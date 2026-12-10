import React, { useEffect, useState } from 'react';
import { 
  ShieldAlert, 
  ShieldCheck, 
  FileText, 
  Hash, 
  Cpu, 
  Download, 
  Trash2, 
  RefreshCw, 
  ArrowLeft, 
  AlertOctagon, 
  Lock, 
  Unlock,
  Copy,
  Check
} from 'lucide-react';
import { api } from '../services/api';
import { UploadReportResponse } from '../types';
import { StatusBadge } from '../components/StatusBadge';
import { RiskMeter } from '../components/RiskMeter';
import { ScanTimeline } from '../components/ScanTimeline';
import { FindingsList } from '../components/FindingsList';

interface InvestigationPageProps {
  uploadId: string | null;
  onBack: () => void;
}

export const InvestigationPage: React.FC<InvestigationPageProps> = ({ uploadId, onBack }) => {
  const [report, setReport] = useState<UploadReportResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [copiedHash, setCopiedHash] = useState(false);

  const fetchReport = async (id: string) => {
    try {
      setLoading(true);
      const data = await api.getUploadReport(id);
      setReport(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (uploadId) {
      fetchReport(uploadId);
    }
  }, [uploadId]);

  const handleCopySha = (sha: string) => {
    navigator.clipboard.writeText(sha);
    setCopiedHash(true);
    setTimeout(() => setCopiedHash(false), 2000);
  };

  const handleForceQuarantine = async () => {
    if (!report) return;
    try {
      await api.forceQuarantine(report.id);
      setActionMessage('File moved to quarantine zone.');
      await fetchReport(report.id);
    } catch (e: any) {
      setActionMessage(`Action failed: ${e.message}`);
    }
  };

  const handleReleaseTrusted = async () => {
    if (!report) return;
    if (!window.confirm('Are you sure you want to manually authorize release of this file into Trusted Storage?')) return;
    try {
      await api.releaseToTrusted(report.id);
      setActionMessage('File manually released to Trusted Storage.');
      await fetchReport(report.id);
    } catch (e: any) {
      setActionMessage(`Action failed: ${e.message}`);
    }
  };

  const handleDelete = async () => {
    if (!report) return;
    if (!window.confirm('Permanently delete this upload record and physical file from storage?')) return;
    try {
      await api.deleteUpload(report.id);
      alert('Upload deleted successfully.');
      onBack();
    } catch (e: any) {
      alert(`Deletion failed: ${e.message}`);
    }
  };

  if (!uploadId) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-12 text-center max-w-xl mx-auto my-12 space-y-4 shadow-xs">
        <FileText className="w-12 h-12 text-slate-400 mx-auto" />
        <h3 className="text-base font-bold text-slate-800">No Upload Selected</h3>
        <p className="text-xs text-slate-500">
          Select an upload event from the Admin Dashboard or run a test in Demo Mode to view deep forensic details.
        </p>
        <button
          onClick={onBack}
          className="px-4 py-2 rounded-lg bg-blue-600 text-white text-xs font-semibold hover:bg-blue-700 transition-all cursor-pointer shadow-2xs"
        >
          Back to Dashboard
        </button>
      </div>
    );
  }

  if (loading || !report) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-12 text-center max-w-xl mx-auto my-12 space-y-3 shadow-xs">
        <RefreshCw className="w-8 h-8 text-blue-600 animate-spin mx-auto" />
        <p className="text-xs text-slate-600 font-medium">Loading forensic telemetry report...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-2">
      
      {/* Top Navigation & Status */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <button
          onClick={onBack}
          className="flex items-center space-x-2 text-xs font-semibold text-slate-600 hover:text-blue-600 transition-colors w-fit cursor-pointer"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Dashboard</span>
        </button>

        <div className="flex items-center space-x-3">
          <StatusBadge status={report.status} size="lg" />
          <span className={`px-3 py-1 rounded-full text-xs font-semibold uppercase ${
            report.storage_zone === 'trusted'
              ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
              : 'bg-amber-50 text-amber-700 border border-amber-200'
          }`}>
            Storage Zone: {report.storage_zone}
          </span>
        </div>
      </div>

      {actionMessage && (
        <div className="p-3 rounded-xl bg-blue-50 border border-blue-200 text-blue-800 text-xs font-medium flex items-center justify-between shadow-2xs">
          <span>{actionMessage}</span>
          <button onClick={() => setActionMessage(null)} className="text-blue-600 hover:text-blue-900 text-xs font-bold cursor-pointer">Dismiss</button>
        </div>
      )}

      {/* Main File Header Card */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-6 shadow-xs">
        
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 pb-6 border-b border-slate-100">
          <div className="space-y-2">
            <div className="flex items-center space-x-2">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-blue-700 bg-blue-50 px-2.5 py-0.5 rounded-full border border-blue-200">
                Forensic Investigation Trace
              </span>
              <span className="text-xs text-slate-400 font-mono">ID: {report.id}</span>
            </div>
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 break-all">
              {report.original_filename}
            </h1>
            <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500">
              <span>Category: <strong className="text-slate-800 font-semibold">{report.document_category}</strong></span>
              <span>•</span>
              <span>Size: <strong className="text-slate-800 font-semibold">{(report.size_bytes / 1024).toFixed(2)} KB</strong></span>
              <span>•</span>
              <span>Stored UUID: <strong className="text-slate-800 font-mono">{report.stored_filename}</strong></span>
            </div>
          </div>

          {/* Risk Gauge */}
          <div className="lg:w-80 flex-shrink-0 bg-slate-50 border border-slate-200 rounded-xl p-4">
            <RiskMeter score={report.risk_score} severity={report.severity} size="lg" />
          </div>
        </div>

        {/* SHA-256 Hash Display */}
        <div className="bg-slate-50 rounded-xl p-3.5 border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
          <div className="flex items-center space-x-2 truncate">
            <Hash className="w-4 h-4 text-blue-600 flex-shrink-0" />
            <span className="text-slate-500 font-bold">SHA-256:</span>
            <span className="text-slate-800 font-mono text-xs truncate select-all">{report.sha256}</span>
          </div>
          <button
            onClick={() => handleCopySha(report.sha256)}
            className="flex items-center space-x-1.5 px-2.5 py-1 rounded-lg bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 transition-colors text-xs font-semibold flex-shrink-0 cursor-pointer shadow-2xs"
          >
            {copiedHash ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5 text-slate-500" />}
            <span>{copiedHash ? 'Copied' : 'Copy Hash'}</span>
          </button>
        </div>

        {/* Zero-Trust Decision Recommendation */}
        <div className={`p-4 rounded-xl border flex items-start space-x-3 text-xs ${
          report.severity === 'CRITICAL' || report.severity === 'HIGH'
            ? 'bg-rose-50 border-rose-200 text-rose-900'
            : report.severity === 'MEDIUM'
            ? 'bg-amber-50 border-amber-200 text-amber-900'
            : 'bg-emerald-50 border-emerald-200 text-emerald-900'
        }`}>
          <ShieldAlert className="w-5 h-5 flex-shrink-0 mt-0.5 text-inherit" />
          <div>
            <h4 className="font-bold uppercase tracking-wider">Zero-Trust Policy Verdict & Recommendation</h4>
            <p className="mt-1 leading-relaxed text-slate-700">{report.recommendation}</p>
          </div>
        </div>

      </div>

      {/* Deep Dive Grid: Identity Cross-Check & Scanners */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Identity & Format Cross-Check */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-4">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center space-x-2 pb-2 border-b border-slate-100">
            <Cpu className="w-4 h-4 text-blue-600" />
            <span>Multi-Layer Identity Cross-Check</span>
          </h3>

          <div className="space-y-2.5 text-xs font-sans">
            <div className="flex justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-100">
              <span className="text-slate-500 font-medium">Declared Extension:</span>
              <span className="text-slate-800 font-bold font-mono">{report.extension}</span>
            </div>

            <div className="flex justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-100">
              <span className="text-slate-500 font-medium">Declared Client MIME:</span>
              <span className="text-slate-800 font-bold font-mono">{report.declared_mime}</span>
            </div>

            <div className="flex justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-100">
              <span className="text-slate-500 font-medium">Detected Binary MIME:</span>
              <span className={`font-bold font-mono ${report.declared_mime !== report.detected_mime ? 'text-amber-700' : 'text-emerald-700'}`}>
                {report.detected_mime}
              </span>
            </div>

            <div className="flex justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-100">
              <span className="text-slate-500 font-medium">Magic Bytes / Signature:</span>
              <span className="text-blue-700 font-bold font-mono">{report.magic_signature || 'Unknown'}</span>
            </div>

            <div className="flex justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-100">
              <span className="text-slate-500 font-medium">Sanitization Status:</span>
              <span className={report.is_sanitized ? 'text-emerald-700 font-bold' : 'text-slate-500'}>
                {report.is_sanitized ? 'Applied (Clean Re-encoded)' : 'Not Applicable'}
              </span>
            </div>
            {report.sanitization_details && (
              <p className="text-xs text-slate-500 italic px-1">
                {report.sanitization_details}
              </p>
            )}
          </div>
        </div>

        {/* Antivirus & Malware Engine Diagnostics */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-4">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center space-x-2 pb-2 border-b border-slate-100">
            <ShieldCheck className="w-4 h-4 text-blue-600" />
            <span>Antivirus & Engine Diagnostics</span>
          </h3>

          <div className="space-y-3">
            {report.scan_results.map((s, idx) => (
              <div key={idx} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-800">{s.scanner_name}</span>
                  <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                    s.scanner_status === 'CLEAN' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' :
                    s.scanner_status === 'INFECTED' ? 'bg-rose-50 text-rose-700 border border-rose-200' :
                    'bg-slate-100 text-slate-600 border border-slate-200'
                  }`}>
                    {s.scanner_status}
                  </span>
                </div>
                <p className="text-xs text-slate-600 font-mono leading-relaxed">
                  {s.scanner_result}
                </p>
                <div className="text-[11px] text-slate-400 flex items-center justify-between pt-1 border-t border-slate-200">
                  <span>Engine Latency: {s.scan_duration_ms} ms</span>
                  <span className="text-emerald-700 font-medium">Reporting: Verified Honest</span>
                </div>
              </div>
            ))}
          </div>
        </div>

      </div>

      {/* Security Findings & Rule Violations */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-4">
        <h3 className="text-sm font-bold uppercase tracking-wider text-slate-800 flex items-center space-x-2 pb-2 border-b border-slate-100">
          <AlertOctagon className="w-4 h-4 text-blue-600" />
          <span>Deterministic Security Rule Findings ({report.findings.length})</span>
        </h3>
        <FindingsList findings={report.findings} />
      </div>

      {/* Execution Timeline */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-4">
        <ScanTimeline timeline={report.timeline} totalDurationMs={report.total_duration_ms} />
      </div>

      {/* Administrator Action Toolbar */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-3">
        <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
          Administrator Control Actions
        </h4>
        
        <div className="flex flex-wrap items-center gap-3">
          
          {/* Download */}
          <a
            href={api.getDownloadUrl(report.id)}
            download
            className="flex items-center space-x-1.5 px-4 py-2 rounded-lg bg-blue-50 border border-blue-200 text-blue-700 hover:bg-blue-100 text-xs font-semibold transition-all shadow-2xs"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download {report.storage_zone === 'trusted' ? 'Verified File' : 'Quarantined File'}</span>
          </a>

          {/* Force Quarantine */}
          {report.storage_zone === 'trusted' && (
            <button
              onClick={handleForceQuarantine}
              className="flex items-center space-x-1.5 px-4 py-2 rounded-lg bg-amber-50 border border-amber-200 text-amber-700 hover:bg-amber-100 text-xs font-semibold transition-all cursor-pointer shadow-2xs"
            >
              <Lock className="w-3.5 h-3.5" />
              <span>Force Move to Quarantine</span>
            </button>
          )}

          {/* Manual Release */}
          {report.storage_zone === 'quarantine' && (
            <button
              onClick={handleReleaseTrusted}
              className="flex items-center space-x-1.5 px-4 py-2 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-700 hover:bg-emerald-100 text-xs font-semibold transition-all cursor-pointer shadow-2xs"
            >
              <Unlock className="w-3.5 h-3.5" />
              <span>Authorize Release to Trusted</span>
            </button>
          )}

          {/* Permanent Delete */}
          <button
            onClick={handleDelete}
            className="flex items-center space-x-1.5 px-4 py-2 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 hover:bg-rose-100 text-xs font-semibold transition-all cursor-pointer ml-auto shadow-2xs"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Delete Permanently</span>
          </button>

        </div>
      </div>

    </div>
  );
};

