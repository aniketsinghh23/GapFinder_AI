import React, { useEffect, useState } from 'react';
import { CalendarCheck, CheckSquare, Square, RefreshCw, Clock, Zap } from 'lucide-react';
import { apiGet, apiPost } from '../api';

export default function StudyPlan({ onStartQuiz }) {
  const [tasks, setTasks] = useState([]);
  const [remaining, setRemaining] = useState(0);

  const loadPlan = async () => {
    const res = await apiGet('/study/plan');
    setTasks(res.tasks || []);
    setRemaining(res.remaining_minutes || 0);
  };

  useEffect(() => {
    loadPlan();
  }, []);

  const handleToggle = async (id) => {
    await apiPost(`/study/plan/${id}/toggle`);
    await loadPlan();
  };

  const handleRecalculate = async () => {
    const res = await apiPost('/study/plan/recalculate');
    setTasks(res.tasks || []);
  };

  return (
    <div className="card">
      <div className="card-header">
        <div>
          <div className="card-title-row">
            <CalendarCheck size={19} color="var(--green-dark)" />
            <h3 className="card-title">Adaptive Revision Plan</h3>
          </div>
          <p className="perf-subtitle">
            Prioritized automatically by knowledge gap severity and exam importance.
          </p>
        </div>

        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <span className="avg-pill">
            <Clock size={12} style={{ marginRight: 5, verticalAlign: 'middle' }} />
            {remaining} mins remaining
          </span>
          <button className="btn-secondary" onClick={handleRecalculate}>
            <RefreshCw size={13} /> Recalculate Priorities
          </button>
        </div>
      </div>

      <div className="subject-list">
        {tasks.map((task) => {
          const statusKey = task.status.toLowerCase();
          return (
            <div
              key={task.id}
              className="subject-item"
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 14,
                opacity: task.completed ? 0.68 : 1,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: 12 }}>
                <button
                  onClick={() => handleToggle(task.id)}
                  style={{ marginTop: 2, color: 'var(--green-dark)' }}
                  aria-label="Toggle task completion"
                >
                  {task.completed ? <CheckSquare size={20} /> : <Square size={20} />}
                </button>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                    <span className="num-badge" style={{ width: 24, height: 24, fontSize: 11 }}>
                      P{task.priority}
                    </span>
                    <span
                      style={{
                        fontWeight: 700,
                        fontSize: 14.5,
                        textDecoration: task.completed ? 'line-through' : 'none',
                      }}
                    >
                      {task.title}
                    </span>
                    <span className={`badge ${statusKey}`}>{task.status}</span>
                  </div>
                  <p style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>
                    {task.description}
                  </p>
                </div>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexShrink: 0 }}>
                <span className="avg-pill">{task.duration_minutes} min</span>
                <button
                  className="btn-secondary"
                  onClick={() =>
                    onStartQuiz({
                      topic: task.title.split(' (')[0],
                      subject: 'DBMS',
                    })
                  }
                >
                  <Zap size={13} /> Retest
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
