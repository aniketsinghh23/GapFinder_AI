import React, { useEffect, useState } from 'react';
import { CheckCircle2, AlertCircle, AlertTriangle, ArrowRight } from 'lucide-react';
import { apiGet } from '../api';

export default function Diagnosis({ onStartQuiz }) {
  const [report, setReport] = useState(null);

  useEffect(() => {
    apiGet('/diagnosis/report').then(setReport);
  }, []);

  if (!report) return <div className="card">Loading diagnostic report...</div>;

  const { summary, topics } = report;

  return (
    <div>
      <div className="grid-3" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="stat-label">Overall Topic Accuracy</div>
          <div className="stat-value-row">
            <span className="stat-value">{summary.overall_accuracy}%</span>
          </div>
          <span className="trend-pill">Across {summary.total_topics} mapped topics</span>
        </div>
        <div className="card">
          <div className="stat-label">Weak Gaps Requiring Focus</div>
          <div className="stat-value-row">
            <span className="stat-value" style={{ color: 'var(--weak-text)' }}>{summary.weak_count}</span>
            <span className="stat-unit">topics</span>
          </div>
          <span className="badge weak">Below 50% threshold</span>
        </div>
        <div className="card">
          <div className="stat-label">Strong Mastery Topics</div>
          <div className="stat-value-row">
            <span className="stat-value" style={{ color: 'var(--strong-text)' }}>{summary.strong_count}</span>
            <span className="stat-unit">topics</span>
          </div>
          <span className="badge strong">75%+ threshold</span>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Complete Knowledge Gap Report</h3>
            <p className="perf-subtitle">
              Topic-by-topic diagnosis with validated strengths, detected gaps, and targeted retests.
            </p>
          </div>
        </div>

        <div className="perf-list">
          {topics.map((topic, idx) => {
            const statusKey = topic.status.toLowerCase();
            const isWeak = statusKey === 'weak';
            return (
              <div className="perf-topic-card" key={topic.id}>
                <div className="perf-topic-head">
                  <div className="perf-topic-left">
                    <div className="num-badge">{String(idx + 1).padStart(2, '0')}</div>
                    <div>
                      <div className="perf-topic-name">{topic.name}</div>
                      <div className="perf-topic-unit">
                        {topic.subject} • {topic.unit_label}
                      </div>
                    </div>
                  </div>
                  <div className="perf-badges">
                    <span className={`badge ${statusKey}`}>{topic.status} Gap</span>
                    <span className="accuracy-pill">{topic.accuracy}% Accuracy</span>
                  </div>
                </div>

                <div className="perf-cols">
                  <div className="perf-box">
                    <div className="perf-box-title strength">
                      <CheckCircle2 size={13} />
                      <span>STRENGTHS VALIDATED</span>
                    </div>
                    <ul className="perf-bullet-list">
                      {(topic.strengths || []).map((s, i) => (
                        <li key={i}>
                          <span style={{ color: 'var(--strong-text)', fontWeight: 700 }}>✓</span>
                          <span>{s}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div className="perf-box">
                    <div className={`perf-box-title ${isWeak ? 'gap' : 'refine'}`}>
                      {isWeak ? <AlertCircle size={13} /> : <AlertTriangle size={13} />}
                      <span>{isWeak ? 'CRITICAL GAPS DETECTED' : 'GAPS TO REFINE'}</span>
                    </div>
                    <ul className="perf-bullet-list">
                      {(topic.gaps || []).map((g, i) => (
                        <li key={i}>
                          <span style={{ color: isWeak ? 'var(--weak-text)' : 'var(--medium-text)', fontWeight: 700 }}>
                            !
                          </span>
                          <span>{g}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="perf-topic-footer">
                  <span>
                    <strong>Recommended Next Step:</strong> {topic.suggested_action}
                  </span>
                  <button
                    className="btn-secondary"
                    onClick={() => onStartQuiz({ topic: topic.name, subject: topic.subject })}
                  >
                    <span>Bridge Gap</span>
                    <ArrowRight size={13} />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
