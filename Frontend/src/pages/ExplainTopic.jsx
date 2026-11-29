import React, { useState, useEffect } from 'react';
import { Sparkles, Send, BookOpen } from 'lucide-react';
import { streamExplain, apiGet } from '../api';

export default function ExplainTopic() {
  const [query, setQuery] = useState('');
  const [subject, setSubject] = useState('');
  const [availableSubjects, setAvailableSubjects] = useState([]);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        'Ask about any concept from your uploaded syllabus or notes. I will retrieve the exact source chunks first and explain with citations.',
    },
  ]);
  const [streaming, setStreaming] = useState(false);

  useEffect(() => {
    apiGet('/materials').then((res) => {
      const subs = Array.from(new Set((res.materials || []).map((m) => m.subject).filter(Boolean)));
      setAvailableSubjects(subs);
    }).catch(() => {});
  }, []);

  const askTopic = async (topicText, subj = subject) => {
    const clean = topicText.trim();
    if (!clean || streaming) return;

    setMessages((prev) => [
      ...prev,
      { role: 'user', content: clean },
      { role: 'assistant', content: '' },
    ]);
    setQuery('');
    setStreaming(true);

    try {
      await streamExplain(clean, subj, (partialText) => {
        setMessages((prev) => {
          const updated = [...prev];
          updated[updated.length - 1] = { role: 'assistant', content: partialText };
          return updated;
        });
      });
    } catch (err) {
      setMessages((prev) => {
        const updated = [...prev];
        updated[updated.length - 1] = {
          role: 'assistant',
          content: 'Unable to reach the RAG explanation stream right now.',
        };
        return updated;
      });
    } finally {
      setStreaming(false);
    }
  };

  return (
    <div className="card" style={{ maxWidth: 920 }}>
      <div className="card-header">
        <div>
          <div className="card-title-row">
            <Sparkles size={19} color="var(--green-dark)" />
            <h3 className="card-title">Explain This Topic (RAG Tutor)</h3>
          </div>
          <p className="perf-subtitle">
            Retrieval-first explanations grounded strictly in your uploaded materials &amp; Groq LLM.
          </p>
        </div>
        <span className="badge strong">Streaming AI</span>
      </div>

      {availableSubjects.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 16 }}>
          {availableSubjects.map((s) => (
            <button
              key={s}
              className="btn-secondary"
              onClick={() => askTopic(`Explain key concepts in ${s}`, s)}
            >
              <BookOpen size={12} /> {s}
            </button>
          ))}
        </div>
      )}

      <div
        style={{
          background: 'var(--bg-subtle)',
          border: '1px solid var(--border-light)',
          borderRadius: 14,
          padding: 16,
          minHeight: 300,
          maxHeight: 430,
          overflowY: 'auto',
          display: 'flex',
          flexDirection: 'column',
          gap: 12,
          marginBottom: 14,
        }}
      >
        {messages.map((m, idx) => (
          <div
            key={idx}
            style={{
              alignSelf: m.role === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '84%',
              padding: '11px 14px',
              borderRadius: 12,
              background: m.role === 'user' ? 'var(--green-dark)' : '#ffffff',
              color: m.role === 'user' ? '#ffffff' : 'var(--text-primary)',
              border: m.role === 'user' ? 'none' : '1px solid var(--border-light)',
              fontSize: 13.5,
              whiteSpace: 'pre-wrap',
            }}
          >
            {m.content || (streaming ? 'Retrieving source chunks...' : '')}
          </div>
        ))}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          askTopic(query, subject);
        }}
        style={{ display: 'flex', gap: 10 }}
      >
        <select
          className="input-field"
          style={{ width: 170 }}
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
        >
          <option value="">All Subjects</option>
          {availableSubjects.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <input
          className="input-field"
          style={{ flex: 1 }}
          placeholder="Ask about any concept from your notes..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button className="btn-primary" type="submit" disabled={streaming}>
          <Send size={15} />
          <span>{streaming ? 'Streaming...' : 'Explain'}</span>
        </button>
      </form>
    </div>
  );
}
