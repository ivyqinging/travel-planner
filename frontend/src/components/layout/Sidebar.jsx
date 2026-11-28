import { Link, useLocation } from 'react-router-dom';
import { Home, ClipboardList, MapPin, Calendar, History, Settings } from 'lucide-react';

const navItems = [
  { to: '/', icon: Home, label: '首页' },
  { to: '/quiz', icon: ClipboardList, label: '偏好测试' },
  { to: '/plan/new', icon: MapPin, label: '创建规划' },
  { to: '/history', icon: History, label: '历史记录' },
];

/**
 * Optional sidebar navigation — available if mobile/desktop layout needs it.
 * Currently the Header handles navigation; this component is available for
 * future two-column layouts.
 */
export default function Sidebar({ className = '' }) {
  const location = useLocation();

  return (
    <aside className={`bg-white border-r border-border-light w-64 min-h-screen p-4 space-y-1 ${className}`}>
      <div className="px-3 py-4 mb-4">
        <h1 className="text-lg font-semibold text-warm-500">🗺️ 旅行规划</h1>
        <p className="text-xs text-ink-400 mt-1">AI-Powered Travel Planner</p>
      </div>

      {navItems.map(({ to, icon: Icon, label }) => {
        const active = location.pathname === to;
        return (
          <Link
            key={to}
            to={to}
            className={`flex items-center gap-3 px-3 py-2.5 rounded-button text-sm font-medium transition-colors
              ${active
                ? 'bg-cream-100 text-warm-500'
                : 'text-ink-500 hover:text-ink-900 hover:bg-cream-50'
              }`}
          >
            <Icon className="w-5 h-5" />
            {label}
          </Link>
        );
      })}

      <div className="pt-8 mt-8 border-t border-border-light px-3">
        <p className="text-xs text-ink-400">
          行程建议仅供参考
          <br />
          出行前请核实具体信息
        </p>
      </div>
    </aside>
  );
}
