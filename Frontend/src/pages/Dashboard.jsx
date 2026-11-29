import React from 'react';
import {
  Zap,
  Clock,
  Flame,
  TrendingUp,
  CheckCircle2,
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  Lightbulb,
  Download,
  BookOpen,
  PlusCircle,
  Sparkles,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  Cell,
  Tooltip,
  LabelList,
} from 'recharts';

export default function Dashboard({ data, onStartQuiz, onNavigate }) {
  if (!data) {
    return (
      <div className="dashboard-loading-state">
        <div className="loading-spinner" />
        <p>Loading your study dashboard...</p>
      </div>
    );
  }

  const user = data?.user || {};
  const knowledgeLevels = data?.knowledge_levels || [];
  const performanceTopics = (data?.performance_topics || []).slice(0, 3);
  const activity = data?.study_activity || {
    weekly_delta_percent: 0,
    avg_daily_hours: 0,
    peak_day: '—',
    peak_hours: 0,
    daily: [],
    has_activity: false,
  };
  const lastScan = data?.last_scan;
  const hasMaterials = data?.has_materials || false;
  const hasScans = data?.has_scans || false;

  const handleDownloadLog = () => {
    const rows = ['Day,Hours', ...(activity.daily || []).map((d) => `${d.day},${d.hours}`)];
    const blob = new Blob([rows.join('\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `gapfinder_study_activity_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const isBrandNewUser = !hasMaterials && knowledgeLevels.length === 0;

  return (
    <div>
      {/* Top Row: Hero + 2 Stat Cards */}
      <div className="top-grid">
        <div className="card hero-card">
          <div>
            <div className="status-pill">
              <span className="status-dot" />
              <span>
                {hasScans
                  ? 'DIAGNOSTIC STATUS: ACTIVE'
                  : hasMaterials
                  ? 'READY FOR FIRST DIAGNOSTIC REVIEW'
                  : 'GETTING STARTED'}
              </span>
            </div>
            <h2 className="hero-title">Hello, {user.name || 'Learner'}!</h2>
            <p className="hero-subtitle">
              {hasScans
                ? 'Review your concept gaps and reinforce weak areas through quick targeted diagnostics.'
                : hasMaterials
                ? 'Your study materials are indexed. Start your first diagnostic review to reveal your learning gaps.'
                : 'Upload your syllabus or study notes in My Materials to automatically identify your knowledge gaps.'}
            </p>
            <div className="hero-actions">
              {performanceTopics.length > 0 ? (
                <button
                  className="btn-primary"
                  onClick={() =>
                    onStartQuiz({
                      topic: performanceTopics[0]?.name,
                      subject: performanceTopics[0]?.subject,
                    })
                  }
                >
                  <Zap size={16} />
                  <span>Start Diagnostic Review</span>
                </button>
              ) : hasMaterials ? (
                <button
                  className="btn-primary"
                  onClick={() => onNavigate('materials')}
                >
                  <Zap size={16} />
                  <span>Choose Topic to Review</span>
                </button>
              ) : (
                <button
                  className="btn-primary"
                  onClick={() => onNavigate('materials')}
                >
                  <PlusCircle size={16} />
                  <span>Upload Study Material</span>
                </button>
              )}

              {user.active_course ? (
                <span className="sync-note">
                  <CheckCircle2 size={14} color="var(--green-dark)" />
                  Course: {user.active_course}
                </span>
              ) : (
                <span className="sync-note">
                  <BookOpen size={14} color="var(--green-dark)" />
                  {hasMaterials ? 'Syllabus & notes indexed' : 'No syllabus uploaded yet'}
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-header">
            <span className="stat-label">
              Hours
              <br />
              Studied
            </span>
            <div className="stat-icon-circle sage">
              <Clock size={17} />
            </div>
          </div>
          <div className="stat-value-row">
            <span className="stat-value">{user.hours_studied ?? 0}</span>
            <span className="stat-unit">hrs</span>
          </div>
          <div className="trend-pill">
            <TrendingUp size={13} />
            <span>
              {activity.weekly_delta_percent > 0
                ? `+${activity.weekly_delta_percent}% vs last week`
                : activity.has_activity
                ? 'Logged this week'
                : 'Start studying to track'}
            </span>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-header">
            <span className="stat-label">Study Streak</span>
            <div className="stat-icon-circle amber">
              <Flame size={17} />
            </div>
          </div>
          <div className="stat-value-row">
            <span className="stat-value">{user.study_streak ?? 0}</span>
            <span className="stat-unit">{user.study_streak === 1 ? 'Day' : 'Days'}</span>
          </div>
          <div className="streak-footer">
            <span>
              {user.study_streak > 0
                ? `${user.study_streak} day streak! Keep it up`
                : 'Complete a quiz to start streak'}
            </span>
            <div className="streak-dots">
              {Array.from({ length: 7 }).map((_, idx) => (
                <span
                  key={idx}
                  className="streak-dot"
                  style={{
                    opacity: idx < (user.study_streak || 0) ? 1 : 0.22,
                  }}
                />
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Main 2-Column Grid */}
      <div className="main-grid">
        {/* Left Column */}
        <div className="left-stack">
          {/* Knowledge Level Card */}
          <div className="card">
            <div className="card-header">
              <div className="card-title-row">
                <Lightbulb size={18} color="var(--green-dark)" />
                <h3 className="card-title">Knowledge Level</h3>
              </div>
              {knowledgeLevels.length > 0 && (
                <button className="link-btn" onClick={() => onNavigate('diagnosis')}>
                  View all &gt;
                </button>
              )}
            </div>

            {knowledgeLevels.length === 0 ? (
              <div className="empty-card-state">
                <p className="empty-title">No subjects diagnosed yet</p>
                <p className="empty-desc">
                  Upload study notes or run a diagnostic quiz to see your mastery progress across subjects.
                </p>
                <button
                  className="btn-secondary"
                  onClick={() => onNavigate('materials')}
                  style={{ marginTop: 10 }}
                >
                  <PlusCircle size={14} />
                  <span>Add Notes or Syllabus</span>
                </button>
              </div>
            ) : (
              <div className="subject-list">
                {knowledgeLevels.map((subj) => {
                  const levelKey = subj.level.toLowerCase();
                  return (
                    <div className="subject-item" key={subj.subject}>
                      <div className="subject-top">
                        <div className="subject-name-wrap">
                          <span className={`dot-indicator ${levelKey}`} />
                          <span>{subj.subject}</span>
                        </div>
                        <span className={`badge ${levelKey}`}>{subj.level}</span>
                      </div>
                      <div className="progress-meta">
                        <span>Mastery Progress</span>
                        <strong style={{ color: 'var(--text-primary)' }}>{subj.mastery}%</strong>
                      </div>
                      <div className="progress-track">
                        <div
                          className={`progress-fill ${levelKey}`}
                          style={{ width: `${subj.mastery}%` }}
                        />
                      </div>
                      <div className="subject-bottom">
                        <span>{subj.modules_completed} modules completed</span>
                        <span className="gaps-text">• {subj.gaps_detected} gaps detected</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Study Activity Card */}
          <div className="card">
            <div className="card-header" style={{ marginBottom: 10 }}>
              <div className="card-title-row">
                <h3 className="card-title">Study Activity</h3>
                {activity.weekly_delta_percent !== 0 && (
                  <span className="badge strong">
                    {activity.weekly_delta_percent > 0 ? `+${activity.weekly_delta_percent}%` : `${activity.weekly_delta_percent}%`}
                  </span>
                )}
              </div>
              <span className="avg-pill">This Week</span>
            </div>

            <div className="activity-subrow">
              <span>Daily Distribution</span>
              <span className="avg-pill">Avg. {activity.avg_daily_hours} hrs/day</span>
            </div>

            <div style={{ width: '100%', height: 185 }}>
              <ResponsiveContainer>
                <BarChart
                  data={activity.daily}
                  margin={{ top: 20, right: 4, left: 4, bottom: 0 }}
                >
                  <XAxis
                    dataKey="day"
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: 'var(--text-muted)', fontSize: 12 }}
                  />
                  <Tooltip
                    cursor={{ fill: 'rgba(76, 35, 101, 0.06)' }}
                    formatter={(val) => [`${val} hrs`, 'Studied']}
                  />
                  <Bar dataKey="hours" radius={[8, 8, 4, 4]} barSize={30}>
                    {(activity.daily || []).map((entry) => {
                      const isPeak = entry.hours > 0 && entry.day === activity.peak_day;
                      return (
                        <Cell
                          key={entry.day}
                          fill={isPeak ? 'var(--green-dark)' : 'var(--green-bar-muted)'}
                        />
                      );
                    })}
                    <LabelList
                      dataKey="hours"
                      position="top"
                      formatter={(v) => (v > 0 && v === activity.peak_hours ? `${v}h` : '')}
                      style={{ fill: 'var(--text-primary)', fontSize: 11, fontWeight: 700 }}
                    />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="activity-footer">
              <span>
                {activity.peak_hours > 0 ? (
                  <>Peak Focus: <strong>{activity.peak_day} ({activity.peak_hours} hrs)</strong></>
                ) : (
                  <span>Peak Focus: <strong>No sessions this week</strong></span>
                )}
              </span>
              <button
                className="link-btn"
                onClick={handleDownloadLog}
                disabled={!activity.has_activity}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 5,
                  opacity: activity.has_activity ? 1 : 0.5,
                }}
              >
                <Download size={13} />
                Download Log
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Your Performance */}
        <div className="card">
          <div className="perf-header">
            <div>
              <h3 className="card-title">Your Performance</h3>
              <p className="perf-subtitle">
                AI-analyzed diagnostic breakdown based on recent quizzes and notes.
              </p>
            </div>
            <span className="scan-pill">
              <span className="status-dot" />
              {lastScan ? `Last Scan: ${lastScan}` : 'Last Scan: None yet'}
            </span>
          </div>

          {performanceTopics.length === 0 ? (
            <div className="empty-card-state" style={{ padding: '40px 20px' }}>
              <Sparkles size={32} color="var(--green-mid)" style={{ marginBottom: 12 }} />
              <p className="empty-title">No concept gaps detected yet</p>
              <p className="empty-desc" style={{ maxWidth: 420 }}>
                {hasMaterials
                  ? 'You have uploaded materials ready. Take a diagnostic assessment to test your understanding and uncover exact concept gaps.'
                  : 'Start by uploading your course syllabus or lecture notes. Our AI will analyze your curriculum and prepare targeted diagnostic tests.'}
              </p>
              <div style={{ marginTop: 16 }}>
                <button
                  className="btn-primary"
                  onClick={() => onNavigate('materials')}
                >
                  <PlusCircle size={15} />
                  <span>{hasMaterials ? 'Go to My Materials' : 'Upload First Syllabus / Notes'}</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="perf-list">
              {performanceTopics.map((topic, index) => {
                const statusKey = topic.status.toLowerCase();
                const isWeak = statusKey === 'weak';
                return (
                  <div className="perf-topic-card" key={topic.id}>
                    <div className="perf-topic-head">
                      <div className="perf-topic-left">
                        <div className="num-badge">{String(index + 1).padStart(2, '0')}</div>
                        <div>
                          <div className="perf-topic-name">{topic.name}</div>
                          <div className="perf-topic-unit">{topic.unit_label}</div>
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
                              <span
                                style={{
                                  color: isWeak ? 'var(--weak-text)' : 'var(--medium-text)',
                                  fontWeight: 700,
                                }}
                              >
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
                        <strong>Suggested Review:</strong> {topic.suggested_action}
                      </span>
                      <button
                        className="btn-secondary"
                        onClick={() =>
                          onStartQuiz({ topic: topic.name, subject: topic.subject })
                        }
                      >
                        <span>Bridge Gap</span>
                        <ArrowRight size={13} />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
