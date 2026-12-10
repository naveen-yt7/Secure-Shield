import React, { useEffect, useState } from 'react';
import { Lock, RefreshCw, Search } from 'lucide-react';
import { api } from '../services/api';
import { AuditLog } from '../types';

interface AuditLogsPageProps {
  onInspect: (uploadId: string) => void;
}

export const AuditLogsPage: React.FC<AuditLogsPageProps> = ({ onInspect }) => {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  const fetchLogs = async () => {
    try {
      setLoading(true);
      const data = await api.getAuditLogs();
      setLogs(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  const filteredLogs = logs.filter((l) => {
    if (!searchTerm) return true;
    const term = searchTerm.toLowerCase();
    return (
      l.action.toLowerCase().includes(term) ||
      l.actor.toLowerCase().includes(term) ||
      l.ip_address.toLowerCase().includes(term) ||
      (l.details && l.details.toLowerCase().includes(term))
    );
  });

  const getActionColor = (action: string) => {
    if (action.includes('ALLOW') || action.includes('SAFE') || action.includes('RELEASE')) return 'text-emerald-700 bg-emerald-50 border-emerald-200';
    if (action.includes('QUARANTINE')) return 'text-amber-800 bg-amber-50 border-amber-200';
    if (action.includes('BLOCK') || action.includes('DELETE')) return 'text-rose-700 bg-rose-50 border-rose-200';
    return 'text-blue-700 bg-blue-50 border-blue-200';
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-2">
      
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center space-x-2">
              <Lock className="w-6 h-6 text-blue-600" />
              <span>Security Audit Trail</span>
            </h1>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-200">
              Immutable Log
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">Chronological record of gateway decisions, quarantine movements & administrative overrides</p>
        </div>

        <div className="flex items-center space-x-3">
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search audit logs..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-8 pr-3 py-1.5 rounded-lg border border-slate-300 bg-white text-slate-800 text-xs focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          <button
            onClick={fetchLogs}
            className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-all cursor-pointer shadow-2xs"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Audit Log Table */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-4">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-600 bg-slate-50 uppercase text-[11px] font-semibold">
                <th className="py-3 px-3">Timestamp</th>
                <th className="py-3 px-3">Security Action</th>
                <th className="py-3 px-3">Actor / Principal</th>
                <th className="py-3 px-3">Client IP</th>
                <th className="py-3 px-3">Forensic Details</th>
                <th className="py-3 px-3 text-right">Upload ID</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredLogs.length > 0 ? (
                filteredLogs.map((l) => (
                  <tr key={l.id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-3 px-3 text-slate-500 font-mono text-[11px] whitespace-nowrap">
                      {l.timestamp}
                    </td>

                    <td className="py-3 px-3">
                      <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold uppercase border ${getActionColor(l.action)}`}>
                        {l.action}
                      </span>
                    </td>

                    <td className="py-3 px-3 text-slate-800 font-semibold">
                      {l.actor}
                    </td>

                    <td className="py-3 px-3 text-slate-500 font-mono text-[11px]">
                      {l.ip_address}
                    </td>

                    <td className="py-3 px-3 text-slate-700 font-mono text-xs max-w-md">
                      {l.details || 'N/A'}
                    </td>

                    <td className="py-3 px-3 text-right">
                      {l.upload_id ? (
                        <button
                          onClick={() => onInspect(l.upload_id!)}
                          className="text-blue-600 hover:text-blue-800 font-mono font-semibold text-xs cursor-pointer hover:underline"
                        >
                          {l.upload_id.substring(0, 8)}...
                        </button>
                      ) : (
                        <span className="text-slate-400">—</span>
                      )}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-400">
                    No audit logs recorded yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
};

