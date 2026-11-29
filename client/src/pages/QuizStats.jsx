import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../lib/api';
import Loader from '../components/Loader.jsx';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts';

export default function QuizStats() {
  const [stats, setStats] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const [s, h] = await Promise.all([api.get('/quiz/stats'), api.get('/quiz/history')]);
        setStats(s.data);
        setHistory(h.data.attempts);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  if (loading) return <Loader label="Loading stats…" />;

  const chartData = (stats?.recent || []).map((r, i) => ({
    name: `#${i + 1}`,
    score: r.score,
  }));

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Quiz Analytics</h1>
      <p className="text-sm text-slate-500 mb-6">Track your performance over time.</p>

      <div className="grid sm:grid-cols-4 gap-3 mb-6">
        <Stat label="Attempts" value={stats?.totalAttempts || 0} />
        <Stat label="Avg Score" value={`${stats?.avgScore || 0}%`} />
        <Stat label="Best Score" value={`${stats?.bestScore || 0}%`} />
        <Stat label="Total Correct" value={`${stats?.totalCorrect || 0}/${stats?.totalQuestions || 0}`} />
      </div>

      <div className="card p-5 mb-6">
        <h2 className="font-semibold mb-3">Recent Performance</h2>
        {chartData.length === 0 ? (
          <p className="text-sm text-slate-500">No attempts yet — take a quiz to see your progress.</p>
        ) : (
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" opacity={0.3} />
                <XAxis dataKey="name" />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Line type="monotone" dataKey="score" stroke="#4f7cff" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      <div className="card p-5">
        <h2 className="font-semibold mb-1">History</h2>
        <p className="text-xs text-slate-500 mb-3">
          Click any attempt to review the questions, your answers, and the AI feedback.
        </p>
        {history.length === 0 ? (
          <p className="text-sm text-slate-500">No history yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-700">
                  <th className="py-2">Document</th>
                  <th className="py-2">Score</th>
                  <th className="py-2">Correct</th>
                  <th className="py-2">Date</th>
                  <th className="py-2"></th>
                </tr>
              </thead>
              <tbody>
                {history.map((h) => (
                  <tr
                    key={h._id}
                    className="border-b border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition cursor-pointer"
                    onClick={() => { window.location.href = `/attempts/${h._id}`; }}
                  >
                    <td className="py-2">
                      <Link to={`/attempts/${h._id}`} className="text-brand-600 hover:underline font-medium">
                        {h.documentTitle}
                      </Link>
                    </td>
                    <td className="py-2 font-semibold">{h.score}%</td>
                    <td className="py-2">
                      {h.correctAnswers}/{h.totalQuestions}
                    </td>
                    <td className="py-2 text-slate-500">
                      {new Date(h.createdAt).toLocaleString()}
                    </td>
                    <td className="py-2 text-right">
                      <Link to={`/attempts/${h._id}`} className="text-xs text-brand-600 hover:underline">
                        Review →
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="card p-4">
      <div className="text-xs uppercase text-slate-500">{label}</div>
      <div className="text-2xl font-bold mt-1">{value}</div>
    </div>
  );
}
