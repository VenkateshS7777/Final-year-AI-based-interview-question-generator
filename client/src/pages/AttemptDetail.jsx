import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../lib/api';
import Loader from '../components/Loader.jsx';
import { ResultCard } from './Quiz.jsx';

export default function AttemptDetail() {
  const { id } = useParams();
  const [attempt, setAttempt] = useState(null);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');

  useEffect(() => {
    (async () => {
      try {
        const { data } = await api.get(`/quiz/attempts/${id}`);
        setAttempt(data.attempt);
      } catch (e) {
        setErr(e?.response?.data?.message || 'Failed to load attempt');
      } finally {
        setLoading(false);
      }
    })();
  }, [id]);

  if (loading) return <Loader label="Loading attempt…" />;
  if (err)
    return (
      <div className="max-w-2xl mx-auto card p-6">
        <p className="text-red-600 mb-4">{err}</p>
        <Link to="/stats" className="btn-secondary">← Back to History</Link>
      </div>
    );
  if (!attempt) return null;

  return (
    <div>
      <div className="mb-4">
        <Link to="/stats" className="text-sm text-brand-600 hover:underline">
          ← Back to History
        </Link>
        <div className="text-xs text-slate-500 mt-1">
          Attempted on {new Date(attempt.createdAt).toLocaleString()}
        </div>
      </div>
      <ResultCard result={attempt} docId={attempt.document} />
    </div>
  );
}
