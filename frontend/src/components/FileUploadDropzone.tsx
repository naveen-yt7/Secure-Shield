import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, CheckCircle2, AlertTriangle, ShieldX, Loader2, ArrowRight, RefreshCw, Check } from 'lucide-react';
import { api } from '../services/api';
import { UploadReportResponse } from '../types';
import { StatusBadge } from './StatusBadge';
import { RiskMeter } from './RiskMeter';

interface FileUploadDropzoneProps {
  label: string;
  category: string;
  allowedTypesText: string;
  accept: string;
  onScanComplete?: (report: UploadReportResponse) => void;
  onInspect?: (uploadId: string) => void;
}

const SCAN_STEPS = [
  'Uploading to secure gateway...',
  'Quarantining payload...',
  'Validating format & magic bytes...',
  'Scanning structure & active content...',
  'Evaluating Zero-Trust risk score...',
  'Applying security policy...'
];

export const FileUploadDropzone: React.FC<FileUploadDropzoneProps> = ({
  label,
  category,
  allowedTypesText,
  accept,
  onScanComplete,
  onInspect
}) => {
  const [isDragging, setIsDragging] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [selectedFileMeta, setSelectedFileMeta] = useState<{ name: string; size: number } | null>(null);
  const [report, setReport] = useState<UploadReportResponse | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileProcess = async (file: File) => {
    setSelectedFileMeta({ name: file.name, size: file.size });
    setIsScanning(true);
    setErrorMessage(null);
    setReport(null);
    setCurrentStepIndex(0);

    const stepInterval = setInterval(() => {
      setCurrentStepIndex((prev) => (prev < SCAN_STEPS.length - 1 ? prev + 1 : prev));
    }, 240);

    try {
      const result = await api.uploadFile(file, category);
      clearInterval(stepInterval);
      setReport(result);
      if (onScanComplete) onScanComplete(result);
    } catch (err: any) {
      clearInterval(stepInterval);
      setErrorMessage(err.message || 'Security verification failed.');
    } finally {
      setIsScanning(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFileProcess(e.dataTransfer.files[0]);
    }
  };

  const handleSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFileProcess(e.target.files[0]);
    }
  };

  const resetUpload = () => {
    setReport(null);
    setErrorMessage(null);
    setSelectedFileMeta(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const isSafe = report?.status === 'SAFE';
  const primaryFinding = report?.findings && report.findings.length > 0 ? report.findings[0] : null;

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs flex flex-col justify-between transition-all hover:border-slate-300">
      
      {/* Card Header */}
      <div className="flex items-start justify-between gap-2 mb-3">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">{label}</h4>
          <p className="text-xs text-slate-500 mt-0.5">{allowedTypesText}</p>
        </div>
        {report && (
          <button
            onClick={resetUpload}
            className="text-xs text-blue-600 hover:text-blue-800 font-medium flex items-center space-x-1 cursor-pointer"
          >
            <RefreshCw className="w-3 h-3" />
            <span>Replace</span>
          </button>
        )}
      </div>

      {/* Initial Empty Upload State */}
      {!isScanning && !report && !errorMessage && (
        <div
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all duration-150 ${
            isDragging
              ? 'border-blue-500 bg-blue-50/60'
              : 'border-slate-200 hover:border-blue-400 bg-slate-50/60 hover:bg-blue-50/30'
          }`}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept={accept}
            onChange={handleSelect}
            className="hidden"
          />
          <div className="w-10 h-10 rounded-full bg-blue-50 text-blue-600 mx-auto flex items-center justify-center mb-2">
            <UploadCloud className="w-5 h-5" />
          </div>
          <p className="text-xs font-semibold text-slate-800">
            Drag & drop file here, or <span className="text-blue-600 underline">browse</span>
          </p>
          <p className="text-[11px] text-slate-500 mt-1">
            File will be uploaded to secure quarantine
          </p>
        </div>
      )}

      {/* Active Scanning State */}
      {isScanning && (
        <div className="border border-blue-200 rounded-xl p-5 bg-blue-50/40 text-center space-y-3">
          <div className="flex items-center justify-between text-xs text-slate-700 font-medium pb-1 border-b border-blue-100">
            <span className="truncate max-w-[200px] font-semibold">{selectedFileMeta?.name}</span>
            <span className="text-slate-500">
              {selectedFileMeta ? (selectedFileMeta.size / 1024).toFixed(1) + ' KB' : ''}
            </span>
          </div>

          <div className="flex items-center justify-center space-x-2 text-blue-700 pt-1">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span className="text-xs font-semibold">Zero-Trust Verification in Progress</span>
          </div>

          <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-blue-600 h-full rounded-full transition-all duration-300 ease-out"
              style={{ width: `${((currentStepIndex + 1) / SCAN_STEPS.length) * 100}%` }}
            />
          </div>

          <p className="text-xs text-blue-800 font-medium">
            {SCAN_STEPS[currentStepIndex]}
          </p>
        </div>
      )}

      {/* Error Message */}
      {errorMessage && (
        <div className="border border-rose-200 rounded-xl p-4 bg-rose-50/60 text-rose-800 space-y-2">
          <div className="flex items-center space-x-2">
            <ShieldX className="w-4 h-4 text-rose-600 flex-shrink-0" />
            <span className="text-xs font-bold uppercase">Security Gateway Rejected</span>
          </div>
          <p className="text-xs text-rose-700 leading-relaxed">{errorMessage}</p>
          <button
            onClick={resetUpload}
            className="text-xs font-semibold text-blue-600 hover:underline pt-1 block"
          >
            Try another file
          </button>
        </div>
      )}

      {/* Completed Scan Result */}
      {report && (
        <div className={`border rounded-xl p-4 space-y-3 ${
          isSafe
            ? 'border-emerald-200 bg-emerald-50/30'
            : report.status === 'QUARANTINED'
            ? 'border-amber-200 bg-amber-50/30'
            : 'border-rose-200 bg-rose-50/30'
        }`}>
          {/* File summary & badge */}
          <div className="flex items-start justify-between gap-2 pb-2 border-b border-slate-200/80">
            <div className="flex items-center space-x-2.5">
              <div className={`p-2 rounded-lg ${isSafe ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-800'}`}>
                <FileText className="w-4 h-4" />
              </div>
              <div>
                <p className="text-xs font-bold text-slate-800 truncate max-w-[180px]" title={report.original_filename}>
                  {report.original_filename}
                </p>
                <p className="text-[11px] text-slate-500 font-mono">
                  {(report.size_bytes / 1024).toFixed(1)} KB • {report.detected_mime}
                </p>
              </div>
            </div>
            <StatusBadge status={report.status} size="sm" />
          </div>

          {/* Verification Status Details */}
          {isSafe ? (
            <div className="space-y-1.5 text-xs text-emerald-800 py-1 font-medium">
              <div className="flex items-center space-x-1.5">
                <Check className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0" />
                <span>File Type & Signature Verified</span>
              </div>
              <div className="flex items-center space-x-1.5">
                <Check className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0" />
                <span>Security Scan Complete (0 Threats)</span>
              </div>
              <div className="flex items-center space-x-1.5">
                <Check className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0" />
                <span>Risk Assessment: Low Risk ({report.risk_score}/100)</span>
              </div>
              <div className="flex items-center space-x-1.5">
                <Check className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0" />
                <span>Trusted Storage Approved</span>
              </div>
            </div>
          ) : (
            <div className="space-y-2 py-1">
              <div className="flex items-center space-x-1.5 text-xs font-bold text-amber-900">
                <AlertTriangle className="w-4 h-4 text-amber-600 flex-shrink-0" />
                <span>Security Verification Failed</span>
              </div>
              <div className="p-2.5 rounded-lg bg-white border border-amber-200 text-xs space-y-1 text-slate-700">
                <div className="flex justify-between">
                  <span className="text-slate-500">Risk Score:</span>
                  <span className="font-bold text-rose-700">{report.risk_score}/100 ({report.severity})</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Status:</span>
                  <span className="font-bold text-amber-800">{report.status}</span>
                </div>
                <div className="pt-1 border-t border-slate-100">
                  <span className="text-slate-500 block text-[11px]">Primary Finding:</span>
                  <span className="font-medium text-rose-800 text-[11px] leading-tight block mt-0.5">
                    {primaryFinding ? primaryFinding.title : 'File retained in quarantine for review.'}
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* Action Row */}
          <div className="flex items-center justify-between pt-2 border-t border-slate-200/80 text-xs">
            <span className="text-slate-500">
              Zone: <strong className="text-slate-800 uppercase font-semibold">{report.storage_zone}</strong>
            </span>
            {onInspect && (
              <button
                onClick={() => onInspect(report.id)}
                className="text-blue-600 hover:text-blue-800 flex items-center space-x-1 font-semibold cursor-pointer"
              >
                <span>View Forensic Trace</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        </div>
      )}

    </div>
  );
};

