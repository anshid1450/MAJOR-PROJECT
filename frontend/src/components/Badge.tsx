import React from 'react';
import type { Severity, AssessmentStatus } from '../types';

interface SeverityBadgeProps {
  severity: Severity;
  className?: string;
}

export const SeverityBadge: React.FC<SeverityBadgeProps> = ({ severity, className = '' }) => {
  const styles: Record<Severity, string> = {
    critical: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
    high: 'bg-orange-500/15 text-orange-400 border-orange-500/30',
    medium: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    low: 'bg-blue-500/15 text-blue-400 border-blue-500/30',
    informational: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
  };

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wider border ${
        styles[severity] || styles.informational
      } ${className}`}
    >
      {severity}
    </span>
  );
};

interface StatusBadgeProps {
  status: AssessmentStatus | 'passed' | 'warning' | 'failed' | 'skipped' | 'error';
  className?: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, className = '' }) => {
  const map: Record<string, { bg: string; text: string; label: string }> = {
    completed: { bg: 'bg-emerald-500/15 border-emerald-500/30', text: 'text-emerald-400', label: 'Completed' },
    completed_with_errors: { bg: 'bg-amber-500/15 border-amber-500/30', text: 'text-amber-400', label: 'Completed (Errors)' },
    running: { bg: 'bg-cyan-500/15 border-cyan-500/30 animate-pulse', text: 'text-cyan-400', label: 'Scanning' },
    validating: { bg: 'bg-blue-500/15 border-blue-500/30', text: 'text-blue-400', label: 'Validating' },
    analyzing: { bg: 'bg-purple-500/15 border-purple-500/30', text: 'text-purple-400', label: 'Analyzing' },
    queued: { bg: 'bg-slate-500/15 border-slate-500/30', text: 'text-slate-400', label: 'Queued' },
    failed: { bg: 'bg-rose-500/15 border-rose-500/30', text: 'text-rose-400', label: 'Failed' },
    cancelled: { bg: 'bg-slate-500/15 border-slate-500/30', text: 'text-slate-400', label: 'Cancelled' },
    passed: { bg: 'bg-emerald-500/15 border-emerald-500/30', text: 'text-emerald-400', label: 'Passed' },
    warning: { bg: 'bg-amber-500/15 border-amber-500/30', text: 'text-amber-400', label: 'Warning' },
    error: { bg: 'bg-rose-500/15 border-rose-500/30', text: 'text-rose-400', label: 'Error' },
  };

  const item = map[status] || { bg: 'bg-slate-500/15 border-slate-500/30', text: 'text-slate-400', label: status };

  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${item.bg} ${item.text} ${className}`}>
      {item.label}
    </span>
  );
};
