import React, { useEffect, useState } from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  BarChart,
  Bar,
  Cell,
} from 'recharts';
import { apiGet } from '../api';

const DIST_COLORS = {
  Weak: 'var(--weak-text)',
  Medium: 'var(--medium-text)',
  Strong: 'var(--strong-text)',
};

export default function Progress() {
  const [progress, setProgress] = useState(null);

  useEffect(() => {
    apiGet('/study/progress').then(setProgress);
  }, []);

  if (!progress) return <div className="card">Loading learning progress...</div>;

  const chartData = (progress.attempts || []).map((a, idx) => ({
    label: `#${idx + 1} ${a.topic_name.slice(0, 14)}`,
    score: a.score_percent,
  }));

  return (
    <div>
      <div className="grid-2" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Assessment Score Trajectory</h3>
            <span className="badge strong">Adaptive Retesting</span>
          </div>
          <div style={{ width: '100%', height: 240 }}>
            <ResponsiveContainer>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-light)" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v) => [`${v}%`, 'Accuracy']} />
                <Line
                  type="monotone"
                  dataKey="score"
                  stroke="var(--green-dark)"
                  strokeWidth={3}
                  dot={{ r: 5, fill: 'var(--green-dark)' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Knowledge Level Distribution</h3>
          </div>
          <div style={{ width: '100%', height: 240 }}>
            <ResponsiveContainer>
              <BarChart data={progress.distribution || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-light)" />
                <XAxis dataKey="name" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="value" radius={[8, 8, 0, 0]} barSize={46}>
                  {(progress.distribution || []).map((entry) => (
                    <Cell key={entry.name} fill={DIST_COLORS[entry.name] || 'var(--green-dark)'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Quiz Attempt History</h3>
        </div>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13.5 }}>
            <thead>
              <tr style={{ textAlign: 'left', borderBottom: '1px solid var(--border-light)', color: 'var(--text-secondary)' }}>
                <th style={{ padding: '10px 8px' }}>Subject</th>
                <th style={{ padding: '10px 8px' }}>Topic</th>
                <th style={{ padding: '10px 8px' }}>Score</th>
                <th style={{ padding: '10px 8px' }}>Correct</th>
              </tr>
            </thead>
            <tbody>
              {(progress.attempts || []).map((a) => (
                <tr key={a.id} style={{ borderBottom: '1px solid var(--border-light)' }}>
                  <td style={{ padding: '12px 8px', fontWeight: 600 }}>{a.subject}</td>
                  <td style={{ padding: '12px 8px' }}>{a.topic_name}</td>
                  <td style={{ padding: '12px 8px' }}>
                    <span
                      className={`badge ${
                        a.score_percent < 50 ? 'weak' : a.score_percent < 75 ? 'medium' : 'strong'
                      }`}
                    >
                      {a.score_percent}%
                    </span>
                  </td>
                  <td style={{ padding: '12px 8px' }}>
                    {a.correct_count} / {a.total_count}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
