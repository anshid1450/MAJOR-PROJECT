import React, { useState } from 'react';
import { X, Copy, Check, Wrench, Terminal, Shield, FileCode2, Globe } from 'lucide-react';
import type { Finding } from '../types';

interface RemediationCodeModalProps {
  hostname: string;
  findings: Finding[];
  onClose: () => void;
  onCopySuccess: () => void;
}

export const RemediationCodeModal: React.FC<RemediationCodeModalProps> = ({
  hostname,
  findings,
  onClose,
  onCopySuccess
}) => {
  const [activeTab, setActiveTab] = useState<'nginx' | 'apache' | 'caddy' | 'dns'>('nginx');
  const [copied, setCopied] = useState(false);

  // Analyze findings to see what directives are needed
  const hasHstsIssue = findings.some(f => f.title.toLowerCase().includes('hsts') || f.check_id === 'CHK_SEC_HEADERS' && f.title.includes('Strict-Transport'));
  const hasXContentType = findings.some(f => f.title.toLowerCase().includes('content-type-options') || f.title.toLowerCase().includes('mime'));
  const hasFrameOptions = findings.some(f => f.title.toLowerCase().includes('frame') || f.title.toLowerCase().includes('clickjacking'));
  const hasCspIssue = findings.some(f => f.title.toLowerCase().includes('content-security-policy') || f.check_id === 'CHK_CSP_DEEP');
  const hasServerTokenIssue = findings.some(f => f.title.toLowerCase().includes('server') && f.title.toLowerCase().includes('disclosure') || f.check_id === 'CHK_SERVER_EXPOSURE');
  const hasSpfIssue = findings.some(f => f.title.toLowerCase().includes('spf') || f.check_id === 'CHK_DNS_CONFIG' && f.title.includes('SPF'));
  const hasDmarcIssue = findings.some(f => f.title.toLowerCase().includes('dmarc') || f.check_id === 'CHK_DNS_CONFIG' && f.title.includes('DMARC'));
  const hasCaaIssue = findings.some(f => f.title.toLowerCase().includes('caa') || f.check_id === 'CHK_DNS_CONFIG' && f.title.includes('CAA'));
  const hasSecTxtIssue = findings.some(f => f.title.toLowerCase().includes('security.txt') || f.check_id === 'CHK_SECURITY_TXT');

  const getNginxConfig = () => {
    let lines: string[] = [
      `# ========================================================`,
      `# CyberSentinel Hardened Configuration for: ${hostname}`,
      `# Place in /etc/nginx/conf.d/${hostname}.conf or inside server { }`,
      `# ========================================================`,
      ``,
      `server {`,
      `    listen 80;`,
      `    server_name ${hostname};`,
      `    # Automatic HTTP to HTTPS redirection`,
      `    return 301 https://$host$request_uri;`,
      `}`,
      ``,
      `server {`,
      `    listen 443 ssl http2;`,
      `    server_name ${hostname};`,
      ``,
      `    # SSL/TLS Protocols (TLS 1.2 and TLS 1.3 only)`,
      `    ssl_protocols TLSv1.2 TLSv1.3;`,
      `    ssl_prefer_server_ciphers on;`,
      `    ssl_session_cache shared:SSL:10m;`,
      `    ssl_session_timeout 1d;`,
      ``,
    ];

    if (hasServerTokenIssue || true) {
      lines.push(`    # Prevent Server Banner & Version Disclosures`);
      lines.push(`    server_tokens off;`);
      lines.push(``);
    }

    lines.push(`    # Defensive Security Response Headers`);
    if (hasHstsIssue || true) {
      lines.push(`    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;`);
    }
    if (hasXContentType || true) {
      lines.push(`    add_header X-Content-Type-Options "nosniff" always;`);
    }
    if (hasFrameOptions || true) {
      lines.push(`    add_header X-Frame-Options "DENY" always;`);
    }
    lines.push(`    add_header Referrer-Policy "strict-origin-when-cross-origin" always;`);
    lines.push(`    add_header Permissions-Policy "geolocation=(), camera=(), microphone=(), payment=()" always;`);
    lines.push(`    add_header Cross-Origin-Opener-Policy "same-origin" always;`);

    if (hasCspIssue || true) {
      lines.push(``);
      lines.push(`    # Content-Security-Policy (Restricts unauthorized script/style injection)`);
      lines.push(`    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self';" always;`);
    }

    if (hasSecTxtIssue) {
      lines.push(``);
      lines.push(`    # RFC 9116 security.txt vulnerability disclosure`);
      lines.push(`    location ^~ /.well-known/security.txt {`);
      lines.push(`        alias /var/www/${hostname}/.well-known/security.txt;`);
      lines.push(`        default_type text/plain;`);
      lines.push(`    }`);
    }

    lines.push(`}`);
    return lines.join('\n');
  };

  const getApacheConfig = () => {
    return [
      `# ========================================================`,
      `# CyberSentinel Hardened Configuration for Apache (.htaccess)`,
      `# Target Hostname: ${hostname}`,
      `# ========================================================`,
      ``,
      `# 1. Force HTTPS Redirection`,
      `<IfModule mod_rewrite.c>`,
      `    RewriteEngine On`,
      `    RewriteCond %{HTTPS} off`,
      `    RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]`,
      `</IfModule>`,
      ``,
      `# 2. Hide Server Banner & Token Disclosures`,
      `ServerSignature Off`,
      `ServerTokens Prod`,
      ``,
      `# 3. Defensive Security Headers`,
      `<IfModule mod_headers.c>`,
      `    # HSTS`,
      `    Header always set Strict-Transport-Security "max-age=63072000; includeSubDomains; preload"`,
      `    # MIME Sniffing Defense`,
      `    Header always set X-Content-Type-Options "nosniff"`,
      `    # Clickjacking Defense`,
      `    Header always set X-Frame-Options "DENY"`,
      `    # Cross-Origin Policies`,
      `    Header always set Referrer-Policy "strict-origin-when-cross-origin"`,
      `    Header always set Cross-Origin-Opener-Policy "same-origin"`,
      `    Header always set Permissions-Policy "geolocation=(), camera=(), microphone=()"`,
      `    # Content-Security-Policy`,
      `    Header always set Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none';"`,
      `</IfModule>`,
    ].join('\n');
  };

  const getCaddyConfig = () => {
    return [
      `# ========================================================`,
      `# CyberSentinel Caddyfile Security Configuration`,
      `# Target: ${hostname}`,
      `# ========================================================`,
      ``,
      `${hostname} {`,
      `    # Security response headers`,
      `    header {`,
      `        Strict-Transport-Security "max-age=63072000; includeSubDomains; preload"`,
      `        X-Content-Type-Options "nosniff"`,
      `        X-Frame-Options "DENY"`,
      `        Referrer-Policy "strict-origin-when-cross-origin"`,
      `        Permissions-Policy "camera=(), microphone=(), geolocation=()"`,
      `        Content-Security-Policy "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none';"`,
      `        -Server`,
      `    }`,
      `}`,
    ].join('\n');
  };

  const getDnsConfig = () => {
    return [
      `; ========================================================`,
      `; CyberSentinel Anti-Spoofing & DNS Hardening Records`,
      `; Domain: ${hostname}`,
      `; Add these resource records to your DNS provider (Cloudflare, Route53, Namecheap)`,
      `; ========================================================`,
      ``,
      `; 1. SPF Record (Prevents email address forgery from unauthorized mail servers)${hasSpfIssue ? ' [DETECTED DEFICIT]' : ''}`,
      `${hostname}. IN TXT "v=spf1 -all"`,
      `; (If using Google Workspace: "v=spf1 include:_spf.google.com ~all")`,
      ``,
      `; 2. DMARC Policy (Instructs receiving mail servers on rejecting unauthenticated email)${hasDmarcIssue ? ' [DETECTED DEFICIT]' : ''}`,
      `_dmarc.${hostname}. IN TXT "v=DMARC1; p=reject; rua=mailto:security@${hostname}; pct=100; sp=reject"`,
      ``,
      `; 3. CAA Record (Certificate Authority Authorization - prevents fraudulent cert issuance)${hasCaaIssue ? ' [DETECTED DEFICIT]' : ''}`,
      `${hostname}. IN CAA 0 issue "letsencrypt.org"`,
      `${hostname}. IN CAA 0 issue "digicert.com"`,
      `${hostname}. IN CAA 0 iodef "mailto:security@${hostname}"`,
      ``,
      `; 4. RFC 9116 security.txt Contact Information`,
      `; Place at: https://${hostname}/.well-known/security.txt`,
      `Contact: mailto:security@${hostname}`,
      `Expires: 2027-12-31T23:59:59.000Z`,
      `Preferred-Languages: en`,
    ].join('\n');
  };

  const getCurrentSnippet = () => {
    if (activeTab === 'nginx') return getNginxConfig();
    if (activeTab === 'apache') return getApacheConfig();
    if (activeTab === 'caddy') return getCaddyConfig();
    return getDnsConfig();
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(getCurrentSnippet());
    setCopied(true);
    onCopySuccess();
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-fadeIn">
      <div className="relative w-full max-w-4xl max-h-[90vh] flex flex-col bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-800 bg-slate-950/70">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-blue-500/10 border border-blue-500/30 text-cyan-400">
              <Wrench className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                1-Click Remediation & Hardening Generator
              </h3>
              <p className="text-xs text-slate-400">
                Ready-to-deploy configuration rules synthesized from detected findings for <span className="font-mono text-cyan-300">{hostname}</span>
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Tab Selection */}
        <div className="px-6 pt-4 border-b border-slate-800 bg-slate-950/40 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setActiveTab('nginx')}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer ${
                activeTab === 'nginx'
                  ? 'border-cyan-400 text-cyan-300 bg-slate-900/80'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <FileCode2 className="w-3.5 h-3.5" />
              Nginx Configuration
            </button>
            <button
              onClick={() => setActiveTab('apache')}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer ${
                activeTab === 'apache'
                  ? 'border-cyan-400 text-cyan-300 bg-slate-900/80'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Terminal className="w-3.5 h-3.5" />
              Apache (.htaccess)
            </button>
            <button
              onClick={() => setActiveTab('caddy')}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer ${
                activeTab === 'caddy'
                  ? 'border-cyan-400 text-cyan-300 bg-slate-900/80'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Shield className="w-3.5 h-3.5" />
              Caddy Server
            </button>
            <button
              onClick={() => setActiveTab('dns')}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer ${
                activeTab === 'dns'
                  ? 'border-cyan-400 text-cyan-300 bg-slate-900/80'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Globe className="w-3.5 h-3.5" />
              DNS Records & CAA
            </button>
          </div>

          <button
            onClick={handleCopy}
            className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-xs font-bold text-white bg-blue-600 hover:bg-blue-500 transition shadow cursor-pointer mb-2"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-300" /> : <Copy className="w-3.5 h-3.5" />}
            {copied ? 'Copied to Clipboard!' : 'Copy Snippet'}
          </button>
        </div>

        {/* Code Content */}
        <div className="flex-1 overflow-y-auto p-6 bg-slate-950 font-mono text-xs">
          <pre className="text-cyan-300 leading-relaxed overflow-x-auto whitespace-pre selection:bg-cyan-500/30">
            {getCurrentSnippet()}
          </pre>
        </div>

        {/* Footer info */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/70 flex items-center justify-between text-xs text-slate-400">
          <span className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
            Includes automatic mitigation directives for all detected missing security headers & policies.
          </span>
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold cursor-pointer transition"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
