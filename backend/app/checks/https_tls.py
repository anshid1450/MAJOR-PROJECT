import ssl
import socket
import datetime
from urllib.parse import urlparse
from typing import Dict, Any, List, Tuple
from cryptography import x509
from cryptography.hazmat.backends import default_backend
from backend.app.core.network import safe_fetch
from backend.app.core.safety import resolve_and_verify_hostname, async_resolve_and_verify_hostname

async def run_check_https_availability(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 1: Evaluates HTTPS availability and accessibility.
    """
    findings = []
    evidence = {}
    status = "passed"

    https_url = f"https://{hostname}/"
    try:
        resp = await safe_fetch(https_url, timeout=8.0)
        evidence = {
            "status_code": resp.status_code,
            "latency_ms": resp.latency_ms,
            "final_url": resp.final_url,
            "reachable": True
        }
        if resp.status_code >= 500:
            status = "warning"
            findings.append({
                "check_id": "CHK_HTTPS_AVAIL",
                "title": f"HTTPS Server Responding with Server Error (HTTP {resp.status_code})",
                "description": f"The HTTPS endpoint was reachable, but returned a server error status code {resp.status_code}.",
                "severity": "medium",
                "confidence": "high",
                "impact": "Users may encounter degradation or availability issues when accessing the secure endpoint.",
                "likelihood": "high",
                "affected_component": "Web Server / Gateway",
                "remediation": "Investigate web server error logs and upstream application gateway status.",
                "verification_steps": f"curl -Iv {https_url}",
                "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Status#server_error_responses"],
                "raw_evidence": f"HTTP Status: {resp.status_code}, Response time: {resp.latency_ms}ms"
            })
    except Exception as e:
        status = "failed"
        evidence = {"reachable": False, "error": str(e)}
        findings.append({
            "check_id": "CHK_HTTPS_AVAIL",
            "title": "HTTPS Endpoint Inaccessible or Unreachable",
            "description": f"Failed to establish a secure HTTPS connection to {hostname}: {str(e)}",
            "severity": "critical",
            "confidence": "high",
            "impact": "Communications are unencrypted, leaving visitors vulnerable to eavesdropping and man-in-the-middle attacks.",
            "likelihood": "high",
            "affected_component": "Network Transport / Port 443",
            "remediation": "Deploy and configure a TLS/SSL certificate on port 443 and ensure firewall rules permit HTTPS traffic.",
            "verification_steps": f"openssl s_client -connect {hostname}:443",
            "references": ["https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Protection_Cheat_Sheet.html"],
            "raw_evidence": f"Connection error: {str(e)}"
        })

    return status, evidence, findings


import asyncio

def _fetch_tls_handshake_sync(hostname: str, port: int = 443, timeout: float = 4.0):
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    with socket.create_connection((hostname, port), timeout=timeout) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as ssock:
            der = ssock.getpeercert(binary_form=True)
            cipher = ssock.cipher()
            ver = ssock.version()
            return der, cipher, ver

async def run_check_tls_certificate(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 2: Inspects TLS Certificate validity, expiration, SAN match, and issuer.
    Executes in a worker thread via asyncio.to_thread to keep the event loop non-blocking.
    """
    findings = []
    evidence = {}
    status = "passed"

    try:
        # Pre-verify IP safety before raw socket connection (non-blocking)
        await async_resolve_and_verify_hostname(hostname)

        der_cert, cipher, tls_version = await asyncio.to_thread(_fetch_tls_handshake_sync, hostname, 443, 4.0)

        if not der_cert:
            return "failed", {"error": "No peer certificate returned"}, findings


        cert = x509.load_der_x509_certificate(der_cert, default_backend())
        
        # Issuer & Subject
        issuer_str = cert.issuer.rfc4514_string()
        subject_str = cert.subject.rfc4514_string()
        
        # Validity dates
        not_before = cert.not_valid_before_utc if hasattr(cert, 'not_valid_before_utc') else cert.not_valid_before.replace(tzinfo=datetime.timezone.utc)
        not_after = cert.not_valid_after_utc if hasattr(cert, 'not_valid_after_utc') else cert.not_valid_after.replace(tzinfo=datetime.timezone.utc)
        now = datetime.datetime.now(datetime.timezone.utc)
        
        days_remaining = (not_after - now).days
        is_expired = now > not_after
        is_not_yet_valid = now < not_before

        # Extract Subject Alternative Names (SAN)
        san_list = []
        try:
            san_ext = cert.extensions.get_extension_for_oid(x509.oid.ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
            san_list = [name.value for name in san_ext.value]
        except Exception:
            pass

        # Hostname matching check
        hostname_matched = False
        hn_lower = hostname.lower()
        for san_name in san_list:
            if isinstance(san_name, str):
                s_lower = san_name.lower()
                if s_lower == hn_lower:
                    hostname_matched = True
                    break
                if s_lower.startswith("*.") and hn_lower.endswith(s_lower[1:]) and hn_lower.count(".") == s_lower.count("."):
                    hostname_matched = True
                    break

        evidence = {
            "tls_version": tls_version,
            "cipher": cipher[0] if cipher else "Unknown",
            "issuer": issuer_str,
            "subject": subject_str,
            "not_before": not_before.isoformat(),
            "not_after": not_after.isoformat(),
            "days_remaining": days_remaining,
            "is_expired": is_expired,
            "hostname_matched": hostname_matched,
            "san_entries": san_list[:10]
        }

        # Analyze findings
        if is_expired:
            status = "failed"
            findings.append({
                "check_id": "CHK_TLS_CERT",
                "title": "TLS/SSL Certificate Expired",
                "description": f"The TLS certificate for {hostname} expired on {not_after.strftime('%Y-%m-%d')}.",
                "severity": "critical",
                "confidence": "high",
                "impact": "Browsers will display severe security warnings, blocking normal users and breaking HTTPS trust.",
                "likelihood": "high",
                "affected_component": "TLS Certificate",
                "remediation": "Renew the TLS certificate immediately using an authorized Certificate Authority (e.g. Let's Encrypt, DigiCert).",
                "verification_steps": f"openssl s_client -connect {hostname}:443 -servername {hostname} | openssl x509 -noout -dates",
                "references": ["https://wiki.mozilla.org/Security/Server_Side_TLS"],
                "raw_evidence": f"Expired on: {not_after.isoformat()}, Days past: {abs(days_remaining)}"
            })
        elif days_remaining <= 14:
            status = "warning"
            findings.append({
                "check_id": "CHK_TLS_CERT",
                "title": f"TLS Certificate Expiring Soon ({days_remaining} Days Remaining)",
                "description": f"The TLS certificate for {hostname} will expire in {days_remaining} days on {not_after.strftime('%Y-%m-%d')}.",
                "severity": "high",
                "confidence": "high",
                "impact": "Imminent expiration risks site outage and security warnings for visitors if automated renewal fails.",
                "likelihood": "high",
                "affected_component": "TLS Certificate Management",
                "remediation": "Ensure automated ACME/certbot renewal is functional or manually renew the certificate.",
                "verification_steps": f"certbot renew --dry-run or openssl s_client -connect {hostname}:443",
                "references": ["https://letsencrypt.org/docs/"],
                "raw_evidence": f"Expires on: {not_after.isoformat()}, Remaining: {days_remaining} days"
            })
        elif days_remaining <= 30:
            status = "warning"
            findings.append({
                "check_id": "CHK_TLS_CERT",
                "title": f"TLS Certificate Renewal Window Approaching ({days_remaining} Days Remaining)",
                "description": f"The certificate has {days_remaining} days remaining before expiration.",
                "severity": "low",
                "confidence": "high",
                "impact": "Operational risk of expiration if not scheduled for renewal.",
                "likelihood": "medium",
                "affected_component": "TLS Certificate Management",
                "remediation": "Verify that your certificate authority's auto-renewal daemon is scheduled.",
                "verification_steps": f"echo | openssl s_client -connect {hostname}:443 -servername {hostname}",
                "references": ["https://wiki.mozilla.org/Security/Server_Side_TLS"],
                "raw_evidence": f"Remaining days: {days_remaining}"
            })

        if not hostname_matched and san_list:
            status = "failed"
            findings.append({
                "check_id": "CHK_TLS_CERT",
                "title": "TLS Certificate Hostname Mismatch",
                "description": f"The certificate does not cover the requested hostname '{hostname}'. SANs found: {', '.join(san_list[:5])}",
                "severity": "critical",
                "confidence": "high",
                "impact": "Clients will reject the connection with a name mismatch warning (SSL_ERROR_BAD_CERT_DOMAIN).",
                "likelihood": "high",
                "affected_component": "TLS Certificate Subject Alternative Names",
                "remediation": "Reissue certificate to include '{hostname}' in the Subject Alternative Name (SAN) extension.",
                "verification_steps": f"openssl s_client -connect {hostname}:443 -servername {hostname}",
                "references": ["https://datatracker.ietf.org/doc/html/rfc6125"],
                "raw_evidence": f"Requested hostname: {hostname}, SANs: {san_list[:5]}"
            })

        if tls_version in ("TLSv1", "TLSv1.1"):
            status = "warning"
            findings.append({
                "check_id": "CHK_TLS_CERT",
                "title": f"Legacy TLS Protocol Detected ({tls_version})",
                "description": f"The server negotiated {tls_version}, which is deprecated by RFC 8996 due to known cryptographic vulnerabilities.",
                "severity": "high",
                "confidence": "high",
                "impact": "Vulnerable to cryptographic downgrade and eavesdropping attacks (POODLE, BEAST).",
                "likelihood": "medium",
                "affected_component": "TLS Protocol Configuration",
                "remediation": "Disable TLS 1.0 and TLS 1.1 on the web server; mandate TLS 1.2 and TLS 1.3.",
                "verification_steps": f"openssl s_client -connect {hostname}:443 -tls1_1",
                "references": ["https://datatracker.ietf.org/doc/html/rfc8996"],
                "raw_evidence": f"Negotiated protocol: {tls_version}"
            })

    except Exception as e:
        status = "failed"
        evidence = {"error": str(e)}
        findings.append({
            "check_id": "CHK_TLS_CERT",
            "title": "TLS Handshake Inspection Failed",
            "description": f"Could not inspect TLS certificate on port 443: {str(e)}",
            "severity": "high",
            "confidence": "medium",
            "impact": "Unable to verify encryption integrity or authenticity.",
            "likelihood": "medium",
            "affected_component": "TLS Handshake / Port 443",
            "remediation": "Verify port 443 is open and configured with a standard TLS listener.",
            "verification_steps": f"openssl s_client -connect {hostname}:443",
            "references": ["https://wiki.mozilla.org/Security/Server_Side_TLS"],
            "raw_evidence": f"Error: {str(e)}"
        })

    return status, evidence, findings


async def run_check_http_redirect(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 3: Inspects port 80 HTTP-to-HTTPS redirect enforcement.
    """
    findings = []
    evidence = {}
    status = "passed"

    http_url = f"http://{hostname}/"
    try:
        resp = await safe_fetch(http_url, follow_redirects=True, timeout=3.5)
        
        redirected_to_https = resp.final_url.startswith("https://")
        redirect_chain = resp.redirect_chain
        
        evidence = {
            "initial_url": http_url,
            "final_url": resp.final_url,
            "redirect_chain": redirect_chain,
            "redirected_to_https": redirected_to_https,
            "status_code": resp.status_code
        }

        if not redirected_to_https:
            status = "warning"
            findings.append({
                "check_id": "CHK_HTTP_REDIRECT",
                "title": "Insecure HTTP Traffic Not Automatically Redirected to HTTPS",
                "description": f"Requests to plain HTTP ({http_url}) did not automatically redirect to an HTTPS destination. Final URL was {resp.final_url}.",
                "severity": "medium",
                "confidence": "high",
                "impact": "Users typing the domain without 'https://' may transmit session tokens or credentials in plaintext, vulnerable to sslstrip attacks.",
                "likelihood": "high",
                "affected_component": "Web Server Redirection Rules (Port 80)",
                "remediation": "Configure an HTTP 301 Permanent Redirect on port 80 to forward all requests to https://{hostname}/.",
                "verification_steps": f"curl -I {http_url}",
                "references": ["https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Strict_Transport_Security_Cheat_Sheet.html"],
                "raw_evidence": f"Initial: {http_url} -> Final: {resp.final_url}, Hops: {len(redirect_chain)}"
            })
    except Exception as e:
        status = "warning"
        evidence = {"error": str(e), "initial_url": http_url}
        # In many modern setups, port 80 is closed entirely; note appropriately
        findings.append({
            "check_id": "CHK_HTTP_REDIRECT",
            "title": "Port 80 Plain HTTP Unreachable or Connection Refused",
            "description": f"Plain HTTP connection to port 80 could not be established ({str(e)}). This may indicate port 80 is filtered or closed.",
            "severity": "informational",
            "confidence": "high",
            "impact": "If port 80 is intentionally closed, users without HSTS bookmarks might fail to reach the site if they omit https://.",
            "likelihood": "low",
            "affected_component": "Port 80 Listener",
            "remediation": "Optionally open port 80 with an immediate 301 redirect to HTTPS for maximum user compatibility.",
            "verification_steps": f"curl -I {http_url}",
            "references": ["https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Protection_Cheat_Sheet.html"],
            "raw_evidence": f"Error: {str(e)}"
        })

    return status, evidence, findings
