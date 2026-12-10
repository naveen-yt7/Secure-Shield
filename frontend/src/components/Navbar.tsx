import React, { useEffect, useState } from 'react';
import { Shield, ShieldCheck, Activity, Terminal, Eye, FileText, Lock, CheckCircle, Cpu } from 'lucide-react';
import { api } from '../services/api';
import { ScannerStatus } from '../types';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  investigationId?: string | null;
}

export const Navbar: React.FC<NavbarProps> = ({ activeTab, setActiveTab, investigationId }) => {
  const [scannerStatus, setScannerStatus] = useState<ScannerStatus | null>(null);

  const fetchStatus = async () => {
    try {
      const status = await api.getScannerStatus();
      setScannerStatus(status);
    } catch (e) {
      setScannerStatus(null);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const navItems = [
    { id: 'exam-portal', label: 'University Exam Portal', icon: FileText, badge: 'Portal' },
    { id: 'soc-dashboard', label: 'Admin Dashboard', icon: Activity },
    { id: 'investigation', label: 'Forensic Investigation', icon: Eye, badge: investigationId ? 'Active' : undefined },
    { id: 'audit-logs', label: 'Audit Trail', icon: Lock },
    { id: 'demo-mode', label: 'Demo Mode', icon: Terminal, badge: 'Test Suite' },
  ];

  return (
    <header className="sticky top-0 z-50 bg-white border-b border-slate-200 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          
          {/* Logo & Branding */}
          <div className="flex items-center space-x-3 cursor-pointer select-none" onClick={() => setActiveTab('exam-portal')}>
            <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-blue-600 text-white shadow-sm">
              <Shield className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-bold text-slate-900 text-base tracking-tight">
                  SECUREFILE SHIELD
                </span>
                <span className="hidden sm:inline-block px-1.5 py-0.5 text-[10px] font-semibold text-blue-700 bg-blue-50 border border-blue-200 rounded">
                  v1.0
                </span>
              </div>
              <p className="text-xs text-slate-500 font-medium leading-tight">Zero-Trust File Upload Gateway</p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="hidden lg:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center space-x-2 px-3.5 py-2 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-blue-50 text-blue-700 font-semibold border border-blue-200/80 shadow-xs'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                  }`}
                >
                  <Icon className={`w-4 h-4 ${isActive ? 'text-blue-600' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                  {item.badge && (
                    <span className={`px-1.5 py-0.5 text-[10px] rounded font-medium ${
                      isActive ? 'bg-blue-200/60 text-blue-800' : 'bg-slate-100 text-slate-500'
                    }`}>
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Right Status Badge */}
          <div className="flex items-center space-x-3">
            {/* Zero-Trust Security Status Badge */}
            <div className="flex items-center space-x-2.5 px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-slate-800 text-xs shadow-2xs">
              <div className="relative flex items-center justify-center">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
              </div>
              <div className="leading-tight">
                <div className="font-semibold text-emerald-800 text-xs">Zero-Trust</div>
                <div className="text-[10px] text-emerald-600 font-medium">All uploads secured</div>
              </div>
            </div>
          </div>

        </div>

        {/* Mobile Navigation Tabs */}
        <div className="lg:hidden flex items-center space-x-1 overflow-x-auto py-2 border-t border-slate-100 scrollbar-none">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap transition-all ${
                  isActive
                    ? 'bg-blue-50 text-blue-700 font-semibold border border-blue-200'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>

      </div>
    </header>
  );
};

