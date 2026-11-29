import React from 'react';
import { Menu } from 'lucide-react';

const PAGE_TITLES = {
  dashboard: 'Dashboard',
  materials: 'My Materials & Topic Map',
  diagnosis: 'Knowledge Gap Diagnosis',
  'study-plan': 'Personalized Study Plan',
  progress: 'Learning Progress',
  explain: 'Explain This Topic',
  support: 'Support & Guide',
};

export default function Header({ activePage, user, onToggleSidebar }) {
  const initials = (user?.name || 'A')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  return (
    <header className="topbar">
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <button
          className="icon-btn mobile-menu-btn"
          onClick={onToggleSidebar}
          aria-label="Toggle navigation menu"
        >
          <Menu size={19} />
        </button>
        <h1 className="topbar-title">{PAGE_TITLES[activePage] || 'Dashboard'}</h1>
      </div>

      <div className="topbar-right">
        <div className="user-pill" title={`${user?.name || 'Learner'} — ${user?.program || 'Student'}`}>
          <div className="user-avatar">{initials}</div>
          <div className="user-meta">
            <span className="user-name">{user?.name || 'Learner'}</span>
            <span className="user-role">{user?.program || 'Student'}</span>
          </div>
        </div>
      </div>
    </header>
  );
}
