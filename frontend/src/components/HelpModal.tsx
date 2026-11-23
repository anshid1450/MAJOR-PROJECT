import React, { useState } from 'react';
import { X, HelpCircle, Shield, CheckCircle2, Lock, Cpu, Sparkles, BookOpen } from 'lucide-react';

interface HelpModalProps {
  onClose: () => void;
}

export const HelpModal: React.FC<HelpModalProps> = ({ onClose }) => {
  const [activeTab, setActiveTab] = useState<'pipeline' | 'checks' | 'scoring' | 'safety' | 'faq'>('pipeline');

  const approvedChecksList = [
    { id: 'CHK_HTTPS_AVAIL', name: 'HTTPS Availability', cat: 'Transport Security', desc: 'Validates port 443 TLS reachability, HTTP response code, and latency.' },
    { id: 'CHK_TLS_CERT', name: 'TLS Certificate Validity', cat: 'Transport Security', desc: 'Inspects expiration date, days remaining, CA issuer trust chain, and Subject Alternative Names (SAN).' },
    { id: 'CHK_HTTP_REDIRECT', name: 'HTTP-to-HTTPS Redirection', cat: 'Network Transport', desc: 'Verifies insecure port 80 requests automatically upgrade with 301/308 redirects to secure HTTPS.' },
    { id: 'CHK_SEC_HEADERS', name: 'HTTP Security Headers', cat: 'HTTP Configuration', desc: 'Audits HSTS (Strict-Transport-Security), nosniff (X-Content-Type-Options), and frame-ancestors.' },
    { id: 'CHK_COOKIES', name: 'Cookie Security Flags', cat: 'Session Defense', desc: 'Verifies Set-Cookie headers enforce Secure, HttpOnly, and SameSite (Lax/Strict) attributes.' },
    { id: 'CHK_DNS_CONFIG', name: 'DNS Anti-Spoofing & CAA', cat: 'DNS Security', desc: 'Inspects CAA certificate issuance policies, SPF email authorization, and DMARC anti-phishing policies.' },
    { id: 'CHK_SERVER_EXPOSURE', name: 'Server Banner Disclosure', cat: 'Information Disclosure', desc: 'Detects detailed web server software releases in Server and X-Powered-By response headers.' },
    { id: 'CHK_INFO_DISCLOSURE', name: 'Infrastructure Metadata', cat: 'Information Disclosure', desc: 'Probes for leaked internal IP addresses, debugging headers, and verbose stack traces.' },
    { id: 'CHK_CSP_DEEP', name: 'CSP Syntactic Analysis', cat: 'Client Defense', desc: 'Syntactically analyzes Content-Security-Policy for unsafe-inline, unsafe-eval, and wildcard script sources.' },
    { id: 'CHK_WEB_CONFIG', name: 'Web Config & Isolation', cat: 'HTTP Configuration', desc: 'Checks Content-Type charset specification, Cross-Origin-Opener-Policy (COOP), and MIME protections.' },
    { id: 'CHK_SECURITY_TXT', name: 'RFC 9116 security.txt', cat: 'Compliance', desc: 'Verifies presence of /.well-known/security.txt for standard ethical vulnerability disclosure contact.' },
    { id: 'CHK_RELIABILITY', name: 'Scan Scope Integrity', cat: 'Integrity & Audit', desc: 'Cross-checks planned vs completed probes, confirming zero scope overflow and audit completeness.' },
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/85 backdrop-blur-md animate-fadeIn">
      <div className="relative w-full max-w-4xl max-h-[90vh] flex flex-col bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-800 bg-slate-950/70">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
              <HelpCircle className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                CyberSentinel AI — Architecture & Methodology Guide
              </h3>
              <p className="text-xs text-slate-400">
                Major Project Framework • Safe Agentic Auditing • Deterministic Risk Scoring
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
        <div className="px-6 pt-3 border-b border-slate-800 bg-slate-950/40 flex flex-wrap gap-2">
          <button
            onClick={() => setActiveTab('pipeline')}
            className={`px-3.5 py-2 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
              activeTab === 'pipeline'
                ? 'border-cyan-400 text-cyan-300 bg-slate-900'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Cpu className="w-3.5 h-3.5" />
            Agent Pipeline
          </button>
          <button
            onClick={() => setActiveTab('checks')}
            className={`px-3.5 py-2 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
              activeTab === 'checks'
                ? 'border-cyan-400 text-cyan-300 bg-slate-900'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Shield className="w-3.5 h-3.5" />
            12 Approved Probes
          </button>
          <button
            onClick={() => setActiveTab('scoring')}
            className={`px-3.5 py-2 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
              activeTab === 'scoring'
                ? 'border-cyan-400 text-cyan-300 bg-slate-900'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" />
            Scoring Math
          </button>
          <button
            onClick={() => setActiveTab('safety')}
            className={`px-3.5 py-2 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
              activeTab === 'safety'
                ? 'border-cyan-400 text-cyan-300 bg-slate-900'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Lock className="w-3.5 h-3.5" />
            SSRF & Safety Guardrails
          </button>
          <button
            onClick={() => setActiveTab('faq')}
            className={`px-3.5 py-2 text-xs font-semibold rounded-t-xl border-b-2 transition cursor-pointer flex items-center gap-1.5 ${
              activeTab === 'faq'
                ? 'border-cyan-400 text-cyan-300 bg-slate-900'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            FAQ & Tips
          </button>
        </div>

        {/* Tab Content Body */}
        <div className="flex-1 overflow-y-auto p-6 text-xs text-slate-300 space-y-6">
          {/* 1. Pipeline */}
          {activeTab === 'pipeline' && (
            <div className="space-y-4">
              <h4 className="text-sm font-bold text-white uppercase tracking-wider">
                Autonomous Controlled Agent Pipeline
              </h4>
              <p className="text-slate-400 leading-relaxed">
                CyberSentinel AI operates in strict sequential phases under a closed execution sandbox. It gathers empirical network telemetry without active exploitation or invasive payloads.
              </p>

              <div className="grid grid-cols-1 md:grid-cols-5 gap-3 pt-2">
                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <span className="font-mono text-cyan-400 font-bold text-[11px]">PHASE 1</span>
                  <div className="font-bold text-white text-xs">Scope Validation</div>
                  <p className="text-[11px] text-slate-400 leading-snug">
                    Resolves domain, inspects target IP against RFC 1918 & cloud metadata, and verifies user authorization.
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <span className="font-mono text-cyan-400 font-bold text-[11px]">PHASE 2</span>
                  <div className="font-bold text-white text-xs">Assessment Planning</div>
                  <p className="text-[11px] text-slate-400 leading-snug">
                    Assembles whitelist of approved check probes according to the selected profile (Quick, Standard, or Extended).
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <span className="font-mono text-cyan-400 font-bold text-[11px]">PHASE 3</span>
                  <div className="font-bold text-white text-xs">Concurrent Probes</div>
                  <p className="text-[11px] text-slate-400 leading-snug">
                    Executes non-destructive checks concurrently with bounded async semaphores (Max 4 concurrent probes).
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <span className="font-mono text-cyan-400 font-bold text-[11px]">PHASE 4</span>
                  <div className="font-bold text-white text-xs">Deterministic Scoring</div>
                  <p className="text-[11px] text-slate-400 leading-snug">
                    Calculates deterministic posture score from 0-100 using mathematical penalty heuristics.
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <span className="font-mono text-cyan-400 font-bold text-[11px]">PHASE 5</span>
                  <div className="font-bold text-white text-xs">AI Correlation & PDF</div>
                  <p className="text-[11px] text-slate-400 leading-snug">
                    Synthesizes executive impact themes and compiles an audit-ready multi-page ReportLab PDF.
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* 2. Approved Checks */}
          {activeTab === 'checks' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-bold text-white uppercase tracking-wider">
                  Approved Check Registry (12 Core Probes)
                </h4>
                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/15 text-emerald-400">
                  100% Non-Destructive
                </span>
              </div>
              <p className="text-slate-400 leading-relaxed">
                CyberSentinel strictly adheres to an approved registry. No arbitrary or intrusive commands are executed.
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
                {approvedChecksList.map(chk => (
                  <div key={chk.id} className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-bold text-white">{chk.name}</span>
                        <span className="font-mono text-[10px] text-cyan-400">{chk.id}</span>
                      </div>
                      <span className="text-[10px] text-slate-500 uppercase tracking-wider block mb-1.5">{chk.cat}</span>
                      <p className="text-slate-400 leading-relaxed text-[11px]">{chk.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 3. Scoring Math */}
          {activeTab === 'scoring' && (
            <div className="space-y-4">
              <h4 className="text-sm font-bold text-white uppercase tracking-wider">
                Deterministic Posture Scoring Model
              </h4>
              <p className="text-slate-400 leading-relaxed">
                Rather than using unpredictable opaque algorithms, CyberSentinel implements an explainable, deterministic penalty-based scoring formula:
              </p>

              <div className="p-4 rounded-xl bg-slate-950 border border-cyan-500/30 font-mono text-cyan-300 text-sm text-center">
                Posture Score = max( 0 , 100 - [ 25 × Crit + 15 × High + 7 × Med + 3 × Low ] )
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
                <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <h5 className="font-bold text-white text-xs">Penalty Weight Matrix</h5>
                  <div className="space-y-1.5 font-mono text-[11px]">
                    <div className="flex justify-between text-rose-400"><span>Critical Severity:</span><span>-25 points each</span></div>
                    <div className="flex justify-between text-orange-400"><span>High Severity:</span><span>-15 points each</span></div>
                    <div className="flex justify-between text-amber-400"><span>Medium Severity:</span><span>-7 points each</span></div>
                    <div className="flex justify-between text-blue-400"><span>Low Severity:</span><span>-3 points each</span></div>
                    <div className="flex justify-between text-slate-400"><span>Informational:</span><span>0 points (informational only)</span></div>
                  </div>
                </div>

                <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <h5 className="font-bold text-white text-xs">Rating Benchmark Scale</h5>
                  <div className="space-y-1.5 text-[11px]">
                    <div className="flex justify-between"><span className="text-emerald-400 font-bold">90 – 100:</span><span>Exceptional Security Posture</span></div>
                    <div className="flex justify-between"><span className="text-teal-400 font-bold">75 – 89:</span><span>Good Posture (Minor configuration items)</span></div>
                    <div className="flex justify-between"><span className="text-amber-400 font-bold">60 – 74:</span><span>Needs Attention (Defensive headers missing)</span></div>
                    <div className="flex justify-between"><span className="text-orange-400 font-bold">40 – 59:</span><span>High Risk (Insecure transport or scripting)</span></div>
                    <div className="flex justify-between"><span className="text-rose-400 font-bold">0 – 39:</span><span>Critical Risk (Cert errors, public stack traces)</span></div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* 4. Safety Guardrails */}
          {activeTab === 'safety' && (
            <div className="space-y-4">
              <h4 className="text-sm font-bold text-white uppercase tracking-wider">
                Target Safety & SSRF Guardrails
              </h4>
              <p className="text-slate-400 leading-relaxed">
                CyberSentinel AI implements enterprise-grade guardrails to ensure outbound network operations cannot be manipulated into an SSRF (Server-Side Request Forgery) or internal reconnaissance attack vector.
              </p>

              <div className="space-y-2.5 pt-2">
                <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 flex items-start gap-3">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-bold text-white">Private Subnet Blocking (RFC 1918)</span>
                    <p className="text-slate-400 text-[11px] mt-0.5">
                      Target hostnames resolving to 10.0.0.0/8, 172.16.0.0/12, or 192.168.0.0/16 are automatically rejected.
                    </p>
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 flex items-start gap-3">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-bold text-white">Loopback & Cloud Metadata Protection</span>
                    <p className="text-slate-400 text-[11px] mt-0.5">
                      127.0.0.0/8 (localhost) and cloud metadata services (169.254.169.254) are strictly blocked.
                    </p>
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 flex items-start gap-3">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-bold text-white">Hop-by-Hop Redirect Validation (Anti-DNS Rebinding)</span>
                    <p className="text-slate-400 text-[11px] mt-0.5">
                      On every HTTP redirect hop, the destination IP address is re-resolved and re-validated before issuing subsequent socket connections.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* 5. FAQ */}
          {activeTab === 'faq' && (
            <div className="space-y-3">
              <h4 className="text-sm font-bold text-white uppercase tracking-wider mb-2">
                Frequently Asked Questions
              </h4>

              <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1">
                <span className="font-bold text-white">What targets can I safely test for demos?</span>
                <p className="text-slate-400 text-[11px] leading-relaxed">
                  You can use our 1-click testbed buttons for <code>example.com</code> (RFC 2606 standard domain), <code>scanme.nmap.org</code> (Nmap project authorized testbed), or <code>owasp.org</code>.
                </p>
              </div>

              <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1">
                <span className="font-bold text-white">Does CyberSentinel require an external paid AI API?</span>
                <p className="text-slate-400 text-[11px] leading-relaxed">
                  No! CyberSentinel features a 100% offline Deterministic Correlation Engine that runs completely locally without API keys or costs. Gemini/OpenAI integration is an optional enhancement for enriched summaries.
                </p>
              </div>

              <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1">
                <span className="font-bold text-white">How do I fix findings detected on my site?</span>
                <p className="text-slate-400 text-[11px] leading-relaxed">
                  Open the assessment report and click <strong>"1-Click Remediation Config"</strong> to get instant copy-pasteable Nginx, Apache, or Caddy configuration blocks that fix all detected missing headers.
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/70 flex justify-end">
          <button
            onClick={onClose}
            className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs transition cursor-pointer"
          >
            Got It
          </button>
        </div>
      </div>
    </div>
  );
};
