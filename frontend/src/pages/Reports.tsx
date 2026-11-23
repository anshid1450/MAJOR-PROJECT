import React, { useEffect, useState } from 'react';
import { FileText, Download, FileJson, ArrowUpRight, Search, RotateCw, Filter } from 'lucide-react';
import type { AssessmentSummary } from '../types';
import { fetchAssessments, getPdfDownloadUrl, getJsonDownloadUrl } from '../services/api';
import { EmptyState } from '../components/EmptyState';

interface ReportsProps {
  onSelectAssessment: (id: string) => void;
  onNavigateNewScan: (prefillUrl?: string) => void;
}

export const Reports: React.FC<ReportsProps> = ({ onSelectAssessment, onNavigateNewScan }) => {
  const [assessments, setAssessments] = useState<AssessmentSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [sortBy, setSortBy] = useState<'date' | 'score'>('date');

  useEffect(() => {
    loadReports();
  }, []);

  const loadReports = async () => {
    try {
      setLoading(true);
      const res = await fetchAssessments();
      setAssessments(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const filtered = assessments
    .filter(a => a.hostname.toLowerCase().includes(search.toLowerCase()))
    .sort((a, b) => {
      if (sortBy === 'score') return b.posture_score - a.posture_score;
      return new Date(b.start_time).getTime() - new Date(a.start_time).getTime();
    });

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8 animate-fadeIn">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-black text-white tracking-tight">Security Assessment Reports</h2>
          <p className="text-xs text-slate-400 mt-1">
            Exportable multi-page executive PDF deliverables and structured JSON compliance reports.
          </p>
        </div>

        <button
          onClick={() => onNavigateNewScan()}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-blue-600 hover:bg-blue-500 shadow-lg shadow-blue-600/30 transition cursor-pointer self-start sm:self-auto"
        >
          Generate New Report
        </button>
      </div>

      <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search report by domain..."
            className="w-full pl-9 pr-4 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono"
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <Filter className="w-3.5 h-3.5 text-slate-500" />
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as any)}
            className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-300 focus:outline-none cursor-pointer"
          >
            <option value="date">Sort by Date (Newest first)</option>
            <option value="score">Sort by Score (Highest first)</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3].map(i => <div key={i} className="h-44 bg-slate-900 rounded-2xl animate-pulse"></div>)}
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState
          title="No Reports Generated Yet"
          description="Reports are automatically prepared upon the completion of any authorized website scan."
          actionText="Run Assessment"
          onAction={() => onNavigateNewScan()}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map(scan => (
            <div
              key={scan.id}
              className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 hover:border-slate-700 transition flex flex-col justify-between group"
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <div className="p-2.5 rounded-xl bg-blue-500/10 border border-blue-500/20 text-cyan-400">
                    <FileText className="w-5 h-5" />
                  </div>
                  <span className={`font-mono text-xs font-bold px-2.5 py-1 rounded border ${
                    scan.posture_score >= 80 
                      ? 'bg-emerald-500/15 border-emerald-500/30 text-emerald-400' 
                      : scan.posture_score >= 60 
                      ? 'bg-amber-500/15 border-amber-500/30 text-amber-400' 
                      : 'bg-rose-500/15 border-rose-500/30 text-rose-400'
                  }`}>
                    {scan.posture_score}/100
                  </span>
                </div>
                <h3 className="text-base font-bold text-white font-mono truncate">{scan.hostname}</h3>
                <p className="text-xs text-slate-400 mt-1">
                  Profile: <span className="capitalize">{scan.profile}</span> • Duration: {scan.duration_seconds}s
                </p>
                <div className="text-[11px] text-slate-500 mt-1">
                  Generated: {new Date(scan.start_time).toLocaleDateString()}
                </div>
              </div>

              <div className="mt-6 pt-4 border-t border-slate-800/80 flex items-center justify-between gap-2">
                <a
                  href={getPdfDownloadUrl(scan.id)}
                  download
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-cyan-300 text-xs font-semibold border border-cyan-500/30 transition cursor-pointer"
                >
                  <Download className="w-3.5 h-3.5" />
                  PDF Report
                </a>
                <a
                  href={getJsonDownloadUrl(scan.id)}
                  download
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition cursor-pointer"
                >
                  <FileJson className="w-3.5 h-3.5 text-blue-400" />
                  JSON
                </a>
                <button
                  onClick={() => onNavigateNewScan(scan.hostname)}
                  className="p-1.5 text-slate-400 hover:text-cyan-300 transition cursor-pointer"
                  title="Re-run assessment"
                >
                  <RotateCw className="w-4 h-4" />
                </button>
                <button
                  onClick={() => onSelectAssessment(scan.id)}
                  className="p-1.5 text-slate-400 hover:text-white transition cursor-pointer"
                  title="View online report"
                >
                  <ArrowUpRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
