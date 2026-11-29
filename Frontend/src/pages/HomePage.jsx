import React, { useEffect, useState } from 'react';
import {
  ArrowRight,
  BookOpen,
  ClipboardCheck,
  CalendarCheck,
  Compass,
  MessageCircle,
  Github,
} from 'lucide-react';

const steps = [
  {
    icon: BookOpen,
    title: 'Add your study material',
    description: 'Upload a PDF or text file, or paste your notes to get started.',
  },
  {
    icon: ClipboardCheck,
    title: 'Find your knowledge gaps',
    description: 'Take a quiz based on your material and see which topics need more practice.',
  },
  {
    icon: CalendarCheck,
    title: 'Focus your study time',
    description: 'Get a prioritized revision plan, review explanations, and retest your progress.',
  },
];

export default function HomePage({ onGoLogin }) {
  const [atPageBottom, setAtPageBottom] = useState(false);

  useEffect(() => {
    const updateHeader = () => {
      const nearBottom =
        window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 80;
      setAtPageBottom(nearBottom);
    };

    updateHeader();
    window.addEventListener('scroll', updateHeader, { passive: true });
    window.addEventListener('resize', updateHeader);
    return () => {
      window.removeEventListener('scroll', updateHeader);
      window.removeEventListener('resize', updateHeader);
    };
  }, []);

  return (
    <div className="home-page">
      <header className={`home-header${atPageBottom ? ' home-header-bottom' : ''}`}>
        <a className="home-brand" href="#" aria-label="GapFinder AI home">
          <span className="brand-name">GapFinder AI</span>
        </a>

        <nav className="home-nav" aria-label="Main navigation">
          <a href="#how-it-works">How it works</a>
          <a href="#what-you-get">What you get</a>
        </nav>

      </header>

      <main>
        <section className="home-hero">
          <div className="home-hero-copy">
            <span className="home-eyebrow">
              <Compass size={15} />
              A clearer way to study
            </span>
            <h1>
              Study what you need, <span>not everything again.</span>
            </h1>
            <p>
              GapFinder helps you discover what you understand, spot the topics that need work,
              and decide what to study next.
            </p>
            <div className="home-actions home-hero-actions">
              <button className="btn-primary" onClick={() => onGoLogin('register')}>
                Get started
                <ArrowRight size={15} />
              </button>
            </div>
          </div>

          <aside className="home-summary" aria-label="How GapFinder supports your study">
            <div className="home-summary-heading">
              <span className="home-summary-icon"><Compass size={19} /></span>
              <div>
                <strong>Your next steps, made clearer</strong>
                <p>One focused study cycle</p>
              </div>
            </div>
            <div className="home-summary-item">
              <BookOpen size={17} />
              <span>Start with your own notes</span>
            </div>
            <div className="home-summary-item">
              <ClipboardCheck size={17} />
              <span>See topics to strengthen</span>
            </div>
            <div className="home-summary-item">
              <CalendarCheck size={17} />
              <span>Follow a focused revision plan</span>
            </div>
          </aside>
        </section>

        <section id="how-it-works" className="home-section">
          <div className="home-section-heading">
            <span className="home-eyebrow">Simple, focused, personal</span>
            <h2>How it works</h2>
            <p>Turn your learning material into a practical plan for what to work on next.</p>
          </div>
          <div className="home-steps">
            {steps.map(({ icon: Icon, title, description }, index) => (
              <article className="home-step card" key={title}>
                <div className="home-step-top">
                  <span className="stat-icon-circle sage"><Icon size={18} /></span>
                  <span className="home-step-number">0{index + 1}</span>
                </div>
                <h3>{title}</h3>
                <p>{description}</p>
              </article>
            ))}
          </div>
        </section>

        <section id="what-you-get" className="home-benefits">
          <div>
            <span className="home-eyebrow">Built around your learning</span>
            <h2>Know where to focus next.</h2>
          </div>
          <ul>
            <li><ClipboardCheck size={17} /> Quizzes based on your uploaded material</li>
            <li><CalendarCheck size={17} /> A revision plan prioritized by your needs</li>
            <li><MessageCircle size={17} /> Explanations to help review difficult topics</li>
          </ul>
        </section>

        <section className="home-bottom-cta">
          <div>
            <h2>Make your next study session count.</h2>
            <p>Create an account to add your material and begin.</p>
          </div>
          <button className="btn-primary" onClick={() => onGoLogin('register')}>
            Create account
            <ArrowRight size={15} />
          </button>
        </section>
      </main>

      <footer className="home-footer">
        <span className="home-footer-label">About the developer</span>
        <strong className="home-footer-name">Aniket Singh</strong>
        <a
          className="home-github-link"
          href="https://github.com/aniketsinghh23"
          target="_blank"
          rel="noopener noreferrer"
        >
          <Github size={15} />
          <span>@aniketsinghh23</span>
        </a>
      </footer>
    </div>
  );
}
