import React, { useEffect, useState } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import QuizModal from './components/QuizModal';
import AuthModal from './components/AuthModal';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import Dashboard from './pages/Dashboard';
import Materials from './pages/Materials';
import Diagnosis from './pages/Diagnosis';
import StudyPlan from './pages/StudyPlan';
import Progress from './pages/Progress';
import ExplainTopic from './pages/ExplainTopic';
import { Support } from './pages/SettingsSupport';
import { apiGet, apiPost } from './api';

export default function App() {
  const [view, setView] = useState('home');
  const [checkingSession, setCheckingSession] = useState(true);
  const [activePage, setActivePage] = useState('dashboard');
  const [dashboardData, setDashboardData] = useState(null);
  const [quizTarget, setQuizTarget] = useState(null);
  const [showAuth, setShowAuth] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);

  const loadDashboard = async () => {
    try {
      const data = await apiGet('/diagnosis/dashboard');
      setDashboardData(data);
      if (data?.user) setCurrentUser(data.user);
    } catch (err) {
      console.error('Failed to load dashboard:', err);
    }
  };

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get('auth_success') === 'google') {
      window.history.replaceState({}, document.title, window.location.pathname);
    }
    apiGet('/auth/me')
      .then((res) => {
        if (res?.user) setCurrentUser(res.user);
        setView('app');
      })
      .catch(() => setView('home'))
      .finally(() => setCheckingSession(false));
  }, []);

  useEffect(() => {
    if (view === 'app') loadDashboard();
  }, [view]);

  const handleLogout = async () => {
    try {
      await apiPost('/auth/logout');
    } catch {
      // Clear the UI even if the logout request is unavailable.
    }
    setDashboardData(null);
    setCurrentUser(null);
    setView('home');
  };

  if (checkingSession) return null;

  if (view === 'home') {
    return (
      <HomePage
        onGoLogin={() => setView('login')}
      />
    );
  }

  if (view === 'login') {
    return (
      <LoginPage
        onBackHome={() => setView('home')}
        onAuthenticated={() => {
          setView('app');
          setActivePage('dashboard');
        }}
      />
    );
  }

  const user = currentUser || dashboardData?.user || {
    name: 'Learner',
    program: 'Student',
    active_course: '',
  };

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        onLogout={handleLogout}
        isOpen={mobileSidebarOpen}
        onClose={() => setMobileSidebarOpen(false)}
      />

      <div className="main-area">
        <Header
          activePage={activePage}
          user={user}
          onToggleSidebar={() => setMobileSidebarOpen((prev) => !prev)}
        />

        <main className="page-content">
          {activePage === 'dashboard' && (
            <Dashboard
              data={dashboardData}
              onStartQuiz={(target) => setQuizTarget(target)}
              onNavigate={setActivePage}
            />
          )}
          {activePage === 'materials' && (
            <Materials onStartQuiz={(target) => setQuizTarget(target)} />
          )}
          {activePage === 'diagnosis' && (
            <Diagnosis onStartQuiz={(target) => setQuizTarget(target)} />
          )}
          {activePage === 'study-plan' && (
            <StudyPlan onStartQuiz={(target) => setQuizTarget(target)} />
          )}
          {activePage === 'progress' && <Progress />}
          {activePage === 'explain' && <ExplainTopic />}
          {activePage === 'support' && <Support />}
        </main>
      </div>

      {quizTarget && (
        <QuizModal
          target={quizTarget}
          onClose={() => setQuizTarget(null)}
          onCompleted={() => loadDashboard()}
        />
      )}

      {showAuth && (
        <AuthModal
          onClose={() => setShowAuth(false)}
          onAuthenticated={() => loadDashboard()}
        />
      )}
    </div>
  );
}
