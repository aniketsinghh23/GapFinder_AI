import React, { useState, useEffect, useMemo } from 'react';
import {
  X,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  ArrowLeft,
  BookOpen,
  RotateCcw,
  Sparkles,
  AlertTriangle,
  Clock,
  Maximize2,
  Minimize2,
  ShieldAlert,
  Flag,
} from 'lucide-react';
import { apiPost } from '../api';

export default function QuizModal({ target, onClose, onCompleted }) {
  const [loading, setLoading] = useState(true);
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [markedForReview, setMarkedForReview] = useState({});
  const [currentIndex, setCurrentIndex] = useState(0);
  const [activeSection, setActiveSection] = useState('All');
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [timeLeft, setTimeLeft] = useState(25 * 60); // 25 minutes timer
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [confirmSubmitOpen, setConfirmSubmitOpen] = useState(false);

  const targetTopic = target?.topic || '';
  const targetSubject = target?.subject || '';
  const targetMode = target?.mode || (targetTopic ? 'single_topic' : 'comprehensive');

  // Request browser full screen for genuine test environment
  const toggleFullScreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().then(() => setIsFullscreen(true)).catch(() => {});
    } else {
      if (document.exitFullscreen) {
        document.exitFullscreen().then(() => setIsFullscreen(false)).catch(() => {});
      }
    }
  };

  useEffect(() => {
    // Automatically trigger fullscreen mode upon opening formal exam
    toggleFullScreen();
    return () => {
      if (document.fullscreenElement && document.exitFullscreen) {
        document.exitFullscreen().catch(() => {});
      }
    };
  }, []);

  // Countdown Timer
  useEffect(() => {
    if (loading || result) return;
    const interval = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev <= 1) {
          clearInterval(interval);
          handleSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(interval);
  }, [loading, result]);

  const formatTime = (secs) => {
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  const fetchQuestions = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await apiPost('/quiz/generate', {
        topic: targetTopic,
        subject: targetSubject,
        mode: targetMode,
        num_questions: 15, // 15 to 20 formal exam questions
      });
      const qs = res.questions || [];
      setQuestions(qs);
      if (qs.length > 0 && qs[0].topic) {
        setActiveSection(qs[0].topic);
      }
    } catch (err) {
      setError('Could not generate formal diagnostic assessment. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQuestions();
  }, [targetTopic, targetSubject]);

  // Extract distinct topic sections
  const sections = useMemo(() => {
    const set = new Set(questions.map((q) => q.topic).filter(Boolean));
    return Array.from(set);
  }, [questions]);

  // Questions filtered by active section tab
  const filteredQuestions = useMemo(() => {
    if (!activeSection || activeSection === 'All') return questions;
    return questions.filter((q) => q.topic === activeSection);
  }, [questions, activeSection]);

  const currentQ = questions[currentIndex] || questions[0];

  const handleSelect = (qId, optionIdx) => {
    setAnswers((prev) => ({
      ...prev,
      [String(qId)]: optionIdx,
    }));
  };

  const toggleMarkForReview = (qId) => {
    setMarkedForReview((prev) => ({
      ...prev,
      [String(qId)]: !prev[String(qId)],
    }));
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    setError('');
    setConfirmSubmitOpen(false);
    try {
      const res = await apiPost('/quiz/submit', {
        questions,
        answers,
      });
      setResult(res);
      if (onCompleted) onCompleted(res);
    } catch (err) {
      setError('Failed to submit formal exam. Please retry.');
    } finally {
      setSubmitting(false);
    }
  };

  const answeredCount = Object.keys(answers).length;
  const totalCount = questions.length;
  const aiAnalysis = result?.ai_analysis;
  const weakTopics = result?.weak_topics || [];

  return (
    <div className="exam-fullscreen-container">
      {/* Top Test Navigation Bar */}
      <div className="exam-topbar">
        <div className="exam-topbar-left">
          <span className="exam-badge-live">LIVE EXAMINATION</span>
          <h2 className="exam-title">
            {targetTopic ? `Comprehensive Diagnostic: ${targetTopic}` : 'Official Academic Diagnostic Exam'}
          </h2>
        </div>

        <div className="exam-topbar-right">
          <div className={`exam-timer ${timeLeft < 300 ? 'urgent' : ''}`}>
            <Clock size={16} />
            <span>Time Remaining: <strong>{formatTime(timeLeft)}</strong></span>
          </div>

          <button className="icon-btn" onClick={toggleFullScreen} title="Toggle Fullscreen">
            {isFullscreen ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
          </button>

          {!result && (
            <button
              className="btn-primary"
              onClick={() => setConfirmSubmitOpen(true)}
              style={{ padding: '8px 16px', fontSize: 13 }}
            >
              Finish &amp; Submit Test
            </button>
          )}

          {result && (
            <button className="icon-btn" onClick={onClose} title="Exit Test">
              <X size={18} />
            </button>
          )}
        </div>
      </div>

      {loading && (
        <div className="exam-loading-screen">
          <div className="loading-spinner" style={{ width: 44, height: 44 }} />
          <h3>Groq AI is assembling your diagnostic examination...</h3>
          <p>Compiling 15-20 conceptual questions, multi-topic sections, and scenario-based problems from your curriculum.</p>
        </div>
      )}

      {error && !loading && (
        <div style={{ padding: 40, textAlign: 'center' }}>
          <p style={{ color: 'var(--weak-text)', fontSize: 14 }}>{error}</p>
          <button className="btn-secondary" onClick={fetchQuestions} style={{ marginTop: 12 }}>
            Retry Generation
          </button>
        </div>
      )}

      {/* Main Systematic Test View */}
      {!loading && !result && currentQ && (
        <div className="exam-layout">
          {/* Left / Center: Question & Section View */}
          <div className="exam-main-pane">
            {/* Topic Section Tabs */}
            {sections.length > 1 && (
              <div className="exam-section-tabs">
                <span className="exam-section-label">Sections:</span>
                {sections.map((sec) => {
                  const secQuestions = questions.filter((q) => q.topic === sec);
                  const secAnswered = secQuestions.filter((q) => answers[String(q.id)] !== undefined).length;
                  const isActive = activeSection === sec;
                  return (
                    <button
                      key={sec}
                      className={`exam-section-tab ${isActive ? 'active' : ''}`}
                      onClick={() => {
                        setActiveSection(sec);
                        const firstIdx = questions.findIndex((q) => q.topic === sec);
                        if (firstIdx !== -1) setCurrentIndex(firstIdx);
                      }}
                    >
                      <span>{sec}</span>
                      <small>({secAnswered}/{secQuestions.length})</small>
                    </button>
                  );
                })}
              </div>
            )}

            {/* Current Question Card */}
            <div className="exam-question-card">
              <div className="exam-question-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <span className="exam-q-num">Question {currentIndex + 1} of {totalCount}</span>
                  <span className="badge medium">{currentQ.topic}</span>
                  <span className="badge strong">{currentQ.difficulty || 'Applied'}</span>
                </div>
                <button
                  className={`btn-secondary ${markedForReview[String(currentQ.id)] ? 'marked' : ''}`}
                  onClick={() => toggleMarkForReview(currentQ.id)}
                  style={{ padding: '4px 10px', fontSize: 11.5 }}
                >
                  <Flag size={12} />
                  <span>{markedForReview[String(currentQ.id)] ? 'Marked for Review' : 'Mark for Review'}</span>
                </button>
              </div>

              <div className="exam-question-text">
                {currentQ.question}
              </div>

              <div className="exam-options-list">
                {currentQ.options.map((opt, optIdx) => {
                  const isSelected = answers[String(currentQ.id)] === optIdx;
                  return (
                    <button
                      key={optIdx}
                      className={`exam-option-row ${isSelected ? 'selected' : ''}`}
                      onClick={() => handleSelect(currentQ.id, optIdx)}
                    >
                      <div className="exam-option-circle">
                        {String.fromCharCode(65 + optIdx)}
                      </div>
                      <span className="exam-option-text">{opt}</span>
                    </button>
                  );
                })}
              </div>

              <div className="exam-footer-nav">
                <button
                  className="btn-secondary"
                  disabled={currentIndex === 0}
                  onClick={() => setCurrentIndex((prev) => Math.max(0, prev - 1))}
                >
                  <ArrowLeft size={15} /> Previous Question
                </button>

                <div style={{ display: 'flex', gap: 10 }}>
                  {currentIndex < totalCount - 1 ? (
                    <button
                      className="btn-primary"
                      onClick={() => setCurrentIndex((prev) => Math.min(totalCount - 1, prev + 1))}
                    >
                      <span>Next Question</span> <ArrowRight size={15} />
                    </button>
                  ) : (
                    <button
                      className="btn-primary"
                      onClick={() => setConfirmSubmitOpen(true)}
                    >
                      <span>Review &amp; Submit</span> <CheckCircle2 size={15} />
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Right Pane: Question Palette & Status Grid */}
          <div className="exam-sidebar-pane">
            <div className="exam-palette-card">
              <h4 className="exam-palette-title">Question Palette</h4>
              <p style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>
                Answered: <strong>{answeredCount} / {totalCount}</strong>
              </p>

              <div className="exam-palette-grid">
                {questions.map((q, idx) => {
                  const isAnswered = answers[String(q.id)] !== undefined;
                  const isMarked = markedForReview[String(q.id)];
                  const isCurrent = idx === currentIndex;
                  return (
                    <button
                      key={q.id}
                      className={`exam-palette-btn ${isCurrent ? 'current' : ''} ${isMarked ? 'marked' : isAnswered ? 'answered' : ''}`}
                      onClick={() => {
                        setCurrentIndex(idx);
                        if (q.topic) setActiveSection(q.topic);
                      }}
                    >
                      {idx + 1}
                    </button>
                  );
                })}
              </div>

              <div className="exam-legend">
                <div className="exam-legend-item">
                  <span className="legend-box answered" /> <span>Answered</span>
                </div>
                <div className="exam-legend-item">
                  <span className="legend-box marked" /> <span>Marked for Review</span>
                </div>
                <div className="exam-legend-item">
                  <span className="legend-box" /> <span>Unanswered</span>
                </div>
              </div>

              <div style={{ marginTop: 24, paddingTop: 16, borderTop: '1px solid var(--border-light)' }}>
                <button
                  className="btn-primary"
                  onClick={() => setConfirmSubmitOpen(true)}
                  style={{ width: '100%', justifyContent: 'center' }}
                >
                  Submit Assessment
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Confirmation Modal before Submit */}
      {confirmSubmitOpen && (
        <div className="modal-backdrop" style={{ zIndex: 120 }}>
          <div className="modal-card" style={{ maxWidth: 440 }}>
            <h3 style={{ fontSize: 18, marginBottom: 8, display: 'flex', alignItems: 'center', gap: 8 }}>
              <ShieldAlert size={20} color="var(--palette-purple-deep)" />
              Confirm Test Submission
            </h3>
            <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 16 }}>
              You have answered <strong>{answeredCount}</strong> out of <strong>{totalCount}</strong> questions.
              {answeredCount < totalCount && ' Unanswered questions will be scored as incorrect.'}
            </p>
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
              <button className="btn-secondary" onClick={() => setConfirmSubmitOpen(false)}>
                Return to Test
              </button>
              <button className="btn-primary" onClick={handleSubmit} disabled={submitting}>
                {submitting ? 'Analyzing Performance...' : 'Yes, Submit Test'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Post-Test Formal Diagnosis Report */}
      {result && (
        <div className="exam-result-container">
          <div className="card" style={{ maxWidth: 900, margin: '0 auto', padding: 28 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
              <div>
                <span className="badge strong" style={{ marginBottom: 6 }}>EXAMINATION REPORT</span>
                <h2 style={{ fontSize: 24, fontWeight: 800 }}>Comprehensive Diagnostic Breakdown</h2>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div style={{ fontSize: 32, fontWeight: 800, color: 'var(--green-dark)' }}>
                  {result.score_percent}%
                </div>
                <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  {result.attempt?.correct_count} of {result.attempt?.total_count} correct
                </span>
              </div>
            </div>

            {/* AI Performance Diagnosis by Groq */}
            {aiAnalysis && (
              <div style={{ background: 'var(--bg-subtle)', border: '1px solid var(--border-strong)', borderRadius: 14, padding: 18, marginBottom: 24 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 10 }}>
                  <Sparkles size={18} color="var(--green-dark)" />
                  <strong style={{ fontSize: 14, color: 'var(--green-dark)' }}>
                    Groq AI Clinical Assessment of Weak Areas
                  </strong>
                </div>

                <p style={{ fontSize: 13.5, color: 'var(--text-primary)', lineHeight: 1.6, marginBottom: 14 }}>
                  {aiAnalysis.overall_evaluation}
                </p>

                {weakTopics.length > 0 && (
                  <div style={{ marginBottom: 12 }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: 'var(--weak-text)', textTransform: 'uppercase', marginBottom: 6 }}>
                      Critical Weak Topics Identified:
                    </div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                      {weakTopics.map((wt, i) => (
                        <span key={i} className="badge weak" style={{ padding: '4px 10px', fontSize: 12 }}>
                          <AlertTriangle size={12} /> {wt}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {aiAnalysis.suggested_remediation && (
                  <div style={{ background: '#ffffff', padding: 12, borderRadius: 10, border: '1px solid var(--border-light)', fontSize: 13, color: 'var(--text-secondary)' }}>
                    <strong>Prescribed Study Plan:</strong> {aiAnalysis.suggested_remediation}
                  </div>
                )}
              </div>
            )}

            {/* Questions Review */}
            <h3 style={{ fontSize: 16, marginBottom: 14 }}>Question-by-Question Review</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {result.details.map((item, idx) => (
                <div
                  key={idx}
                  style={{
                    border: '1px solid var(--border-light)',
                    borderRadius: 12,
                    padding: 16,
                    background: item.is_correct ? 'var(--strong-bg)' : 'var(--weak-bg)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                    {item.is_correct ? (
                      <CheckCircle2 size={16} color="var(--strong-text)" />
                    ) : (
                      <AlertCircle size={16} color="var(--weak-text)" />
                    )}
                    <span style={{ fontWeight: 700, fontSize: 14 }}>
                      Q{idx + 1}: {item.question}
                    </span>
                  </div>
                  <p style={{ fontSize: 12.5, color: 'var(--text-secondary)', marginBottom: 4 }}>
                    <strong>Section:</strong> {item.topic} • <strong>Correct Answer:</strong> {item.options[item.correct_index]}
                  </p>
                  <p style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>
                    {item.explanation}
                  </p>
                </div>
              ))}
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 12, marginTop: 24 }}>
              <button
                className="btn-secondary"
                onClick={() => {
                  setResult(null);
                  setAnswers({});
                  fetchQuestions();
                }}
              >
                <RotateCcw size={15} /> Retest with New 15 Questions
              </button>
              <button className="btn-primary" onClick={onClose}>
                Finish &amp; Update Dashboard
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
