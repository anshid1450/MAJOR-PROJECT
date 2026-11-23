import React from 'react';
import { 
  LayoutDashboard, 
  PlusCircle, 
  History, 
  ShieldAlert, 
  FileText, 
  Settings as SettingsIcon,
  Shield,
  GraduationCap,
  HelpCircle,
  X
} from 'lucide-react';

interface SidebarProps {
  currentTab: string;
  setCurrentTab: (tab: string) => void;
  onOpenHelp?: () => void;
  isOpenMobile?: boolean;
  onCloseMobile?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ 
  currentTab, 
  setCurrentTab,
  onOpenHelp,
  isOpenMobile = false,
  onCloseMobile
}) => {
  const menuItems = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'new_assessment', label: 'New Assessment', icon: PlusCircle },
    { id: 'scan_history', label: 'Scan History', icon: History },
    { id: 'vulnerabilities', label: 'Vulnerabilities', icon: ShieldAlert },
    { id: 'reports', label: 'Reports', icon: FileText },
    { id: 'settings', label: 'Settings', icon: SettingsIcon },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpenMobile && (
        <div 
          onClick={onCloseMobile}
          className="fixed inset-0 bg-black/70 backdrop-blur-sm z-40 md:hidden"
        />
      )}

      <aside className={`
        fixed md:static inset-y-0 left-0 z-50
        w-64 bg-slate-950 border-r border-slate-800/80 flex flex-col shrink-0 min-h-screen
        transition-transform duration-300 ease-in-out
        ${isOpenMobile ? 'translate-x-0' : '-translate-x-full md:translate-x-0'}
      `}>
        {/* Brand Logo */}
        <div className="p-6 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-cyan-400 p-0.5 shadow-lg shadow-blue-500/20 flex items-center justify-center">
              <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
                <Shield className="w-5 h-5 text-cyan-400" />
              </div>
            </div>
            <div>
              <h1 className="text-base font-extrabold text-white tracking-tight">CyberSentinel</h1>
              <div className="flex items-center gap-1.5">
                <span className="text-[10px] font-bold text-cyan-400 tracking-wider uppercase">AI Agent</span>
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
              </div>
            </div>
          </div>

          {/* Close button for mobile */}
          {onCloseMobile && (
            <button
              onClick={onCloseMobile}
              className="md:hidden p-1.5 rounded-lg text-slate-400 hover:text-white"
            >
              <X className="w-5 h-5" />
            </button>
          )}
        </div>

        {/* Nav Menu */}
        <nav className="flex-1 p-4 space-y-1.5">
          {menuItems.map(item => {
            const Icon = item.icon;
            const isActive = currentTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => {
                  setCurrentTab(item.id);
                  if (onCloseMobile) onCloseMobile();
                }}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition cursor-pointer ${
                  isActive
                    ? 'bg-blue-600/15 text-cyan-300 border border-cyan-500/30 shadow-md shadow-blue-500/10'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900 border border-transparent'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-cyan-400' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}

          {/* Guide & Methodology button */}
          {onOpenHelp && (
            <button
              onClick={() => {
                onOpenHelp();
                if (onCloseMobile) onCloseMobile();
              }}
              className="w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold text-slate-400 hover:text-cyan-300 hover:bg-slate-900 border border-transparent transition cursor-pointer mt-3"
            >
              <HelpCircle className="w-4 h-4 text-cyan-400" />
              <span>Guide & Methodology</span>
            </button>
          )}
        </nav>

        {/* Project Footnote */}
        <div className="p-4 m-4 rounded-xl bg-slate-900/60 border border-slate-800/80 text-[11px] text-slate-400">
          <div className="flex items-center gap-2 text-cyan-400 font-bold mb-1">
            <GraduationCap className="w-4 h-4" />
            <span>Major Project</span>
          </div>
          <p className="leading-relaxed text-slate-400">
            Agentic AI-Based Framework for Cybersecurity Risk Analysis.
          </p>
        </div>
      </aside>
    </>
  );
};
