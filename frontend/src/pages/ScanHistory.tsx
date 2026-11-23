import React, { useEffect, useState } from 'react';
import { 
  Search, 
  Download, 
  Trash2, 
  Filter,
  RotateCw,
  FileSpreadsheet
} from 'lucide-react';
import type { AssessmentSummary } from '../types';
import { fetchAssessments, deleteAssessmentRequest, getPdfDownloadUrl } from '../services/api';
import { StatusBadge } from '../components/Badge';
import { EmptyState } from '../components/EmptyState';

interface ScanHistoryProps {
  onSelectAssessment: (id: string) => void;
  onNavigateNewScan: (prefillUrl?: string) => void;
}

export const ScanHistory: React.FC<ScanHistoryProps> = ({ onSelectAssessment, onNavigateNewScan }) => {
  const [assessments, setAssessments] = useState<AssessmentSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [profileFilter, setProfileFilter] = useState('');
  const [scoreFilter, setScoreFilter] = useState('all');

  useEffect(() => {
    loadScans();
  }, [profileFilter]);

  const loadScans = async () => {
    try {
      setLoading(true);
      const res = await fetchAssessments({ search, profile: profileFilter || undefined });
      setAssessments(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    loadScans();
  };

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to delete this scan from history?')) return;
    try {
      await deleteAssessmentRequest(id);
      setAssessments(prev => prev.filter(a => a.id !== id));
    } catch (err) {
      alert('Failed to delete scan');
    }
  };

  const exportAsCsv = () => {
    if (assessments.length === 0) return;
    const headers = ['ID', 'Hostname', 'Profile', 'Status', 'Posture Score', 'Rating', 'Critical', 'High', 'Medium', 'Low', 'Duration (s)', 'Date'];
    const rows = filteredAssessments.map(a => [
      a.id,
      a.hostname,
      a.profile,
      a.status,
      a.posture_score,
      a.score_rating,
      a.critical_findings_count,
      a.high_findings_count,
      a.medium_findings_count,
      a.low_findings_count,
      a.duration_seconds,
      new Date(a.start_time).toISOString()
    ]);

    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(e => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `cybersentinel_history_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const filteredAssessments = assessments.filter(scan => {
    if (scoreFilter === 'exceptional' && scan.posture_score < 90) return false;
    if (scoreFilter === 'good' && (scan.posture_score < 75 || scan.posture_score >= 90)) return false;
    if (scoreFilter === 'attention' && (scan.posture_score < 60 || scan.posture_score >= 75)) return false;
    if (scoreFilter === 'risk' && scan.posture_score >= 60) return false;
    return true;
  });

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8 animate-fadeIn">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-black text-white tracking-tight">Assessment History & Audit Trail</h2>
          <p className="text-xs text-slate-400 mt-1">
            Complete empirical telemetry archive with one-click re-testing and CSV data export.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          {assessments.length > 0 && (
            <button
              onClick={exportAsCsv}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-semibold text-slate-300 hover:text-white bg-slate-900 hover:bg-slate-800 border border-slate-800 transition cursor-pointer"
            >
              <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-400" />
              Export CSV
            </button>
          )}

          <button
            onClick={() => onNavigateNewScan()}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-blue-600 hover:bg-blue-500 shadow-lg shadow-blue-600/30 transition cursor-pointer"
          >
            New Assessment
          </button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4">
        <form onSubmit={handleSearchSubmit} className="relative w-full sm:w-80">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search domain or host..."
            className="w-full pl-9 pr-4 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono"
          />
        </form>

        <div className="flex flex-wrap items-center gap-2.5 w-full sm:w-auto">
          {/* Profile Filter */}
          <div className="flex items-center gap-1.5 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5">
            <Filter className="w-3.5 h-3.5 text-slate-500" />
            <select
              value={profileFilter}
              onChange={(e) => setProfileFilter(e.target.value)}
              className="bg-transparent text-xs text-slate-300 focus:outline-none cursor-pointer"
            >
              <option value="">All Profiles</option>
              <option value="quick">Quick</option>
              <option value="standard">Standard</option>
              <option value="extended">Extended</option>
            </select>
          </div>

          {/* Score Rating Filter */}
          <div className="flex items-center gap-1.5 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5">
            <span className="text-xs text-slate-400">Score:</span>
            <select
              value={scoreFilter}
              onChange={(e) => setScoreFilter(e.target.value)}
              className="bg-transparent text-xs text-slate-300 focus:outline-none cursor-pointer"
            >
              <option value="all">All Scores</option>
              <option value="exceptional">Exceptional (90-100)</option>
              <option value="good">Good (75-89)</option>
              <option value="attention">Needs Attention (60-74)</option>
              <option value="risk">High Risk (&lt;60)</option>
            </select>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map(i => <div key={i} className="h-16 bg-slate-900 rounded-xl animate-pulse"></div>)}
        </div>
      ) : filteredAssessments.length === 0 ? (
        <EmptyState
          title="No Matching Assessments Found"
          description="Try broadening your search term or launch a new security evaluation against a public domain."
          actionText="Run Assessment"
          onAction={() => onNavigateNewScan()}
        />
      ) : (
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 uppercase font-semibold text-[11px]">
                <th className="py-3 px-4">Target Hostname</th>
                <th className="py-3 px-4">Profile</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Score</th>
                <th className="py-3 px-4">Severities</th>
                <th className="py-3 px-4">Duration</th>
                <th className="py-3 px-4">Date</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {filteredAssessments.map(scan => (
                <tr 
                  key={scan.id}
                  onClick={() => onSelectAssessment(scan.id)}
                  className="hover:bg-slate-800/40 transition cursor-pointer"
                >
                  <td className="py-3.5 px-4 font-mono font-semibold text-white">
                    {scan.hostname}
                  </td>
                  <td className="py-3.5 px-4 capitalize text-slate-400">
                    {scan.profile}
                  </td>
                  <td className="py-3.5 px-4">
                    <StatusBadge status={scan.status} />
                  </td>
                  <td className="py-3.5 px-4 font-bold text-cyan-400 font-mono">
                    {scan.posture_score} / 100
                  </td>
                  <td className="py-3.5 px-4">
                    <div className="flex items-center gap-1.5 font-mono text-[10px]">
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
                        <span className="text-emerald-400 font-medium">Clean</span>
                      )}
                    </div>
                  </td>
                  <td className="py-3.5 px-4 text-slate-400 font-mono">
                    {scan.duration_seconds}s
                  </td>
                  <td className="py-3.5 px-4 text-slate-400">
                    {new Date(scan.start_time).toLocaleDateString()}
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <div className="flex items-center justify-end gap-1.5" onClick={(e) => e.stopPropagation()}>
                      <button
                        onClick={() => onNavigateNewScan(scan.hostname)}
                        title="Re-run assessment"
                        className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-cyan-300 transition cursor-pointer"
                      >
                        <RotateCw className="w-3.5 h-3.5" />
                      </button>
                      <a
                        href={getPdfDownloadUrl(scan.id)}
                        download
                        title="Download PDF Report"
                        className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-emerald-300 transition cursor-pointer"
                      >
                        <Download className="w-3.5 h-3.5" />
                      </a>
                      <button
                        onClick={(e) => handleDelete(scan.id, e)}
                        title="Delete from history"
                        className="p-1.5 rounded-lg bg-slate-800 hover:bg-rose-900/40 text-slate-400 hover:text-rose-400 transition cursor-pointer"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
