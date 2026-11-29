import React, { useState } from 'react';
import { HelpCircle, Mail, Send, CheckCircle2, AlertCircle, MessageSquare } from 'lucide-react';
import { apiPost } from '../api';

export function Support() {
  const [category, setCategory] = useState('Bug / Issue');
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    setSuccessMsg('');

    if (message.trim().length < 10) {
      setErrorMsg('Please enter a description of at least 10 characters.');
      return;
    }

    setSubmitting(true);
    try {
      const res = await apiPost('/feedback', {
        category,
        subject: subject.trim() || `${category} Report`,
        message: message.trim(),
      });
      setSuccessMsg(res.note || 'Thank you! Your feedback has been received and routed to the development team.');
      setSubject('');
      setMessage('');
    } catch (err) {
      setErrorMsg('Could not submit your feedback right now. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ maxWidth: 720, margin: '0 auto' }}>
      {/* Feedback Form */}
      <div className="card">
        <div className="card-header">
          <div className="card-title-row">
            <MessageSquare size={19} color="var(--green-dark)" />
            <h3 className="card-title">Send Feedback or Report an Issue</h3>
          </div>
          <span className="badge strong">Direct Support</span>
        </div>

        <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 16 }}>
          Encountered a bug, confusing quiz question, or have a feature suggestion? Let us know and it will be sent directly to our team's Gmail inbox.
        </p>

        <form onSubmit={handleSubmit}>
          <div className="grid-2" style={{ gap: 12 }}>
            <div className="form-group">
              <label className="form-label">Category</label>
              <select
                className="input-field"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              >
                <option value="Bug / Issue">Bug / Technical Issue</option>
                <option value="Incorrect Quiz Question">Incorrect Quiz Question</option>
                <option value="Feature Request">Feature Request</option>
                <option value="General Feedback">General Feedback</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Subject</label>
              <input
                className="input-field"
                placeholder="e.g. Question generation error on PDF"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Detailed Description</label>
            <textarea
              className="input-field"
              rows={6}
              placeholder="Describe the issue, what you were doing, or what you'd like improved..."
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              required
            />
          </div>

          {errorMsg && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--weak-text)', fontSize: 13, marginBottom: 12 }}>
              <AlertCircle size={15} />
              <span>{errorMsg}</span>
            </div>
          )}

          {successMsg && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--strong-text)', fontSize: 13, marginBottom: 12, background: 'var(--strong-bg)', padding: '10px 12px', borderRadius: 8 }}>
              <CheckCircle2 size={16} />
              <span>{successMsg}</span>
            </div>
          )}

          <button
            className="btn-primary"
            type="submit"
            disabled={submitting}
            style={{ width: '100%', justifyContent: 'center' }}
          >
            <Send size={15} />
            <span>{submitting ? 'Sending to Admin Gmail...' : 'Submit Feedback'}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
