import React from 'react';

interface RiskMeterProps {
  score: number;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL' | string;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
}

export const RiskMeter: React.FC<RiskMeterProps> = ({ score, severity, size = 'md', showLabel = true }) => {
  const normSeverity = (severity || 'LOW').toUpperCase();

  const getScoreColor = () => {
    if (score <= 30) return { text: 'text-emerald-700', bgBadge: 'bg-emerald-50 text-emerald-700 border-emerald-200', bar: 'bg-emerald-500' };
    if (score <= 60) return { text: 'text-amber-700', bgBadge: 'bg-amber-50 text-amber-700 border-amber-200', bar: 'bg-amber-500' };
    if (score <= 80) return { text: 'text-orange-700', bgBadge: 'bg-orange-50 text-orange-700 border-orange-200', bar: 'bg-orange-500' };
    return { text: 'text-rose-700', bgBadge: 'bg-rose-50 text-rose-700 border-rose-200', bar: 'bg-rose-500' };
  };

  const colors = getScoreColor();

  if (size === 'sm') {
    return (
      <div className="flex items-center space-x-2">
        <div className="w-16 bg-slate-200 rounded-full h-2 overflow-hidden">
          <div
            className={`h-full ${colors.bar} transition-all duration-500`}
            style={{ width: `${Math.max(4, Math.min(100, score))}%` }}
          />
        </div>
        <span className={`text-xs font-semibold ${colors.text}`}>{score}/100</span>
      </div>
    );
  }

  return (
    <div className="w-full">
      {showLabel && (
        <div className="flex items-center justify-between text-xs mb-1.5 font-sans">
          <span className="text-slate-600 font-medium">Security Risk Score</span>
          <div className="flex items-center space-x-1.5">
            <span className={`font-bold text-sm ${colors.text}`}>{score}</span>
            <span className="text-slate-400">/100</span>
            <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold border ${colors.bgBadge}`}>
              {normSeverity}
            </span>
          </div>
        </div>
      )}
      
      {/* Progress Bar Container */}
      <div className="relative w-full bg-slate-100 border border-slate-200 rounded-full h-2.5 overflow-hidden">
        {/* Active Fill */}
        <div
          className={`h-full rounded-full ${colors.bar} transition-all duration-500 ease-out`}
          style={{ width: `${Math.max(3, Math.min(100, score))}%` }}
        />
      </div>

      {/* Threshold Labels */}
      <div className="flex justify-between text-[10px] text-slate-400 mt-1 px-0.5">
        <span>0 (Low Risk)</span>
        <span>30</span>
        <span>60</span>
        <span>80</span>
        <span>100 (Critical)</span>
      </div>
    </div>
  );
};

