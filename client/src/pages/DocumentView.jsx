import { useEffect, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import api from '../lib/api';
import Loader from '../components/Loader.jsx';
import { useLanguage } from '../context/LanguageContext.jsx';

const TABS = [
  { id: 'summary', label: '🧠 Summary' },
  { id: 'chat', label: '💬 Chat with PDF' },
  { id: 'flashcards', label: '🗂️ Flashcards' },
  { id: 'importance', label: '🎯 Exam Importance' },
  { id: 'lastnight', label: '🔥 Last Night Revision' },
];

function asPlainText(value) {
  if (value == null) return '';
  if (typeof value === 'string') return value.trim();
  if (Array.isArray(value)) return value.map((item) => asPlainText(item)).filter(Boolean).join('\n');
  if (typeof value === 'object') {
    return Object.entries(value)
      .map(([key, item]) => `**${key.replace(/_/g, ' ')}:** ${asPlainText(item)}`)
      .join('\n\n');
  }
  return String(value);
}

/** Turn Gemini JSON dumps into readable Markdown so Tamil stays inside the card. */
function coerceSummaryMarkdown(raw) {
  if (!raw) return '';
  const text = String(raw).trim();
  const cleaned = text
    .replace(/^```(?:json|markdown|md)?\s*/i, '')
    .replace(/```\s*$/i, '')
    .trim();
  const first = cleaned.indexOf('{');
  const last = cleaned.lastIndexOf('}');
  const looksLikeJson =
    first !== -1 &&
    last > first &&
    /"(overview|key_points|keyPoints|quick_revision|important_definitions)/.test(cleaned);

  if (looksLikeJson) {
    try {
      const jsonStr = cleaned
        .slice(first, last + 1)
        .replace(/[\u201C\u201D]/g, '"')
        .replace(/,\s*([}\]])/g, '$1');
      const obj = JSON.parse(jsonStr);
      if (obj && typeof obj === 'object') {
        const lines = [];
        if (obj.overview) lines.push('## Overview', '', asPlainText(obj.overview), '');
        const points = obj.key_points || obj.keyPoints;
        if (Array.isArray(points) && points.length) {
          lines.push('## Key points', '');
          points.forEach((point) => lines.push(`- ${asPlainText(point)}`));
          lines.push('');
        } else if (typeof points === 'string' && points.trim()) {
          lines.push('## Key points', '', points, '');
        }
        const defs =
          obj.important_definitions_formulas ||
          obj.importantDefinitionsFormulas ||
          obj.definitions;
        if (defs) {
          lines.push('## Definitions / formulas', '');
          if (typeof defs === 'object' && !Array.isArray(defs)) {
            if (defs.definitions) {
              lines.push('**Definitions:**', '', asPlainText(defs.definitions), '');
            }
            if (defs.formulas) {
              lines.push('**Formulas:**', '', asPlainText(defs.formulas), '');
            }
            if (!defs.definitions && !defs.formulas) lines.push(asPlainText(defs), '');
          } else {
            lines.push(asPlainText(defs), '');
          }
        }
        const quick = obj.quick_revision || obj.quickRevision;
        if (quick) lines.push('## Quick revision', '', asPlainText(quick));
        if (lines.length) return lines.join('\n');
      }
    } catch {
      // Keep the original text if JSON is malformed.
    }
  }
  return text;
}

export default function DocumentView() {
  const { id } = useParams();
  const [doc, setDoc] = useState(null);
  const [tab, setTab] = useState('summary');
  const { lang } = useLanguage();

  // Remember which tabs the user has opened. Once a panel has been visited
  // it stays mounted (just hidden via CSS) so in-flight AI requests keep
  // running and per-tab state — chat messages, generated flashcards, etc.
  // — survives when the user switches modules and comes back.
  const [visited, setVisited] = useState(() => new Set(['summary']));

  useEffect(() => {
    setVisited((prev) => (prev.has(tab) ? prev : new Set(prev).add(tab)));
  }, [tab]);

  useEffect(() => {
    api.get(`/documents/${id}`).then(({ data }) => setDoc(data.document));
  }, [id]);

  if (!doc) return <Loader label="Loading document…" />;

  return (
    <div className="min-w-0 max-w-full overflow-x-hidden">
      <div className="flex items-start justify-between mb-4 gap-3 min-w-0">
        <div className="min-w-0">
          <h1 className="text-2xl font-bold break-words">{doc.title}</h1>
          <p className="text-sm text-slate-500">
            {doc.pages} pages · uploaded {new Date(doc.createdAt).toLocaleString()}
          </p>
        </div>
        <Link to={`/documents/${id}/quiz`} className="btn-primary">
          🎯 Start Quiz
        </Link>
      </div>

      <div className="flex gap-2 border-b border-slate-200 dark:border-slate-700 mb-4 overflow-x-auto">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`px-4 py-2 text-sm font-medium border-b-2 whitespace-nowrap ${
              tab === t.id
                ? 'border-brand-500 text-brand-600'
                : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Each panel is mounted lazily on first visit and then kept alive.
          `hidden` hides the inactive one without unmounting it, preserving
          state and letting any in-flight AI request keep running. */}
      {visited.has('summary') && (
        <div hidden={tab !== 'summary'} className="min-w-0 max-w-full">
          <SummaryPanel id={id} lang={lang} />
        </div>
      )}
      {visited.has('chat') && (
        <div hidden={tab !== 'chat'} className="min-w-0 max-w-full">
          <ChatPanel id={id} lang={lang} />
        </div>
      )}
      {visited.has('flashcards') && (
        <div hidden={tab !== 'flashcards'} className="min-w-0 max-w-full">
          <FlashcardsPanel id={id} lang={lang} />
        </div>
      )}
      {visited.has('importance') && (
        <div hidden={tab !== 'importance'} className="min-w-0 max-w-full">
          <ExamImportancePanel id={id} lang={lang} />
        </div>
      )}
      {visited.has('lastnight') && (
        <div hidden={tab !== 'lastnight'} className="min-w-0 max-w-full">
          <LastNightPanel id={id} title={doc.title} lang={lang} />
        </div>
      )}
    </div>
  );
}

function SummaryPanel({ id, lang }) {
  const [summary, setSummary] = useState('');
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');

  const load = async (refresh = false) => {
    setLoading(true);
    setErr('');
    try {
      const params = new URLSearchParams({ lang });
      if (refresh) params.set('refresh', '1');
      const { data } = await api.get(`/ai/${id}/summary?${params}`);
      setSummary(data.summary);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Failed to generate summary');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, lang]);

  return (
    <div className="card p-6 overflow-hidden min-w-0 max-w-full">
      <div className="flex justify-end mb-3">
        <button onClick={() => load(true)} className="btn-secondary text-sm" disabled={loading}>
          🔄 Regenerate
        </button>
      </div>
      {loading ? (
        <Loader label="Generating summary…" />
      ) : err ? (
        <div className="text-red-600 text-sm">{err}</div>
      ) : (
        <article className="prose-doc min-w-0 max-w-full overflow-hidden">
          <ReactMarkdown>{coerceSummaryMarkdown(summary)}</ReactMarkdown>
        </article>
      )}
    </div>
  );
}

function ChatPanel({ id, lang }) {
  const { setLang, languages } = useLanguage();
  const greetings = {
    en: 'Hi! Ask me anything about this document.',
    ta: 'வணக்கம்! இந்த ஆவணம் பற்றி எதையும் என்னிடம் கேளுங்கள்.',
    tg: 'Vanakkam! 😊 Inda PDF-a pathi enna doubt irundhalum free-aa ketkalam — Tanglish-la pesalam!',
  };
  const placeholders = {
    en: 'Ask a question from this PDF…',
    ta: 'இந்த PDF-ல் இருந்து கேள்வி கேளுங்கள்…',
    tg: 'Type pannu Tanglish-la… e.g. "deadlock-na enna?"',
  };
  const hints = {
    en: '💡 Tip: use the language selector on the right to chat in Tamil or Tanglish.',
    ta: '💡 குறிப்பு: வலதுபுறம் உள்ள மொழி தேர்வை மாற்றி தமிழ்/Tanglish-ல் கேட்கலாம்.',
    tg: '💡 Tip: "deadlock-na enna?", "5 mark ku enna padikkanum?" madhiri ketkalam.',
  };

  const [messages, setMessages] = useState([
    { role: 'assistant', content: greetings[lang] || greetings.en },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);
  // Holds the AbortController for the currently in-flight AI request so a
  // newer question can cancel the older one and be answered together.
  const abortRef = useRef(null);

  // Refresh greeting when user changes the language (but keep history if any)
  useEffect(() => {
    setMessages((m) =>
      m.length <= 1
        ? [{ role: 'assistant', content: greetings[lang] || greetings.en }]
        : m
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lang]);

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [messages, loading]);

  const send = async (e) => {
    e.preventDefault();
    const q = input.trim();
    if (!q) return;
    setInput('');

    // Append the new user message and use that same snapshot to compute
    // which questions still need an answer (all trailing user messages).
    const nextMessages = [...messages, { role: 'user', content: q }];
    setMessages(nextMessages);

    // Cancel any in-flight request — we'll fire a new one that covers
    // both the previous unanswered question(s) AND this new one.
    abortRef.current?.abort();

    // Collect every user message after the most recent assistant reply.
    const unanswered = [];
    for (let i = nextMessages.length - 1; i >= 0; i--) {
      if (nextMessages[i].role === 'assistant') break;
      unanswered.unshift(nextMessages[i].content);
    }

    // If the user sent multiple prompts back-to-back, ask the AI to
    // address all of them in a single reply.
    const combinedQuestion =
      unanswered.length > 1
        ? `Please answer the following ${unanswered.length} questions together in one reply:\n` +
          unanswered.map((u, i) => `${i + 1}. ${u}`).join('\n')
        : unanswered[0];

    // History = everything before the still-unanswered user questions.
    const history = nextMessages
      .slice(0, nextMessages.length - unanswered.length)
      .slice(-6);

    const controller = new AbortController();
    abortRef.current = controller;
    setLoading(true);

    try {
      const { data } = await api.post(
        `/ai/${id}/chat?lang=${lang}`,
        { question: combinedQuestion, history, lang },
        { signal: controller.signal }
      );
      setMessages((m) => [...m, { role: 'assistant', content: data.answer }]);
    } catch (err) {
      // Silently ignore aborts — a newer request is already handling this.
      if (
        err?.name === 'CanceledError' ||
        err?.code === 'ERR_CANCELED' ||
        controller.signal.aborted
      ) {
        return;
      }
      setMessages((m) => [
        ...m,
        {
          role: 'assistant',
          content: '⚠️ ' + (err?.response?.data?.message || 'AI error'),
        },
      ]);
    } finally {
      // Only the most recent request should clear the loading state.
      if (abortRef.current === controller) {
        setLoading(false);
        abortRef.current = null;
      }
    }
  };

  return (
    <div className="card flex flex-col h-[600px]">
      <div className="px-4 py-2 border-b border-slate-200 dark:border-slate-700 text-xs text-slate-500 flex items-center justify-between gap-2">
        <span>{hints[lang] || hints.en}</span>
        <select
          value={lang}
          onChange={(e) => setLang(e.target.value)}
          className="input w-auto py-1 text-xs"
          title="Chat language"
        >
          {languages.map((l) => (
            <option key={l.code} value={l.code}>
              {l.flag} {l.label}
            </option>
          ))}
        </select>
      </div>
      <div ref={scrollRef} className="flex-1 overflow-y-auto scroll-slim p-4 space-y-3">
        {messages.map((m, i) => (
          <div
            key={i}
            className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] min-w-0 rounded-2xl px-4 py-2 text-sm break-words overflow-hidden ${
                m.role === 'user'
                  ? 'bg-brand-500 text-white'
                  : 'bg-slate-100 dark:bg-slate-700 text-slate-800 dark:text-slate-100'
              }`}
            >
              {m.role === 'assistant' ? (
                <article className="prose-doc text-sm min-w-0">
                  <ReactMarkdown>{m.content}</ReactMarkdown>
                </article>
              ) : (
                <span className="break-words whitespace-pre-wrap">{m.content}</span>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-slate-100 dark:bg-slate-700 rounded-2xl px-4 py-3">
              <Loader label="AI is typing" />
            </div>
          </div>
        )}
      </div>
      <form onSubmit={send} className="border-t border-slate-200 dark:border-slate-700 p-3 flex gap-2">
        <input
          className="input"
          placeholder={placeholders[lang] || placeholders.en}
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <button disabled={!input.trim()} className="btn-primary">
          {lang === 'tg' ? 'Anuppu' : lang === 'ta' ? 'அனுப்பு' : 'Send'}
        </button>
      </form>
    </div>
  );
}

function FlashcardsPanel({ id, lang }) {
  const [cards, setCards] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');
  const [flipped, setFlipped] = useState({});

  const load = async () => {
    setLoading(true);
    setErr('');
    setFlipped({});
    try {
      const { data } = await api.get(`/ai/${id}/flashcards?count=10&lang=${lang}`);
      setCards(data.flashcards || []);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Failed to generate flashcards');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, lang]);

  if (loading) return <Loader label="Generating flashcards…" />;
  if (err) return <div className="text-red-600 text-sm">{err}</div>;

  return (
    <div>
      <div className="flex justify-end mb-3">
        <button onClick={load} className="btn-secondary text-sm">
          🔄 Regenerate
        </button>
      </div>
      <div className="grid sm:grid-cols-2 gap-4">
        {cards.map((c, i) => (
          <button
            key={i}
            onClick={() => setFlipped((f) => ({ ...f, [i]: !f[i] }))}
            className="card p-5 text-left min-h-[140px] min-w-0 overflow-hidden hover:border-brand-500 transition"
          >
            <div className="text-xs uppercase text-slate-400 mb-1">
              {flipped[i] ? 'Answer' : 'Question'}
            </div>
            <div className="font-medium break-words">{flipped[i] ? c.back : c.front}</div>
            <div className="text-xs text-slate-400 mt-3">Click to flip</div>
          </button>
        ))}
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Exam Importance Predictor
// ---------------------------------------------------------------------------
function importanceTier(score) {
  if (score >= 90) return { label: 'Critical', color: 'rose', cls: 'bg-rose-500 text-white', ring: 'ring-rose-500/40', text: 'text-rose-600 dark:text-rose-400' };
  if (score >= 70) return { label: 'Important', color: 'amber', cls: 'bg-amber-500 text-white', ring: 'ring-amber-500/40', text: 'text-amber-600 dark:text-amber-400' };
  if (score >= 50) return { label: 'Moderate', color: 'brand', cls: 'bg-brand-500 text-white', ring: 'ring-brand-500/40', text: 'text-brand-600 dark:text-brand-400' };
  return { label: 'Low', color: 'slate', cls: 'bg-slate-400 text-white', ring: 'ring-slate-400/40', text: 'text-slate-500' };
}

function probabilityBadge(p) {
  const map = {
    'Very High': 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300',
    High: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
    Medium: 'bg-brand-50 text-brand-700 dark:bg-brand-500/10 dark:text-brand-300',
    Low: 'bg-slate-100 text-slate-600 dark:bg-slate-700 dark:text-slate-300',
  };
  return map[p] || map.Medium;
}

function difficultyBadge(d) {
  const map = {
    Easy: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300',
    Medium: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
    Hard: 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300',
  };
  return map[d] || map.Medium;
}

function ExamImportancePanel({ id, lang }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');

  const load = async (refresh = false) => {
    setLoading(true);
    setErr('');
    try {
      const params = new URLSearchParams({ lang });
      if (refresh) params.set('refresh', '1');
      const { data: payload } = await api.get(`/ai/${id}/exam-importance?${params}`);
      setData(payload);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Failed to predict exam importance');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, lang]);

  if (loading) return <Loader label="Analyzing exam importance…" />;
  if (err) return <div className="text-red-600 text-sm">{err}</div>;
  if (!data) return null;

  const topics = (data.topics || []).slice().sort(
    (a, b) => (b.importanceScore || 0) - (a.importanceScore || 0)
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold">🎯 Exam Importance Predictor</h2>
          <p className="text-sm text-slate-500">
            AI-predicted likelihood of each topic appearing in your exam.
            {data.cached && <span className="ml-2 text-xs text-emerald-500">· cached</span>}
          </p>
        </div>
        <button onClick={() => load(true)} className="btn-secondary text-sm">
          🔄 Regenerate
        </button>
      </div>

      {/* Color legend */}
      <div className="card p-4 flex flex-wrap gap-3 text-xs">
        <Legend color="bg-rose-500" label="90+ Critical" />
        <Legend color="bg-amber-500" label="70+ Important" />
        <Legend color="bg-brand-500" label="50+ Moderate" />
        <Legend color="bg-slate-400" label="<50 Low" />
      </div>

      {/* Topic cards */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {topics.map((t, i) => {
          const tier = importanceTier(t.importanceScore || 0);
          return (
            <div key={i} className={`card p-5 ring-1 min-w-0 overflow-hidden ${tier.ring}`}>
              <div className="flex items-start justify-between gap-2 mb-2">
                <h3 className="font-semibold leading-snug break-words min-w-0">{t.topic}</h3>
                <span className={`text-xs px-2 py-1 rounded-full font-semibold ${tier.cls}`}>
                  {tier.label}
                </span>
              </div>
              <div className="flex items-end gap-3 mb-3">
                <div className={`text-3xl font-bold ${tier.text}`}>{t.importanceScore}</div>
                <div className="text-xs text-slate-500 mb-1">/100 importance</div>
              </div>
              <div className="h-2 bg-slate-200 dark:bg-slate-700 rounded mb-3 overflow-hidden">
                <div
                  className={`h-2 ${tier.cls} transition-all`}
                  style={{ width: `${Math.min(100, t.importanceScore || 0)}%` }}
                />
              </div>
              <div className="flex flex-wrap gap-2 mb-3">
                <span className={`text-xs px-2 py-0.5 rounded ${difficultyBadge(t.difficulty)}`}>
                  {t.difficulty || 'Medium'}
                </span>
                <span className={`text-xs px-2 py-0.5 rounded ${probabilityBadge(t.examProbability)}`}>
                  📈 {t.examProbability || 'Medium'}
                </span>
              </div>
              <p className="text-xs text-slate-500 leading-relaxed break-words">{t.reason}</p>
            </div>
          );
        })}
      </div>

      {/* Must / Optional study */}
      <div className="grid sm:grid-cols-2 gap-4">
        <div className="card p-5 border-l-4 border-rose-500">
          <h3 className="font-semibold mb-2">🔥 Must Study</h3>
          {data.mustStudy?.length ? (
            <ul className="text-sm space-y-1 list-disc pl-5 break-words">
              {data.mustStudy.map((s, i) => <li key={i} className="break-words">{s}</li>)}
            </ul>
          ) : <p className="text-xs text-slate-500">No items.</p>}
        </div>
        <div className="card p-5 border-l-4 border-slate-400">
          <h3 className="font-semibold mb-2">💤 Optional Study</h3>
          {data.optionalStudy?.length ? (
            <ul className="text-sm space-y-1 list-disc pl-5 break-words">
              {data.optionalStudy.map((s, i) => <li key={i} className="break-words">{s}</li>)}
            </ul>
          ) : <p className="text-xs text-slate-500">No items.</p>}
        </div>
      </div>

      {/* Expected questions */}
      <div className="grid md:grid-cols-2 gap-4">
        <ExpectedQuestionsCard label="2-Mark Questions" emoji="📝" tone="brand" items={data.expected2MarkQuestions} />
        <ExpectedQuestionsCard label="5-Mark Questions" emoji="📚" tone="amber" items={data.expected5MarkQuestions} />
        <ExpectedQuestionsCard label="10-Mark Questions" emoji="🧠" tone="rose" items={data.expected10MarkQuestions} />
        <ExpectedQuestionsCard label="16-Mark Questions" emoji="🏆" tone="emerald" items={data.expected16MarkQuestions} />
      </div>

      {/* Revision priority */}
      {data.revisionPriority?.length > 0 && (
        <div className="card p-5">
          <h3 className="font-semibold mb-3">🗒️ Revision Priority Order</h3>
          <ol className="text-sm space-y-1 list-decimal pl-6 break-words">
            {data.revisionPriority.map((s, i) => <li key={i} className="break-words">{s}</li>)}
          </ol>
        </div>
      )}
    </div>
  );
}

function Legend({ color, label }) {
  return (
    <span className="inline-flex items-center gap-2">
      <span className={`inline-block w-3 h-3 rounded-full ${color}`} />
      <span className="text-slate-600 dark:text-slate-300">{label}</span>
    </span>
  );
}

function ExpectedQuestionsCard({ label, emoji, tone, items = [] }) {
  const toneCls = {
    brand: 'border-brand-500',
    amber: 'border-amber-500',
    rose: 'border-rose-500',
    emerald: 'border-emerald-500',
  }[tone] || 'border-brand-500';
  return (
    <div className={`card p-5 border-l-4 ${toneCls}`}>
      <h3 className="font-semibold mb-2">{emoji} {label}</h3>
      {items?.length ? (
        <ul className="text-sm space-y-1 list-disc pl-5 break-words">
          {items.map((q, i) => <li key={i} className="break-words">{q}</li>)}
        </ul>
      ) : <p className="text-xs text-slate-500">No expected questions in this category.</p>}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Last Night Study Mode
// ---------------------------------------------------------------------------
function LastNightPanel({ id, title, lang }) {
  const [duration, setDuration] = useState(60);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');

  const load = async (refresh = false, dur = duration) => {
    setLoading(true);
    setErr('');
    try {
      const params = new URLSearchParams({ duration: dur, lang });
      if (refresh) params.set('refresh', '1');
      const { data: payload } = await api.get(`/ai/${id}/last-night?${params}`);
      setData(payload);
    } catch (e) {
      setErr(e?.response?.data?.message || 'Failed to generate revision plan');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, lang]);

  const onDurationChange = (n) => {
    setDuration(n);
    load(false, n);
  };

  return (
    <div className="space-y-6 print-area">
      <div className="flex flex-wrap items-center justify-between gap-3 print:hidden">
        <div>
          <h2 className="text-xl font-bold">🔥 Last Night Revision</h2>
          <p className="text-sm text-slate-500">
            Compressed plan to maximise marks per minute.
            {data?.cached && <span className="ml-2 text-xs text-emerald-500">· cached</span>}
          </p>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <select
            value={duration}
            onChange={(e) => onDurationChange(+e.target.value)}
            className="input w-auto"
            disabled={loading}
          >
            <option value={30}>30 mins</option>
            <option value={60}>1 hour</option>
            <option value={120}>2 hours</option>
            <option value={240}>4 hours</option>
          </select>
          <button onClick={() => load(true)} className="btn-secondary text-sm" disabled={loading}>
            🔄 Regenerate
          </button>
          <button onClick={() => window.print()} className="btn-primary text-sm" disabled={loading || !data}>
            📄 Export PDF
          </button>
        </div>
      </div>

      {/* Print header (only visible on print) */}
      <div className="hidden print:block mb-4">
        <h1 className="text-2xl font-bold">{title} — Last Night Revision</h1>
        <p className="text-sm">Duration: {data?.duration} minutes · Generated by AI Study Generator</p>
      </div>

      {loading ? (
        <Loader label="Crafting tonight's plan…" />
      ) : err ? (
        <div className="text-red-600 text-sm">{err}</div>
      ) : !data ? null : (
        <>
          <div className="card p-5 bg-gradient-to-r from-rose-500/10 via-amber-500/10 to-brand-500/10">
            <div className="flex items-center gap-3 flex-wrap">
              <span className="text-3xl">⏰</span>
              <div>
                <div className="text-xs uppercase text-slate-500">Tonight's Sprint</div>
                <div className="text-xl font-bold">{data.duration} minutes</div>
              </div>
              <div className="flex-1" />
              <div className="text-xs text-slate-500">
                {(data.mustKnowConcepts?.length || 0)} concepts ·
                {' '}{(data.criticalDefinitions?.length || 0)} definitions ·
                {' '}{(data.importantFormulas?.length || 0)} formulas
              </div>
            </div>
          </div>

          <Section title="🧠 Must-Know Concepts" items={data.mustKnowConcepts} render={(c) => (
            <div>
              <div className="font-semibold break-words">{c.concept}</div>
              <p className="text-sm text-slate-600 dark:text-slate-300 mt-1 break-words">{c.summary}</p>
              {c.whyItMatters && (
                <p className="text-xs text-amber-600 dark:text-amber-400 mt-1">★ {c.whyItMatters}</p>
              )}
            </div>
          )} />

          <Section title="📖 Critical Definitions" items={data.criticalDefinitions} render={(d) => (
            <div>
              <div className="font-semibold">{d.term}</div>
              <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">{d.definition}</p>
            </div>
          )} />

          <Section title="🧮 Important Formulas" items={data.importantFormulas} render={(f) => (
            <div>
              <div className="font-semibold">{f.name}</div>
              <code className="block text-sm bg-slate-100 dark:bg-slate-700 rounded px-2 py-1 my-1 font-mono break-words whitespace-pre-wrap">
                {f.formula}
              </code>
              {f.use && <p className="text-xs text-slate-500">When: {f.use}</p>}
            </div>
          )} />

          <Section title="❓ High-Probability Questions" items={data.highProbabilityQuestions} render={(q) => (
            <div>
              <div className="font-semibold">Q: {q.question}</div>
              {q.answerHint && (
                <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">💡 {q.answerHint}</p>
              )}
            </div>
          )} />

          <Section title="🎩 Memory Tricks" items={data.memoryTricks} render={(m) => (
            <div>
              <div className="font-semibold">{m.topic}</div>
              <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">🪄 {m.trick}</p>
            </div>
          )} />

          {/* Revision Plan timeline */}
          {data.revisionPlan?.length > 0 && (
            <div className="card p-5">
              <h3 className="font-semibold mb-3">⏳ Revision Timeline</h3>
              <ol className="relative border-l-2 border-brand-500/30 ml-3 space-y-4">
                {data.revisionPlan.map((b, i) => (
                  <li key={i} className="ml-4">
                    <span className="absolute -left-[9px] w-4 h-4 rounded-full bg-brand-500 ring-4 ring-white dark:ring-slate-900" />
                    <div className="text-xs uppercase text-brand-600 font-semibold">{b.timeBlock}</div>
                    <div className="text-sm mt-0.5">{b.task}</div>
                  </li>
                ))}
              </ol>
            </div>
          )}
        </>
      )}
    </div>
  );
}

function Section({ title, items, render }) {
  if (!items?.length) return null;
  return (
    <div className="card p-5">
      <h3 className="font-semibold mb-3">{title}</h3>
      <div className="grid md:grid-cols-2 gap-3">
        {items.map((it, i) => (
          <div key={i} className="rounded-lg border border-slate-200 dark:border-slate-700 p-3 min-w-0 overflow-hidden break-words">
            {render(it)}
          </div>
        ))}
      </div>
    </div>
  );
}
