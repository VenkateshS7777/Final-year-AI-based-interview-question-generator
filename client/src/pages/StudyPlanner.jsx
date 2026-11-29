import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../lib/api';
import Loader from '../components/Loader.jsx';
import { useLanguage } from '../context/LanguageContext.jsx';

export default function StudyPlanner() {
  const nav = useNavigate();
  const { lang } = useLanguage();
  const [docs, setDocs] = useState([]);
  const [plans, setPlans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [err, setErr] = useState('');

  const today = new Date().toISOString().slice(0, 10);
  const [form, setForm] = useState({
    documentId: '',
    examDate: '',
    dailyHours: 2,
    confidence: 'Beginner',
  });

  const load = async () => {
    setLoading(true);
    try {
      const [d, p] = await Promise.all([api.get('/documents'), api.get('/ai/study-plans')]);
      setDocs(d.data.documents || []);
      setPlans(p.data.plans || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const generate = async (e) => {
    e.preventDefault();
    setErr('');
    if (!form.documentId) return setErr('Please select a document.');
    if (!form.examDate) return setErr('Please choose an exam date.');
    setGenerating(true);
    try {
      const { data } = await api.post('/ai/study-plan', {
        ...form,
        dailyHours: parseFloat(form.dailyHours),
        lang,
      });
      nav(`/study-planner/${data.plan._id}`);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Failed to generate study plan');
    } finally {
      setGenerating(false);
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this study plan?')) return;
    await api.delete(`/ai/study-plans/${id}`);
    setPlans((p) => p.filter((x) => x._id !== id));
  };

  if (loading) return <Loader label="Loading study planner…" />;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">📅 AI Study Planner</h1>
        <p className="text-sm text-slate-500">
          Generate a personalised day-by-day study plan based on your document, exam date, and confidence level.
        </p>
      </div>

      {/* Generate form */}
      <form onSubmit={generate} className="card p-6 space-y-4">
        <h2 className="font-semibold">Create a New Plan</h2>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="label">Document</label>
            <select
              className="input"
              value={form.documentId}
              onChange={(e) => setForm((f) => ({ ...f, documentId: e.target.value }))}
            >
              <option value="">— Select a document —</option>
              {docs.map((d) => (
                <option key={d._id} value={d._id}>
                  {d.title}
                </option>
              ))}
            </select>
            {docs.length === 0 && (
              <p className="text-xs text-slate-500 mt-1">
                No documents yet. <Link to="/upload" className="text-brand-600 hover:underline">Upload one →</Link>
              </p>
            )}
          </div>
          <div>
            <label className="label">Exam Date</label>
            <input
              type="date"
              min={today}
              className="input"
              value={form.examDate}
              onChange={(e) => setForm((f) => ({ ...f, examDate: e.target.value }))}
            />
          </div>
          <div>
            <label className="label">Daily Study Hours</label>
            <select
              className="input"
              value={form.dailyHours}
              onChange={(e) => setForm((f) => ({ ...f, dailyHours: e.target.value }))}
            >
              {[0.5, 1, 1.5, 2, 3, 4, 5, 6, 8].map((h) => (
                <option key={h} value={h}>{h} hours / day</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Confidence Level</label>
            <select
              className="input"
              value={form.confidence}
              onChange={(e) => setForm((f) => ({ ...f, confidence: e.target.value }))}
            >
              <option>Beginner</option>
              <option>Intermediate</option>
              <option>Advanced</option>
            </select>
          </div>
        </div>
        {err && <div className="text-sm text-red-600">{err}</div>}
        <button disabled={generating} className="btn-primary">
          {generating ? 'Generating plan…' : '✨ Generate Study Plan'}
        </button>
      </form>

      {/* Existing plans */}
      <div>
        <h2 className="font-semibold mb-3">Your Plans</h2>
        {plans.length === 0 ? (
          <div className="card p-8 text-center">
            <div className="text-4xl mb-2">🗓️</div>
            <p className="text-sm text-slate-500">No study plans yet — generate your first one above.</p>
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {plans.map((p) => {
              const days = Math.max(0, Math.round(
                (new Date(p.examDate).setHours(0, 0, 0, 0) - new Date().setHours(0, 0, 0, 0)) /
                  (1000 * 60 * 60 * 24)
              ));
              return (
                <div key={p._id} className="card p-5 flex flex-col">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="font-semibold line-clamp-2">{p.documentTitle}</h3>
                      <p className="text-xs text-slate-500 mt-1">
                        Exam: {new Date(p.examDate).toLocaleDateString()} · {days} day{days === 1 ? '' : 's'} left
                      </p>
                    </div>
                    <button onClick={() => remove(p._id)} className="text-slate-400 hover:text-red-500 text-sm">✕</button>
                  </div>
                  <div className="my-3">
                    <div className="flex justify-between text-xs text-slate-500 mb-1">
                      <span>Progress</span><span>{p.completionPercentage}%</span>
                    </div>
                    <div className="h-2 bg-slate-200 dark:bg-slate-700 rounded">
                      <div
                        className="h-2 bg-brand-500 rounded transition-all"
                        style={{ width: `${p.completionPercentage}%` }}
                      />
                    </div>
                  </div>
                  <div className="text-xs text-slate-500 mb-3">
                    {p.studyDays} days · {p.dailyHours}h/day · {p.confidence}
                  </div>
                  <Link to={`/study-planner/${p._id}`} className="btn-primary text-sm mt-auto">
                    Open Plan →
                  </Link>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
