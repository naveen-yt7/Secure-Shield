import React, { useEffect, useState } from 'react';
import { 
  ShieldCheck, 
  AlertTriangle, 
  ShieldX, 
  Activity, 
  FileText, 
  Clock, 
  RefreshCw, 
  Eye, 
  TrendingUp, 
  Sparkles,
  Search
} from 'lucide-react';
import { 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  Tooltip, 
  Legend 
} from 'recharts';
import { api } from '../services/api';
import { DashboardStats } from '../types';
import { StatusBadge } from '../components/StatusBadge';
import { RiskMeter } from '../components/RiskMeter';

interface SocDashboardProps {
  onInspect: (uploadId: string) => void;
}

const STATUS_COLORS = {
  SAFE: '#10b981', // Emerald
  QUARANTINED: '#f59e0b', // Amber
  BLOCKED: '#ef4444', // Rose
};

const SEVERITY_COLORS = {
  LOW: '#10b981',
  MEDIUM: '#f59e0b',
  HIGH: '#f97316',
  CRITICAL: '#ef4444',
};

export const SocDashboard: React.FC<SocDashboardProps> = ({ onInspect }) => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [filterSeverity, setFilterSeverity] = useState<string>('ALL');
  const [filterStatus, setFilterStatus] = useState<string>('ALL');
  const [searchTerm, setSearchTerm] = useState('');
  const [isSeeding, setIsSeeding] = useState(false);

  const fetchStats = async () => {
    try {
      setLoading(true);
      const data = await api.getDashboardStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to load SOC dashboard metrics', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleSeedData = async () => {
    setIsSeeding(true);
    try {
      await api.seedDemoData();
      await fetchStats();
    } catch (e) {
      console.error(e);
    } finally {
      setIsSeeding(false);
    }
  };

  // Prepare chart data
  const statusPieData = stats ? [
    { name: 'SAFE', value: stats.status_distribution['SAFE'] || 0 },
    { name: 'QUARANTINED', value: stats.status_distribution['QUARANTINED'] || 0 },
    { name: 'BLOCKED', value: stats.status_distribution['BLOCKED'] || 0 },
  ].filter(d => d.value > 0) : [];

  const severityBarData = stats ? [
    { name: 'LOW', count: stats.severity_distribution['LOW'] || 0, fill: SEVERITY_COLORS.LOW },
    { name: 'MEDIUM', count: stats.severity_distribution['MEDIUM'] || 0, fill: SEVERITY_COLORS.MEDIUM },
    { name: 'HIGH', count: stats.severity_distribution['HIGH'] || 0, fill: SEVERITY_COLORS.HIGH },
    { name: 'CRITICAL', count: stats.severity_distribution['CRITICAL'] || 0, fill: SEVERITY_COLORS.CRITICAL },
  ] : [];

  // Filter uploads
  const filteredUploads = (stats?.recent_uploads || []).filter((u) => {
    if (filterSeverity !== 'ALL' && u.severity !== filterSeverity) return false;
    if (filterStatus !== 'ALL' && u.status !== filterStatus) return false;
    if (searchTerm) {
      const term = searchTerm.toLowerCase();
      return u.original_filename.toLowerCase().includes(term) || u.sha256.toLowerCase().includes(term) || u.id.toLowerCase().includes(term);
    }
    return true;
  });

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-2">
      
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center space-x-2">
              <Activity className="w-6 h-6 text-blue-600" />
              <span>Admin Security Dashboard</span>
            </h1>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200">
              Live Telemetry
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">Real-time Zero-Trust upload telemetry, threat isolation, and forensic metrics.</p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={handleSeedData}
            disabled={isSeeding}
            className="flex items-center space-x-1.5 px-3 py-2 rounded-lg bg-blue-50 border border-blue-200 text-xs font-semibold text-blue-700 hover:bg-blue-100 transition-all cursor-pointer shadow-2xs"
            title="Populates dashboard with initial safe, mismatch, and suspicious test uploads"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>{isSeeding ? 'Seeding Data...' : 'Seed Sample Uploads'}</span>
          </button>

          <button
            onClick={fetchStats}
            className="flex items-center space-x-1.5 px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-all cursor-pointer shadow-2xs"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* KPI Metric Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        
        {/* Total Uploads */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase font-semibold text-slate-500">Total Uploads</span>
            <FileText className="w-4 h-4 text-blue-600" />
          </div>
          <p className="text-2xl font-bold text-slate-900 mt-2">{stats?.total_uploads || 0}</p>
          <span className="text-[11px] text-slate-400">Evaluated via pipeline</span>
        </div>

        {/* Safe Promoted */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase font-semibold text-emerald-700">Safe Files</span>
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
          </div>
          <p className="text-2xl font-bold text-emerald-700 mt-2">{stats?.safe_count || 0}</p>
          <span className="text-[11px] text-emerald-600">In Trusted Storage</span>
        </div>

        {/* Quarantined */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase font-semibold text-amber-700">Quarantined</span>
            <AlertTriangle className="w-4 h-4 text-amber-600" />
          </div>
          <p className="text-2xl font-bold text-amber-700 mt-2">{stats?.quarantined_count || 0}</p>
          <span className="text-[11px] text-amber-600">Isolated in Quarantine</span>
        </div>

        {/* Blocked / Critical Threats */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase font-semibold text-rose-700">Critical Threats</span>
            <ShieldX className="w-4 h-4 text-rose-600" />
          </div>
          <p className="text-2xl font-bold text-rose-700 mt-2">
            {(stats?.critical_count ?? stats?.blocked_count ?? 0)}
          </p>
          <span className="text-[11px] text-rose-600">Active Content / Malicious</span>
        </div>

        {/* Avg Scan Latency */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs uppercase font-semibold text-blue-700">Avg Latency</span>
            <Clock className="w-4 h-4 text-blue-600" />
          </div>
          <p className="text-2xl font-bold text-slate-900 mt-2">
            {stats?.avg_processing_time_ms || 0} <span className="text-xs font-normal text-slate-500">ms</span>
          </p>
          <span className="text-[11px] text-slate-400">Measured gateway speed</span>
        </div>

      </div>

      {/* Visual Telemetry Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Status Distribution Donut Chart */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-3">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center space-x-2">
            <Activity className="w-4 h-4 text-blue-600" />
            <span>Upload Decision Distribution</span>
          </h3>
          
          <div className="h-56 w-full">
            {statusPieData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={statusPieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {statusPieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={STATUS_COLORS[entry.name as keyof typeof STATUS_COLORS] || '#64748b'} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', fontSize: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.08)' }} />
                  <Legend wrapperStyle={{ fontSize: '12px' }} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-slate-400">
                No upload telemetry data available yet
              </div>
            )}
          </div>
        </div>

        {/* Threat Severity Breakdown Bar Chart */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-3">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center space-x-2">
            <TrendingUp className="w-4 h-4 text-blue-600" />
            <span>Threat Severity Classification</span>
          </h3>
          
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={severityBarData}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} allowDecimals={false} />
                <Tooltip contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', fontSize: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.08)' }} />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {severityBarData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

      </div>

      {/* Live Recent Security Events Table */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-100">
          <div>
            <h3 className="text-sm font-bold text-slate-900">
              Recent Security Events ({filteredUploads.length})
            </h3>
            <p className="text-xs text-slate-500">Click any upload to view its complete forensic trace and policy decision</p>
          </div>

          {/* Filters & Search */}
          <div className="flex flex-wrap items-center gap-2 text-xs">
            
            {/* Search */}
            <div className="relative">
              <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-400" />
              <input
                type="text"
                placeholder="Search file, hash..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-8 pr-3 py-1.5 rounded-lg border border-slate-300 bg-white text-slate-800 text-xs focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>

            {/* Severity Filter */}
            <select
              value={filterSeverity}
              onChange={(e) => setFilterSeverity(e.target.value)}
              className="px-3 py-1.5 rounded-lg border border-slate-300 bg-white text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500 text-xs font-medium"
            >
              <option value="ALL">All Severities</option>
              <option value="LOW">Low</option>
              <option value="MEDIUM">Medium</option>
              <option value="HIGH">High</option>
              <option value="CRITICAL">Critical</option>
            </select>

            {/* Status Filter */}
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="px-3 py-1.5 rounded-lg border border-slate-300 bg-white text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500 text-xs font-medium"
            >
              <option value="ALL">All Decisions</option>
              <option value="SAFE">Safe</option>
              <option value="QUARANTINED">Quarantined</option>
              <option value="BLOCKED">Blocked</option>
            </select>
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-600 bg-slate-50 uppercase text-[11px] font-semibold">
                <th className="py-3 px-3">Filename</th>
                <th className="py-3 px-3">File Type</th>
                <th className="py-3 px-3">Risk Score</th>
                <th className="py-3 px-3">Severity</th>
                <th className="py-3 px-3">Decision</th>
                <th className="py-3 px-3">Storage Zone</th>
                <th className="py-3 px-3">Time</th>
                <th className="py-3 px-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredUploads.length > 0 ? (
                filteredUploads.map((u) => (
                  <tr
                    key={u.id}
                    className="hover:bg-slate-50/80 transition-colors group cursor-pointer"
                    onClick={() => onInspect(u.id)}
                  >
                    <td className="py-3 px-3">
                      <div className="flex items-center space-x-2">
                        <FileText className="w-4 h-4 text-slate-400 flex-shrink-0" />
                        <div>
                          <span className="font-semibold text-slate-800 group-hover:text-blue-600 transition-colors">
                            {u.original_filename}
                          </span>
                          <span className="block text-[10px] text-slate-400 font-mono truncate max-w-[200px]">
                            SHA: {u.sha256.substring(0, 16)}...
                          </span>
                        </div>
                      </div>
                    </td>

                    <td className="py-3 px-3 text-slate-600 font-mono text-[11px]">
                      {u.detected_mime}
                    </td>

                    <td className="py-3 px-3">
                      <RiskMeter score={u.risk_score} severity={u.severity} size="sm" />
                    </td>

                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${
                        u.severity === 'LOW' ? 'bg-emerald-50 text-emerald-700' :
                        u.severity === 'MEDIUM' ? 'bg-amber-50 text-amber-700' :
                        u.severity === 'HIGH' ? 'bg-orange-50 text-orange-700' :
                        'bg-rose-50 text-rose-700'
                      }`}>
                        {u.severity}
                      </span>
                    </td>

                    <td className="py-3 px-3">
                      <StatusBadge status={u.status} size="sm" />
                    </td>

                    <td className="py-3 px-3">
                      <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold uppercase ${
                        u.storage_zone === 'trusted' 
                          ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' 
                          : 'bg-amber-50 text-amber-700 border border-amber-200'
                      }`}>
                        {u.storage_zone}
                      </span>
                    </td>

                    <td className="py-3 px-3 text-slate-500 font-mono text-[11px]">
                      {u.total_duration_ms} ms
                    </td>

                    <td className="py-3 px-3 text-right">
                      <button
                        onClick={(e) => { e.stopPropagation(); onInspect(u.id); }}
                        className="px-2.5 py-1 rounded-lg bg-blue-50 border border-blue-200 text-blue-700 hover:bg-blue-100 transition-colors text-xs font-semibold inline-flex items-center space-x-1 cursor-pointer"
                      >
                        <Eye className="w-3.5 h-3.5" />
                        <span>Investigate</span>
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={8} className="py-8 text-center text-slate-400">
                    No matching upload events found. Upload a document from the Portal or use Demo Mode.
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

