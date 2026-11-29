import { Link } from 'react-router-dom';

const features = [
  { icon: '📄', title: 'Upload any PDF', desc: 'Notes, textbooks, slides — we extract text instantly.' },
  { icon: '🧠', title: 'AI Summary', desc: 'Crisp summaries, key points and revision blocks.' },
  { icon: '❓', title: 'Auto MCQs', desc: 'Generate quizzes with explanations from any chapter.' },
  { icon: '💬', title: 'Chat with PDF', desc: 'Ask any question — answered straight from your doc.' },
  { icon: '🗂️', title: 'Flashcards', desc: 'Memorize concepts with AI-built flashcards.' },
  { icon: '📊', title: 'Quiz Analytics', desc: 'Track scores and improvements over time.' },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-brand-50 to-white dark:from-slate-900 dark:to-slate-950">
      <header className="max-w-6xl mx-auto px-4 py-5 flex justify-between items-center">
        <div className="flex items-center gap-2 font-bold text-lg">
          <span className="inline-flex w-8 h-8 rounded-lg bg-brand-500 text-white items-center justify-center">📘</span>
          AI Study Generator
        </div>
        <div className="flex gap-2">
          <Link to="/login" className="btn-secondary">Login</Link>
          <Link to="/register" className="btn-primary">Get Started</Link>
        </div>
      </header>
      <section className="max-w-4xl mx-auto px-4 pt-12 pb-16 text-center">
        <span className="inline-block px-3 py-1 text-xs font-semibold rounded-full bg-brand-100 text-brand-700">
          Generative AI · NLP · RAG
        </span>
        <h1 className="text-4xl sm:text-5xl font-extrabold mt-4 tracking-tight">
          Turn any PDF into <span className="text-brand-500">smart study material</span>
        </h1>
        <p className="mt-4 text-lg text-slate-600 dark:text-slate-300">
          Upload your notes — get instant summaries, MCQs, flashcards and an AI tutor that answers
          questions from your document.
        </p>
        <div className="mt-6 flex justify-center gap-3">
          <Link to="/register" className="btn-primary px-6 py-3">Start free</Link>
          <Link to="/login" className="btn-secondary px-6 py-3">I have an account</Link>
        </div>
      </section>
      <section className="max-w-6xl mx-auto px-4 pb-20 grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {features.map((f) => (
          <div key={f.title} className="card p-5">
            <div className="text-3xl">{f.icon}</div>
            <h3 className="font-semibold mt-2">{f.title}</h3>
            <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">{f.desc}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
