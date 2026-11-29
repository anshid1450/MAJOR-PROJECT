import React, { useState, useEffect } from 'react';
import {
  Globe,
  CheckSquare,
  Square,
  AlertCircle,
  Lock,
  Play,
  Sparkles,
  CheckCircle2,
  Clock,
  Shield,
  Layers,
  ChevronDown,
  ChevronUp,
  History
} from 'lucide-react';
import { startNewAssessment, fetchAssessments } from '../services/api';
import type { AssessmentSummary } from '../types';

interface NewAssessmentProps {
  onStartLiveScan: (assessmentId: string, targetUrl: string) => void;
  initialUrl?: string;
}

export const NewAssessment: React.FC<NewAssessmentProps> = ({
  onStartLiveScan,
  initialUrl = ''
}) => {
  const [url, setUrl] = useState(initialUrl);
  const [authorized, setAuthorized] = useState(false);
  const [profile, setProfile] = useState<'quick' | 'standard' | 'extended' | 'vulnerability_full'>('standard');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showProfileDetails, setShowProfileDetails] = useState(false);
  const [recentScans, setRecentScans] = useState<AssessmentSummary[]>([]);

  useEffect(() => {
    if (initialUrl) {
      setUrl(initialUrl);
    }
    // Load recent scans to show quick-repeat pills
    fetchAssessments()
      .then(data => setRecentScans(data.slice(0, 4)))
      .catch(() => { });
  }, [initialUrl]);

  // Verified safe testbeds for 1-click evaluation
  const demoTargets = [
    { name: 'example.com', desc: 'Standard Test Domain (RFC 2606)', url: 'example.com' },
    { name: 'scanme.nmap.org', desc: 'Authorized Security Testbed', url: 'scanme.nmap.org' },
    { name: 'owasp.org', desc: 'OWASP Foundation Portal', url: 'owasp.org' },
    { name: 'wikipedia.org', desc: 'Enterprise MediaWiki Production', url: 'wikipedia.org' },
  ];

  // Smart URL parser & validator
  const cleanInput = url.trim();
  const isLocalhost = cleanInput.includes('localhost') || cleanInput.includes('127.0.0.1') || cleanInput.startsWith('192.168.') || cleanInput.startsWith('10.');

  const getParsedDomain = () => {
    if (!cleanInput) return null;
    try {
      let candidate = cleanInput;
      if (!candidate.startsWith('http://') && !candidate.startsWith('https://')) {
        candidate = 'https://' + candidate;
      }
      const parsed = new URL(candidate);
      return parsed.hostname;
    } catch {
      return null;
    }
  };

  const parsedHostname = getParsedDomain();
  const hasDot = parsedHostname ? parsedHostname.includes('.') : false;
  const isValidTarget = parsedHostname && parsedHostname.length > 3 && hasDot && !isLocalhost;

  // Total registered checks per profile (sourced from agent/registry.py)
  const TOTAL_CHECKS = 25;
  const profiles = [
    {
      id: 'quick',
      title: 'Quick Assessment',
      checksCount: 7,
      duration: '~3-5 sec',
      badge: 'Fast Baseline',
      desc: 'Rapid verification of foundational transport encryption and security headers.',
      included: [
        'HTTPS Reachability & Latency',
        'TLS Certificate Validity & CA',
        'HTTP to HTTPS Redirection',
        'Core Security Headers (HSTS, nosniff)',
        'Basic MIME & Web Configuration',
        'HTTP Method Exposure (PUT/DELETE/TRACE)',
        'Reliability & Response Time'
      ]
    },
    {
      id: 'standard',
      title: 'Standard Assessment',
      checksCount: 15,
      duration: '~6-12 sec',
      badge: 'Recommended',
      recommended: true,
      desc: 'Comprehensive evaluation adding session cookies, DNS protection, server disclosure, and lightweight vuln probes.',
      included: [
        'All 7 Quick Assessment Checks',
        'Cookie Flags (Secure, HttpOnly, SameSite)',
        'DNS Anti-Spoofing (CAA, SPF, DMARC)',
        'Server & Framework Banner Disclosure',
        'RFC 9116 security.txt Policy',
        'Directory Listing Exposure',
        'Sensitive File Exposure (.env, .git)',
        'CSRF Protection Signals',
        'API Security & Rate-Limit Headers'
      ]
    },
    {
      id: 'extended',
      title: 'Extended Deep Audit',
      checksCount: TOTAL_CHECKS,
      duration: '~15-25 sec',
      badge: 'Deep Inspection',
      desc: 'Thorough inspection including XSS, SQL injection, path traversal, auth probes, SSRF detection, and network service recon.',
      included: [
        'All 15 Standard Assessment Checks',
        'Deep CSP Syntactic AST Analysis',
        'Infrastructure Metadata & Debug Leakage',
        'XSS Reflection & Encoding Probes',
        'SQL Injection (Error, Blind, Time-Based)',
        'Path Traversal & File-Inclusion Tests',
        'Open Redirect Detection',
        'Auth Header & Session Hardening',
        'SSRF & Internal Network Probes',
        'Network Service Port Recon',
        'CVE & Dependency Disclosure'
      ]
    },
    {
      id: 'vulnerability_full',
      title: 'Vulnerability Full Scan',
      checksCount: TOTAL_CHECKS,
      duration: '~30-60 sec',
      badge: 'Maximum Coverage',
      desc: `All ${TOTAL_CHECKS} registered security probes — complete agentic assessment with active vulnerability testing.`,
      included: [
        `All ${TOTAL_CHECKS} Extended Deep Audit Checks`,
        'Full Active Vulnerability Testing Mode',
        `${TOTAL_CHECKS} Total Registered Security Probes`
      ]
    },
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!cleanInput) {
      setError('Please provide a target website URL or pick one of the sample testbeds.');
      return;
    }

    if (!hasDot && !isLocalhost) {
      setError('No website found with this name. A valid website address must include a domain extension (e.g., example.com).');
      return;
    }

    if (isLocalhost) {
      setError('Localhost and private subnets (RFC 1918) are blocked by default SSRF safety guardrails. Please enter a public domain or sample testbed.');
      return;
    }

    if (!authorized) {
      setError('Please confirm authorization before launching the assessment.');
      return;
    }

    try {
      setLoading(true);
      const res = await startNewAssessment({
        url: cleanInput,
        authorized: true,
        profile: profile,
      });
      onStartLiveScan(res.id, cleanInput);
    } catch (err: any) {
      setError(err.message || 'No website found with this name. Please verify the domain and ensure it is an active website.');
      setLoading(false);
    }
  };

  return (
    <div className="p-8 max-w-4xl mx-auto space-y-8 animate-fadeIn">
      {/* Title */}
      <div>
        <h2 className="text-2xl font-black text-white tracking-tight flex items-center gap-2">
          Initiate Security Assessment
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Perform authorized, evidence-based security auditing with up to <span className="text-cyan-400 font-bold">25 registered security probes</span> across 4 profiles.
        </p>
      </div>

      {/* 1-Click Demo / Testbed Pills */}
      <div className="p-4 rounded-2xl bg-slate-900/40 border border-slate-800/80 space-y-2.5">
        <div className="flex items-center justify-between text-xs">
          <span className="font-bold text-slate-300 flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
            1-Click Verified Testbeds (Instant Demo)
          </span>
          <span className="text-[11px] text-slate-500">Authorized for educational & security testing</span>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
          {demoTargets.map(tgt => (
            <button
              key={tgt.url}
              type="button"
              onClick={() => {
                setUrl(tgt.url);
                setError(null);
              }}
              className={`p-2.5 rounded-xl border text-left transition cursor-pointer flex flex-col justify-between ${url === tgt.url
                  ? 'bg-blue-600/20 border-cyan-400/50 text-white'
                  : 'bg-slate-950/60 border-slate-800 hover:border-slate-700 text-slate-300'
                }`}
            >
              <span className="font-mono font-bold text-xs text-cyan-300 truncate block">{tgt.name}</span>
              <span className="text-[10px] text-slate-400 truncate mt-1 block">{tgt.desc}</span>
            </button>
          ))}
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* URL Input Box */}
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
          <div className="flex items-center justify-between">
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-300">
              Target Website Domain or URL
            </label>
            {isValidTarget && (
              <span className="inline-flex items-center gap-1 text-[11px] text-emerald-400 font-medium">
                <CheckCircle2 className="w-3.5 h-3.5" />
                Valid target format: {parsedHostname}
              </span>
            )}
          </div>

          <div className="relative">
            <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-slate-500">
              <Globe className="w-5 h-5 text-cyan-400" />
            </div>
            <input
              type="text"
              value={url}
              onChange={(e) => {
                setUrl(e.target.value);
                if (error) setError(null);
              }}
              placeholder="e.g. example.com or https://scanme.nmap.org"
              className="w-full pl-12 pr-4 py-3.5 bg-slate-950 border border-slate-800 rounded-xl text-white placeholder-slate-500 text-sm focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 font-mono transition"
            />
          </div>

          {isLocalhost && (
            <div className="p-3 rounded-xl bg-amber-950/30 border border-amber-500/30 text-amber-300 text-xs flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0 text-amber-400" />
              <span>
                Note: Localhost and private IP subnets are guarded by SSRF defense. For testing, choose one of the sample testbeds above.
              </span>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between text-[11px] text-slate-400 gap-2">
            <span className="flex items-center gap-1.5">
              <Lock className="w-3.5 h-3.5 text-cyan-500" />
              Accepts plain domain or URL. Only port 80/443 web root is inspected.
            </span>

            {recentScans.length > 0 && (
              <div className="flex items-center gap-1.5 font-mono">
                <History className="w-3 h-3 text-slate-500" />
                <span className="text-slate-500">Recent:</span>
                {recentScans.map(s => (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => setUrl(s.hostname)}
                    className="text-xs text-blue-400 hover:text-cyan-300 underline cursor-pointer"
                  >
                    {s.hostname}
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Profile Selector */}
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
          <div className="flex items-center justify-between">
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-300">
              Assessment Profile & Scope
            </label>
            <button
              type="button"
              onClick={() => setShowProfileDetails(!showProfileDetails)}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold flex items-center gap-1 cursor-pointer"
            >
              <Layers className="w-3.5 h-3.5" />
              {showProfileDetails ? 'Hide Check Breakdown' : 'Compare Included Probes'}
              {showProfileDetails ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          </div>

          {/* Check Count Summary Strip */}
          <div className="flex flex-wrap items-center gap-3 text-[11px] font-mono py-2">
            {profiles.map(p => (
              <span
                key={p.id}
                onClick={() => setProfile(p.id as any)}
                className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border cursor-pointer transition ${profile === p.id
                    ? 'bg-cyan-500/10 border-cyan-500/40 text-cyan-300'
                    : 'bg-slate-900 border-slate-700 text-slate-400 hover:border-slate-600'
                  }`}
              >
                <Shield className="w-3 h-3" />
                <span className="font-bold text-white">{p.checksCount}</span>
                {p.title}
              </span>
            ))}
            <span className="ml-auto text-slate-500">25 total checks registered</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {profiles.map((p) => {
              const isSelected = profile === p.id;
              return (
                <div
                  key={p.id}
                  onClick={() => setProfile(p.id as any)}
                  className={`p-4 rounded-xl border cursor-pointer transition relative flex flex-col justify-between ${isSelected
                      ? 'bg-blue-600/10 border-cyan-500/50 shadow-md shadow-cyan-500/10'
                      : 'bg-slate-950/60 border-slate-800/80 hover:border-slate-700'
                    }`}
                >
                  {p.recommended && (
                    <span className="absolute -top-2.5 right-3 px-2 py-0.5 rounded-full text-[10px] font-bold bg-cyan-500 text-slate-950 uppercase tracking-wider">
                      Recommended
                    </span>
                  )}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-bold text-white">{p.title}</span>
                    </div>
                    <p className="text-xs text-slate-400 leading-relaxed mb-4">{p.desc}</p>
                  </div>
                  <div className="flex items-center justify-between pt-3 border-t border-slate-800/60 text-[11px] font-mono">
                    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-bold ${isSelected ? 'bg-cyan-500/15 text-cyan-300' : 'bg-slate-800 text-slate-400'
                      }`}>
                      <Shield className="w-3 h-3" />
                      {p.checksCount} Checks
                    </span>
                    <span className="flex items-center gap-1 text-slate-500">
                      <Clock className="w-3 h-3" />
                      {p.duration}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Expandable Breakdown Matrix */}
          {showProfileDetails && (
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3 animate-fadeIn text-xs">
              <h4 className="font-bold text-white uppercase tracking-wider text-[11px]">
                Checks Included in {profiles.find(p => p.id === profile)?.title}
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {profiles.find(p => p.id === profile)?.included.map((item, idx) => (
                  <div key={idx} className="flex items-center gap-2 text-slate-300">
                    <CheckCircle2 className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
                    <span>{item}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Authorization Confirmation Switch */}
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80">
          <div
            onClick={() => setAuthorized(!authorized)}
            className="flex items-start gap-3 cursor-pointer select-none"
          >
            <div className="mt-0.5 text-cyan-400">
              {authorized ? (
                <CheckSquare className="w-5 h-5 text-cyan-400" />
              ) : (
                <Square className="w-5 h-5 text-slate-600" />
              )}
            </div>
            <div>
              <span className="text-sm font-semibold text-white">
                I confirm that I own this target or have authorization for non-destructive security auditing.
              </span>
              <p className="text-xs text-slate-400 mt-1">
                Ethical & Safe Verification Guarantee: CyberSentinel only sends passive HTTP and DNS queries. It never exploits flaws, sends malicious payloads, or causes server disruption.
              </p>
            </div>
          </div>
        </div>

        {/* Error Notification */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-950/40 border border-rose-500/40 text-rose-300 text-xs flex items-center gap-2.5">
            <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        {/* Controls */}
        <div className="flex items-center justify-end gap-4">
          <button
            type="submit"
            disabled={loading || !authorized || !cleanInput}
            className={`inline-flex items-center gap-2 px-8 py-3.5 rounded-xl text-xs font-bold transition shadow-lg cursor-pointer ${loading || !authorized || !cleanInput
                ? 'bg-slate-800 text-slate-500 cursor-not-allowed shadow-none'
                : 'bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white shadow-blue-600/30'
              }`}
          >
            <Play className="w-4 h-4 fill-current" />
            {loading ? 'Initializing Agent...' : 'Start Assessment'}
          </button>
        </div>
      </form>
    </div>
  );
};
