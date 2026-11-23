import React from 'react';

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: React.ReactNode;
  variant?: 'blue' | 'cyan' | 'rose' | 'amber' | 'emerald';
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  subtitle,
  icon,
  variant = 'blue'
}) => {
  const variantStyles = {
    blue: 'border-blue-500/20 bg-blue-950/20 hover:border-blue-500/40 text-blue-400',
    cyan: 'border-cyan-500/20 bg-cyan-950/20 hover:border-cyan-500/40 text-cyan-400',
    rose: 'border-rose-500/20 bg-rose-950/20 hover:border-rose-500/40 text-rose-400',
    amber: 'border-amber-500/20 bg-amber-950/20 hover:border-amber-500/40 text-amber-400',
    emerald: 'border-emerald-500/20 bg-emerald-950/20 hover:border-emerald-500/40 text-emerald-400',
  };

  return (
    <div className={`p-5 rounded-xl border backdrop-blur-sm transition-all duration-200 ${variantStyles[variant]}`}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold tracking-wider uppercase text-slate-400">{title}</span>
        <div className="p-2 rounded-lg bg-slate-800/80 border border-slate-700/50">
          {icon}
        </div>
      </div>
      <div className="mt-4 flex items-baseline">
        <span className="text-3xl font-extrabold text-white tracking-tight">{value}</span>
      </div>
      {subtitle && (
        <p className="mt-1 text-xs text-slate-400 truncate">{subtitle}</p>
      )}
    </div>
  );
};
