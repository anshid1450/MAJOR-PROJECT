import React, { useEffect, useState, useRef } from 'react';
import { 
  Shield, 
  CheckCircle2, 
  AlertTriangle, 
  XCircle, 
  Loader2, 
  StopCircle, 
  ArrowRight,
  Minimize2,
  Maximize2,
  Sparkles,
  Activity
} from 'lucide-react';
import { cancelAssessmentRequest } from '../services/api';

interface LiveProgressModalProps {
  assessmentId: string;
  targetUrl: string;
  onFinished: (assessmentId: string) => void;
  onClose: () => void;
}

interface CheckEvent {
  check_id: string;
  name: string;
  status: 'running' | 'passed' | 'warning' | 'failed' | 'error';
  execution_time_ms?: number;
}

export const LiveProgressModal: React.FC<LiveProgressModalProps> = ({
  assessmentId,
  targetUrl,
  onFinished,
  onClose
}) => {
  const [currentStage, setCurrentStage] = useState('Initializing scan engine...');
  const [stageMessage, setStageMessage] = useState('Connecting to CyberSentinel security agent...');
  const [progressPercent, setProgressPercent] = useState(5);
  const [completedCount, setCompletedCount] = useState(0);
  const [totalCount, setTotalCount] = useState(12);
  const [checksMap, setChecksMap] = useState<Record<string, CheckEvent>>({});
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [isCompleted, setIsCompleted] = useState(false);
  const [hasError, setHasError] = useState<string | null>(null);
  const [isMinimized, setIsMinimized] = useState(false);
  const [countdown, setCountdown] = useState<number | null>(null);

  const eventSourceRef = useRef<EventSource | null>(null);

  // Timer
  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds(prev => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  // Completion auto-countdown
  useEffect(() => {
    if (isCompleted && countdown === null) {
      setCountdown(3);
    }
    if (countdown !== null && countdown > 0) {
      const timer = setTimeout(() => {
        setCountdown(prev => (prev !== null ? prev - 1 : null));
      }, 1000);
      return () => clearTimeout(timer);
    } else if (countdown === 0) {
      onFinished(assessmentId);
    }
  }, [isCompleted, countdown, assessmentId, onFinished]);

  // SSE Stream
  useEffect(() => {
    const sseUrl = `/api/assessments/${assessmentId}/stream`;
    const es = new EventSource(sseUrl);
    eventSourceRef.current = es;

    es.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        const { event: evtType, data } = payload;

        if (evtType === 'stage_change') {
          setCurrentStage(data.stage || 'Executing');
          if (data.message) setStageMessage(data.message);
          if (data.progress_percent) setProgressPercent(data.progress_percent);
        } else if (evtType === 'plan_created') {
          setTotalCount(data.total_checks || 12);
        } else if (evtType === 'check_started') {
          setChecksMap(prev => ({
            ...prev,
            [data.check_id]: {
              check_id: data.check_id,
              name: data.name,
              status: 'running'
            }
          }));
        } else if (evtType === 'check_completed') {
          setCompletedCount(data.completed || 0);
          setProgressPercent(data.progress_percent || 70);
          setChecksMap(prev => ({
            ...prev,
            [data.check_id]: {
              check_id: data.check_id,
              name: data.name,
              status: data.status,
              execution_time_ms: data.execution_time_ms
            }
          }));
        } else if (evtType === 'completed') {
          setProgressPercent(100);
          setCurrentStage('Assessment Completed');
          setStageMessage('Report, risk correlation, and PDF generated successfully.');
          setIsCompleted(true);
          es.close();
        } else if (evtType === 'error') {
          setHasError(data.error || 'Assessment failed');
          setCurrentStage('Scan Halted');
          setStageMessage(data.error || 'The assessment could not be completed.');
          es.close();
        }
      } catch (err) {
        console.error('SSE parse error:', err);
      }
    };

    es.onerror = () => {
      // Stream error handling
    };

    return () => {
      es.close();
    };
  }, [assessmentId]);

  // Polling fallback to ensure progress/status is synchronized even if SSE is interrupted
  useEffect(() => {
    if (isCompleted || hasError) return;
    const interval = setInterval(async () => {
      try {
        const res = await fetch(`/api/assessments/${assessmentId}`);
        if (res.ok) {
          const data = await res.json();
          if (data.status === 'completed' || data.status === 'completed_with_errors') {
            setProgressPercent(100);
            setCurrentStage('Assessment Completed');
            setStageMessage('Report, risk correlation, and PDF generated successfully.');
            setIsCompleted(true);
            if (eventSourceRef.current) eventSourceRef.current.close();
          } else if (data.status === 'failed') {
            setHasError(data.error_message || 'Assessment failed');
            setCurrentStage('Scan Halted');
            setStageMessage(data.error_message || 'The assessment could not be completed.');
            if (eventSourceRef.current) eventSourceRef.current.close();
          }
        }
      } catch {
        // ignore polling network errors
      }
    }, 2000);
    return () => clearInterval(interval);
  }, [assessmentId, isCompleted, hasError]);

  const handleCancel = async () => {
    if (window.confirm('Are you sure you want to cancel this ongoing security scan?')) {
      await cancelAssessmentRequest(assessmentId);
      onClose();
    }
  };

  const getCleanHostname = () => {
    try {
      return targetUrl.replace(/^https?:\/\//i, '').split('/')[0];
    } catch {
      return targetUrl;
    }
  };

  // If user minimized the modal, show an elegant floating bottom-right dock widget
  if (isMinimized) {
    return (
      <div 
        onClick={() => setIsMinimized(false)}
        className="fixed bottom-5 right-5 z-50 p-4 rounded-2xl bg-slate-900/95 border border-cyan-500/40 shadow-2xl backdrop-blur-md cursor-pointer hover:border-cyan-400 transition-all flex items-center gap-3.5 group max-w-sm"
      >
        <div className="relative">
          <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
            {isCompleted ? (
              <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            ) : (
              <Activity className="w-5 h-5 animate-pulse" />
            )}
          </div>
          {!isCompleted && (
            <span className="absolute -top-1 -right-1 w-2.5 h-2.5 rounded-full bg-cyan-400 animate-ping"></span>
          )}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-bold text-white truncate font-mono">{getCleanHostname()}</span>
            <span className="text-[10px] font-mono text-cyan-400 font-bold">{progressPercent}%</span>
          </div>
          <p className="text-[11px] text-slate-400 truncate mt-0.5">
            {isCompleted ? 'Finished • Click to view report' : currentStage}
          </p>
          <div className="w-full h-1 bg-slate-800 rounded-full mt-2 overflow-hidden">
            <div 
              className="h-full bg-cyan-400 transition-all duration-300" 
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>

        <button 
          title="Restore full window"
          className="p-1.5 rounded-lg text-slate-400 group-hover:text-white transition"
        >
          <Maximize2 className="w-4 h-4" />
        </button>
      </div>
    );
  }

  // Determine active stage step index for visual stepper
  const getStageStep = () => {
    if (isCompleted) return 4;
    if (progressPercent >= 80) return 3;
    if (progressPercent >= 20) return 2;
    return 1;
  };

  const activeStep = getStageStep();

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/85 backdrop-blur-md animate-fadeIn">
      <div className="relative w-full max-w-2xl bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[88vh]">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 bg-slate-950/80 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className={`p-2.5 rounded-xl border ${isCompleted ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400' : 'bg-blue-500/10 border-blue-500/30 text-blue-400'}`}>
              <Shield className={`w-5 h-5 ${!isCompleted ? 'animate-pulse' : ''}`} />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                {isCompleted ? 'Assessment Completed' : 'Live Security Assessment in Progress'}
                {!isCompleted && <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping"></span>}
              </h3>
              <p className="text-xs text-slate-400 font-mono truncate max-w-sm mt-0.5">{getCleanHostname()}</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs font-mono text-slate-400 px-2.5 py-1 rounded-lg bg-slate-950 border border-slate-800">
              {elapsedSeconds}s
            </span>
            <button
              onClick={() => setIsMinimized(true)}
              className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition cursor-pointer"
              title="Minimize to background dock"
            >
              <Minimize2 className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* 4-Stage Stepper */}
        <div className="px-6 py-3.5 border-b border-slate-800/80 bg-slate-950/40">
          <div className="grid grid-cols-4 gap-2 text-center text-[10px] font-semibold">
            <div className={`p-2 rounded-lg border transition ${activeStep >= 1 ? 'bg-cyan-500/10 border-cyan-500/40 text-cyan-300' : 'bg-slate-950/40 border-slate-800 text-slate-500'}`}>
              <span className="block font-mono">1. Scope Check</span>
            </div>
            <div className={`p-2 rounded-lg border transition ${activeStep >= 2 ? 'bg-cyan-500/10 border-cyan-500/40 text-cyan-300' : 'bg-slate-950/40 border-slate-800 text-slate-500'}`}>
              <span className="block font-mono">2. Probes ({completedCount}/{totalCount})</span>
            </div>
            <div className={`p-2 rounded-lg border transition ${activeStep >= 3 ? 'bg-cyan-500/10 border-cyan-500/40 text-cyan-300' : 'bg-slate-950/40 border-slate-800 text-slate-500'}`}>
              <span className="block font-mono">3. Risk Scoring</span>
            </div>
            <div className={`p-2 rounded-lg border transition ${activeStep >= 4 ? 'bg-emerald-500/15 border-emerald-500/40 text-emerald-300' : 'bg-slate-950/40 border-slate-800 text-slate-500'}`}>
              <span className="block font-mono">4. Report Synthesized</span>
            </div>
          </div>
        </div>

        {/* Current Stage Indicator */}
        <div className="p-5 border-b border-slate-800/60 bg-slate-950/30">
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-xs font-bold uppercase tracking-wider text-cyan-400 flex items-center gap-2">
              {!isCompleted && !hasError && <Loader2 className="w-3.5 h-3.5 animate-spin text-cyan-400" />}
              {currentStage}
            </span>
            <span className="text-xs font-mono font-bold text-white">{progressPercent}%</span>
          </div>
          <p className="text-xs text-slate-400 mb-3">{stageMessage}</p>

          {/* Progress bar */}
          <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
            <div
              className={`h-full transition-all duration-300 ${
                isCompleted 
                  ? 'bg-gradient-to-r from-emerald-500 to-cyan-400' 
                  : 'bg-gradient-to-r from-blue-600 to-cyan-400'
              }`}
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>

        {/* Check by check logs */}
        <div className="flex-1 overflow-y-auto p-5 space-y-2 bg-slate-900/50">
          <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
            <span>Approved Check Probes Execution Stream</span>
            <span className="text-[11px] font-mono font-normal text-slate-400">
              Completed: {completedCount} / {totalCount}
            </span>
          </div>

          {Object.keys(checksMap).length === 0 ? (
            <div className="p-8 text-center text-xs text-slate-500 flex flex-col items-center gap-2">
              <Loader2 className="w-5 h-5 animate-spin text-cyan-500" />
              <span>Verifying DNS resolution, target IP, and assembling probe queue...</span>
            </div>
          ) : (
            Object.values(checksMap).map(chk => (
              <div
                key={chk.check_id}
                className="flex items-center justify-between p-2.5 rounded-xl bg-slate-950/60 border border-slate-800/80 text-xs hover:border-slate-700 transition"
              >
                <div className="flex items-center gap-2.5">
                  {chk.status === 'running' && <Loader2 className="w-3.5 h-3.5 text-cyan-400 animate-spin shrink-0" />}
                  {chk.status === 'passed' && <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />}
                  {chk.status === 'warning' && <AlertTriangle className="w-3.5 h-3.5 text-amber-400 shrink-0" />}
                  {(chk.status === 'failed' || chk.status === 'error') && <XCircle className="w-3.5 h-3.5 text-rose-400 shrink-0" />}
                  <span className="font-medium text-slate-200">{chk.name}</span>
                </div>
                <div className="flex items-center gap-2.5">
                  {chk.execution_time_ms && (
                    <span className="font-mono text-slate-400 text-[10px]">{chk.execution_time_ms}ms</span>
                  )}
                  <span
                    className={`capitalize font-semibold text-[10px] px-2 py-0.5 rounded ${
                      chk.status === 'passed'
                        ? 'bg-emerald-500/15 text-emerald-400'
                        : chk.status === 'warning'
                        ? 'bg-amber-500/15 text-amber-400'
                        : chk.status === 'running'
                        ? 'bg-cyan-500/15 text-cyan-400'
                        : 'bg-rose-500/15 text-rose-400'
                    }`}
                  >
                    {chk.status}
                  </span>
                </div>
              </div>
            ))
          )}

          {hasError && (
            <div className="p-4 rounded-xl bg-rose-950/50 border border-rose-500/50 text-rose-300 text-xs flex items-center justify-between gap-3 shadow-lg shadow-rose-950/50">
              <div className="flex items-center gap-3">
                <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0" />
                <div>
                  <span className="font-bold text-rose-200 block text-xs">No Website Found with this Name</span>
                  <span className="text-rose-300/90 text-[11px]">{hasError}</span>
                </div>
              </div>
              <button
                onClick={onClose}
                className="px-3.5 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white font-bold text-xs shrink-0 cursor-pointer transition shadow-md"
              >
                Close
              </button>
            </div>
          )}
        </div>

        {/* Footer Controls */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/90 flex items-center justify-between">
          {hasError ? (
            <div className="w-full flex items-center justify-between">
              <span className="text-xs text-rose-400 font-medium">Scan closed: Target is not an active website.</span>
              <button
                onClick={onClose}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-bold transition cursor-pointer border border-slate-700"
              >
                Close Window
              </button>
            </div>
          ) : !isCompleted ? (
            <button
              onClick={handleCancel}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-rose-900/40 text-slate-400 hover:text-rose-300 text-xs font-semibold transition cursor-pointer"
            >
              <StopCircle className="w-3.5 h-3.5" />
              Cancel Scan
            </button>
          ) : (
            <div className="text-xs text-emerald-400 font-semibold flex items-center gap-1.5">
              <Sparkles className="w-4 h-4" />
              <span>Assessment & AI Analysis Ready</span>
              {countdown !== null && (
                <span className="text-[11px] text-slate-400 ml-1 font-mono">
                  (Opening in {countdown}s...)
                </span>
              )}
            </div>
          )}

          {isCompleted ? (
            <button
              onClick={() => onFinished(assessmentId)}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white text-xs font-bold shadow-lg shadow-blue-600/30 transition cursor-pointer"
            >
              View Detailed Report
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : hasError ? null : (
            <div className="flex items-center gap-2 text-xs text-slate-400">
              <span className="text-[11px]">Running in background</span>
              <button
                onClick={() => setIsMinimized(true)}
                className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold cursor-pointer underline ml-1"
              >
                Minimize
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
