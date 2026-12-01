import React, { useEffect, useState } from 'react';
import {
  ArrowRight,
  BookOpen,
  CalendarCheck,
  Compass,
  MessageCircle,
  Github,
  Sparkles,
  BrainCircuit,
  FileText,
  Target,
  Zap,
  AlertCircle,
  Layers,
  TrendingUp,
} from 'lucide-react';
import NeuralCanvas from '../components/NeuralCanvas';
import BrandLogo from '../components/BrandLogo';

const sampleSubjects = {
  DBMS: {
    title: 'Database Systems • Midterm Scan',
    readiness: 68,
    citedPage: 'Page 14 • B+ Trees & Locking',
    topics: [
      { name: 'Normalization (1NF–BCNF)', score: 92, status: 'Strong' },
      { name: 'ACID & Two-Phase Locking', score: 44, status: 'Weak' },
      { name: 'B+ Tree Split & Indexing', score: 66, status: 'Medium' },
    ],
    nextAction: 'Review Lock Escalation & retake 5-question micro-quiz (15 min)',
  },
  'Operating Systems': {
    title: 'OS Concepts • Kernel & Memory',
    readiness: 74,
    citedPage: 'Page 27 • Page Replacement',
    topics: [
      { name: 'CPU Scheduling & Threads', score: 88, status: 'Strong' },
      { name: 'Deadlock & Banker’s Algo', score: 41, status: 'Weak' },
      { name: 'Virtual Memory & TLB', score: 71, status: 'Medium' },
    ],
    nextAction: 'Walk through Safe-State Allocation proof & practice 6 MCQs (20 min)',
  },
  Algorithms: {
    title: 'Algorithms • Graph & DP Audit',
    readiness: 81,
    citedPage: 'Page 9 • Dynamic Programming',
    topics: [
      { name: 'Greedy & Shortest Paths', score: 90, status: 'Strong' },
      { name: 'DP State Transitions', score: 49, status: 'Weak' },
      { name: 'Amortized Analysis', score: 78, status: 'Strong' },
    ],
    nextAction: 'Practice Bottom-Up Memoization patterns with cited hints (15 min)',
  },
};

const steps = [
  {
    icon: FileText,
    tag: '01 • Ingest',
    title: 'Drop in PDFs, slides, or raw notes',
    description:
      'Small or large textbooks are chunked, embedded, and organized into a clean concept map automatically.',
  },
  {
    icon: BrainCircuit,
    tag: '02 • Diagnose',
    title: 'Pinpoint blind spots with surgical quizzes',
    description:
      'AI-crafted diagnostic checks test real conceptual reasoning instead of surface memorization.',
  },
  {
    icon: CalendarCheck,
    tag: '03 • Remediate',
    title: 'Follow a prioritized revision queue',
    description:
      'Review page-cited tutor explanations on weak spots and retest until every topic turns Strong.',
  },
];

const marqueeItems = [
  'PDF & Large Textbook Indexing',
  'Page-Level RAG Citations',
  'Surgical Knowledge Gap Scans',
  'Adaptive Priority Study Queue',
  'Zero-Fluff Diagnostic Quizzes',
  'Interactive AI Concept Tutor',
  'Mastery Retest Tracking',
];

export default function HomePage({ onGoLogin }) {
  const [scrolled, setScrolled] = useState(false);
  const [activeSubject, setActiveSubject] = useState('DBMS');

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const preview = sampleSubjects[activeSubject];

  return (
    <div className="home-page home-v2">
      {/* Multi-layer Animated Background */}
      <div className="home-bg-stage" aria-hidden="true">
        <div className="home-bg-grid" />
        <div className="home-orb home-orb-1" />
        <div className="home-orb home-orb-2" />
        <div className="home-orb home-orb-3" />
        <NeuralCanvas />
      </div>

      {/* Full-Width Glass Sticky Navbar */}
      <header className={`home-header home-v2-header${scrolled ? ' is-scrolled' : ''}`}>
        <a className="home-v2-brand" href="#" aria-label="GapFinder AI home">
          <BrandLogo size={36} />
          <span className="brand-name">GapFinder AI</span>
        </a>

        <nav className="home-v2-nav" aria-label="Main navigation">
          <a href="#live-features">Capabilities</a>
          <a href="#how-it-works">Workflow</a>
          <a href="#why-gapfinder">Why GapFinder</a>
        </nav>

        <div className="home-v2-header-actions">
          <button type="button" className="home-ghost-btn" onClick={() => onGoLogin('login')}>
            Sign in
          </button>
          <button type="button" className="btn-primary home-cta-sm" onClick={() => onGoLogin('register')}>
            <span>Start Free</span>
            <ArrowRight size={14} />
          </button>
        </div>
      </header>

      <main className="home-v2-main">
        {/* Full-Viewport Split Hero */}
        <section className="home-v2-hero">
          <div className="home-v2-hero-copy">
            <span className="home-v2-pill">
              <Zap size={13} />
              AI Knowledge Diagnostics • Grounded in Your Notes
            </span>

            <h1>
              Stop re-reading everything.
              <span className="home-gradient-text"> Fix only the gaps.</span>
            </h1>

            <p className="home-v2-lead">
              Upload any syllabus, lecture notes, or multi-megabyte PDF. GapFinder AI maps every
              topic, tests your real understanding, cites exact page numbers, and builds a focused
              study plan around what you actually missed.
            </p>

            <div className="home-v2-hero-actions">
              <button
                type="button"
                className="btn-primary home-btn-glow"
                onClick={() => onGoLogin('register')}
              >
                <span>Launch GapFinder</span>
                <ArrowRight size={16} />
              </button>
              <a href="#live-features" className="home-secondary-cta">
                <Compass size={16} />
                <span>Explore Features</span>
              </a>
            </div>

            <div className="home-v2-trust-row">
              <div>
                <strong>100% Grounded</strong>
                <span>Built from your exact PDFs &amp; notes</span>
              </div>
              <div>
                <strong>Page Citations</strong>
                <span>Every answer points back to source text</span>
              </div>
              <div>
                <strong>Zero-Sleep Cloud</strong>
                <span>Fast browser PDF parsing + live AI</span>
              </div>
            </div>
          </div>

          {/* Interactive Diagnostic Preview Deck */}
          <aside className="home-v2-preview-wrap" aria-label="Interactive GapFinder diagnostic preview">
            <div className="home-preview-float-badge top-right">
              <TrendingUp size={14} />
              <span>+34% Faster Exam Prep</span>
            </div>

            <div className="home-v2-preview-card">
              <div className="home-preview-scanner-line" aria-hidden="true" />

              <div className="home-preview-top">
                <div className="home-preview-dots" aria-hidden="true">
                  <span />
                  <span />
                  <span />
                </div>
                <span className="home-preview-status">
                  <span className="pulse-dot" /> Live Diagnostic Preview
                </span>
              </div>

              <div className="home-preview-tabs" role="tablist" aria-label="Sample subjects">
                {Object.keys(sampleSubjects).map((subj) => (
                  <button
                    key={subj}
                    type="button"
                    role="tab"
                    aria-selected={activeSubject === subj}
                    className={`home-preview-tab${activeSubject === subj ? ' active' : ''}`}
                    onClick={() => setActiveSubject(subj)}
                  >
                    {subj}
                  </button>
                ))}
              </div>

              <div className="home-preview-header-row">
                <div>
                  <h3>{preview.title}</h3>
                  <span className="home-preview-citation">
                    <BookOpen size={12} /> {preview.citedPage}
                  </span>
                </div>
                <div className="home-readiness-badge">
                  <strong>{preview.readiness}%</strong>
                  <small>Readiness</small>
                </div>
              </div>

              <div className="home-preview-topics">
                {preview.topics.map((topic) => (
                  <div className="home-preview-topic" key={topic.name}>
                    <div className="home-preview-topic-head">
                      <span>{topic.name}</span>
                      <span className={`badge ${topic.status.toLowerCase()}`}>
                        {topic.status} • {topic.score}%
                      </span>
                    </div>
                    <div className="home-preview-bar-track">
                      <div
                        className={`home-preview-bar-fill ${topic.status.toLowerCase()}`}
                        style={{ width: `${topic.score}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <div className="home-preview-action-box">
                <div className="home-preview-action-label">
                  <AlertCircle size={14} />
                  <span>Top Priority Recommendation</span>
                </div>
                <p>{preview.nextAction}</p>
              </div>
            </div>
          </aside>
        </section>

        {/* Full-Bleed Scrolling Feature Ticker */}
        <section className="home-marquee-band" aria-label="Platform capabilities">
          <div className="home-marquee-track">
            {[...marqueeItems, ...marqueeItems].map((item, idx) => (
              <span className="home-marquee-item" key={`${item}-${idx}`}>
                <Sparkles size={13} />
                {item}
              </span>
            ))}
          </div>
        </section>

        {/* Full-Width Bento Feature Grid */}
        <section id="live-features" className="home-v2-section">
          <div className="home-v2-section-head">
            <span className="home-v2-pill">Built for High-Leverage Studying</span>
            <h2>Everything you need in one intelligent loop.</h2>
            <p>
              Every upload, quiz attempt, explanation, and revision block connects seamlessly across
              the full width of your study workspace.
            </p>
          </div>

          <div className="home-bento-grid">
            <article className="home-bento-card span-2 accent-card">
              <div className="home-bento-icon">
                <Layers size={20} />
              </div>
              <div className="home-bento-content">
                <span className="home-bento-kicker">RAG Document Pipeline</span>
                <h3>Handles massive PDFs &amp; dense lecture notes</h3>
                <p>
                  Upload notes or full multi-megabyte textbooks. Text is extracted cleanly, indexed
                  with page numbers, and distilled into an interactive topic hierarchy.
                </p>
              </div>
              <div className="home-bento-flow" aria-hidden="true">
                <span>PDF / Notes</span>
                <ArrowRight size={14} />
                <span>Smart Chunks</span>
                <ArrowRight size={14} />
                <span>Topic Graph</span>
              </div>
            </article>

            <article className="home-bento-card">
              <div className="home-bento-icon">
                <Target size={20} />
              </div>
              <span className="home-bento-kicker">Gap Detection</span>
              <h3>Weak, Medium &amp; Strong breakdown</h3>
              <p>
                Spot hidden misconceptions early with adaptive questions that validate real mastery
                instead of guesswork.
              </p>
              <div className="home-mini-pills">
                <span className="badge weak">Weak • Focus</span>
                <span className="badge medium">Medium • Review</span>
                <span className="badge strong">Strong • Ready</span>
              </div>
            </article>

            <article className="home-bento-card">
              <div className="home-bento-icon">
                <MessageCircle size={20} />
              </div>
              <span className="home-bento-kicker">AI Tutor</span>
              <h3>Explanations grounded in exact pages</h3>
              <p>
                Ask about any tricky theorem or formula. GapFinder retrieves your uploaded chunks
                first and streams clear, cited answers.
              </p>
              <div className="home-mini-quote">
                “Two-phase locking ensures serializability…” <strong>[Page 14]</strong>
              </div>
            </article>

            <article className="home-bento-card span-2">
              <div className="home-bento-icon">
                <CalendarCheck size={20} />
              </div>
              <span className="home-bento-kicker">Adaptive Revision Queue</span>
              <h3>Know the highest-ROI topic to study in the next 20 minutes</h3>
              <p>
                Your study plan automatically recalculates whenever you finish a quiz or retest,
                pushing urgent weak spots to the top so every minute moves your score upward.
              </p>
            </article>
          </div>
        </section>

        {/* Connected 3-Step Workflow */}
        <section id="how-it-works" className="home-v2-section">
          <div className="home-v2-section-head">
            <span className="home-v2-pill">3-Step Study Engine</span>
            <h2>From raw notes to exam readiness in minutes.</h2>
          </div>

          <div className="home-v2-steps">
            {steps.map(({ icon: Icon, tag, title, description }) => (
              <article className="home-v2-step-card" key={title}>
                <div className="home-v2-step-top">
                  <span className="home-v2-step-icon">
                    <Icon size={20} />
                  </span>
                  <span className="home-v2-step-tag">{tag}</span>
                </div>
                <h3>{title}</h3>
                <p>{description}</p>
              </article>
            ))}
          </div>
        </section>

        {/* Full-Width High-Contrast Dark Gradient CTA */}
        <section id="why-gapfinder" className="home-v2-cta-banner">
          <div className="home-v2-cta-orb" aria-hidden="true" />
          <div className="home-v2-cta-copy">
            <span className="home-v2-cta-eyebrow">Ready when you are</span>
            <h2>Make your next study session three times sharper.</h2>
            <p>
              Create your free workspace, drop in your material, and uncover your exact study
              priorities in under two minutes.
            </p>
          </div>
          <div className="home-v2-cta-buttons">
            <button
              type="button"
              className="home-cta-light-btn"
              onClick={() => onGoLogin('register')}
            >
              <span>Create Free Account</span>
              <ArrowRight size={16} />
            </button>
          </div>
        </section>
      </main>

      <footer className="home-v2-footer">
        <div className="home-v2-footer-inner">
          <div className="home-v2-footer-brand">
            <BrandLogo size={26} />
            <strong>GapFinder AI</strong>
            <span>— Personalized knowledge-gap diagnostics</span>
          </div>
          <div className="home-v2-footer-meta">
            <span>Built by</span>
            <strong>Aniket Singh</strong>
            <a
              className="home-github-link"
              href="https://github.com/aniketsinghh23"
              target="_blank"
              rel="noopener noreferrer"
            >
              <Github size={15} />
              <span>@aniketsinghh23</span>
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}
