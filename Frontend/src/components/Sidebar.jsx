import React from 'react';
import {
  LayoutDashboard,
  BookOpen,
  Compass,
  CalendarCheck,
  TrendingUp,
  Sparkles,
  HelpCircle,
  LogOut,
  X,
} from 'lucide-react';
import BrandLogo from './BrandLogo';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'materials', label: 'My Materials', icon: BookOpen },
  { id: 'diagnosis', label: 'Diagnosis', icon: Compass },
  { id: 'study-plan', label: 'Study Plan', icon: CalendarCheck },
  { id: 'progress', label: 'Progress', icon: TrendingUp },
  { id: 'explain', label: 'Explain Topic', icon: Sparkles },
  { id: 'support', label: 'Support', icon: HelpCircle },
];

export default function Sidebar({ activePage, onNavigate, onLogout, isOpen, onClose }) {
  const handleNavClick = (id) => {
    onNavigate(id);
    if (onClose) onClose();
  };

  return (
    <>
      {isOpen && (
        <div
          className="sidebar-backdrop"
          onClick={onClose}
          aria-hidden="true"
        />
      )}
      <aside className={`sidebar ${isOpen ? 'open' : ''}`}>
        <div>
          <div className="brand" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <BrandLogo size={60} />
              <span className="brand-name">GapFinder AI</span>
            </div>
            <button className="icon-btn mobile-close-btn" onClick={onClose} aria-label="Close menu">
              <X size={17} />
            </button>
          </div>

          <nav className="nav-list">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const isActive = activePage === item.id;
              return (
                <button
                  key={item.id}
                  className={`nav-item ${isActive ? 'active' : ''}`}
                  onClick={() => handleNavClick(item.id)}
                >
                  <Icon size={17} strokeWidth={isActive ? 2.2 : 1.8} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        <div>
          <div className="sidebar-footer-card">
            <div className="sidebar-footer-title">
              <span>CURATED INDEX</span>
            </div>
            <p className="sidebar-footer-desc">
              Daily analytical scans completed for active academic term.
            </p>
          </div>
          {onLogout && (
            <button
              className="nav-item"
              onClick={onLogout}
              style={{ marginTop: 8, color: 'var(--weak-text)' }}
            >
              <LogOut size={16} />
              <span>Sign Out</span>
            </button>
          )}
        </div>
      </aside>
    </>
  );
}
