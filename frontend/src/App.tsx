import React, { useState } from 'react';
import { Navbar } from './components/Navbar';
import { ExamPortal } from './pages/ExamPortal';
import { SocDashboard } from './pages/SocDashboard';
import { InvestigationPage } from './pages/InvestigationPage';
import { DemoModePage } from './pages/DemoModePage';
import { AuditLogsPage } from './pages/AuditLogsPage';
import { Shield, Lock, Activity } from 'lucide-react';

export function App() {
  const [activeTab, setActiveTab] = useState<string>('exam-portal');
  const [investigationId, setInvestigationId] = useState<string | null>(null);

  const handleInspect = (uploadId: string) => {
    setInvestigationId(uploadId);
    setActiveTab('investigation');
  };

  const handleBackToFeed = () => {
    setActiveTab('soc-dashboard');
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 font-sans">
      
      {/* Top Navigation Bar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        investigationId={investigationId}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === 'exam-portal' && <ExamPortal onInspect={handleInspect} />}
        {activeTab === 'soc-dashboard' && <SocDashboard onInspect={handleInspect} />}
        {activeTab === 'investigation' && (
          <InvestigationPage uploadId={investigationId} onBack={handleBackToFeed} />
        )}
        {activeTab === 'demo-mode' && <DemoModePage onInspect={handleInspect} />}
        {activeTab === 'audit-logs' && <AuditLogsPage onInspect={handleInspect} />}
      </main>

      {/* Professional University Portal Footer */}
      <footer className="border-t border-slate-200 bg-white py-6 mt-12 text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center space-x-2">
            <Shield className="w-4 h-4 text-blue-600" />
            <span className="font-bold text-slate-800">SECUREFILE SHIELD</span>
            <span className="text-slate-400">| Zero-Trust File Upload Gateway</span>
          </div>

          <div className="flex items-center space-x-6 text-xs text-slate-500">
            <span className="flex items-center space-x-1.5">
              <Lock className="w-3.5 h-3.5 text-emerald-600" />
              <span>Quarantine Isolation Enforced</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <Activity className="w-3.5 h-3.5 text-blue-600" />
              <span>Deterministic Security Engine</span>
            </span>
            <span className="hidden sm:inline text-slate-400">National Examination Portal Edition</span>
          </div>
        </div>
      </footer>

    </div>
  );
}

export default App;

