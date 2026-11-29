import React, { useState } from 'react';
import { X, Eye, EyeOff } from 'lucide-react';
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

export default function AuthModal({ onClose, onAuthenticated }) {
  const [mode, setMode] = useState('login'); // 'login' | 'register'
  const [name, setName] = useState('');
  const [program, setProgram] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const res =
        mode === 'login'
          ? await apiPost('/auth/login', { email, password })
          : await apiPost('/auth/register', { name, email, password, program });
      onAuthenticated(res.user);
      onClose();
    } catch (err) {
      setError('Authentication failed. Check your credentials or try guest access.');
    }
  };

  const handleDemo = async () => {
    const res = await apiPost('/auth/demo');
    onAuthenticated(res.user);
    onClose();
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card" style={{ maxWidth: 440 }} onClick={(e) => e.stopPropagation()}>
        <div className="card-header">
          <div className="card-title-row">
            <h3 className="card-title">{mode === 'login' ? 'Student Sign In' : 'Create Account'}</h3>
          </div>
          <button className="icon-btn" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <button
          type="button"
          className="btn-google"
          onClick={() => {
            window.location.href = '/api/auth/google';
          }}
          style={{ marginBottom: 14 }}
        >
          <GoogleIcon />
          <span>{mode === 'login' ? 'Sign in with Google' : 'Sign up with Google'}</span>
        </button>

        <div className="auth-divider">or with email</div>

        <form onSubmit={handleSubmit}>
          {mode === 'register' && (
            <>
              <div className="form-group">
                <label className="form-label">Full Name</label>
                <input
                  className="input-field"
                  placeholder="e.g. Alex Johnson"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label className="form-label">Academic Program / Major</label>
                <input
                  className="input-field"
                  placeholder="e.g. Mechanical Engineering, Biology"
                  value={program}
                  onChange={(e) => setProgram(e.target.value)}
                  required
                />
              </div>
            </>
          )}
          <div className="form-group">
            <label className="form-label">Email</label>
            <input
              className="input-field"
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Password</label>
            <div className="password-input-wrapper">
              <input
                className="input-field"
                type={showPassword ? 'text' : 'password'}
                placeholder="Enter your password"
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

          {error && <p style={{ color: 'var(--weak-text)', fontSize: 12.5, marginBottom: 10 }}>{error}</p>}

          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <button className="btn-primary" type="submit" style={{ justifyContent: 'center' }}>
              {mode === 'login' ? 'Sign In' : 'Create Student Account'}
            </button>
            <button type="button" className="btn-secondary" onClick={handleDemo} style={{ justifyContent: 'center' }}>
              Explore as Guest
            </button>
          </div>
        </form>

        <div style={{ marginTop: 14, textAlign: 'center', fontSize: 12.5, color: 'var(--text-secondary)' }}>
          {mode === 'login' ? (
            <button className="link-btn" onClick={() => setMode('register')}>
              Need an account? Register
            </button>
          ) : (
            <button className="link-btn" onClick={() => setMode('login')}>
              Already have an account? Sign In
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
