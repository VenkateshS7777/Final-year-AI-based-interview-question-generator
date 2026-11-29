import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import api from '../lib/api';
import Loader from '../components/Loader.jsx';
import { useLanguage } from '../context/LanguageContext.jsx';

export default function Quiz() {
  const { id } = useParams();
  const { lang } = useLanguage();
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [count, setCount] = useState(10);

  const load = async (n = count) => {
    setLoading(true);
    setErr('');
    setResult(null);
    setAnswers({});
    try {
      const { data } = await api.get(`/ai/${id}/mcqs?count=${n}&lang=${lang}`);
      setQuestions(data.questions || []);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Failed to generate MCQs');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, lang]);

  const submit = async () => {
    setSubmitting(true);
    try {
      const ansArr = questions.map((_, i) => answers[i] || '');
      const { data } = await api.post('/quiz/submit', {
        documentId: id,
        questions,
        answers: ansArr,
        lang,
      });
      setResult(data.attempt);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <Loader label="Generating questions…" />;
  if (submitting && !result)
    return (
      <div className="max-w-md mx-auto card p-10 text-center mt-12">
        <div className="text-5xl mb-4 animate-pulse">🧠</div>
        <h2 className="text-xl font-bold">Analyzing your performance…</h2>
        <p className="text-sm text-slate-500 mt-2">
          AI is reviewing your answers and preparing personalized feedback.
        </p>
        <div className="mt-4">
          <Loader label="Please wait" />
        </div>
      </div>
    );
  if (err) return <div className="text-red-600">{err}</div>;

  if (result) {
    return <ResultCard result={result} onRetry={() => load()} docId={id} />;
  }

  const answered = Object.keys(answers).length;
  const progress = questions.length ? Math.round((answered / questions.length) * 100) : 0;

  return (
    <div className="max-w-3xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">Quiz Time</h1>
        <div className="flex gap-2 items-center">
          <select
            value={count}
            onChange={(e) => {
              setCount(+e.target.value);
              load(+e.target.value);
            }}
            className="input w-auto"
          >
            {[5, 10, 15, 20].map((n) => (
              <option key={n} value={n}>
                {n} questions
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="sticky top-16 z-[1] bg-slate-50/80 dark:bg-slate-900/80 backdrop-blur py-2 mb-4">
        <div className="h-2 bg-slate-200 dark:bg-slate-700 rounded">
          <div
            className="h-2 bg-brand-500 rounded transition-all"
            style={{ width: `${progress}%` }}
          />
        </div>
        <div className="text-xs text-slate-500 mt-1">
          {answered} / {questions.length} answered
        </div>
      </div>

      <div className="space-y-4">
        {questions.map((q, i) => (
          <div key={i} className="card p-5">
            <div className="font-medium mb-3">
              {i + 1}. {q.question}
            </div>
            <div className="space-y-2">
              {q.options.map((opt) => {
                const checked = answers[i] === opt;
                return (
                  <label
                    key={opt}
                    className={`flex items-start gap-3 p-3 rounded-lg cursor-pointer border ${
                      checked
                        ? 'border-brand-500 bg-brand-50 dark:bg-slate-700'
                        : 'border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800'
                    }`}
                  >
                    <input
                      type="radio"
                      name={`q-${i}`}
                      checked={checked}
                      onChange={() => setAnswers((a) => ({ ...a, [i]: opt }))}
                      className="mt-1"
                    />
                    <span className="text-sm">{opt}</span>
                  </label>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 flex gap-2">
        <button onClick={submit} disabled={submitting} className="btn-primary">
          {submitting ? 'Submitting…' : 'Submit Quiz'}
        </button>
        <Link to={`/documents/${id}`} className="btn-secondary">Cancel</Link>
      </div>
    </div>
  );
}

export function ResultCard({ result, onRetry, docId }) {
  const { score, correctAnswers, totalQuestions, analysis = {}, details = [] } = result;
  const wrong = totalQuestions - correctAnswers;

  // Performance band
  const band =
    score >= 85
      ? { label: 'Excellent', color: 'text-emerald-500', ring: 'stroke-emerald-500', bg: 'from-emerald-500/20 to-emerald-500/5', emoji: '🏆' }
      : score >= 70
      ? { label: 'Great', color: 'text-brand-500', ring: 'stroke-brand-500', bg: 'from-brand-500/20 to-brand-500/5', emoji: '🎯' }
      : score >= 50
      ? { label: 'Good', color: 'text-amber-500', ring: 'stroke-amber-500', bg: 'from-amber-500/20 to-amber-500/5', emoji: '💪' }
      : { label: 'Needs Practice', color: 'text-rose-500', ring: 'stroke-rose-500', bg: 'from-rose-500/20 to-rose-500/5', emoji: '📚' };

  const radius = 70;
  const circ = 2 * Math.PI * radius;
  const offset = circ - (score / 100) * circ;

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Hero score card */}
      <div className={`card p-8 bg-gradient-to-br ${band.bg} relative overflow-hidden`}>
        <div className="absolute top-3 right-3 text-xs px-3 py-1 rounded-full bg-white/70 dark:bg-slate-900/70 backdrop-blur font-medium">
          {result.documentTitle}
        </div>
        <div className="flex flex-col sm:flex-row items-center gap-6">
          {/* Circular progress */}
          <div className="relative w-44 h-44 flex-shrink-0">
            <svg className="w-full h-full -rotate-90" viewBox="0 0 160 160">
              <circle
                cx="80"
                cy="80"
                r={radius}
                strokeWidth="12"
                className="stroke-slate-200 dark:stroke-slate-700"
                fill="none"
              />
              <circle
                cx="80"
                cy="80"
                r={radius}
                strokeWidth="12"
                strokeLinecap="round"
                className={band.ring}
                fill="none"
                style={{
                  strokeDasharray: circ,
                  strokeDashoffset: offset,
                  transition: 'stroke-dashoffset 1s ease-out',
                }}
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
              <div className="text-4xl">{band.emoji}</div>
              <div className={`text-4xl font-extrabold ${band.color} mt-1`}>{score}%</div>
            </div>
          </div>

          <div className="flex-1 text-center sm:text-left">
            <div className={`inline-block text-xs uppercase tracking-wider font-bold px-3 py-1 rounded-full bg-white/70 dark:bg-slate-900/70 ${band.color}`}>
              {band.label}
            </div>
            <h1 className="text-3xl font-extrabold mt-2">
              {correctAnswers}/{totalQuestions} correct
            </h1>
            {analysis.verdict && (
              <p className="mt-2 text-slate-700 dark:text-slate-200">{analysis.verdict}</p>
            )}
            <div className="flex gap-2 justify-center sm:justify-start mt-4 text-xs">
              <span className="px-2 py-1 rounded bg-emerald-100 dark:bg-emerald-900/40 text-emerald-700 dark:text-emerald-300 font-medium">
                ✓ {correctAnswers} correct
              </span>
              <span className="px-2 py-1 rounded bg-rose-100 dark:bg-rose-900/40 text-rose-700 dark:text-rose-300 font-medium">
                ✗ {wrong} wrong
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Strengths & Weaknesses */}
      <div className="grid md:grid-cols-2 gap-4">
        <div className="card p-5 border-emerald-200/60 dark:border-emerald-900/40">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-9 h-9 rounded-lg bg-emerald-500/10 text-emerald-600 flex items-center justify-center text-lg">
              ✨
            </span>
            <h3 className="font-bold text-emerald-700 dark:text-emerald-400">You're strong in</h3>
          </div>
          {analysis.strengths?.length ? (
            <ul className="space-y-2">
              {analysis.strengths.map((s, i) => (
                <li key={i} className="flex items-start gap-2 text-sm">
                  <span className="text-emerald-500 mt-0.5">●</span>
                  <span>{s}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-500">Keep going to discover your strong areas!</p>
          )}
        </div>

        <div className="card p-5 border-rose-200/60 dark:border-rose-900/40">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-9 h-9 rounded-lg bg-rose-500/10 text-rose-600 flex items-center justify-center text-lg">
              🎯
            </span>
            <h3 className="font-bold text-rose-700 dark:text-rose-400">Areas to improve</h3>
          </div>
          {analysis.weaknesses?.length ? (
            <ul className="space-y-2">
              {analysis.weaknesses.map((w, i) => (
                <li key={i} className="flex items-start gap-2 text-sm">
                  <span className="text-rose-500 mt-0.5">●</span>
                  <span>{w}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-500">No weak spots identified — amazing!</p>
          )}
        </div>
      </div>

      {/* Personalized tips */}
      {analysis.tips?.length > 0 && (
        <div className="card p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-9 h-9 rounded-lg bg-brand-500/10 text-brand-600 flex items-center justify-center text-lg">
              💡
            </span>
            <h3 className="font-bold">Personalized improvement plan</h3>
          </div>
          <ol className="space-y-2 list-none">
            {analysis.tips.map((t, i) => (
              <li key={i} className="flex items-start gap-3 text-sm">
                <span className="flex-shrink-0 w-6 h-6 rounded-full bg-brand-500 text-white text-xs font-bold flex items-center justify-center">
                  {i + 1}
                </span>
                <span className="pt-0.5">{t}</span>
              </li>
            ))}
          </ol>
          {analysis.motivation && (
            <p className="mt-4 text-sm italic text-slate-600 dark:text-slate-300 border-l-4 border-brand-500 pl-3">
              "{analysis.motivation}"
            </p>
          )}
        </div>
      )}

      {/* Detailed breakdown */}
      <details className="card p-5" open={wrong > 0}>
        <summary className="font-bold cursor-pointer select-none">
          📋 Question-by-question review
        </summary>
        <div className="mt-4 space-y-3">
          {details.map((d, i) => (
            <div
              key={i}
              className={`rounded-lg p-4 border-l-4 ${
                d.isCorrect
                  ? 'border-emerald-500 bg-emerald-50/50 dark:bg-emerald-900/10'
                  : 'border-rose-500 bg-rose-50/50 dark:bg-rose-900/10'
              }`}
            >
              <div className="font-medium text-sm">
                {d.isCorrect ? '✓' : '✗'} {i + 1}. {d.question}
              </div>
              <div className="text-xs mt-2 text-slate-600 dark:text-slate-300">
                Your answer:{' '}
                <span className={d.isCorrect ? 'text-emerald-600 font-semibold' : 'text-rose-600 font-semibold'}>
                  {d.userAnswer || '— skipped —'}
                </span>
              </div>
              {!d.isCorrect && (
                <div className="text-xs text-emerald-600 font-semibold">
                  Correct: {d.correctAnswer}
                </div>
              )}
            </div>
          ))}
        </div>
      </details>

      {/* Actions */}
      <div className="flex flex-wrap gap-2">
        {onRetry && (
          <button onClick={onRetry} className="btn-primary">🔄 Try Again</button>
        )}
        {docId && (
          <Link to={`/documents/${docId}`} className="btn-secondary">📖 Review Document</Link>
        )}
        <Link to="/stats" className="btn-ghost">📊 View Stats</Link>
      </div>
    </div>
  );
}

