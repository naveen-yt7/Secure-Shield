import React from 'react';
import { ShieldCheck, AlertTriangle, ShieldX, Ban, CheckCircle, Clock } from 'lucide-react';

interface StatusBadgeProps {
  status: string;
  size?: 'sm' | 'md' | 'lg';
  showIcon?: boolean;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, size = 'md', showIcon = true }) => {
  const norm = (status || 'UNKNOWN').toUpperCase();

  const getStyle = () => {
    switch (norm) {
      case 'SAFE':
      case 'ALLOW':
      case 'CLEAN':
        return {
          bg: 'bg-emerald-50 text-emerald-700 border-emerald-200',
          icon: ShieldCheck,
          label: 'SAFE'
        };
      case 'QUARANTINED':
      case 'QUARANTINE':
      case 'WARNING':
        return {
          bg: 'bg-amber-50 text-amber-800 border-amber-200',
          icon: AlertTriangle,
          label: 'QUARANTINED'
        };
      case 'BLOCKED':
      case 'BLOCK':
      case 'INFECTED':
        return {
          bg: 'bg-rose-50 text-rose-700 border-rose-200',
          icon: ShieldX,
          label: 'BLOCKED'
        };
      case 'REJECTED':
      case 'REJECT':
        return {
          bg: 'bg-red-50 text-red-700 border-red-200',
          icon: Ban,
          label: 'REJECTED'
        };
      default:
        return {
          bg: 'bg-slate-100 text-slate-700 border-slate-200',
          icon: Clock,
          label: norm
        };
    }
  };

  const style = getStyle();
  const Icon = style.icon;

  const sizeClasses = {
    sm: 'px-2 py-0.5 text-[11px]',
    md: 'px-2.5 py-1 text-xs font-semibold',
    lg: 'px-3.5 py-1.5 text-sm font-semibold'
  };

  return (
    <span className={`inline-flex items-center space-x-1.5 rounded-full border font-sans ${style.bg} ${sizeClasses[size]}`}>
      {showIcon && <Icon className={size === 'lg' ? 'w-4 h-4' : 'w-3.5 h-3.5'} />}
      <span>{style.label}</span>
    </span>
  );
};

