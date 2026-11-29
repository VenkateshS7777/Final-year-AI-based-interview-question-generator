# 📘 AI Study Material Generator

> **MCA Final Year Project** — A full-stack web application that turns any PDF (notes, textbooks, slides) into a complete AI-powered study suite: **summaries**, **MCQs**, **flashcards**, a **Chat-with-PDF tutor**, an **Exam Importance Predictor**, a **Last-Night Revision Mode**, a **personalized Study Planner**, and a **quiz analytics dashboard** — all available in **English, Tamil (தமிழ்) and Tanglish**.
>
> Built **entirely on the free tier** of Google Gemini — no paid API credits required.

---

## ✨ Features

| # | Module | What it does | AI? |
|---|---|---|---|
| 1 | 🔐 **Login / Register** | JWT auth (7-day expiry), bcrypt password hashing, auto-logout on 401 | – |
| 2 | 📄 **PDF Upload** | Drag-style picker, in-memory parsing with `pdf-parse`, 15 MB cap, MIME + extension validation | – |
| 3 | 🧠 **AI Summary** | Overview + 8–12 key points + definitions + 5-sentence "quick revision" block in Markdown. Cached per language. | ✅ Gemini |
| 4 | ❓ **MCQ Generator** | 5 / 10 / 15 / 20 questions with 4 options, correct answer, and per-question explanation | ✅ Gemini |
| 5 | 🗂️ **Flashcards** | 10 AI-generated Q/A cards with click-to-flip animation | ✅ Gemini |
| 6 | 💬 **Chat with PDF** | Doc-scoped tutor with rolling 6-message history, length-aware answers, Tanglish input understanding. **Non-blocking send** — users can type new questions while the AI is still answering; unanswered prompts are automatically coalesced into one follow-up so nothing is lost. Slim modern scrollbar. | ✅ Gemini |
| 7 | 🎯 **Exam Importance Predictor** | Ranks 6–12 topics by importance (0–100), classifies difficulty, predicts 2/5/10/16-mark questions, builds a revision priority list | ✅ Gemini |
| 8 | 🔥 **Last Night Revision Mode** | Time-boxed cram plan (30 / 60 / 120 / 240 min): must-know concepts, definitions, formulas, high-probability questions, memory tricks and a minute-by-minute timeline. **Print/PDF export ready.** | ✅ Gemini |
| 9 | 📅 **AI Study Planner** | Day-by-day plan from exam date + daily hours + confidence; calendar grid with completion tracking, readiness KPIs, AI completion probability | ✅ Gemini |
| 10 | 🧪 **Quiz Engine** | Sticky progress bar, configurable question count, server-side grading, attempt history, click-to-review per question | – |
| 11 | 🎯 **AI Quiz Analysis** | Post-quiz verdict + strengths + weaknesses + 3 tips + motivation (best-effort with static fallback) | ✅ Gemini |
| 12 | 📊 **Quiz Analytics Dashboard** | Total/avg/best score KPIs, Recharts line chart, attempt history table with deep-link review | – |
| 13 | 🌐 **Multi-language** | UI + AI output in **English / Tamil / Tanglish**, plus Tanglish *input* understanding for chat | ✅ Gemini |
| 14 | 🌙 **Dark Mode + Responsive UI** | Tailwind design system, sticky topbar, mobile-friendly grid | – |
| 15 | 🛡️ **Self-healing backend** | DB-readiness gate, fast-fail 503s, exponential auto-reconnect, DNS hardening for restrictive ISPs | – |
| 16 | 🔀 **Multi-Account Gemini Failover** | Configure multiple keys from separate Google accounts. When one account hits its per-day quota, the backend transparently switches to the next — users see no interruption. Per-`(account, model)` daily-quota tracking avoids wasted retries. Supports both legacy `AIzaSy…` standard keys **and** the new `AQ.…` auth-key format (routed via direct REST with `x-goog-api-key` header, since the old SDK only supports URL-param auth). | ✅ Gemini |
| 17 | 🗂️ **Persistent Tab State** | On `DocumentView`, panels are lazy-mounted then kept alive via the `hidden` attribute. An in-progress AI request on Chat continues while the user hops to Flashcards or Exam Importance — return to the tab and the answer is already there. | – |

---

## 🧱 Tech Stack

| Layer | Tools |
|---|---|
| Frontend | **React 18.3**, **Vite 5.3**, **Tailwind CSS 3.4**, **React Router 6.26**, **Axios 1.7**, `react-markdown 9.0`, **Recharts 2.12** |
| Backend | **Node.js 18+**, **Express 4.19**, **JWT 9.0**, **bcryptjs 2.4**, **Multer 1.4** (memory storage), **dotenv 16.4** |
| Database | **MongoDB Atlas** (M0 free tier) via **Mongoose 9.6** |
| AI | **Google Gemini** — `@google/generative-ai@0.21.0` for legacy `AIzaSy…` keys **+ direct `fetch` REST** (`x-goog-api-key` header) for new `AQ.…` auth keys. **Multi-account pool** with per-model per-account daily-quota tracking and a 5-model fallback chain (`gemini-2.0-flash-lite` → `gemini-2.5-flash-lite` → `gemini-2.0-flash` → `gemini-2.5-flash`). |
| PDF | `pdf-parse 1.1` (pure-JS, no native deps) |
| Hosting (suggested) | **Vercel** (frontend) + **Render** (backend) + **Atlas** (DB) |

Total cost: **₹0**.

---

## 📁 Project Structure

```
Final year AI based interview question generator/
├── client/                              # React + Vite frontend
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js               # Custom `brand` palette + dark mode
│   ├── postcss.config.js
│   ├── vite.config.js                   # Proxies /api → http://localhost:5000
│   └── src/
│       ├── main.jsx                     # Mounts ThemeProvider → LanguageProvider → AuthProvider
│       ├── App.jsx                      # Router with PrivateRoute guard
│       ├── index.css                    # Tailwind + design system + typing-dot animation
│       ├── lib/api.js                   # Axios instance with JWT injection + 401 auto-logout
│       ├── context/
│       │   ├── AuthContext.jsx          # token + user, persisted to localStorage
│       │   ├── ThemeContext.jsx         # light/dark toggle, persisted
│       │   └── LanguageContext.jsx      # en / ta / tg selector, persisted
│       ├── components/
│       │   ├── Layout.jsx               # Sticky topbar: nav, language picker, theme toggle, logout
│       │   └── Loader.jsx               # Typing-dots loading indicator
│       └── pages/
│           ├── Landing.jsx              # Marketing page (shown when logged out)
│           ├── Login.jsx · Register.jsx
│           ├── Dashboard.jsx            # Document grid + delete + open + quiz shortcuts
│           ├── Upload.jsx               # File picker + live upload progress
│           ├── DocumentView.jsx         # 5-tab interface (Summary / Chat / Flashcards / Importance / Last Night)
│           ├── Quiz.jsx                 # MCQ runner + ResultCard (reused on AttemptDetail)
│           ├── QuizStats.jsx            # KPIs + Recharts line chart + history table
│           ├── AttemptDetail.jsx        # Re-renders ResultCard for any past attempt
│           ├── StudyPlanner.jsx         # Create plan + list existing plans
│           └── StudyPlanDetail.jsx      # Calendar grid, daily tasks, readiness KPIs, progress toggling
│
├── server/                              # Node.js + Express backend
│   ├── .env.example
│   ├── package.json
│   └── src/
│       ├── app.js                       # Express bootstrap, DNS hardening, DB self-healing, 503 gate
│       ├── middleware/auth.js           # JWT auth guard (Bearer token)
│       ├── models/
│       │   ├── User.js                  # name / email (unique) / password (bcrypt)
│       │   ├── Document.js              # text + cached summary + examImportance + lastNight (per-lang)
│       │   ├── QuizAttempt.js           # graded details + AI analysis
│       │   └── StudyPlan.js             # dailyPlan, progress[], completion %
│       ├── services/
│       │   ├── pdfService.js            # In-memory pdf-parse extraction
│       │   └── geminiService.js         # 7 AI features + 5-model fallback + JSON hardening
│       ├── controllers/
│       │   ├── authController.js        # register / login / me
│       │   ├── documentController.js    # upload / list / get / delete
│       │   ├── aiController.js          # summary, mcqs, flashcards, chat, exam-importance,
│       │   │                            # last-night, study-plan CRUD
│       │   └── quizController.js        # submit (grade + AI analysis) / history / stats / attempt
│       └── routes/
│           ├── authRoutes.js
│           ├── documentRoutes.js        # multer memory-storage, 15 MB cap, PDF MIME filter
│           ├── aiRoutes.js              # All /api/ai/* including study-planner
│           └── quizRoutes.js
│
└── README.md
```

---

## 🚀 Quick Start (Local)

### Prerequisites
- **Node.js 18+** and **npm**
- A **MongoDB** connection string — either:
  - Free **MongoDB Atlas** cluster: https://www.mongodb.com/cloud/atlas/register
  - Or local MongoDB running on `mongodb://127.0.0.1:27017`
- A **free Gemini API key**: https://aistudio.google.com/app/apikey

### 1. Clone / open this folder

```powershell
cd "Final year AI based interview question generator"
```

### 2. Backend setup

```powershell
cd server
npm install
Copy-Item .env.example .env
# Open .env and paste your GEMINI_API_KEY + MONGO_URI
npm run dev
```

Server runs on **http://localhost:5000**.

### 3. Frontend setup (new terminal)

```powershell
cd client
npm install
npm run dev
```

Open **http://localhost:5173** — the Vite dev server proxies `/api/*` to the backend.

### 4. Use it
1. Register an account
2. Upload a PDF (lecture notes work great)
3. View the AI Summary, ask questions in the Chat tab, or jump straight to a Quiz
4. Check your performance under **Stats**

---

## 🔑 Environment Variables (`server/.env`)

```env
PORT=5000
MONGO_URI=mongodb+srv://<user>:<pass>@cluster0.xxxxx.mongodb.net/ai_study_generator
JWT_SECRET=replace_with_a_long_random_string_at_least_32_chars
JWT_EXPIRES_IN=7d

# Primary Gemini key. Two formats are supported:
#   Auth key    → starts with "AQ."       (current AI Studio format)
#   Standard    → starts with "AIzaSy"    (legacy, deprecated Sept 2026)
GEMINI_API_KEY=AQ.Ab8...your_key...
GEMINI_MODEL=gemini-2.0-flash-lite

# Optional: extra keys from OTHER Google accounts for automatic per-day failover.
# When account #1 exhausts its daily free-tier quota, the backend silently
# rotates to account #2 (etc.) without any user interruption.
# GEMINI_API_KEY_2=AIza...second_account_key...
# GEMINI_API_KEY_3=AQ....third_account_key...

# OR use a single comma-separated list (takes precedence over the numbered vars):
# GEMINI_API_KEYS=key1,key2,key3
```

> **Where to get a free Gemini key:** Visit [Google AI Studio](https://aistudio.google.com/apikey) → "Create API key". All newly created AI Studio keys are now **auth keys** (`AQ.…`). The old **standard keys** (`AIzaSy…`) continue to work but Google will reject unrestricted standard keys after June 2026 and all standard keys by Sept 2026. This project supports both formats transparently. If a key's daily quota is exhausted, the backend automatically retries with the other models in the fallback chain and, failing that, with the next configured account.

---

## 🔌 API Reference

All `/api/documents`, `/api/ai` and `/api/quiz` endpoints require an `Authorization: Bearer <token>` header.

> **Built-in fast-fail**: If MongoDB isn't connected, every `/api/*` call returns **HTTP 503** with `{ message, db, dbError }` instead of buffering for 10s. Hit `GET /` to inspect live DB status and the most recent connection error.

### System
| Method | Endpoint | Description |
|---|---|---|
| GET  | `/` | Liveness + DB status: `{ ok, name, db, dbError? }` |

### Auth
| Method | Endpoint | Body | Returns |
|---|---|---|---|
| POST | `/api/auth/register` | `{ name, email, password }` (min 6 chars) | `{ token, user }` |
| POST | `/api/auth/login` | `{ email, password }` | `{ token, user }` |
| GET  | `/api/auth/me` | – | `{ user }` |

### Documents
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/documents/upload` | Multipart `file` (PDF, ≤15 MB) + optional `title` |
| GET  | `/api/documents` | List the user's documents (id, title, pages, createdAt, summary preview) |
| GET  | `/api/documents/:id` | Document details + 2 KB text preview |
| DELETE | `/api/documents/:id` | Delete document |

### AI — Document-scoped
All accept `?lang=en|ta|tg` to control AI output language.

| Method | Endpoint | Description |
|---|---|---|
| GET  | `/api/ai/:id/summary?refresh=1` | Markdown summary (cached on `Document.summary` per language) |
| GET  | `/api/ai/:id/mcqs?count=10` | `{ questions: [{ question, options[], answer, explanation }] }`, 3 ≤ count ≤ 20 |
| GET  | `/api/ai/:id/flashcards?count=10` | `{ flashcards: [{ front, back }] }` |
| POST | `/api/ai/:id/chat` | Body: `{ question, history, lang }` → `{ answer }` (rolling 6-msg history) |
| GET  | `/api/ai/:id/exam-importance?refresh=1` | Topics ranked 0–100, must/optional study, expected 2/5/10/16-mark questions, revision priority (cached per language) |
| GET  | `/api/ai/:id/last-night?duration=60` | Cram plan for 30 / 60 / 120 / 240 min: concepts, definitions, formulas, high-prob questions, mnemonics, minute-blocked timeline (cached per `${lang}-${duration}`) |

### AI — Study Planner
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/ai/study-plan` | Body: `{ documentId, examDate, dailyHours (0.5–16), confidence (Beginner/Intermediate/Advanced), lang }` → generates day-by-day plan with type tags (study/revision/mock/final) |
| GET  | `/api/ai/study-plans` | List user's plans (summary fields only) |
| GET  | `/api/ai/study-plans/:id` | Full plan + derived `readiness` (completedDays, remainingHours, examReadinessScore, projectedReadiness, daysUntilExam) |
| PATCH| `/api/ai/study-plans/:id/progress` | Body: `{ day, completed }` → toggles day completion, recomputes % |
| DELETE | `/api/ai/study-plans/:id` | Delete plan |

### Quiz
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/quiz/submit` | `{ documentId, questions, answers[], lang }` → graded attempt with per-question `details` and AI `analysis` `{ verdict, strengths[], weaknesses[], tips[], motivation }` |
| GET  | `/api/quiz/history` | Last 50 attempts (summary fields only) |
| GET  | `/api/quiz/attempts/:id` | Full attempt — used by the **Review** page |
| GET  | `/api/quiz/stats` | `{ totalAttempts, avgScore, bestScore, totalQuestions, totalCorrect, recent[] }` for the dashboard line chart |

---

## 🧭 Frontend Routing

Declared in [`client/src/App.jsx`](client/src/App.jsx). All authenticated routes live inside a single `Layout` shell guarded by `PrivateRoute` (redirects to `/login` when there's no JWT in `AuthContext`).

| Path | Component | Access | Purpose |
|---|---|---|---|
| `/` | `Landing` · `Dashboard` | Public / Auth | Marketing hero when logged out, redirects to Dashboard when logged in |
| `/login` | `Login` | Public | Email/password form, JWT stored in `localStorage` via `AuthContext` |
| `/register` | `Register` | Public | Sign-up form (name + email + password ≥ 6 chars) |
| `/dashboard` | `Dashboard` | 🔒 Auth | Document grid, delete, open, quiz shortcuts, upload CTA |
| `/upload` | `Upload` | 🔒 Auth | PDF picker with live upload progress bar |
| `/documents/:id` | `DocumentView` | 🔒 Auth | 5-tab shell: Summary / Chat / Flashcards / Exam Importance / Last Night. Panels are lazy-mounted then kept alive via the `hidden` attribute so AI activity survives tab switches. |
| `/documents/:id/quiz` | `Quiz` | 🔒 Auth | MCQ runner with sticky progress bar, count picker (5/10/15/20), animated submit, circular score ring, per-question review |
| `/stats` | `QuizStats` | 🔒 Auth | KPI cards (Attempts / Avg / Best / Correct-Total) + Recharts line chart + attempt-history table (deep links to `/attempts/:id`) |
| `/attempts/:id` | `AttemptDetail` | 🔒 Auth | Re-renders the Quiz `ResultCard` for any past attempt |
| `/study-planner` | `StudyPlanner` | 🔒 Auth | Create plan form (document, exam date, daily hours, confidence) + list of existing plans with per-card progress |
| `/study-planner/:id` | `StudyPlanDetail` | 🔒 Auth | 4 readiness KPIs, completion bar, clickable calendar grid, day-by-day task list, today/done highlighting |
| `*` | Redirect → `/` | — | Catch-all fallback |

### Context providers (mounted in [`client/src/main.jsx`](client/src/main.jsx))

```
<ThemeProvider>          → light/dark toggle, persisted in localStorage
  <LanguageProvider>     → en / ta / tg selector, persisted
    <AuthProvider>       → token + user, JWT persisted; `/api/auth/me` on boot
      <App />
```

### Axios instance ([`client/src/lib/api.js`](client/src/lib/api.js))

- Base URL `/api` (proxied to `http://localhost:5000` by `vite.config.js` in dev)
- Request interceptor: injects `Authorization: Bearer <token>` from `localStorage`
- Response interceptor: on **401** wipes auth state and redirects to `/login`

---

## 🌐 Multi-Language Support (English · Tamil · Tanglish)

The app ships with three first-class languages, selectable from the topbar (persisted in `localStorage`):

| Code | Label | Behaviour |
|---|---|---|
| `en` | English | Default. Clear, simple English. |
| `ta` | தமிழ் (Tamil) | All human-readable text in Tamil script; technical terms (SQL, JOIN, OS, …) kept in English. |
| `tg` | Tanglish | Tamil written in Roman letters mixed with English tech terms — casual student-friendly tone. |

**How it works (`server/src/services/geminiService.js`):**

- **Output control** — Every prompt is appended with a `LANGUAGE INSTRUCTION` block. JSON keys/schema always stay in English; only the *values* are translated, so the frontend never breaks.
- **Input understanding for chat** — Tanglish users naturally write things like *"deadlock-na enna?"* or *"SQL la JOIN explain pannu da"*. The chat prompt adds an explicit `INPUT LANGUAGE — TANGLISH` block teaching the model how to:
  - Recognise verb/particle suffixes (`-na`, `-la`, `-oda`, `pannu`, `iruku`, `venum`…)
  - Recognise question words (`enna`, `epdi`, `yen`, `evlo`…)
  - Strip casual address (`da`, `bro`, `machi`)
  - Treat English tech terms as-is
  - Mentally translate to English → answer → respond in Tanglish
- **Per-language caching** — `Document.summary`, `Document.examImportance[lang]` and `Document.lastNight[${lang}-${duration}]` are cached separately so switching language re-runs Gemini once, then loads instantly forever.

---

## 🧠 The 7 AI Prompts (Deep Dive)

All prompts live in [`server/src/services/geminiService.js`](server/src/services/geminiService.js).

| Prompt | Output | Notable rules |
|---|---|---|
| `summarize()` | Markdown | Overview (4–6 sentences) + 8–12 bullets + definitions + 5-sentence quick revision |
| `generateMCQs()` | Strict JSON | `answer` must equal one of `options`; distractors must be plausible |
| `generateFlashcards()` | Strict JSON | `[{front, back}]` |
| `chatWithDoc()` | Plain text | Length-aware (factual → 1–2 sentences, *list* → ≤5 bullets, *compare* → 3-row table); refuses if not in doc; Tanglish input understanding |
| `analyzePerformance()` | Strict JSON | `verdict`, 2–4 `strengths`, 2–4 `weaknesses`, 3 `tips`, `motivation`; never blocks quiz submission (static fallback) |
| `generateExamImportance()` | Strict JSON | 6–12 topics sorted by importance, mustStudy ≥75, optional <50, expected questions per mark category |
| `generateLastNight()` | Strict JSON | Scales item counts by duration (30/60/120/240 min), revision plan **must** cover the full duration |
| `generateStudyPlan()` | Strict JSON | Exactly `daysAvailable` entries; reserves last 1–2 days for revision/mock; difficulty-tuned by confidence |

### Built-in resilience (`generate()` helper)

Every Gemini call goes through one wrapper that handles:

1. **Multi-account key pool** — all `GEMINI_API_KEY*` values are pooled at startup. Each request iterates `(healthy accounts) × (fallback models) × (3 attempts per model)`. When one account's per-day counter is spent, its 24 h cooldown is remembered and future requests skip it fast.
2. **Per-`(account, model)` daily-quota tracking** — Gemini's free-tier daily quota is scoped `PerProjectPerModel`. If `gemini-2.0-flash-lite` on account #1 is exhausted, `gemini-2.5-flash-lite` on the same account may still be usable, and the code tries it before rotating to account #2.
3. **Dual transport** — legacy standard keys (`AIzaSy…`) use the `@google/generative-ai` SDK (URL-param auth). New auth keys (`AQ.…`) are routed through a direct `fetch` REST call with the `x-goog-api-key` header, because the SDK's URL-param auth is rejected for auth keys with `ACCESS_TOKEN_TYPE_UNSUPPORTED`. Key format is auto-detected at startup.
4. **5-model fallback chain** — tries `gemini-2.0-flash-lite` → `gemini-2.5-flash-lite` → `gemini-2.0-flash` → `gemini-2.5-flash`. Each model on the free tier has its **own** daily quota, so falling back usually unblocks the user transparently.
5. **429 per-minute back-off** — parses `retry in N s` from Gemini's error and waits before retrying (up to 8 s, max 3 attempts per model).
6. **5xx exponential back-off** — 800 ms → 1.6 s → next model.
7. **Network glitch retry** — `ECONNRESET`, `ETIMEDOUT`, `EAI_AGAIN`, `ENETUNREACH`, `ECONNREFUSED`.
8. **Auto-disable bad keys** — 400 / 401 / 403 on a key marks it as disabled for the process lifetime (not just the day) with a clear reason (`invalid API key format` / `unauthorized (key rejected)` / `forbidden (Generative Language API not enabled)`).
9. **Final actionable error** — when everything fails, returns `429` ("all N accounts hit quota — add `GEMINI_API_KEY_${N+1}`") or `503` ("Gemini unavailable") instead of a generic stack trace.

### JSON hardening (`parseJSON()`)
LLMs love to wrap JSON in ```` ```json ```` fences. The parser strips the fences and clamps to the first `{` … last `}` before `JSON.parse`. If parsing still fails, the client gets a clean `502 — AI returned invalid JSON. Please retry.`

---

## 🗄️ Database Schema

**User** — [`server/src/models/User.js`](server/src/models/User.js)
```js
{ name, email (unique, lowercase), password (bcrypt), timestamps }
```

**Document** — [`server/src/models/Document.js`](server/src/models/Document.js)
```js
{
  user: ObjectId,
  title, originalName, text, pages,
  summary, summaryLang,                       // cached per language
  examImportance: { en: {...}, ta: {...}, tg: {...} },        // cached per lang
  lastNight:      { 'en-60': {...}, 'ta-120': {...}, ... },   // cac lang+duration
  timestamps
}
```

**QuizAttempt** — [`server/src/models/QuizAttempt.js`](server/src/models/QuizAttempt.js)
```js
{
  user, document, documentTitle,
  totalQuestions, correctAnswers, score,                       // percee
  details: [{ question, options, correctAnswer, userAnswer, isCorrect }],
  analysis: { verdict, strengths[], weaknesses[], tips[], motivation },  // AI, best-effort
  timestamps
}
```

**StudyPlan** — [`server/src/models/StudyPlan.js`](server/src/models/StudyPlan.js)
```js
{
  user, document, documentTitle,
  examDate, dailyHours (0.5–16), confidence (Beginner|Intermediate|Advanced), lang,
  studyDays, completionProbability,                  // AI's estimate %
  dailyPlan: [{ day, date, topics[], hours, goal, type: study|revision|mock|final }],
  revisionDays[], mockTestDays[], finalRevisionDay,
  progress: [day numbers completed],
  completionPercentage,                              // derived via recomputeCompletion()
  timestamps
}
```

---

## 🛠️ What Was Built (Build Log)

### Backend (`/server`)
1. **Express bootstrap** with CORS, JSON body parsing (10 MB), central error handler.
2. **DNS hardening** — overrides default resolvers with `8.8.8.8 / 1.1.1.1 / 8.8.4.4` so Atlas SRV lookups work behind restrictive ISPs.
3. **Self-healing MongoDB connection** — `bufferCommands: false`, exponential reconnect (3 s → 30 s cap), recovers automatically when credentials/IP whitelist are fixed without restarting nodemon.
4. **Readiness gate** — `/api/*` short-circuits with HTTP 503 + diagnostic JSON if the DB isn't connected, instead of buffering for 10 s.
5. **JWT auth middleware** with 7-day default expiry; `/me` for session restore.
6. **Mongoose models** — `User`, `Document`, `QuizAttempt`, `StudyPlan` with per-language caching on `Document`.
7. **PDF service** — `pdf-parse` on an in-memory `Buffer` (no disk writes anywhere).
8. **Multer** memory storage with a **15 MB limit** and dual MIME + extension PDF filter.
9. **Document controller** — upload + list + get + delete (all scoped to `req.user.id`).
10. **Gemini service** — **multi-account key pool + 5-model fallback chain** that survives 429, 5xx and network errors:
    - Auto-detects key format at startup (`AIzaSy…` standard vs `AQ.…` auth)
    - Standard keys route through `@google/generative-ai` SDK; auth keys route through a direct `fetch` REST call with the `x-goog-api-key` header (the SDK's URL-param auth is rejected for auth keys with `ACCESS_TOKEN_TYPE_UNSUPPORTED`)
    - Per-`(account, model)` daily-quota cooldown tracking — Gemini's daily quota is `PerProjectPerModel`, so failing on one `(key, model)` still tries other models on the same key before rotating accounts
    - Auto-disables keys returning 400/401/403 for the process lifetime with a clear reason (`invalid API key format` / `unauthorized (key rejected)` / `forbidden (Generative Language API not enabled)`)
    - Silent account rotation when one hits its per-day quota — no user interruption
11. **7 AI prompt functions** — `summarize()` (cached per language), `generateMCQs()` (strict JSON, count 3–20), `generateFlashcards()` (strict JSON), `chatWithDoc()` (rolling 6-msg history, length-aware, Tanglish input understanding), `analyzePerformance()` (post-quiz feedback in strict JSON), `generateExamImportance()` (cached per language), `generateLastNight()` (cached per `${lang}-${duration}`, supports 30/60/120/240 min), `generateStudyPlan()` (day-by-day plan with day-type tagging).
12. **Robust JSON parser** — strips ` ``` ` fences and surrounding prose; throws 502 on truly broken output.
13. **Multi-language prompt engineering** — `langInstruction()` for output, `chatInputInstruction()` for Tanglish input comprehension.
14. **Text clamping** to ~60 000 characters to stay inside Gemini's context window.
15. **Quiz controller** — grades attempts server-side, runs AI analysis (with static fallback if Gemini fails), computes aggregate stats.
16. **Study planner controller** — validates exam date, clamps hours/confidence, annotates each AI day with a concrete calendar date, exposes a derived `readiness` block (completedDays, remainingHours, examReadinessScore, projectedReadiness blend, daysUntilExam).
17. **Routes** wired under `/api/auth`, `/api/documents`, `/api/ai`, `/api/quiz`.
18. **Environment template** (`.env.example`) — documents both `AIzaSy…` and `AQ.…` key formats.

### Frontend (`/client`)
1. **Vite + React 18** with `/api` proxy to the backend.
2. **Tailwind CSS** with a custom `brand` palette, dark-mode class strategy, reusable components (`.btn-primary`, `.btn-secondary`, `.card`, `.input`, `.label`, `.prose-doc`) and a slim modern scrollbar utility (`.scroll-slim`, 6 px WebKit + Firefox).
3. **Typing-dots animation** for AI loading states (`Loader.jsx`).
4. **Axios instance** with JWT injection + auto-logout/redirect on 401.
5. **Three React contexts** persisted to `localStorage`:
   - `AuthContext` (token + user)
   - `ThemeContext` (light/dark)
   - `LanguageContext` (en / ta / tg)
6. **Routing** with a public Landing/Login/Register and a protected `Layout` shell behind `PrivateRoute`. See the [Frontend Routing](#-frontend-routing) table above.
7. **Pages**:
   - **Landing** — marketing hero + feature grid (shown only when logged out)
   - **Login / Register** — clean centered forms with inline errors
   - **Dashboard** — document cards grid, delete confirm, open + quiz shortcuts, empty-state CTA
   - **Upload** — file picker with live upload progress bar + inline error
   - **DocumentView** — **5-tab interface**: Summary · Chat with PDF · Flashcards · Exam Importance · Last Night Revision. Panels are **lazy-mounted then kept alive via the `hidden` attribute** so in-progress AI requests keep running when the user switches tabs. Chat has **non-blocking send** — typing a new question while the AI is still answering coalesces the messages into one combined follow-up via `AbortController`. Each tab regenerates on language change and supports a 🔄 Regenerate button.
   - **Quiz** — sticky progress bar, configurable count (5/10/15/20), beautiful animated submitting state, circular score ring, per-question correct/your-answer review
   - **QuizStats** — KPI cards (Attempts, Avg, Best, Correct/Total), Recharts line chart, sortable attempts table with deep-link review
   - **AttemptDetail** — re-uses Quiz's `ResultCard` to render any past attempt from history
   - **StudyPlanner** — form (document + exam date + daily hours + confidence) + grid of existing plans with per-card progress bar
   - **StudyPlanDetail** — 4 readiness KPIs, completion progress bar, **clickable calendar grid**, day-by-day task list with topic chips, today/done highlighting, revision/mock/final summary
8. **Markdown rendering** with `react-markdown` and a `prose-doc` style block.
9. **Print-ready Last Night Revision** — dedicated `.print:hidden` controls + a print header that shows only when printing → one-click "📄 Export PDF" via `window.print()`.
10. **Mobile-responsive** layouts throughout (grid breakpoints, sticky topbar, scrollable tab strip).

### Polish / "Startup feel" Touches
- 🌙 Light / 🌞 Dark mode toggle, persisted
- 🌐 Three-language switcher (English / Tamil / Tanglish) in the topbar
- AI typing-dots animation
- Smooth progress bars on upload, quiz and study plan
- Recharts performance line graph
- Click-to-flip flashcards
- Markdown summaries with headings, bullets and code styling
- Color-coded exam-importance tiers (Critical / Important / Moderate / Low)
- Color-coded study-plan day types (study / revision / mock / final) + today indicator
- Cached AI responses (per language and per duration) — instant re-loads
- Auto-logout on token expiry
- Centralized inline errors (no toast library needed)

---

## 🧪 Suggested Test Flow

1. **Register** a new account.
2. **Upload** a small PDF — a single chapter from your syllabus works perfectly.
3. Open the doc → wait for the **🧠 Summary** to generate (cached after the first call).
4. Switch to **💬 Chat with PDF** and ask: *"Explain the most important concept in this chapter in 3 lines."* Try the same in **Tanglish** by switching the language in the topbar: *"inda chapter-la most important concept enna da?"*
5. Hop into the **🎯 Exam Importance** tab to see the AI-ranked topic list and predicted 2/5/10/16-mark questions.
6. Run **🔥 Last Night Revision** for 60 min → optionally click **📄 Export PDF** to print the plan.
7. Build a **📅 Study Plan**: pick an exam date 7–14 days out, 2 h/day, Beginner → AI generates a day-by-day calendar; tick a day done and watch the readiness KPI move.
8. Hit **🎯 Start Quiz** → answer 10 MCQs → submit → see your circular score ring + AI feedback.
9. Take a few more quizzes, then open **📊 Stats** → click any row to **review** that attempt question-by-question.

---

## 🛡️ Built-in Reliability & Diagnostics

This project was hardened against the failure modes a final-year demo *will* hit:

| Failure | What the app does |
|---|---|
| MongoDB Atlas IP not whitelisted (TLS alert 80) | Backend keeps retrying every 3 s → 30 s; `/` endpoint reports the exact error so you fix it in one click |
| MongoDB credentials wrong | Same — once you fix the password in `.env`, nodemon reloads and the next retry succeeds. No manual restart needed for Atlas-side fixes. |
| MongoDB unreachable but UI loads | Every `/api/*` returns **HTTP 503** with `{ message, db, dbError }` in <50 ms (no 10 s buffering wait). |
| Gemini per-minute quota | Parses Gemini's `retry in N s` and waits, up to 3 attempts per model. |
| Gemini per-model daily quota (one model on one key) | Auto-falls back through the 5-model chain on the **same account** — each model has its own daily counter (`…PerProjectPerModel`). |
| Gemini per-account daily quota exhausted | Rotates to the next configured `GEMINI_API_KEY_N` from a **different Google account**. Silent to the user. |
| Gemini key rejected (bad format / revoked / API not enabled) | HTTP 400/401/403 marks that key as **disabled for the process lifetime** with a clear reason; other configured keys keep serving traffic. |
| New AQ. auth-key format rejected by old SDK | Auto-detected at startup; routed via direct `fetch` REST with the `x-goog-api-key` header instead of the SDK's URL-param auth. |
| Gemini returns malformed JSON | Code-fence stripper + first/last-brace clamp; if still broken → 502 with retry guidance. |
| Chat: user sends 2 messages while AI is still typing | `AbortController` cancels the in-flight request and both prompts are **coalesced** into one combined follow-up (`"Please answer the following 2 questions together…"`) — nothing is lost. |
| Tab-switch during AI activity | Panels are lazy-mounted then kept alive with `hidden`; the fetch continues in the background and the answer is ready when you return. |
| Quiz analysis call fails | Quiz still submits with a sensible static verdict + tips. |
| ISP blocks default DNS for SRV lookups | App.js overrides resolvers to Google + Cloudflare. |
| Token expires mid-session | Axios 401 interceptor wipes auth and redirects to `/login`. |

---

## 🚢 Deployment (Free)

### Frontend → **Vercel**
1. Push the repo to GitHub (or use the `client/` folder as the root).
2. Import in Vercel → framework preset: **Vite**.
3. If hosting frontend and backend on different domains, set `VITE_API_URL=https://<your-render-app>.onrender.com` and update `client/src/lib/api.js` to use it.

### Backend → **Render**
1. New → **Web Service** → connect the repo (root = `server/`).
2. Build command: `npm install`
3. Start command: `npm start`
4. Add every variable from `.env.example` (`MONGO_URI`, `JWT_SECRET`, `JWT_EXPIRES_IN`, `GEMINI_API_KEY`, `GEMINI_MODEL`).

### Database → **MongoDB Atlas**
- Free **M0** cluster, paste the connection string into `MONGO_URI`.
- Network Access → whitelist `0.0.0.0/0` for Render.

---

## 🧭 Roadmap / Bonus Ideas (Add for Higher Marks)

- 📤 **Export summaries** to PDF / DOCX (Last-Night plan already prints!)
- 🔊 **Voice reading** of summaries (Web Speech API — free)
- 📷 **OCR for image-only PDFs** (Tesseract.js)
- 🧮 **Vector DB + true RAG** (pgvector / Chroma) for very large PDFs
- 👥 **Share documents** with classmates via tokenized link
- 🔔 **Email/SMS daily reminders** for Study Planner
- 🏅 **Gamification** — streaks, badges, XP for quiz scores
- 🎙️ **Voice chat** with the PDF tutor

---

## 📝 Viva Cheat Sheet

| Question | One-liner |
|---|---|
| Why this project? | Demonstrates AI integration, full-stack MERN development, prompt engineering, multi-language NLP, and exam-focused product UX in one app. |
| Why Gemini? | Free tier with generous quota; **multi-account key pool + 5-model fallback chain** means I never need billing even during a demo. Supports both legacy `AIzaSy…` and new `AQ.…` auth-key formats side by side. |
| How does Chat-with-PDF work? | The document text is sent in the prompt with the question and a 6-message history window — lightweight RAG without a vector DB. The model is instructed to refuse if the answer isn't in the doc. |
| What's the AI doing exactly? | Prompt engineering against Gemini with **deterministic JSON contracts**, language directives, and length-aware response rules. Five model fallbacks handle quota issues automatically. |
| How does Tanglish work? | A dedicated `INPUT LANGUAGE` block in the chat prompt teaches the model Tanglish particles (`-na`, `-la`, `pannu`, `iruku`…) and question words (`enna`, `epdi`…) so it can mentally translate → answer → respond in Tanglish. |
| How is the Study Planner personalized? | Takes exam date, daily hours, confidence level. AI scales topic difficulty by confidence, reserves the last 1–2 days for revision/mock, and returns a per-day plan; backend annotates concrete calendar dates and a derived readiness blend. |
| Security? | JWT auth (7-day), bcrypt password hashing, per-user document isolation on every query, 15 MB file-size + dual MIME/extension validation, 401 auto-logout. |
| What if MongoDB drops mid-session? | Express returns 503 in <50 ms with the live `dbError`; backend keeps retrying with exponential back-off (3 s → 30 s cap) — no manual restart needed. |
| Scalability? | Stateless backend (Render auto-scale), per-user data isolation, swap-in for a vector DB (Chroma/pgvector) when corpora outgrow Gemini's 60 K context. |

### Buzzwords for your Viva 🎓
Generative AI · NLP · LLM Orchestration · Prompt Engineering · Lightweight RAG · Document Understanding · Multi-language AI · Cross-lingual Code-Switching · Personalized Learning · Self-healing Backend · JSON Schema Hardening · Model Fallback Chain

---

## 📜 License

MIT — free for academic and personal use.

---

### Made for MCA Final Year — 2026 ✨
