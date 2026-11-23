import React, { useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { Overview } from './pages/Overview';
import { NewAssessment } from './pages/NewAssessment';
import { AssessmentDetail } from './pages/AssessmentDetail';
import { ScanHistory } from './pages/ScanHistory';
import { Vulnerabilities } from './pages/Vulnerabilities';
import { Reports } from './pages/Reports';
import { Settings } from './pages/Settings';
import { LiveProgressModal } from './components/LiveProgressModal';
import { HelpModal } from './components/HelpModal';
import { ToastContainer } from './components/Toast';
import type { ToastMessage } from './components/Toast';

export const App: React.FC = () => {
  const [currentTab, setCurrentTab] = useState<string>('overview');
  const [selectedAssessmentId, setSelectedAssessmentId] = useState<string | null>(null);
  const [prefillUrl, setPrefillUrl] = useState<string>('');
  
  // Live Scan Modal State
  const [liveScan, setLiveScan] = useState<{ id: string; targetUrl: string } | null>(null);

  // Help / Methodology Modal State
  const [showHelpModal, setShowHelpModal] = useState(false);

  // Mobile Sidebar State
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);

  // Toast System State
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  const showToast = (message: string, type: 'success' | 'error' | 'info' = 'info') => {
    const id = Date.now().toString() + Math.random().toString();
    setToasts(prev => [...prev, { id, type, message }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 3500);
  };

  const handleDismissToast = (id: string) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  };

  const handleStartLiveScan = (id: string, targetUrl: string) => {
    setLiveScan({ id, targetUrl });
    showToast(`Security assessment launched for ${targetUrl}`, 'info');
  };

  const handleLiveScanFinished = (id: string) => {
    setLiveScan(null);
    setSelectedAssessmentId(id);
    setCurrentTab('assessment_detail');
    showToast('Assessment and AI correlation report generated!', 'success');
  };

  const handleSelectAssessment = (id: string) => {
    setSelectedAssessmentId(id);
    setCurrentTab('assessment_detail');
  };

  const handleBackToOverview = () => {
    setSelectedAssessmentId(null);
    setCurrentTab('overview');
  };

  const handleNavigateNewScanWithUrl = (url?: string) => {
    if (url) {
      setPrefillUrl(url);
    } else {
      setPrefillUrl('');
    }
    setSelectedAssessmentId(null);
    setCurrentTab('new_assessment');
  };

  return (
    <div className="flex min-h-screen bg-[#080d1a] text-slate-100 font-sans antialiased selection:bg-cyan-500/30 selection:text-cyan-200">
      {/* Sidebar Navigation */}
      <Sidebar
        currentTab={currentTab}
        setCurrentTab={(tab) => {
          setSelectedAssessmentId(null);
          setCurrentTab(tab);
        }}
        onOpenHelp={() => setShowHelpModal(true)}
        isOpenMobile={isMobileSidebarOpen}
        onCloseMobile={() => setIsMobileSidebarOpen(false)}
      />

      {/* Main Container */}
      <div className="flex-1 flex flex-col min-w-0">
        <Header 
          activeScanCount={liveScan ? 1 : 0} 
          onOpenHelp={() => setShowHelpModal(true)}
          onRestoreActiveScan={() => {
            // Re-open/unminimize modal
          }}
          onToggleSidebar={() => setIsMobileSidebarOpen(!isMobileSidebarOpen)}
        />

        <main className="flex-1 overflow-y-auto">
          {currentTab === 'overview' && (
            <Overview
              onNavigateNewScan={handleNavigateNewScanWithUrl}
              onSelectAssessment={handleSelectAssessment}
            />
          )}

          {currentTab === 'new_assessment' && (
            <NewAssessment
              onStartLiveScan={handleStartLiveScan}
              initialUrl={prefillUrl}
            />
          )}

          {currentTab === 'assessment_detail' && selectedAssessmentId && (
            <AssessmentDetail
              assessmentId={selectedAssessmentId}
              onBack={handleBackToOverview}
              onRerun={(url) => handleNavigateNewScanWithUrl(url)}
              onShowToast={showToast}
            />
          )}

          {currentTab === 'scan_history' && (
            <ScanHistory
              onSelectAssessment={handleSelectAssessment}
              onNavigateNewScan={handleNavigateNewScanWithUrl}
            />
          )}

          {currentTab === 'vulnerabilities' && (
            <Vulnerabilities />
          )}

          {currentTab === 'reports' && (
            <Reports
              onSelectAssessment={handleSelectAssessment}
              onNavigateNewScan={handleNavigateNewScanWithUrl}
            />
          )}

          {currentTab === 'settings' && (
            <Settings />
          )}
        </main>
      </div>

      {/* Real-time Assessment Progress Modal */}
      {liveScan && (
        <LiveProgressModal
          assessmentId={liveScan.id}
          targetUrl={liveScan.targetUrl}
          onFinished={handleLiveScanFinished}
          onClose={() => setLiveScan(null)}
        />
      )}

      {/* Architecture & Methodology Help Modal */}
      {showHelpModal && (
        <HelpModal onClose={() => setShowHelpModal(false)} />
      )}

      {/* Global Toast Feedback */}
      <ToastContainer toasts={toasts} onDismiss={handleDismissToast} />
    </div>
  );
};

export default App;
