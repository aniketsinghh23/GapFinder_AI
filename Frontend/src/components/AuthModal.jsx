import React, { useState } from 'react';
import { X } from 'lucide-react';
import { apiPost } from '../api';

export default function AuthModal({ onClose, onAuthenticated }) {
  const [mode, setMode] = useState('login'); // 'login' | 'register'
  const [name, setName] = useState('');
  const [program, setProgram] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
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
            <input className="input-field" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </div>
          <div className="form-group">
            <label className="form-label">Password</label>
            <input className="input-field" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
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
