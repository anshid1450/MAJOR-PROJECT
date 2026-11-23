import shutil
import socket
import asyncio
import re
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.safety import resolve_and_verify_hostname

# Approved standard service ports to audit safely
AUDIT_PORTS = [
    (21, "FTP", "File Transfer Protocol"),
    (22, "SSH", "Secure Shell Remote Access"),
    (25, "SMTP", "Simple Mail Transfer Protocol"),
    (53, "DNS", "Domain Name System"),
    (80, "HTTP", "Hypertext Transfer Protocol"),
    (110, "POP3", "Post Office Protocol"),
    (143, "IMAP", "Internet Message Access Protocol"),
    (443, "HTTPS", "HTTP over Transport Layer Security"),
    (465, "SMTPS", "Secure SMTP over TLS"),
    (587, "Submission", "Mail Submission Agent"),
    (993, "IMAPS", "Secure IMAP over TLS"),
    (995, "POP3S", "Secure POP3 over TLS"),
    (3306, "MySQL", "MySQL Database Service"),
    (5432, "PostgreSQL", "PostgreSQL Database Service"),
    (6379, "Redis", "Redis In-Memory Data Store"),
    (8000, "HTTP-Alt", "Common Web App / Testbed Port"),
    (8080, "HTTP-Proxy", "Alternative Web Port / Proxy"),
    (8443, "HTTPS-Alt", "Alternative Secure Web Port")
]

# Reliable offline CVE and security advisory knowledge base for detected services
SERVICE_CVE_KNOWLEDGE = {
    "ftp": {
        "cwe": "CWE-319",
        "title": "Cleartext FTP Service Exposed",
        "severity": "medium",
        "description": "Cleartext FTP transmits user credentials and file contents unencrypted over the wire.",
        "remediation": "Migrate from unencrypted FTP to SFTP (SSH File Transfer Protocol) or FTPS with enforced TLS.",
        "cve": "CWE-319 / Cleartext Protocol"
    },
    "redis": {
        "cwe": "CWE-284",
        "title": "Exposed Redis Database Port (Port 6379)",
        "severity": "critical",
        "description": "Redis database port is reachable over the network. If configured without strong authentication, attackers can achieve remote code execution.",
        "remediation": "Bind Redis to localhost (127.0.0.1), enable protected-mode yes, and configure strong requirepass.",
        "cve": "CWE-284 / Exposed Datastore"
    },
    "mysql": {
        "cwe": "CWE-284",
        "title": "Database Listener Directly Exposed to Network (Port 3306)",
        "severity": "high",
        "description": "MySQL database port is publicly accessible, increasing exposure to authentication attacks and zero-day exploits.",
        "remediation": "Restrict database access to application servers using firewall rules or VPN; bind to internal interface.",
        "cve": "CWE-284 / Exposed Database"
    },
    "postgresql": {
        "cwe": "CWE-284",
        "title": "PostgreSQL Listener Exposed to Network (Port 5432)",
        "severity": "high",
        "description": "PostgreSQL port is directly accessible over the network.",
        "remediation": "Configure pg_hba.conf to whitelist only authorized application IPs and require TLS connections.",
        "cve": "CWE-284 / Exposed Database"
    }
}

async def probe_single_port(host: str, port: int, service_name: str, timeout: float = 1.5) -> Optional[Dict[str, Any]]:
    """Probes a single port asynchronously and grabs banner if available."""
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=timeout
        )
        banner = ""
        try:
            # Send small probe to prompt service banner (if interactive)
            if port in (21, 22, 25, 110, 143):
                data = await asyncio.wait_for(reader.read(256), timeout=1.0)
                banner = data.decode("utf-8", errors="replace").strip()
            elif port in (80, 8000, 8080):
                writer.write(b"HEAD / HTTP/1.0\r\n\r\n")
                await writer.drain()
                data = await asyncio.wait_for(reader.read(256), timeout=1.0)
                banner_first_line = data.decode("utf-8", errors="replace").split("\r\n")[0]
                banner = banner_first_line.strip()
        except Exception:
            pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass

        return {
            "port": port,
            "service": service_name,
            "state": "open",
            "banner": banner
        }
    except Exception:
        return None

async def run_check_network_services(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Network Reconnaissance & Service Assessment Check
    Identifies open ports, service banners, and maps them to known vulnerabilities.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    nmap_path = shutil.which("nmap")
    has_nmap = bool(nmap_path)

    evidence["nmap_installed"] = has_nmap
    if not has_nmap:
        evidence["actionable_notice"] = (
            "Nmap binary not found in system PATH. For deeper OS fingerprinting and advanced NSE scripts, "
            "install Nmap (https://nmap.org/download.html) and add to PATH. CyberSentinel AI executed "
            "safe native Python asynchronous socket service banner reconnaissance."
        )

    try:
        # Resolve target host to verified IP
        resolved_ips = resolve_and_verify_hostname(hostname, allow_local=allow_local)
        target_ip = resolved_ips[0]
        evidence["target_ip"] = target_ip

        open_services: List[Dict[str, Any]] = []

        # Run concurrent port probing on approved ports
        tasks = [
            probe_single_port(target_ip, p_num, p_name)
            for p_num, p_name, _ in AUDIT_PORTS
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for res in results:
            if isinstance(res, dict) and res.get("state") == "open":
                open_services.append(res)

        evidence["open_services_count"] = len(open_services)
        evidence["open_services"] = open_services

        # Analyze detected services and correlate with security advisories
        for svc in open_services:
            p_num = svc["port"]
            s_name = svc["service"].lower()
            banner = svc["banner"]

            # Check database exposure
            if s_name in SERVICE_CVE_KNOWLEDGE:
                advisory = SERVICE_CVE_KNOWLEDGE[s_name]
                if advisory["severity"] == "critical":
                    status = "failed"
                elif status != "failed" and advisory["severity"] in ("high", "medium"):
                    status = "warning"

                findings.append({
                    "check_id": "CHK_NET_SERVICES",
                    "title": advisory["title"],
                    "description": (
                        f"Port {p_num} ({svc['service']}) was confirmed open on {hostname} ({target_ip}). "
                        f"{advisory['description']} Banner: '{banner or 'Silent/TLS'}'."
                    ),
                    "severity": advisory["severity"],
                    "confidence": "confirmed",
                    "impact": "Exposes management services to brute-force attacks and protocol-specific exploit vectors.",
                    "likelihood": "high",
                    "affected_component": f"Network Service: {svc['service']} (Port {p_num})",
                    "remediation": advisory["remediation"],
                    "verification_steps": f"nc -zv {hostname} {p_num}",
                    "references": [
                        "https://cwe.mitre.org/data/definitions/284.html",
                        f"https://nvd.nist.gov/vuln/search#/default?keyword={svc['service']}"
                    ],
                    "raw_evidence": f"Port: {p_num}\nService: {svc['service']}\nBanner: {banner or 'None'}"
                })

            # Check SSH banner version disclosure
            if p_num == 22 and banner:
                findings.append({
                    "check_id": "CHK_NET_SERVICES",
                    "title": f"SSH Service Version Disclosed via Port 22 Banner ('{banner}')",
                    "description": f"The SSH daemon at {hostname}:22 announces software release: '{banner}'.",
                    "severity": "low",
                    "confidence": "confirmed",
                    "impact": "Allows adversaries to query vulnerability databases for target release exploits.",
                    "likelihood": "high",
                    "affected_component": "SSH Daemon (Port 22)",
                    "remediation": "Restrict SSH access via VPN/firewall allowlists and disable verbose banner banners.",
                    "verification_steps": f"nc -zv {hostname} 22",
                    "references": ["https://cwe.mitre.org/data/definitions/200.html"],
                    "raw_evidence": f"SSH Banner: {banner}"
                })

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
