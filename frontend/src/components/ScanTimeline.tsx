import React from 'react';
import { CheckCircle2, Clock, ShieldCheck, Zap } from 'lucide-react';
import { TimelineStage } from '../types';

interface ScanTimelineProps {
  timeline: TimelineStage[];
  totalDurationMs?: number;
}

export const ScanTimeline: React.FC<ScanTimelineProps> = ({ timeline, totalDurationMs }) => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between pb-2 border-b border-slate-200">
        <h4 className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center space-x-2">
          <Zap className="w-4 h-4 text-blue-600" />
          <span>Zero-Trust Security Pipeline Execution Trace</span>
        </h4>
        {totalDurationMs !== undefined && (
          <span className="text-xs font-mono font-semibold text-blue-700 bg-blue-50 border border-blue-200 px-2.5 py-0.5 rounded-full">
            Total Processing Time: {totalDurationMs} ms
          </span>
        )}
      </div>

      <div className="relative border-l-2 border-blue-200 ml-3 pl-4 space-y-3.5 py-1">
        {timeline.map((item, idx) => (
          <div key={idx} className="relative group">
            {/* Dot marker */}
            <div className="absolute -left-[23px] top-2 w-3 h-3 rounded-full bg-white border-2 border-blue-600 shadow-sm flex items-center justify-center">
              <div className="w-1 h-1 bg-blue-600 rounded-full" />
            </div>

            <div className="bg-slate-50 border border-slate-200 rounded-lg p-3 hover:border-slate-300 transition-colors">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-800">{item.stage}</span>
                <span className="text-xs font-mono text-slate-500 bg-white px-2 py-0.5 rounded border border-slate-200">
                  {item.duration_ms} ms
                </span>
              </div>
              <p className="text-xs text-slate-600 mt-1 font-mono-code leading-relaxed">
                {item.action}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

