import React, { useEffect, useState } from 'react';
import { 
  Cpu, 
  ShieldCheck
} from 'lucide-react';
import type { RuntimeSettings, ApprovedCheckMeta } from '../types';
import { fetchRuntimeSettings, fetchApprovedChecks } from '../services/api';

export const Settings: React.FC = () => {
  const [settings, setSettings] = useState<RuntimeSettings | null>(null);
  const [checks, setChecks] = useState<ApprovedCheckMeta[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInfo();
  }, []);

  const loadInfo = async () => {
    try {
      setLoading(true);
      const [sData, cData] = await Promise.all([
        fetchRuntimeSettings(),
        fetchApprovedChecks()
      ]);
      setSettings(sData);
      setChecks(cData);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="p-8 text-slate-400">Loading system settings...</div>;
  }

  return (
    <div className="p-8 max-w-5xl mx-auto space-y-8 animate-fadeIn">
      <div>
        <h2 className="text-2xl font-black text-white tracking-tight">System & AI Agent Settings</h2>
        <p className="text-xs text-slate-400 mt-1">
          Architectural parameters, safety guardrails, and approved check registry.
        </p>
      </div>

      {/* AI Engine Status Card */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-purple-500/10 border border-purple-500/20 text-purple-400">
            <Cpu className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white">AI Analysis Engine</h3>
            <p className="text-xs text-slate-400">Provider-independent analysis architecture</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
          <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[11px] uppercase font-bold text-slate-400 block mb-1">Configured Provider</span>
            <span className="text-sm font-mono font-bold text-cyan-400 uppercase">
              {settings?.llm_provider || 'Deterministic'}
            </span>
            <p className="text-[11px] text-slate-500 mt-2">
              {settings?.llm_provider === 'deterministic' 
                ? 'Using built-in deterministic heuristic correlation engine (100% local, no API fees).' 
                : 'Using external LLM provider API with strict Pydantic JSON schema validation.'}
            </p>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[11px] uppercase font-bold text-slate-400 block mb-1">Gemini API Key</span>
            <div className="flex items-center gap-2">
              <span className={`w-2 h-2 rounded-full ${settings?.has_gemini_key ? 'bg-emerald-400' : 'bg-slate-600'}`}></span>
              <span className="text-xs font-mono text-slate-300">
                {settings?.has_gemini_key ? 'Active / Configured' : 'Not Configured (Fallback Active)'}
              </span>
            </div>
            <p className="text-[11px] text-slate-500 mt-2">
              Reads GEMINI_API_KEY from environment variables.
            </p>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[11px] uppercase font-bold text-slate-400 block mb-1">OpenAI API Key</span>
            <div className="flex items-center gap-2">
              <span className={`w-2 h-2 rounded-full ${settings?.has_openai_key ? 'bg-emerald-400' : 'bg-slate-600'}`}></span>
              <span className="text-xs font-mono text-slate-300">
                {settings?.has_openai_key ? 'Active / Configured' : 'Not Configured (Fallback Active)'}
              </span>
            </div>
            <p className="text-[11px] text-slate-500 mt-2">
              Reads OPENAI_API_KEY from environment variables.
            </p>
          </div>
        </div>
      </div>

      {/* Safety Layer Card */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white">Target Safety & SSRF Guardrails</h3>
            <p className="text-xs text-slate-400">Enforced by backend network validator</p>
          </div>
        </div>

        <div className="space-y-2.5 text-xs text-slate-300 pt-2">
          <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/80 border border-slate-800">
            <span>SSRF & Private Subnet Protection</span>
            <span className="font-mono text-emerald-400 font-bold">Enforced (RFC 1918, Loopback, Link-Local blocked)</span>
          </div>
          <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/80 border border-slate-800">
            <span>DNS Rebinding & Redirect Defense</span>
            <span className="font-mono text-emerald-400 font-bold">Hop-by-hop Destination Verification</span>
          </div>
          <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/80 border border-slate-800">
            <span>Max Concurrent Network Probes</span>
            <span className="font-mono text-cyan-400 font-bold">{settings?.max_concurrent_checks} concurrent</span>
          </div>
          <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/80 border border-slate-800">
            <span>Per-Check Socket Timeout</span>
            <span className="font-mono text-cyan-400 font-bold">{settings?.default_timeout_seconds} seconds</span>
          </div>
        </div>
      </div>

      {/* Approved Check Registry Catalog */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-white">Approved Security Checks Registry ({checks.length})</h3>
            <p className="text-xs text-slate-400">Predefined whitelist of authorized non-destructive checks</p>
          </div>
          <span className="text-xs font-mono text-cyan-400 font-bold px-2 py-0.5 rounded bg-cyan-950/50 border border-cyan-800/50">
            100% Non-Intrusive
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
          {checks.map(c => (
            <div key={c.check_id} className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 text-xs flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="font-bold text-white">{c.name}</span>
                  <span className="font-mono text-[10px] text-cyan-400 bg-slate-900 px-1.5 py-0.5 rounded border border-slate-800">
                    {c.check_id}
                  </span>
                </div>
                <p className="text-slate-400 leading-relaxed mb-3 text-[11px]">{c.description}</p>
              </div>
              <div className="flex items-center justify-between pt-2 border-t border-slate-800/60 text-[10px] text-slate-500 font-mono">
                <span className="text-slate-400">{c.category}</span>
                <span>{c.timeout_seconds}s timeout</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
