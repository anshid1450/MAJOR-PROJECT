import React, { useState } from 'react';
import { Bell, ShieldCheck, Activity, User, X, HelpCircle, Menu } from 'lucide-react';

interface HeaderProps {
  activeScanCount: number;
  onOpenHelp: () => void;
  onRestoreActiveScan?: () => void;
  onToggleSidebar?: () => void;
}

export const Header: React.FC<HeaderProps> = ({ 
  activeScanCount, 
  onOpenHelp,
  onRestoreActiveScan,
  onToggleSidebar 
}) => {
  const [showNotifications, setShowNotifications] = useState(false);
  const [notifications, setNotifications] = useState([
    { id: 1, title: 'Safe Engine Active', time: 'Just now', desc: 'SSRF and DNS rebinding protections active.' },
    { id: 2, title: 'Heuristic Scoring Engine', time: '5m ago', desc: 'Deterministic risk engine initialized with 12 approved checks.' }
  ]);

  const clearNotification = (id: number) => {
    setNotifications(prev => prev.filter(n => n.id !== id));
  };

  return (
    <header className="h-16 px-6 border-b border-slate-800/80 bg-slate-950/70 backdrop-blur-md flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-4">
        {/* Mobile menu button */}
        {onToggleSidebar && (
          <button
            onClick={onToggleSidebar}
            className="md:hidden p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-900 border border-slate-800 transition cursor-pointer"
            title="Toggle Menu"
          >
            <Menu className="w-4 h-4" />
          </button>
        )}

        {/* Assessment Status Badge */}
        {activeScanCount > 0 ? (
          <button
            onClick={onRestoreActiveScan}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-cyan-500/15 border border-cyan-500/40 text-cyan-300 text-xs font-semibold animate-pulse hover:bg-cyan-500/25 transition cursor-pointer"
            title="Click to view live assessment progress"
          >
            <Activity className="w-3.5 h-3.5 animate-spin" />
            <span>Scanning Active Target (Click to view)</span>
          </button>
        ) : (
          <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Agent Engine Ready</span>
          </div>
        )}
      </div>

      <div className="flex items-center gap-3">
        {/* Help & Methodology Button */}
        <button
          onClick={onOpenHelp}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-300 hover:text-white bg-slate-900 hover:bg-slate-800 border border-slate-800 transition cursor-pointer"
          title="Methodology, Scoring Math & FAQ"
        >
          <HelpCircle className="w-3.5 h-3.5 text-cyan-400" />
          <span className="hidden sm:inline">Guide & Docs</span>
        </button>

        {/* Notifications */}
        <div className="relative">
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-900 border border-transparent hover:border-slate-800 transition relative cursor-pointer"
            title="System notifications"
          >
            <Bell className="w-4 h-4" />
            {notifications.length > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-cyan-400"></span>
            )}
          </button>

          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-4 z-50">
              <div className="flex items-center justify-between pb-3 border-b border-slate-800 mb-3">
                <span className="text-xs font-bold text-white uppercase tracking-wider">System Notifications</span>
                <span className="text-[11px] text-slate-500">{notifications.length} alerts</span>
              </div>
              <div className="space-y-2.5">
                {notifications.length === 0 ? (
                  <div className="text-xs text-slate-500 text-center py-4">No new alerts</div>
                ) : (
                  notifications.map(n => (
                    <div key={n.id} className="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800/80 text-xs">
                      <div className="flex items-center justify-between text-slate-200 font-semibold">
                        <span>{n.title}</span>
                        <button
                          onClick={() => clearNotification(n.id)}
                          className="text-slate-500 hover:text-white cursor-pointer"
                        >
                          <X className="w-3 h-3" />
                        </button>
                      </div>
                      <p className="text-[11px] text-slate-400 mt-1">{n.desc}</p>
                      <span className="text-[10px] text-slate-500 mt-1 block">{n.time}</span>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>

        {/* User Profile */}
        <div className="flex items-center gap-3 pl-3 border-l border-slate-800">
          <div className="w-8 h-8 rounded-full bg-slate-800 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
            <User className="w-4 h-4" />
          </div>
          <div className="hidden md:block text-left">
            <div className="text-xs font-bold text-white">Security Evaluator</div>
            <div className="text-[10px] text-slate-400">Final-Year BTech CSE</div>
          </div>
        </div>
      </div>
    </header>
  );
};
