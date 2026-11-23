import React, { useEffect, useState } from 'react';
import { 
  ShieldAlert, 
  Globe, 
  ArrowUpRight, 
  AlertTriangle, 
  FileText, 
  Play, 
  RotateCw, 
  Download, 
  Sparkles 
} from 'lucide-react';
import { ResponsiveContainer, PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, Legend } from 'recharts';
import type { DashboardStats } from '../types';
import { fetchDashboardStats, getPdfDownloadUrl } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/Badge';
import { EmptyState } from '../components/EmptyState';

interface OverviewProps {
  onNavigateNewScan: (prefillUrl?: string) => void;
  onSelectAssessment: (id: string) => void;
}

export const Overview: React.FC<OverviewProps> = ({ onNavigateNewScan, onSelectAssessment }) => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [quickUrl, setQuickUrl] = useState('');

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      setLoading(true);
      const data = await fetchDashboardStats();
      setStats(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleQuickSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (quickUrl.trim()) {
      onNavigateNewScan(quickUrl.trim());
    } else {
      onNavigateNewScan();
    }
  };

  if (loading) {
    return (
      <div className="p-8 space-y-6 animate-pulse max-w-7xl mx-auto">
        <div className="h-8 w-64 bg-slate-800 rounded-lg"></div>
        <div className="h-28 bg-slate-900 rounded-2xl"></div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map(i => <div key={i} className="h-32 bg-slate-900 rounded-xl"></div>)}
        </div>
      </div>
    );
  }

  const hasScans = stats && stats.total_assessments > 0;

  // Pie chart data
  const severityData = stats ? [
    { name: 'Critical', value: stats.severity_distribution.Critical || 0, color: '#EF4444' },
    { name: 'High', value: stats.severity_distribution.High || 0, color: '#F97316' },
    { name: 'Medium', value: stats.severity_distribution.Medium || 0, color: '#F59E0B' },
    { name: 'Low', value: stats.severity_distribution.Low || 0, color: '#3B82F6' },
    { name: 'Info', value: stats.severity_distribution.Informational || 0, color: '#64748B' },
  ].filter(d => d.value > 0) : [];

  // Bar chart data
  const checkStatusData = stats ? [
    { name: 'Passed', count: stats.check_status_distribution.Passed || 0, fill: '#10B981' },
    { name: 'Warning', count: stats.check_status_distribution.Warning || 0, fill: '#F59E0B' },
    { name: 'Failed', count: stats.check_status_distribution.Failed || 0, fill: '#EF4444' },
  ] : [];

  return (
    <div className="p-8 space-y-8 max-w-7xl mx-auto animate-fadeIn">
      {/* Top Banner / Fast Launch Bar */}
      <div className="p-6 rounded-3xl bg-gradient-to-r from-blue-950/60 via-slate-900/90 to-slate-900/90 border border-blue-500/20 shadow-2xl relative overflow-hidden">
        <div className="absolute top-0 right-0 w-96 h-96 bg-cyan-500/5 rounded-full blur-3xl pointer-events-none"></div>

        <div className="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-1.5 max-w-xl">
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 uppercase tracking-wider">
                Autonomous Security Agent
              </span>
              <span className="text-[11px] text-slate-400">Deterministic Heuristics Active</span>
            </div>
            <h2 className="text-2xl font-black text-white tracking-tight">
              Agentic AI-Based Framework for Cybersecurity Risk Analysis
            </h2>
            <p className="text-xs text-slate-300 leading-relaxed">
              Launch non-intrusive security audits against public domains. Analyzes TLS, defensive HTTP headers, DNS anti-spoofing, and cookie flags.
            </p>
          </div>

          {/* Quick-Audit Form */}
          <form onSubmit={handleQuickSubmit} className="flex flex-col sm:flex-row items-center gap-2.5 w-full lg:w-auto">
            <div className="relative w-full sm:w-80">
              <Globe className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-cyan-400" />
              <input
                type="text"
                value={quickUrl}
                onChange={(e) => setQuickUrl(e.target.value)}
                placeholder="Enter domain (e.g. example.com)..."
                className="w-full pl-10 pr-4 py-3 bg-slate-950/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 font-mono focus:outline-none focus:border-cyan-400 transition"
              />
            </div>
            <button
              type="submit"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white text-xs font-bold shadow-lg shadow-blue-600/30 transition cursor-pointer shrink-0"
            >
              <Play className="w-3.5 h-3.5 fill-current" />
              Audit Target
            </button>
          </form>
        </div>

        {/* Quick Sample Target Pills */}
        <div className="mt-4 pt-4 border-t border-slate-800/60 flex flex-wrap items-center gap-2 text-xs">
          <span className="text-[11px] text-slate-400 font-medium flex items-center gap-1">
            <Sparkles className="w-3 h-3 text-cyan-400" />
            Quick Demo Targets:
          </span>
          {['example.com', 'scanme.nmap.org', 'owasp.org', 'wikipedia.org'].map(host => (
            <button
              key={host}
              type="button"
              onClick={() => onNavigateNewScan(host)}
              className="px-2.5 py-1 rounded-lg bg-slate-950/60 border border-slate-800 hover:border-cyan-500/50 text-cyan-300 font-mono text-[11px] transition cursor-pointer"
            >
              {host}
            </button>
          ))}
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Total Assessments"
          value={stats?.total_assessments || 0}
          subtitle="Conducted through safe agent"
          icon={<FileText className="w-4 h-4 text-blue-400" />}
          variant="blue"
        />
        <MetricCard
          title="Total Findings"
          value={stats?.total_findings || 0}
          subtitle="Observed configuration issues"
          icon={<ShieldAlert className="w-4 h-4 text-cyan-400" />}
          variant="cyan"
        />
        <MetricCard
          title="Critical & High Risks"
          value={stats?.critical_and_high_findings || 0}
          subtitle="Requires immediate remediation"
          icon={<AlertTriangle className="w-4 h-4 text-rose-400" />}
          variant="rose"
        />
        <MetricCard
          title="Websites Audited"
          value={stats?.unique_websites_assessed || 0}
          subtitle={`Avg posture: ${stats?.average_posture_score || 100}/100`}
          icon={<Globe className="w-4 h-4 text-emerald-400" />}
          variant="emerald"
        />
      </div>

      {!hasScans ? (
        <EmptyState
          title="No Security Assessments Performed Yet"
          description="Your risk analytics dashboard will automatically populate once you launch your first authorized website assessment."
          actionText="Start First Assessment"
          onAction={() => onNavigateNewScan()}
        />
      ) : (
        <>
          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Severity Distribution */}
            <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">Severity Distribution</h3>
                <span className="text-xs text-slate-400">Total: {stats?.total_findings} findings</span>
              </div>
              <div className="h-64 w-full">
                {severityData.length === 0 ? (
                  <div className="h-full flex items-center justify-center text-xs text-slate-500">
                    No findings recorded yet
                  </div>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={severityData}
                        innerRadius={60}
                        outerRadius={90}
                        paddingAngle={4}
                        dataKey="value"
                      >
                        {severityData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                      />
                      <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                    </PieChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>

            {/* Check Status Distribution */}
            <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">Security Check Status</h3>
                <span className="text-xs text-slate-400">Execution outcome</span>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={checkStatusData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <XAxis dataKey="name" stroke="#64748B" fontSize={11} />
                    <YAxis stroke="#64748B" fontSize={11} allowDecimals={false} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                    />
                    <Bar dataKey="count" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Recent Scans Table */}
          <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">Recent Scan Activity</h3>
                <p className="text-xs text-slate-400">Click any assessment to view comprehensive findings or export reports</p>
              </div>
              <span className="text-xs text-slate-400">Last 5 assessments</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 uppercase font-semibold text-[11px]">
                    <th className="py-3 px-4">Target Website</th>
                    <th className="py-3 px-4">Profile</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4">Posture Score</th>
                    <th className="py-3 px-4">Risk Profile</th>
                    <th className="py-3 px-4">Duration</th>
                    <th className="py-3 px-4 text-right">Quick Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-slate-300">
                  {stats?.recent_assessments.map(scan => (
                    <tr key={scan.id} className="hover:bg-slate-800/30 transition">
                      <td className="py-3.5 px-4 font-mono font-medium text-white">{scan.hostname}</td>
                      <td className="py-3.5 px-4 capitalize text-slate-400">{scan.profile}</td>
                      <td className="py-3.5 px-4">
                        <StatusBadge status={scan.status} />
                      </td>
                      <td className="py-3.5 px-4 font-bold text-cyan-400 font-mono">
                        {scan.posture_score} / 100
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex items-center gap-1.5 font-mono text-[11px]">
                          {scan.critical_findings_count > 0 && (
                            <span className="px-1.5 py-0.5 rounded bg-rose-500/20 text-rose-400 font-bold">
                              {scan.critical_findings_count}C
                            </span>
                          )}
                          {scan.high_findings_count > 0 && (
                            <span className="px-1.5 py-0.5 rounded bg-orange-500/20 text-orange-400 font-bold">
                              {scan.high_findings_count}H
                            </span>
                          )}
                          {scan.medium_findings_count > 0 && (
                            <span className="px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-400 font-bold">
                              {scan.medium_findings_count}M
                            </span>
                          )}
                          {scan.critical_findings_count === 0 && scan.high_findings_count === 0 && scan.medium_findings_count === 0 && (
                            <span className="text-emerald-400 text-xs">Low Risk</span>
                          )}
                        </div>
                      </td>
                      <td className="py-3.5 px-4 text-slate-400 font-mono">{scan.duration_seconds}s</td>
                      <td className="py-3.5 px-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <button
                            onClick={() => onNavigateNewScan(scan.hostname)}
                            className="p-1.5 rounded-lg text-slate-400 hover:text-cyan-300 hover:bg-slate-800 transition cursor-pointer"
                            title="Re-scan this target"
                          >
                            <RotateCw className="w-3.5 h-3.5" />
                          </button>
                          <a
                            href={getPdfDownloadUrl(scan.id)}
                            download
                            className="p-1.5 rounded-lg text-slate-400 hover:text-emerald-300 hover:bg-slate-800 transition cursor-pointer"
                            title="Download PDF Report"
                          >
                            <Download className="w-3.5 h-3.5" />
                          </a>
                          <button
                            onClick={() => onSelectAssessment(scan.id)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-xs text-blue-300 hover:text-cyan-200 font-semibold cursor-pointer border border-blue-500/30"
                          >
                            Report
                            <ArrowUpRight className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
