import React, { useState } from 'react';
import { X, Copy, Check, ExternalLink, ShieldAlert, Wrench, Terminal } from 'lucide-react';
import type { Finding } from '../types';
import { SeverityBadge } from './Badge';

interface FindingDetailModalProps {
  finding: Finding | null;
  onClose: () => void;
}

export const FindingDetailModal: React.FC<FindingDetailModalProps> = ({ finding, onClose }) => {
  const [copiedEvidence, setCopiedEvidence] = useState(false);
  const [copiedRemediation, setCopiedRemediation] = useState(false);
  const [copiedVerify, setCopiedVerify] = useState(false);

  if (!finding) return null;

  const copyEvidence = () => {
    navigator.clipboard.writeText(finding.raw_evidence);
    setCopiedEvidence(true);
    setTimeout(() => setCopiedEvidence(false), 2000);
  };

  const copyRemediation = () => {
    navigator.clipboard.writeText(finding.remediation);
    setCopiedRemediation(true);
    setTimeout(() => setCopiedRemediation(false), 2000);
  };

  const copyVerify = () => {
    navigator.clipboard.writeText(finding.verification_steps);
    setCopiedVerify(true);
    setTimeout(() => setCopiedVerify(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-fadeIn">
      <div className="relative w-full max-w-3xl max-h-[90vh] flex flex-col bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-start justify-between p-6 border-b border-slate-800 bg-slate-950/60">
          <div className="flex flex-col gap-2 pr-4">
            <div className="flex items-center gap-3">
              <SeverityBadge severity={finding.severity} />
              <span className="text-xs font-mono text-slate-400">ID: {finding.check_id}</span>
              <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                Confidence: {finding.confidence.toUpperCase()}
              </span>
            </div>
            <h2 className="text-xl font-bold text-white leading-tight">{finding.title}</h2>
            <div className="text-xs text-slate-400">
              Affected Component: <span className="text-cyan-400 font-mono">{finding.affected_component}</span>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6 text-sm text-slate-300">
          {/* Overview */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2 flex items-center gap-2">
              <ShieldAlert className="w-4 h-4 text-cyan-400" />
              What Was Detected
            </h4>
            <p className="bg-slate-950/50 p-4 rounded-xl border border-slate-800/80 text-slate-300 leading-relaxed text-xs">
              {finding.description}
            </p>
          </div>

          {/* Observed Evidence */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Observed Evidence (Raw Output)
              </h4>
              <button
                onClick={copyEvidence}
                className="inline-flex items-center gap-1.5 text-xs text-cyan-400 hover:text-cyan-300 cursor-pointer"
              >
                {copiedEvidence ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                {copiedEvidence ? 'Copied' : 'Copy Evidence'}
              </button>
            </div>
            <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 font-mono text-xs text-cyan-300 overflow-x-auto whitespace-pre-wrap leading-relaxed">
              {finding.raw_evidence || 'No raw evidence payload available.'}
            </pre>
          </div>

          {/* Potential Impact & Likelihood */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800">
              <h5 className="text-xs font-bold uppercase tracking-wider text-rose-400 mb-1">Potential Security Impact</h5>
              <p className="text-xs text-slate-300 leading-relaxed">{finding.impact || 'Unmitigated configuration exposure.'}</p>
            </div>
            <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800">
              <h5 className="text-xs font-bold uppercase tracking-wider text-amber-400 mb-1">Exploitation Likelihood</h5>
              <p className="text-xs text-slate-300 leading-relaxed capitalize">{finding.likelihood || 'Moderate depending on network vector.'}</p>
            </div>
          </div>

          {/* Remediation Guide */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
                <Wrench className="w-4 h-4 text-emerald-400" />
                Step-by-Step Remediation Guidance
              </h4>
              <button
                onClick={copyRemediation}
                className="inline-flex items-center gap-1.5 text-xs text-emerald-400 hover:text-emerald-300 cursor-pointer"
              >
                {copiedRemediation ? <Check className="w-3.5 h-3.5 text-emerald-300" /> : <Copy className="w-3.5 h-3.5" />}
                {copiedRemediation ? 'Copied' : 'Copy Fix Steps'}
              </button>
            </div>
            <div className="p-4 rounded-xl bg-emerald-950/20 border border-emerald-500/20 text-emerald-100 text-xs leading-relaxed">
              {finding.remediation}
            </div>
          </div>

          {/* Verification Steps */}
          {finding.verification_steps && (
            <div>
              <div className="flex items-center justify-between mb-2">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
                  <Terminal className="w-4 h-4 text-blue-400" />
                  Post-Remediation Verification Command
                </h4>
                <button
                  onClick={copyVerify}
                  className="inline-flex items-center gap-1.5 text-xs text-blue-400 hover:text-blue-300 cursor-pointer"
                >
                  {copiedVerify ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  {copiedVerify ? 'Copied' : 'Copy Command'}
                </button>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 font-mono text-xs text-blue-300 overflow-x-auto">
                {finding.verification_steps}
              </div>
            </div>
          )}

          {/* References */}
          {finding.references && finding.references.length > 0 && (
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Authoritative References</h4>
              <div className="flex flex-wrap gap-2">
                {finding.references.map((ref, idx) => (
                  <a
                    key={idx}
                    href={ref}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-cyan-400 transition"
                  >
                    <ExternalLink className="w-3.5 h-3.5" />
                    {ref.replace(/^https?:\/\//, '').split('/')[0]}
                  </a>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/60 flex justify-end">
          <button
            onClick={onClose}
            className="px-5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold transition cursor-pointer"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
