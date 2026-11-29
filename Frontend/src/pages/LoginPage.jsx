import React, { useState, useEffect } from 'react';
import { ArrowLeft, ArrowRight, Eye, EyeOff } from 'lucide-react';
import { apiPost } from '../api';

function GoogleIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
      <path
        fill="#4285F4"
        d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
      />
      <path
        fill="#34A853"
        d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
      />
      <path
        fill="#FBBC05"
        d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"
      />
      <path
        fill="#EA4335"
        d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"
      />
    </svg>
  );
}

export default function LoginPage({ onBackHome, onAuthenticated }) {
  const [mode, setMode] = useState(null);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [program, setProgram] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const err = params.get('auth_error');
    if (err) {
      setError(decodeURIComponent(err.replace(/\+/g, ' ')));
    }
  }, []);

  const handleGoogleAuth = () => {
    // Initiate Google OAuth 2.0 flow via backend redirect
    window.location.href = '/api/auth/google';
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res =
        mode === 'login'
          ? await apiPost('/auth/login', { email, password })
          : await apiPost('/auth/register', { name, email, password, program });
      onAuthenticated(res.user);
    } catch (err) {
      setError(
        mode === 'login'
          ? 'Could not sign in. Check your email and password.'
          : 'Could not create your account. Check your details or try another email.',
      );
    } finally {
      setLoading(false);
    }
  };

  const chooseMode = (nextMode) => {
    setMode(nextMode);
    setError('');
  };

  return (
    <div className="auth-page">
      <button className="auth-back-home" onClick={onBackHome}>
        <ArrowLeft size={16} />
        Back to home
      </button>

      <main className="auth-main">
        <div className="auth-brand">GapFinder AI</div>
        <section className="auth-glass-card">
          {!mode ? (
            <>
              <span className="auth-eyebrow">A clearer way to study</span>
              <h1>Welcome to GapFinder</h1>
              <p className="auth-description">Choose how you’d like to continue.</p>
              <div className="auth-choice-list">
                <button className="auth-choice-button primary" onClick={() => chooseMode('login')}>
                  <span>
                    <strong>Sign in with Email</strong>
                    <small>Continue to your study space</small>
                  </span>
                  <ArrowRight size={18} />
                </button>
                <button className="auth-choice-button" onClick={() => chooseMode('register')}>
                  <span>
                    <strong>Create account with Email</strong>
                    <small>Start finding your knowledge gaps</small>
                  </span>
                  <ArrowRight size={18} />
                </button>
              </div>

              <div className="auth-divider">or continue with</div>

              <button type="button" className="btn-google" onClick={handleGoogleAuth}>
                <GoogleIcon />
                <span>Continue with Google</span>
              </button>
            </>
          ) : (
            <>
              <button className="auth-back-choice" onClick={() => chooseMode(null)}>
                <ArrowLeft size={14} />
                Choose another option
              </button>
              <h1>{mode === 'login' ? 'Sign in' : 'Create your account'}</h1>
              <p className="auth-description">
                {mode === 'login' ? 'Welcome back to GapFinder AI.' : 'Get started with your study materials.'}
              </p>

              <button type="button" className="btn-google" onClick={handleGoogleAuth} style={{ marginBottom: 14 }}>
                <GoogleIcon />
                <span>{mode === 'login' ? 'Sign in with Google' : 'Sign up with Google'}</span>
              </button>

              <div className="auth-divider">or with email</div>

              <form className="auth-form" onSubmit={handleSubmit}>
                {mode === 'register' && (
                  <>
                    <div className="form-group">
                      <label className="form-label" htmlFor="auth-name">Full Name</label>
                      <input
                        id="auth-name"
                        className="input-field"
                        autoComplete="name"
                        placeholder="e.g. Alex Johnson"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        required
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label" htmlFor="auth-program">Academic Program / Major</label>
                      <input
                        id="auth-program"
                        className="input-field"
                        placeholder="e.g. Mechanical Engineering, Biology, Finance"
                        value={program}
                        onChange={(e) => setProgram(e.target.value)}
                        required
                      />
                    </div>
                  </>
                )}
                <div className="form-group">
                  <label className="form-label" htmlFor="auth-email">Email</label>
                  <input
                    id="auth-email"
                    className="input-field"
                    type="email"
                    autoComplete="email"
                    placeholder="Enter your email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label" htmlFor="auth-password">Password</label>
                  <div className="password-input-wrapper">
                    <input
                      id="auth-password"
                      className="input-field"
                      type={showPassword ? 'text' : 'password'}
                      autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                      placeholder="Enter your password"
                      minLength={mode === 'register' ? 8 : undefined}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                    />
                    <button
                      type="button"
                      className="password-toggle-btn"
                      onClick={() => setShowPassword((prev) => !prev)}
                      aria-label={showPassword ? 'Hide password' : 'Show password'}
                      title={showPassword ? 'Hide password' : 'Show password'}
                    >
                      {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                </div>

                {error && <p className="auth-error" role="alert">{error}</p>}

                <button className="btn-primary auth-submit" type="submit" disabled={loading}>
                  {loading ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'}
                  {!loading && <ArrowRight size={16} />}
                </button>
              </form>

              <p className="auth-mode-switch">
                {mode === 'login' ? 'New to GapFinder?' : 'Already have an account?'}
                {' '}
                <button onClick={() => chooseMode(mode === 'login' ? 'register' : 'login')}>
                  {mode === 'login' ? 'Create account' : 'Sign in'}
                </button>
              </p>
            </>
          )}
        </section>
      </main>

      <footer className="auth-footer">
        GapFinder AI turns your study materials into focused quizzes, knowledge-gap insights, and revision plans.
      </footer>
    </div>
  );
}
