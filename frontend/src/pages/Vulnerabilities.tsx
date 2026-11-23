import React, { useEffect, useState } from 'react';
import { Search, Filter, ChevronRight } from 'lucide-react';
import type { Finding } from '../types';
import { fetchAssessments, fetchAssessmentById } from '../services/api';
import { SeverityBadge } from '../components/Badge';
import { FindingDetailModal } from '../components/FindingDetailModal';

export const Vulnerabilities: React.FC = () => {
  const [allFindings, setAllFindings] = useState<(Finding & { hostname: string; assessmentId: string })[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(null);
  const [search, setSearch] = useState('');
  const [sevFilter, setSevFilter] = useState('all');

  useEffect(() => {
    loadAllFindings();
  }, []);

  const loadAllFindings = async () => {
    try {
      setLoading(true);
      const summaries = await fetchAssessments();
      const findingsList: (Finding & { hostname: string; assessmentId: string })[] = [];

      // Fetch top recent assessments to aggregate findings
      for (const s of summaries.slice(0, 10)) {
        try {
          const detail = await fetchAssessmentById(s.id);
          for (const f of detail.findings) {
            findingsList.push({
              ...f,
              hostname: detail.hostname,
              assessmentId: detail.id
            });
          }
        } catch {}
      }

      setAllFindings(findingsList);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const filtered = allFindings.filter(f => {
    const matchSearch = f.title.toLowerCase().includes(search.toLowerCase()) ||
                        f.affected_component.toLowerCase().includes(search.toLowerCase()) ||
                        f.hostname.toLowerCase().includes(search.toLowerCase());
    const matchSev = sevFilter === 'all' || f.severity === sevFilter;
    return matchSearch && matchSev;
  });

  const critCount = allFindings.filter(f => f.severity === 'critical').length;
  const highCount = allFindings.filter(f => f.severity === 'high').length;
  const medCount = allFindings.filter(f => f.severity === 'medium').length;
  const lowCount = allFindings.filter(f => f.severity === 'low').length;

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8 animate-fadeIn">
      <div>
        <h2 className="text-2xl font-black text-white tracking-tight">Global Vulnerabilities Catalog</h2>
        <p className="text-xs text-slate-400 mt-1">
          Aggregated security weaknesses observed across all scanned targets with defensive remediation guidance.
        </p>
      </div>

      {/* Severity Count Pills */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div 
          onClick={() => setSevFilter(sevFilter === 'critical' ? 'all' : 'critical')}
          className={`p-3.5 rounded-xl border cursor-pointer transition flex items-center justify-between ${
            sevFilter === 'critical' ? 'bg-rose-950/40 border-rose-500' : 'bg-rose-950/20 border-rose-500/20 hover:border-rose-500/40'
          }`}
        >
          <div>
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Critical</span>
            <span className="text-xl font-black text-rose-400">{critCount}</span>
          </div>
          <span className="text-xs text-rose-400 font-bold">Immediate Fix</span>
        </div>

        <div 
          onClick={() => setSevFilter(sevFilter === 'high' ? 'all' : 'high')}
          className={`p-3.5 rounded-xl border cursor-pointer transition flex items-center justify-between ${
            sevFilter === 'high' ? 'bg-orange-950/40 border-orange-500' : 'bg-orange-950/20 border-orange-500/20 hover:border-orange-500/40'
          }`}
        >
          <div>
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">High</span>
            <span className="text-xl font-black text-orange-400">{highCount}</span>
          </div>
          <span className="text-xs text-orange-400 font-bold">Action Needed</span>
        </div>

        <div 
          onClick={() => setSevFilter(sevFilter === 'medium' ? 'all' : 'medium')}
          className={`p-3.5 rounded-xl border cursor-pointer transition flex items-center justify-between ${
            sevFilter === 'medium' ? 'bg-amber-950/40 border-amber-500' : 'bg-amber-950/20 border-amber-500/20 hover:border-amber-500/40'
          }`}
        >
          <div>
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Medium</span>
            <span className="text-xl font-black text-amber-400">{medCount}</span>
          </div>
          <span className="text-xs text-amber-400 font-bold">Hardening</span>
        </div>

        <div 
          onClick={() => setSevFilter(sevFilter === 'low' ? 'all' : 'low')}
          className={`p-3.5 rounded-xl border cursor-pointer transition flex items-center justify-between ${
            sevFilter === 'low' ? 'bg-blue-950/40 border-blue-500' : 'bg-blue-950/20 border-blue-500/20 hover:border-blue-500/40'
          }`}
        >
          <div>
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Low & Info</span>
            <span className="text-xl font-black text-blue-400">{lowCount}</span>
          </div>
          <span className="text-xs text-blue-400 font-bold">Best Practice</span>
        </div>
      </div>

      {/* Filter and Search */}
      <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search vulnerability or domain..."
            className="w-full pl-9 pr-4 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono"
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <Filter className="w-3.5 h-3.5 text-slate-500" />
          <select
            value={sevFilter}
            onChange={(e) => setSevFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-300 focus:outline-none cursor-pointer"
          >
            <option value="all">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
            <option value="informational">Info</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map(i => <div key={i} className="h-16 bg-slate-900 rounded-xl animate-pulse"></div>)}
        </div>
      ) : filtered.length === 0 ? (
        <div className="p-12 text-center rounded-2xl bg-slate-900/40 border border-slate-800 text-slate-400 text-xs">
          No vulnerabilities found matching your search.
        </div>
      ) : (
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 uppercase font-semibold text-[11px]">
                <th className="py-3 px-4">Severity</th>
                <th className="py-3 px-4">Vulnerability Title</th>
                <th className="py-3 px-4">Affected Website</th>
                <th className="py-3 px-4">Component</th>
                <th className="py-3 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {filtered.map((f, idx) => (
                <tr
                  key={`${f.id}-${idx}`}
                  onClick={() => setSelectedFinding(f)}
                  className="hover:bg-slate-800/40 transition cursor-pointer"
                >
                  <td className="py-3.5 px-4">
                    <SeverityBadge severity={f.severity} />
                  </td>
                  <td className="py-3.5 px-4 font-semibold text-white max-w-md">
                    {f.title}
                  </td>
                  <td className="py-3.5 px-4 font-mono text-cyan-400">
                    {f.hostname}
                  </td>
                  <td className="py-3.5 px-4 font-mono text-slate-400">
                    {f.affected_component}
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <span className="text-cyan-400 font-semibold text-xs inline-flex items-center gap-1">
                      Inspect
                      <ChevronRight className="w-3.5 h-3.5" />
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <FindingDetailModal
        finding={selectedFinding}
        onClose={() => setSelectedFinding(null)}
      />
    </div>
  );
};
