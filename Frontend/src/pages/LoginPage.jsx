import React, { useState } from 'react';
import { ArrowLeft, ArrowRight } from 'lucide-react';
import { apiPost } from '../api';

export default function LoginPage({ onBackHome, onAuthenticated }) {
  const [mode, setMode] = useState(null);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [program, setProgram] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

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
                    <strong>Sign in</strong>
                    <small>Continue to your study space</small>
                  </span>
                  <ArrowRight size={18} />
                </button>
                <button className="auth-choice-button" onClick={() => chooseMode('register')}>
                  <span>
                    <strong>Create an account</strong>
                    <small>Start finding your knowledge gaps</small>
                  </span>
                  <ArrowRight size={18} />
                </button>
              </div>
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
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label" htmlFor="auth-password">Password</label>
                  <input
                    id="auth-password"
                    className="input-field"
                    type="password"
                    autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                    minLength={mode === 'register' ? 8 : undefined}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                  />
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
