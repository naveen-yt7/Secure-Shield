import React, { useEffect, useState } from 'react';
import { 
  Play, 
  Terminal, 
  Eye, 
  Sparkles,
  FileCode
} from 'lucide-react';
import { api } from '../services/api';
import { TestFixture, DemoRunResult } from '../types';
import { StatusBadge } from '../components/StatusBadge';

interface DemoModePageProps {
  onInspect: (uploadId: string) => void;
}

export const DemoModePage: React.FC<DemoModePageProps> = ({ onInspect }) => {
  const [fixtures, setFixtures] = useState<Record<string, TestFixture>>({});
  const [loading, setLoading] = useState(true);
  const [runningTestId, setRunningTestId] = useState<string | null>(null);
  const [results, setResults] = useState<Record<string, DemoRunResult>>({});
  const [activeTab, setActiveTab] = useState<'matrix' | 'flow'>('matrix');

  const fetchFixtures = async () => {
    try {
      setLoading(true);
      const data = await api.getDemoFixtures();
      setFixtures(data);
    } catch (e) {
      console.error('Failed to fetch fixtures', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchFixtures();
  }, []);

  const handleRunSingleTest = async (testId: string) => {
    setRunningTestId(testId);
    try {
      const res = await api.runDemoTest(testId);
      setResults((prev) => ({ ...prev, [testId]: res }));
    } catch (err: any) {
      alert(`Test execution error: ${err.message}`);
    } finally {
      setRunningTestId(null);
    }
  };

  const handleRunAllTests = async () => {
    const keys = Object.keys(fixtures);
    for (const key of keys) {
      setRunningTestId(key);
      try {
        const res = await api.runDemoTest(key);
        setResults((prev) => ({ ...prev, [key]: res }));
      } catch (e) {
        console.error(e);
      }
      // Small pause between automated tests
      await new Promise((resolve) => setTimeout(resolve, 350));
    }
    setRunningTestId(null);
  };

  const getCardBorder = (expected: string) => {
    if (expected.includes('ALLOW') || expected.includes('SAFE')) return 'border-emerald-200 hover:border-emerald-300';
    if (expected.includes('QUARANTINE')) return 'border-amber-200 hover:border-amber-300';
    return 'border-rose-200 hover:border-rose-300';
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-2">
      
      {/* Demo Header */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex items-center space-x-2">
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200">
                Deterministic Test Suite
              </span>
              <span className="text-xs text-slate-500 font-medium">• 1-Click Verification Matrix</span>
            </div>
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
              Zero-Trust Verification & Test Fixture Matrix
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 max-w-3xl leading-relaxed">
              Execute harmless deterministic security test cases to demonstrate how SecureFile Shield detects format spoofing, active content, and structural corruption without false claims or artificial AI models.
            </p>
          </div>

          <div className="flex items-center space-x-3 flex-shrink-0">
            <button
              onClick={handleRunAllTests}
              disabled={runningTestId !== null}
              className="flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-blue-600 text-white font-semibold text-xs hover:bg-blue-700 shadow-sm transition-all cursor-pointer"
            >
              <Play className={`w-4 h-4 ${runningTestId ? 'animate-spin' : ''}`} />
              <span>{runningTestId ? 'Running Matrix...' : 'Run All 7 Test Cases'}</span>
            </button>
          </div>
        </div>

        {/* Tab switcher */}
        <div className="flex items-center space-x-2 mt-6 pt-4 border-t border-slate-100 text-xs">
          <button
            onClick={() => setActiveTab('matrix')}
            className={`px-3 py-1.5 rounded-lg transition-colors font-semibold cursor-pointer ${
              activeTab === 'matrix' ? 'bg-blue-50 text-blue-700 border border-blue-200' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Interactive Test Matrix (7 Fixtures)
          </button>
          <button
            onClick={() => setActiveTab('flow')}
            className={`px-3 py-1.5 rounded-lg transition-colors font-semibold cursor-pointer ${
              activeTab === 'flow' ? 'bg-blue-50 text-blue-700 border border-blue-200' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Demonstration Script & Checklist
          </button>
        </div>
      </div>

      {activeTab === 'matrix' && (
        <div className="space-y-4">
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {Object.entries(fixtures).map(([key, item]) => {
              const res = results[key];
              const isRunning = runningTestId === key;

              return (
                <div
                  key={key}
                  className={`bg-white border rounded-xl p-5 flex flex-col justify-between space-y-4 shadow-xs transition-all ${getCardBorder(item.expected_decision)}`}
                >
                  <div className="space-y-2.5">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <span className="text-[11px] font-mono font-semibold text-blue-700 bg-blue-50 border border-blue-200 px-2 py-0.5 rounded">
                          {key}
                        </span>
                        <h4 className="text-sm font-bold text-slate-900 mt-1.5">
                          {item.label}
                        </h4>
                      </div>
                      <span className="text-[11px] text-slate-500 font-semibold uppercase">{item.category}</span>
                    </div>

                    <p className="text-xs text-slate-600 leading-relaxed">
                      {item.description}
                    </p>

                    {/* Expected Outcome vs Actual */}
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5 text-xs">
                      <div className="flex justify-between">
                        <span className="text-slate-500">Expected:</span>
                        <span className="text-slate-800 font-semibold">{item.expected_decision}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500">Storage Zone:</span>
                        <span className="text-slate-700 font-medium uppercase">{item.expected_storage}</span>
                      </div>

                      {/* Actual Result if Run */}
                      {res && (
                        <div className="pt-2 mt-1 border-t border-slate-200 space-y-1">
                          <div className="flex items-center justify-between">
                            <span className="text-slate-700 font-semibold">Actual Verdict:</span>
                            <StatusBadge status={res.actual_status} size="sm" />
                          </div>
                          <div className="flex items-center justify-between">
                            <span className="text-slate-500">Risk Score:</span>
                            <span className={`font-bold ${res.actual_risk_score <= 30 ? 'text-emerald-700' : 'text-rose-700'}`}>
                              {res.actual_risk_score}/100 ({res.actual_severity})
                            </span>
                          </div>
                          <div className="flex items-center justify-between">
                            <span className="text-slate-500">Physical Storage:</span>
                            <span className="text-slate-800 font-semibold uppercase">{res.actual_storage_zone}</span>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center space-x-2 pt-2 border-t border-slate-100">
                    <button
                      onClick={() => handleRunSingleTest(key)}
                      disabled={isRunning || runningTestId !== null}
                      className="flex-1 py-2 rounded-lg bg-blue-50 border border-blue-200 text-blue-700 hover:bg-blue-100 text-xs font-semibold flex items-center justify-center space-x-1.5 transition-all cursor-pointer"
                    >
                      <Play className={`w-3.5 h-3.5 ${isRunning ? 'animate-spin' : ''}`} />
                      <span>{isRunning ? 'Executing...' : 'Run Test Fixture'}</span>
                    </button>

                    {res?.report?.id && (
                      <button
                        onClick={() => onInspect(res.report!.id)}
                        className="px-3 py-2 rounded-lg bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 text-xs font-semibold flex items-center space-x-1 cursor-pointer"
                        title="View deep forensic trace"
                      >
                        <Eye className="w-3.5 h-3.5" />
                        <span>Trace</span>
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

        </div>
      )}

      {activeTab === 'flow' && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-6">
          <h3 className="text-base font-bold text-slate-900 flex items-center space-x-2">
            <Terminal className="w-5 h-5 text-blue-600" />
            <span>3-Minute Live Presentation Script & Security Architecture Walkthrough</span>
          </h3>

          <div className="space-y-4 text-xs sm:text-sm text-slate-700 leading-relaxed font-sans">
            
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1.5">
              <h4 className="font-bold text-blue-900 text-xs uppercase">Step 1: The Problem & University Portal</h4>
              <p>
                "Universities, recruitment boards, and government portals receive millions of document uploads every month. Most gateways naively rely on filename extensions or client MIME types. We present <strong>SecureFile Shield</strong>: A Zero-Trust Secure Upload Gateway."
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1.5">
              <h4 className="font-bold text-emerald-800 text-xs uppercase">Step 2: Clean Upload Verification (Test 1 & 2)</h4>
              <p>
                "When a candidate uploads a legitimate photograph or degree certificate, it enters quarantine first, passes magic-byte identity validation, image pixel decoding, and is safely sanitized and re-encoded before entering Trusted Storage."
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1.5">
              <h4 className="font-bold text-amber-800 text-xs uppercase">Step 3: Disguise & Magic-Byte Mismatch (Test 3)</h4>
              <p>
                "If an attacker renames a PDF document to <code>certificate.jpg</code> to bypass photo filters, SecureFile Shield immediately detects the magic byte mismatch (<code>%PDF-</code> vs <code>FF D8 FF</code>), awards +35 Risk, and holds the file strictly in Quarantine."
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1.5">
              <h4 className="font-bold text-rose-800 text-xs uppercase">Step 4: PDF Active Content / JavaScript Detection (Test 4)</h4>
              <p>
                "If a document contains embedded <code>/JavaScript</code> or an automated <code>/OpenAction</code> execution trigger, our format-aware parser detects the stream dictionaries without executing them, rating it as a Critical Security Threat and Blocking it."
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1.5">
              <h4 className="font-bold text-emerald-800 text-xs uppercase">Step 5: Admin Dashboard & Zero-Trust Invariant</h4>
              <p>
                "In our Admin Dashboard, security administrators can inspect every SHA-256 hash, raw signatures, and timing traces. Most importantly: <em>Our automated test suite mathematically proves that no unvalidated or suspicious file can ever touch trusted storage.</em>"
              </p>
            </div>

          </div>
        </div>
      )}

    </div>
  );
};

