import React, { useEffect, useState } from 'react';
import { 
  Download, 
  FileJson, 
  ArrowLeft, 
  AlertTriangle, 
  CheckCircle2, 
  XCircle, 
  Search,
  Filter,
  Sparkles,
  ChevronDown,
  ChevronUp,
  RotateCw,
  Printer,
  Copy,
  Check,
  Wrench,
  HelpCircle
} from 'lucide-react';
import type { AssessmentDetail as IAssessmentDetail, Finding } from '../types';
import { fetchAssessmentById, getPdfDownloadUrl, getJsonDownloadUrl } from '../services/api';
import { SeverityBadge, StatusBadge } from '../components/Badge';
import { FindingDetailModal } from '../components/FindingDetailModal';
import { RemediationCodeModal } from '../components/RemediationCodeModal';

interface AssessmentDetailProps {
  assessmentId: string;
  onBack: () => void;
  onRerun: (url: string) => void;
  onShowToast?: (msg: string, type?: 'success' | 'info' | 'error') => void;
}

export const AssessmentDetail: React.FC<AssessmentDetailProps> = ({
  assessmentId,
  onBack,
  onRerun,
  onShowToast
}) => {
  const [data, setData] = useState<IAssessmentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(null);
  const [showRemediationModal, setShowRemediationModal] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [severityFilter, setSeverityFilter] = useState<string>('all');
  const [categoryFilter, setCategoryFilter] = useState<string>('all');
  const [showAiDetails, setShowAiDetails] = useState(true);
  const [showScoringMath, setShowScoringMath] = useState(false);
  const [copiedSummary, setCopiedSummary] = useState(false);

  useEffect(() => {
    loadData();
  }, [assessmentId]);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchAssessmentById(assessmentId);
      setData(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handlePrint = () => {
    window.print();
  };

  const handleCopySummary = () => {
    if (!data) return;
    const summaryText = `CyberSentinel AI Assessment Report
Target: ${data.hostname}
Score: ${data.posture_score}/100 (${data.score_rating})
Findings: ${data.critical_findings_count} Critical, ${data.high_findings_count} High, ${data.medium_findings_count} Medium, ${data.low_findings_count} Low
Executive Summary: ${data.ai_summary || 'N/A'}`;
    navigator.clipboard.writeText(summaryText);
    setCopiedSummary(true);
    if (onShowToast) onShowToast('Executive summary copied to clipboard', 'success');
    setTimeout(() => setCopiedSummary(false), 2000);
  };

  if (loading) {
    return (
      <div className="p-8 space-y-6 animate-pulse max-w-7xl mx-auto">
        <div className="h-8 w-48 bg-slate-800 rounded-lg"></div>
        <div className="h-44 bg-slate-900 rounded-2xl"></div>
        <div className="h-96 bg-slate-900 rounded-2xl"></div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="p-8 text-center text-slate-400">
        Assessment data could not be found.
        <button onClick={onBack} className="block mx-auto mt-4 text-cyan-400 underline cursor-pointer">Back to Overview</button>
      </div>
    );
  }

  // Helper to categorize findings
  const getFindingCategory = (f: Finding): string => {
    const comp = f.affected_component.toLowerCase();
    const title = f.title.toLowerCase();
    if (comp.includes('transport') || comp.includes('tls') || comp.includes('port 80') || title.includes('https') || title.includes('tls') || title.includes('cert')) {
      return 'Transport Security';
    }
    if (comp.includes('header') || comp.includes('mime') || comp.includes('framing') || title.includes('hsts') || title.includes('csp') || title.includes('clickjacking')) {
      return 'HTTP Headers';
    }
    if (comp.includes('dns') || title.includes('spf') || title.includes('dmarc') || title.includes('caa')) {
      return 'DNS & Email Defense';
    }
    if (comp.includes('cookie') || title.includes('cookie') || title.includes('samesite')) {
      return 'Session & Cookies';
    }
    return 'Information Disclosure';
  };

  // Filter findings
  const filteredFindings = data.findings.filter(f => {
    const matchesSearch = f.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          f.affected_component.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesSeverity = severityFilter === 'all' || f.severity === severityFilter;
    const cat = getFindingCategory(f);
    const matchesCategory = categoryFilter === 'all' || cat === categoryFilter;
    return matchesSearch && matchesSeverity && matchesCategory;
  });

  const categories = ['all', 'Transport Security', 'HTTP Headers', 'DNS & Email Defense', 'Session & Cookies', 'Information Disclosure'];

  const roadmapItems = (() => {
    try {
      return JSON.parse(data.executive_roadmap || '[]');
    } catch {
      return [];
    }
  })();

  const scoreColor = data.posture_score >= 80 ? 'text-emerald-400' : (data.posture_score >= 60 ? 'text-amber-400' : 'text-rose-400');
  const scoreBorder = data.posture_score >= 80 ? 'border-emerald-500/40' : (data.posture_score >= 60 ? 'border-amber-500/40' : 'border-rose-500/40');

  // Math calculation
  const critDeduction = data.critical_findings_count * 25;
  const highDeduction = data.high_findings_count * 15;
  const medDeduction = data.medium_findings_count * 7;
  const lowDeduction = data.low_findings_count * 3;
  const totalDeduction = critDeduction + highDeduction + medDeduction + lowDeduction;

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8 animate-fadeIn">
      {/* Top Navigation & Actions Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-2 text-xs font-semibold text-slate-400 hover:text-white transition cursor-pointer self-start sm:self-auto"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to Overview
        </button>

        <div className="flex flex-wrap items-center gap-2.5">
          {/* Remediation Config Generator Button */}
          <button
            onClick={() => setShowRemediationModal(true)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold text-white bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 transition shadow-lg shadow-blue-500/20 cursor-pointer"
          >
            <Wrench className="w-3.5 h-3.5" />
            1-Click Remediation Config
          </button>

          {/* Re-test Target Button */}
          <button
            onClick={() => onRerun(data.hostname)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold text-slate-300 hover:text-white bg-slate-900 hover:bg-slate-800 border border-slate-800 transition cursor-pointer"
            title="Re-run assessment against this domain"
          >
            <RotateCw className="w-3.5 h-3.5 text-cyan-400" />
            Re-test
          </button>

          {/* Print Report */}
          <button
            onClick={handlePrint}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold text-slate-300 hover:text-white bg-slate-900 hover:bg-slate-800 border border-slate-800 transition cursor-pointer"
            title="Print or Save as PDF via browser"
          >
            <Printer className="w-3.5 h-3.5 text-slate-400" />
            Print
          </button>

          {/* Copy Summary */}
          <button
            onClick={handleCopySummary}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold text-slate-300 hover:text-white bg-slate-900 hover:bg-slate-800 border border-slate-800 transition cursor-pointer"
            title="Copy Executive Summary"
          >
            {copiedSummary ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5 text-slate-400" />}
            {copiedSummary ? 'Copied' : 'Copy'}
          </button>

          {/* Download PDF */}
          <a
            href={getPdfDownloadUrl(data.id)}
            download
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold text-white bg-slate-800 hover:bg-slate-700 border border-slate-700/80 transition shadow cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-cyan-400" />
            PDF Report
          </a>

          {/* Export JSON */}
          <a
            href={getJsonDownloadUrl(data.id)}
            download
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold text-slate-300 hover:text-white bg-slate-900 hover:bg-slate-800 border border-slate-800 transition cursor-pointer"
          >
            <FileJson className="w-3.5 h-3.5 text-blue-400" />
            JSON
          </a>
        </div>
      </div>

      {/* Failed Assessment Alert */}
      {data.status === 'failed' && (
        <div className="p-5 rounded-2xl bg-rose-950/40 border border-rose-500/50 text-rose-300 text-xs flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <AlertTriangle className="w-6 h-6 text-rose-400 shrink-0" />
            <div>
              <h3 className="font-bold text-sm text-rose-200">Assessment Incomplete: No Active Website Found</h3>
              <p className="text-rose-300/90 text-xs mt-0.5">{data.error_message || 'The specified target could not be reached or has no active website.'}</p>
            </div>
          </div>
          <button
            onClick={onBack}
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs shrink-0 cursor-pointer transition border border-slate-700"
          >
            Back
          </button>
        </div>
      )}

      {/* Target Meta & Scorecard Banner */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
        <div className="space-y-3">
          <div className="flex items-center gap-3">
            <StatusBadge status={data.status} />
            <span className="text-xs font-mono uppercase tracking-wider text-slate-400">Profile: {data.profile}</span>
            <span className="text-xs font-mono text-slate-500">ID: {data.id.slice(0, 13)}...</span>
          </div>
          <h2 className="text-2xl font-black text-white font-mono tracking-tight">{data.hostname}</h2>
          <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400 font-mono">
            <span>IP: <span className="text-slate-200">{data.ip_address || 'Resolved'}</span></span>
            <span>•</span>
            <span>Duration: <span className="text-slate-200">{data.duration_seconds}s</span></span>
            <span>•</span>
            <span>Scanned: <span className="text-slate-200">{new Date(data.created_at).toLocaleString()}</span></span>
          </div>
        </div>

        {/* Score Radial Box */}
        <div className="flex items-center gap-6 p-4 rounded-xl bg-slate-950/80 border border-slate-800">
          <div className={`w-24 h-24 rounded-2xl border-2 ${scoreBorder} bg-slate-900/90 flex flex-col items-center justify-center p-2 text-center`}>
            <span className={`text-3xl font-black tracking-tight ${scoreColor}`}>{data.posture_score}</span>
            <span className="text-[10px] uppercase font-bold text-slate-400">Posture Score</span>
          </div>
          <div className="space-y-1.5">
            <div className="text-sm font-bold text-white">{data.score_rating}</div>
            <p className="text-[11px] text-slate-400 max-w-xs leading-relaxed">
              Deterministic penalty score calculated from verified findings.
            </p>
            <button
              onClick={() => setShowScoringMath(!showScoringMath)}
              className="text-[11px] text-cyan-400 hover:text-cyan-300 font-semibold flex items-center gap-1 cursor-pointer"
            >
              <HelpCircle className="w-3 h-3" />
              {showScoringMath ? 'Hide Math Breakdown' : 'How was this calculated?'}
            </button>
          </div>
        </div>
      </div>

      {/* Expandable Scoring Math Explainer */}
      {showScoringMath && (
        <div className="p-5 rounded-2xl bg-slate-950 border border-cyan-500/30 text-xs space-y-3 animate-fadeIn">
          <div className="flex items-center justify-between">
            <span className="font-bold text-white uppercase tracking-wider text-[11px]">
              Deterministic Posture Penalty Calculation Breakdown
            </span>
            <span className="font-mono text-cyan-400 font-bold">100 Base Points</span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
            <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-slate-400 block text-[10px]">Critical ({data.critical_findings_count} × 25)</span>
              <span className="text-rose-400 font-mono font-bold">-{critDeduction} pts</span>
            </div>
            <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-slate-400 block text-[10px]">High ({data.high_findings_count} × 15)</span>
              <span className="text-orange-400 font-mono font-bold">-{highDeduction} pts</span>
            </div>
            <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-slate-400 block text-[10px]">Medium ({data.medium_findings_count} × 7)</span>
              <span className="text-amber-400 font-mono font-bold">-{medDeduction} pts</span>
            </div>
            <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-slate-400 block text-[10px]">Low ({data.low_findings_count} × 3)</span>
              <span className="text-blue-400 font-mono font-bold">-{lowDeduction} pts</span>
            </div>
          </div>
          <p className="text-[11px] text-slate-400 text-right font-mono">
            Final Score = max(0, 100 - {totalDeduction}) = <span className="text-cyan-300 font-bold">{data.posture_score} / 100</span>
          </p>
        </div>
      )}

      {/* Findings Breakdown Pills */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-center">
        <div className="p-3 rounded-xl bg-rose-950/20 border border-rose-500/20">
          <div className="text-lg font-black text-rose-400">{data.critical_findings_count}</div>
          <div className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">Critical</div>
        </div>
        <div className="p-3 rounded-xl bg-orange-950/20 border border-orange-500/20">
          <div className="text-lg font-black text-orange-400">{data.high_findings_count}</div>
          <div className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">High</div>
        </div>
        <div className="p-3 rounded-xl bg-amber-950/20 border border-amber-500/20">
          <div className="text-lg font-black text-amber-400">{data.medium_findings_count}</div>
          <div className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">Medium</div>
        </div>
        <div className="p-3 rounded-xl bg-blue-950/20 border border-blue-500/20">
          <div className="text-lg font-black text-blue-400">{data.low_findings_count}</div>
          <div className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">Low</div>
        </div>
        <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/30">
          <div className="text-lg font-black text-slate-400">{data.info_findings_count}</div>
          <div className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">Info</div>
        </div>
      </div>

      {/* AI Risk Analysis & Correlation Section */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 overflow-hidden">
        <div 
          onClick={() => setShowAiDetails(!showAiDetails)}
          className="p-5 bg-gradient-to-r from-blue-950/40 via-slate-900 to-slate-900 border-b border-slate-800/80 flex items-center justify-between cursor-pointer select-none"
        >
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
              <Sparkles className="w-5 h-5 animate-pulse" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                CyberSentinel AI Technical & Executive Analysis
              </h3>
              <p className="text-xs text-slate-400">
                Correlated risk themes, business exposure, and strategic remediation roadmap
              </p>
            </div>
          </div>
          <button className="text-slate-400 hover:text-white">
            {showAiDetails ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
          </button>
        </div>

        {showAiDetails && (
          <div className="p-6 space-y-6 text-sm text-slate-300">
            {/* Executive Summary */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-cyan-400 mb-2">
                Executive Posture Summary
              </h4>
              <p className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 text-slate-300 leading-relaxed">
                {data.ai_summary || 'No summary available.'}
              </p>
            </div>

            {/* Business Impact & Correlation */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                <h5 className="text-xs font-bold uppercase tracking-wider text-amber-400 mb-2">
                  Business & Compliance Impact
                </h5>
                <p className="text-xs text-slate-300 leading-relaxed">
                  {data.business_impact || 'No immediate compliance impact flagged.'}
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                <h5 className="text-xs font-bold uppercase tracking-wider text-purple-400 mb-2">
                  Correlated Risk Themes
                </h5>
                <p className="text-xs text-slate-300 leading-relaxed">
                  {data.remediation_summary || 'Individual findings observed independently.'}
                </p>
              </div>
            </div>

            {/* Strategic Roadmap */}
            {roadmapItems.length > 0 && (
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-emerald-400 mb-3">
                  Strategic Remediation Roadmap
                </h4>
                <div className="space-y-2">
                  {roadmapItems.map((step: string, idx: number) => (
                    <div key={idx} className="flex items-start gap-3 p-3 rounded-xl bg-slate-950/50 border border-slate-800 text-xs">
                      <span className="font-mono text-cyan-400 font-bold shrink-0">0{idx + 1}</span>
                      <span className="text-slate-300">{step}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Findings Table */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h3 className="text-sm font-bold text-white uppercase tracking-wider">
              Identified Findings ({data.findings.length})
            </h3>
            <p className="text-xs text-slate-400">Click any finding to inspect evidence, impacts, and remediation commands</p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {/* Search */}
            <div className="relative">
              <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search findings..."
                className="pl-8 pr-3 py-1.5 bg-slate-950 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 w-40"
              />
            </div>

            {/* Severity Filter */}
            <div className="flex items-center gap-1.5 bg-slate-950 border border-slate-800 rounded-lg px-2 py-1">
              <Filter className="w-3.5 h-3.5 text-slate-500" />
              <select
                value={severityFilter}
                onChange={(e) => setSeverityFilter(e.target.value)}
                className="bg-transparent text-xs text-slate-300 focus:outline-none cursor-pointer"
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
        </div>

        {/* Category Pills */}
        <div className="flex flex-wrap gap-1.5 pt-1">
          {categories.map(cat => (
            <button
              key={cat}
              onClick={() => setCategoryFilter(cat)}
              className={`px-3 py-1 rounded-lg text-[11px] font-semibold transition cursor-pointer ${
                categoryFilter === cat
                  ? 'bg-blue-600/30 text-cyan-300 border border-cyan-500/40'
                  : 'bg-slate-950/60 text-slate-400 border border-slate-800/80 hover:text-slate-200'
              }`}
            >
              {cat === 'all' ? 'All Categories' : cat}
            </button>
          ))}
        </div>

        {filteredFindings.length === 0 ? (
          <div className="p-8 text-center text-xs text-slate-500 border border-slate-800/60 rounded-xl">
            No findings match the current filters.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 uppercase font-semibold text-[11px]">
                  <th className="py-3 px-4">Severity</th>
                  <th className="py-3 px-4">Finding Title</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Confidence</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-slate-300">
                {filteredFindings.map(f => (
                  <tr 
                    key={f.id}
                    onClick={() => setSelectedFinding(f)}
                    className="hover:bg-slate-800/40 transition cursor-pointer"
                  >
                    <td className="py-3.5 px-4">
                      <SeverityBadge severity={f.severity} />
                    </td>
                    <td className="py-3.5 px-4 font-semibold text-white max-w-md">
                      {f.title}
                    </td>
                    <td className="py-3.5 px-4 text-cyan-400 text-[11px]">
                      {getFindingCategory(f)}
                    </td>
                    <td className="py-3.5 px-4 uppercase text-slate-400 text-[11px]">
                      {f.confidence}
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <span className="text-cyan-400 hover:text-cyan-300 font-semibold text-xs">
                        Inspect →
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Executed Security Checks Timeline */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">
            Approved Checks Verification Log ({data.check_results.length})
          </h3>
          <span className="text-xs text-slate-400">
            Passed: {data.passed_checks} | Warning: {data.warning_checks} | Failed: {data.failed_checks}
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {data.check_results.map(c => (
            <div key={c.id || c.check_id} className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-between text-xs">
              <div className="flex items-center gap-2.5">
                {c.status === 'passed' && <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />}
                {c.status === 'warning' && <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0" />}
                {c.status === 'failed' && <XCircle className="w-4 h-4 text-rose-400 shrink-0" />}
                {c.status === 'error' && <XCircle className="w-4 h-4 text-rose-400 shrink-0" />}
                <div>
                  <div className="font-semibold text-slate-200">{c.check_name}</div>
                  <div className="text-[10px] font-mono text-slate-500">{c.check_id}</div>
                </div>
              </div>
              <div className="text-right">
                <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded ${
                  c.status === 'passed' ? 'bg-emerald-500/15 text-emerald-400' :
                  c.status === 'warning' ? 'bg-amber-500/15 text-amber-400' :
                  'bg-rose-500/15 text-rose-400'
                }`}>
                  {c.status}
                </span>
                <div className="text-[10px] font-mono text-slate-400 mt-1">{c.execution_time_ms}ms</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Finding Detail Modal */}
      <FindingDetailModal
        finding={selectedFinding}
        onClose={() => setSelectedFinding(null)}
      />

      {/* Remediation Config Generator Modal */}
      {showRemediationModal && (
        <RemediationCodeModal
          hostname={data.hostname}
          findings={data.findings}
          onClose={() => setShowRemediationModal(false)}
          onCopySuccess={() => {
            if (onShowToast) onShowToast('Remediation configuration copied to clipboard!', 'success');
          }}
        />
      )}
    </div>
  );
};
