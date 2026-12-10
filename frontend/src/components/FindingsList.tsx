import React from 'react';
import { AlertOctagon, AlertTriangle, Info, CheckCircle2, ShieldAlert } from 'lucide-react';
import { SecurityFinding } from '../types';

interface FindingsListProps {
  findings: SecurityFinding[];
}

export const FindingsList: React.FC<FindingsListProps> = ({ findings }) => {
  if (!findings || findings.length === 0) {
    return (
      <div className="flex items-center space-x-3 p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800">
        <CheckCircle2 className="w-5 h-5 text-emerald-600 flex-shrink-0" />
        <div>
          <h5 className="font-semibold text-sm">Zero Vulnerabilities Detected</h5>
          <p className="text-xs text-emerald-700 mt-0.5">
            File passed all Zero-Trust identity, structural parsing, active-content inspection, and perimeter checks.
          </p>
        </div>
      </div>
    );
  }

  const getSeverityBadge = (severity: string) => {
    switch (severity.toUpperCase()) {
      case 'CRITICAL':
        return { bg: 'bg-rose-50 text-rose-700 border-rose-200', icon: AlertOctagon };
      case 'HIGH':
        return { bg: 'bg-orange-50 text-orange-700 border-orange-200', icon: ShieldAlert };
      case 'MEDIUM':
        return { bg: 'bg-amber-50 text-amber-800 border-amber-200', icon: AlertTriangle };
      default:
        return { bg: 'bg-blue-50 text-blue-700 border-blue-200', icon: Info };
    }
  };

  return (
    <div className="space-y-3">
      {findings.map((f, idx) => {
        const sev = getSeverityBadge(f.severity);
        const SevIcon = sev.icon;

        return (
          <div
            key={idx}
            className="p-4 rounded-xl bg-white border border-slate-200 shadow-sm space-y-2.5"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center space-x-2">
                <span className={`inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${sev.bg}`}>
                  <SevIcon className="w-3 h-3" />
                  <span>{f.severity}</span>
                </span>
                <span className="text-sm text-slate-800 font-semibold">{f.title}</span>
              </div>
              <div className="flex items-center space-x-2 flex-shrink-0">
                <span className="text-xs font-semibold text-rose-700 bg-rose-50 border border-rose-200 px-2 py-0.5 rounded-full">
                  +{f.score_contribution} Risk
                </span>
                <span className="text-xs font-mono text-slate-500 bg-slate-100 px-2 py-0.5 rounded border border-slate-200">
                  {f.rule_id}
                </span>
              </div>
            </div>

            {/* Explanation */}
            <p className="text-xs text-slate-600 leading-relaxed">
              {f.description}
            </p>

            {/* Technical Evidence */}
            {f.evidence && (
              <div className="mt-2 bg-slate-50 rounded-lg p-3 border border-slate-200 font-mono-code text-xs text-slate-700 break-all overflow-x-auto">
                <span className="text-slate-400 font-bold mr-2 select-none">EVIDENCE:</span>
                {f.evidence}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
};

