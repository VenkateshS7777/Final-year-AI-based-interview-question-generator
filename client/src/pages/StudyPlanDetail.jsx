import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import api from '../lib/api';
import Loader from '../components/Loader.jsx';

export default function StudyPlanDetail() {
  const { id } = useParams();
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');
  const [savingDay, setSavingDay] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const { data } = await api.get(`/ai/study-plans/${id}`);
      setPlan(data.plan);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Failed to load plan');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const toggleDay = async (day, completed) => {
    setSavingDay(day);
    try {
      const { data } = await api.patch(`/ai/study-plans/${id}/progress`, { day, completed });
      setPlan(data.plan);
    } finally {
      setSavingDay(null);
    }
  };

  if (loading) return <Loader label="Loading plan…" />;
  if (err) return <div className="text-red-600 text-sm">{err}</div>;
  if (!plan) return null;

  const r = plan.readiness || {};
  const progressSet = new Set(plan.progress || []);
  const todayStr = new Date().toISOString().slice(0, 10);

  const dayTypeMeta = (t) => {
    const map = {
      study: { label: 'Study', cls: 'bg-brand-100 text-brand-700 dark:bg-brand-500/10 dark:text-brand-300' },
      revision: { label: 'Revision', cls: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300' },
      mock: { label: 'Mock Test', cls: 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300' },
      final: { label: 'Final', cls: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300' },
    };
    return map[t] || map.study;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between gap-3 flex-wrap">
        <div>
          <Link to="/study-planner" className="text-xs text-brand-600 hover:underline">← All plans</Link>
          <h1 className="text-2xl font-bold mt-1">📅 {plan.documentTitle}</h1>
          <p className="text-sm text-slate-500">
            Exam on {new Date(plan.examDate).toLocaleDateString()} ·
            {' '}{plan.dailyHours}h/day · {plan.confidence}
          </p>
        </div>
        <Link to={`/documents/${plan.document}`} className="btn-secondary text-sm">
          Open Document
        </Link>
      </div>

      {/* Readiness KPI cards */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <Kpi label="Exam Readiness" value={`${r.examReadinessScore || 0}%`} accent="brand" />
        <Kpi label="Projected Readiness" value={`${r.projectedReadiness || 0}%`} accent="emerald" />
        <Kpi
          label="Days Until Exam"
          value={r.daysUntilExam ?? 0}
          accent={r.daysUntilExam <= 1 ? 'rose' : r.daysUntilExam <= 3 ? 'amber' : 'brand'}
        />
        <Kpi label="Hours Remaining" value={`${r.remainingHours || 0}h`} accent="amber" />
      </div>

      {/* Progress bar + completion probability */}
      <div className="card p-5">
        <div className="flex justify-between text-xs text-slate-500 mb-1">
          <span>Plan Completion</span>
          <span>
            {r.completedDays}/{plan.dailyPlan?.length} days · AI estimate {plan.completionProbability}%
          </span>
        </div>
        <div className="h-3 bg-slate-200 dark:bg-slate-700 rounded">
          <div
            className="h-3 bg-gradient-to-r from-brand-500 to-emerald-500 rounded transition-all"
            style={{ width: `${plan.completionPercentage}%` }}
          />
        </div>
      </div>

      {/* Calendar grid */}
      <div className="card p-5">
        <h2 className="font-semibold mb-3">📆 Calendar Overview</h2>
        <div className="grid grid-cols-5 sm:grid-cols-7 md:grid-cols-10 gap-2">
          {plan.dailyPlan.map((d) => {
            const done = progressSet.has(d.day);
            const isToday = d.date === todayStr;
            const meta = dayTypeMeta(d.type);
            return (
              <button
                key={d.day}
                onClick={() => toggleDay(d.day, !done)}
                disabled={savingDay === d.day}
                className={`relative aspect-square rounded-lg border-2 flex flex-col items-center justify-center text-xs transition ${
                  done
                    ? 'border-emerald-500 bg-emerald-500/10'
                    : isToday
                    ? 'border-brand-500 bg-brand-50 dark:bg-brand-500/10'
                    : 'border-slate-200 dark:border-slate-700 hover:border-brand-500'
                }`}
                title={d.goal}
              >
                <span className="font-bold text-base">{d.day}</span>
                <span className="text-[10px] text-slate-500 truncate w-full px-1">
                  {meta.label}
                </span>
                {done && <span className="absolute top-1 right-1 text-emerald-500 text-[10px]">✓</span>}
                {isToday && !done && <span className="absolute top-1 right-1 text-brand-600 text-[10px]">●</span>}
              </button>
            );
          })}
        </div>
        <p className="text-xs text-slate-500 mt-2">Click a day to mark it complete.</p>
      </div>

      {/* Daily tasks list */}
      <div className="card p-5">
        <h2 className="font-semibold mb-3">📝 Day-by-Day Tasks</h2>
        <ol className="space-y-3">
          {plan.dailyPlan.map((d) => {
            const done = progressSet.has(d.day);
            const meta = dayTypeMeta(d.type);
            const isToday = d.date === todayStr;
            return (
              <li
                key={d.day}
                className={`rounded-lg border p-4 flex flex-col sm:flex-row gap-3 sm:items-center transition ${
                  done
                    ? 'border-emerald-300 bg-emerald-50 dark:bg-emerald-900/10 dark:border-emerald-800'
                    : isToday
                    ? 'border-brand-400 bg-brand-50 dark:bg-brand-500/5 dark:border-brand-700'
                    : 'border-slate-200 dark:border-slate-700'
                }`}
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-bold">Day {d.day}</span>
                    <span className="text-xs text-slate-500">{d.date}</span>
                    <span className={`text-xs px-2 py-0.5 rounded ${meta.cls}`}>{meta.label}</span>
                    <span className="text-xs text-slate-500">{d.hours}h</span>
                  </div>
                  {d.topics?.length > 0 && (
                    <ul className="mt-1 text-sm flex flex-wrap gap-1">
                      {d.topics.map((t, i) => (
                        <li key={i} className="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-700 text-xs">
                          {t}
                        </li>
                      ))}
                    </ul>
                  )}
                  {d.goal && <p className="text-xs text-slate-500 mt-1">🎯 {d.goal}</p>}
                </div>
                <button
                  onClick={() => toggleDay(d.day, !done)}
                  disabled={savingDay === d.day}
                  className={done ? 'btn-secondary text-sm' : 'btn-primary text-sm'}
                >
                  {savingDay === d.day ? '…' : done ? 'Undo' : 'Mark Done'}
                </button>
              </li>
            );
          })}
        </ol>
      </div>

      {/* Special days */}
      {(plan.revisionDays?.length || plan.mockTestDays?.length || plan.finalRevisionDay) && (
        <div className="grid sm:grid-cols-3 gap-3">
          <SmallCard title="🔁 Revision Days" items={plan.revisionDays} />
          <SmallCard title="📝 Mock Test Days" items={plan.mockTestDays} />
          <SmallCard title="🏁 Final Revision" items={plan.finalRevisionDay ? [plan.finalRevisionDay] : []} />
        </div>
      )}
    </div>
  );
}

function Kpi({ label, value, accent }) {
  const cls = {
    brand: 'text-brand-600 dark:text-brand-400',
    emerald: 'text-emerald-600 dark:text-emerald-400',
    amber: 'text-amber-600 dark:text-amber-400',
    rose: 'text-rose-600 dark:text-rose-400',
  }[accent] || 'text-brand-600';
  return (
    <div className="card p-4">
      <div className="text-xs uppercase text-slate-500">{label}</div>
      <div className={`text-2xl font-bold mt-1 ${cls}`}>{value}</div>
    </div>
  );
}

function SmallCard({ title, items }) {
  return (
    <div className="card p-4">
      <h3 className="text-sm font-semibold mb-2">{title}</h3>
      {items?.length ? (
        <div className="flex flex-wrap gap-1">
          {items.map((d, i) => (
            <span key={i} className="text-xs px-2 py-1 rounded bg-slate-100 dark:bg-slate-700">
              Day {d}
            </span>
          ))}
        </div>
      ) : (
        <p className="text-xs text-slate-500">None</p>
      )}
    </div>
  );
}
