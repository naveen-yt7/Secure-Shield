import React, { useState } from 'react';
import { FileUploadDropzone } from '../components/FileUploadDropzone';
import { UploadReportResponse } from '../types';
import { ShieldCheck, AlertCircle, FileText, CheckCircle, User, Lock, Shield, ArrowRight } from 'lucide-react';

interface ExamPortalProps {
  onInspect: (uploadId: string) => void;
}

export const ExamPortal: React.FC<ExamPortalProps> = ({ onInspect }) => {
  const [candidateName, setCandidateName] = useState('Aarav Sharma');
  const [rollNumber, setRollNumber] = useState('NTA-JEE-2026-89412');
  const [email, setEmail] = useState('aarav.sharma@domain.edu.in');
  const [category, setCategory] = useState('General');

  // Track status of 4 document slots
  const [uploads, setUploads] = useState<{
    photo?: UploadReportResponse;
    signature?: UploadReportResponse;
    idProof?: UploadReportResponse;
    certificate?: UploadReportResponse;
  }>({});

  const [isSubmitted, setIsSubmitted] = useState(false);

  const isAllSafe = 
    uploads.photo?.status === 'SAFE' &&
    uploads.signature?.status === 'SAFE' &&
    uploads.idProof?.status === 'SAFE' &&
    uploads.certificate?.status === 'SAFE';

  const hasAnyQuarantined = 
    uploads.photo?.status === 'QUARANTINED' ||
    uploads.signature?.status === 'QUARANTINED' ||
    uploads.idProof?.status === 'QUARANTINED' ||
    uploads.certificate?.status === 'QUARANTINED' ||
    uploads.photo?.status === 'BLOCKED' ||
    uploads.signature?.status === 'BLOCKED' ||
    uploads.idProof?.status === 'BLOCKED' ||
    uploads.certificate?.status === 'BLOCKED';

  const handleScanUpdate = (key: 'photo' | 'signature' | 'idProof' | 'certificate', report: UploadReportResponse) => {
    setUploads((prev) => ({ ...prev, [key]: report }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (isAllSafe) {
      setIsSubmitted(true);
    }
  };

  const renderSlotStatus = (rep?: UploadReportResponse) => {
    if (!rep) {
      return (
        <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
          Pending
        </span>
      );
    }
    if (rep.status === 'SAFE') {
      return (
        <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
          Verified
        </span>
      );
    }
    return (
      <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
        Flagged ({rep.status})
      </span>
    );
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-2">
      
      {/* Top University Portal Banner */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-700 via-blue-800 to-indigo-900 text-white p-6 sm:p-8 shadow-sm">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6 relative z-10">
          <div className="space-y-2 max-w-3xl">
            <div className="flex items-center space-x-2">
              <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-blue-500/30 text-blue-100 border border-blue-400/30">
                National Examinations Authority • Admissions 2026
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white">
              National Competitive Examination 2026 Application
            </h1>
            <p className="text-sm text-blue-100 leading-relaxed">
              All documents are protected by SecureFile Shield Zero-Trust Gateway. Files are uploaded to quarantine, scanned, validated, and processed before reaching trusted storage.
            </p>
          </div>

          <div className="bg-white/10 backdrop-blur-md border border-white/20 rounded-xl p-4 flex items-center space-x-3 flex-shrink-0 text-white">
            <div className="p-2.5 rounded-lg bg-white/20 text-white">
              <Shield className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-bold text-white uppercase tracking-wider">Zero-Trust Protected</p>
              <p className="text-xs text-blue-100">Quarantine On Ingest</p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Form Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Column: Candidate Info & Verification Status Card */}
        <div className="lg:col-span-1 space-y-6">
          
          {/* Candidate Details Card */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-5">
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider flex items-center space-x-2 pb-3 border-b border-slate-100">
              <User className="w-4 h-4 text-blue-600" />
              <span>Candidate Details</span>
            </h3>

            <div className="space-y-4 text-xs font-sans">
              <div>
                <label className="text-slate-600 font-semibold block mb-1.5">Full Name</label>
                <input
                  type="text"
                  value={candidateName}
                  onChange={(e) => setCandidateName(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-lg border border-slate-300 bg-white text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-xs font-medium"
                />
              </div>

              <div>
                <label className="text-slate-600 font-semibold block mb-1.5">Application Roll No</label>
                <input
                  type="text"
                  value={rollNumber}
                  onChange={(e) => setRollNumber(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-lg border border-slate-300 bg-white text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-xs font-medium"
                />
              </div>

              <div>
                <label className="text-slate-600 font-semibold block mb-1.5">Email Address</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-lg border border-slate-300 bg-white text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-xs font-medium"
                />
              </div>

              <div>
                <label className="text-slate-600 font-semibold block mb-1.5">Category</label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-lg border border-slate-300 bg-white text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-xs font-medium"
                >
                  <option>General</option>
                  <option>OBC-NCL</option>
                  <option>SC / ST</option>
                  <option>EWS</option>
                </select>
              </div>
            </div>

            {/* Document Verification Status */}
            <div className="pt-4 border-t border-slate-100 space-y-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-900">Document Verification Status</h4>
              
              <div className="space-y-2.5 text-xs">
                <div className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="font-medium text-slate-700">1. Photograph</span>
                  {renderSlotStatus(uploads.photo)}
                </div>
                <div className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="font-medium text-slate-700">2. Signature</span>
                  {renderSlotStatus(uploads.signature)}
                </div>
                <div className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="font-medium text-slate-700">3. ID Proof</span>
                  {renderSlotStatus(uploads.idProof)}
                </div>
                <div className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="font-medium text-slate-700">4. Certificate</span>
                  {renderSlotStatus(uploads.certificate)}
                </div>
              </div>
            </div>

            {/* Application Submit Button */}
            <div className="pt-2">
              {isSubmitted ? (
                <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-center text-xs space-y-1.5">
                  <CheckCircle className="w-6 h-6 mx-auto text-emerald-600" />
                  <p className="font-bold text-sm">Application Submitted Successfully!</p>
                  <p className="text-emerald-700">All 4 verification files safely stored in Trusted Storage.</p>
                </div>
              ) : (
                <button
                  onClick={handleSubmit}
                  disabled={!isAllSafe}
                  className={`w-full py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all flex items-center justify-center space-x-2 ${
                    isAllSafe
                      ? 'bg-blue-600 hover:bg-blue-700 text-white shadow-sm cursor-pointer'
                      : 'bg-slate-100 text-slate-400 cursor-not-allowed border border-slate-200'
                  }`}
                >
                  <ShieldCheck className="w-4 h-4" />
                  <span>Submit Exam Application</span>
                </button>
              )}

              {hasAnyQuarantined && (
                <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 text-xs mt-3 flex items-start space-x-2">
                  <AlertCircle className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
                  <p>One or more files did not pass Zero-Trust verification. Please replace the flagged documents before submitting.</p>
                </div>
              )}
            </div>

          </div>

        </div>

        {/* Right Column: The 4 Upload Gateway Slots */}
        <div className="lg:col-span-2 space-y-6">
          
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Required Verification Documents
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              All uploaded files are verified before entering trusted storage.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            
            {/* Slot 1: Candidate Photograph */}
            <FileUploadDropzone
              label="1. Candidate Photograph"
              category="photograph"
              allowedTypesText="Accepted: JPG, JPEG, PNG • Max 10MB"
              accept=".jpg,.jpeg,.png,image/jpeg,image/png"
              onScanComplete={(res) => handleScanUpdate('photo', res)}
              onInspect={onInspect}
            />

            {/* Slot 2: Candidate Signature */}
            <FileUploadDropzone
              label="2. Candidate Signature"
              category="signature"
              allowedTypesText="Accepted: JPG, JPEG, PNG • Max 10MB"
              accept=".jpg,.jpeg,.png,image/jpeg,image/png"
              onScanComplete={(res) => handleScanUpdate('signature', res)}
              onInspect={onInspect}
            />

            {/* Slot 3: Government Photo ID Proof */}
            <FileUploadDropzone
              label="3. Government ID Proof"
              category="id_proof"
              allowedTypesText="Accepted: PDF, JPG, PNG • Max 10MB"
              accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
              onScanComplete={(res) => handleScanUpdate('idProof', res)}
              onInspect={onInspect}
            />

            {/* Slot 4: Educational Certificate */}
            <FileUploadDropzone
              label="4. Educational Certificate"
              category="certificate"
              allowedTypesText="Accepted: PDF, DOCX • Max 10MB"
              accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              onScanComplete={(res) => handleScanUpdate('certificate', res)}
              onInspect={onInspect}
            />

          </div>

          {/* Security Architecture Explainer Card */}
          <div className="bg-blue-50/70 border border-blue-200 rounded-xl p-5 space-y-3">
            <h4 className="text-xs font-bold uppercase tracking-wider text-blue-900 flex items-center space-x-2">
              <ShieldCheck className="w-4 h-4 text-blue-700" />
              <span>How SecureFile Shield Protects This Portal</span>
            </h4>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs text-slate-700">
              <div className="p-3 rounded-lg bg-white border border-blue-100 shadow-2xs">
                <span className="font-semibold text-blue-900 block mb-1">1. Disguise Defense</span>
                Detects files masquerading as images or documents via magic-byte mismatch (e.g. PDF disguised as `.jpg`).
              </div>
              <div className="p-3 rounded-lg bg-white border border-blue-100 shadow-2xs">
                <span className="font-semibold text-blue-900 block mb-1">2. Active-Content Defense</span>
                Inspects PDFs for embedded `/JavaScript` or automated `/OpenAction` execution triggers.
              </div>
              <div className="p-3 rounded-lg bg-white border border-blue-100 shadow-2xs">
                <span className="font-semibold text-blue-900 block mb-1">3. Image Sanitization</span>
                Decodes pixel bitstreams and strips EXIF metadata & non-image payloads before writing to trusted storage.
              </div>
            </div>
          </div>

        </div>

      </div>

    </div>
  );
};

