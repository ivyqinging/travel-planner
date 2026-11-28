import { Link, useLocation } from 'react-router-dom';
import { MapPin, Menu, X } from 'lucide-react';
import { useState } from 'react';

const navLinks = [
  { to: '/quiz', label: '偏好测试' },
  { to: '/plan/new', label: '创建规划' },
  { to: '/history', label: '历史记录' },
];

export default function Header() {
  const location = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className="bg-white border-b border-border-light sticky top-0 z-40">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-2 text-ink-900 hover:text-warm-500 transition-colors">
          <MapPin className="w-6 h-6 text-warm-400" />
          <span className="text-lg font-semibold">旅行规划智能体</span>
        </Link>

        {/* Desktop nav */}
        <nav className="hidden md:flex items-center gap-1">
          {navLinks.map((link) => (
            <Link
              key={link.to}
              to={link.to}
              className={`px-4 py-2 rounded-button text-sm font-medium transition-colors
                ${location.pathname === link.to
                  ? 'bg-cream-100 text-ink-900'
                  : 'text-ink-500 hover:text-ink-900 hover:bg-cream-50'
                }`}
            >
              {link.label}
            </Link>
          ))}
        </nav>

        {/* Mobile menu button */}
        <button
          className="md:hidden p-2 rounded-button hover:bg-cream-100"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          {menuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {/* Mobile nav */}
      {menuOpen && (
        <nav className="md:hidden bg-white border-t border-border-light px-6 py-4 space-y-1">
          {navLinks.map((link) => (
            <Link
              key={link.to}
              to={link.to}
              onClick={() => setMenuOpen(false)}
              className={`block px-4 py-3 rounded-button text-sm font-medium
                ${location.pathname === link.to
                  ? 'bg-cream-100 text-ink-900'
                  : 'text-ink-500 hover:text-ink-900'
                }`}
            >
              {link.label}
            </Link>
          ))}
        </nav>
      )}
    </header>
  );
}
