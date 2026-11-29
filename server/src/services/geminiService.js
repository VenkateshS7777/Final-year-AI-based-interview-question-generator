const { GoogleGenerativeAI } = require('@google/generative-ai');

// ---------------------------------------------------------------------------
// Multi-account key pool
// ---------------------------------------------------------------------------
// The free tier of Google Gemini is enforced *per API key / per Google account*.
// When one account exhausts its daily quota (RequestsPerDay / TokensPerDay),
// every model on that key returns HTTP 429 until UTC midnight. To stay online
// without user intervention we accept multiple keys from separate accounts and
// silently rotate to the next one when the current key is fully exhausted.
//
// Supported .env formats (checked in this order):
//   GEMINI_API_KEYS=keyA,keyB,keyC        ← preferred, comma-separated
//   GEMINI_API_KEY=keyA                   ← primary key
//   GEMINI_API_KEY_2=keyB                 ← numbered extras (2..10)
//   GEMINI_API_KEY_3=keyC
function collectApiKeys() {
  const raw = [];
  if (process.env.GEMINI_API_KEYS && process.env.GEMINI_API_KEYS.trim()) {
    raw.push(...process.env.GEMINI_API_KEYS.split(',').map((k) => k.trim()));
  } else {
    if (process.env.GEMINI_API_KEY) raw.push(process.env.GEMINI_API_KEY.trim());
    for (let i = 2; i <= 10; i++) {
      const k = process.env[`GEMINI_API_KEY_${i}`];
      if (k && k.trim()) raw.push(k.trim());
    }
  }
  // Deduplicate & drop placeholders / empties
  const seen = new Set();
  return raw.filter((k) => {
    if (!k || k === 'your_gemini_api_key_here') return false;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
}

// `-latest` aliases auto-track Google's current stable model, so this chain
// keeps working when a specific version is retired (e.g. gemini-2.0-* was
// removed in 2026). Explicit versioned models act as pinned fallbacks.
const primaryModel = process.env.GEMINI_MODEL || 'gemini-flash-lite-latest';

// Models to try in order if the current model on the current key is rate-limited,
// retired (HTTP 404), or transiently failing. Each model on Gemini's free tier
// has its OWN daily quota counter, so falling back to a different model usually
// unblocks the user before we even have to switch API keys.
const FALLBACK_MODELS = [
  primaryModel,
  'gemini-flash-lite-latest',
  'gemini-3.5-flash-lite',
  'gemini-flash-latest',
  'gemini-3.5-flash',
  'gemini-2.5-flash-lite',
  'gemini-2.5-flash',
];

// ---------------------------------------------------------------------------
// Key-format detection
// ---------------------------------------------------------------------------
// Google now issues TWO kinds of Gemini API keys and they authenticate
// DIFFERENTLY on the wire:
//
//   • Standard key   →  starts with "AIzaSy" (39 chars)
//                       Sent as `?key=…` query param. Deprecated: unrestricted
//                       standard keys will be rejected after Sept 2026.
//   • Auth (auth) key →  starts with "AQ." (variable length)
//                       Must be sent in the `x-goog-api-key` HTTP header.
//                       This is what all newly created AI Studio keys look
//                       like since mid-2025.
//
// The old `@google/generative-ai` SDK only supports the standard-key auth
// mode. For AQ. keys we call the REST endpoint directly with the correct
// header, and expose an identical `{ generateContent(request) }` interface
// so the rest of the file doesn't care which transport is used.
function detectKeyType(key) {
  if (/^AIzaSy[\w-]{33}$/.test(key)) return 'standard';
  if (/^AQ\.[\w.-]{20,}$/.test(key)) return 'auth';
  return 'unknown';
}

async function restGenerateContent(apiKey, modelName, request) {
  const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(modelName)}:generateContent`;
  let res;
  try {
    res = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-goog-api-key': apiKey,
      },
      body: JSON.stringify(request),
    });
  } catch (netErr) {
    // Preserve Node's error code (ECONNRESET etc.) so upstream retry logic works.
    throw netErr;
  }
  if (!res.ok) {
    const bodyText = await res.text().catch(() => '');
    const err = new Error(
      `[GoogleGenerativeAI Error]: Error fetching from ${url}: [${res.status} ${res.statusText}] ${bodyText}`
    );
    err.status = res.status;
    err.statusText = res.statusText;
    err.response = { status: res.status };
    throw err;
  }
  const data = await res.json();
  // Mimic the SDK's `result.response.text()` API so callers stay identical.
  return {
    response: {
      text: () => {
        const parts = data?.candidates?.[0]?.content?.parts || [];
        return parts.map((p) => p.text || '').join('');
      },
    },
  };
}

// One client per API key. Each client remembers when its daily quota is
// expected to reset so we can skip it on subsequent requests without wasting
// a network round-trip on an already-exhausted account.
const clients = collectApiKeys().map((key, idx) => {
  const keyType = detectKeyType(key);
  return {
    index: idx + 1,
    key,
    keyType, // 'standard' | 'auth' | 'unknown'
    // Human-readable label for logs — never prints the full key.
    label: `account#${idx + 1} (…${key.slice(-4)}, ${keyType})`,
    // Only build an SDK instance for standard keys; auth keys use REST.
    genAI: keyType === 'standard' ? new GoogleGenerativeAI(key) : null,
    modelCache: {},
    quotaExhaustedUntil: 0,
    // Per-model daily-quota exhaustion. Google's free-tier daily counter is
    // scoped as "PerProjectPerModel" — each model on the same key has its
    // OWN counter. So if gemini-2.0-flash-lite is exhausted on this account,
    // gemini-2.5-flash on the SAME account may still be usable.
    // Shape: { [modelName]: epochMsWhenQuotaResets }.
    modelQuotaUntil: {},
    // Set once a key is proven invalid (bad format, revoked, wrong service).
    // A disabled client is skipped for the entire process lifetime.
    disabled: false,
    disabledReason: null,
  };
});

// Warn about keys that clearly don't look like either recognised Gemini key
// format so the user notices before wondering why failover "isn't working".
clients.forEach((c) => {
  if (c.keyType === 'unknown') {
    console.warn(
      `[Gemini] ⚠ ${c.label} doesn't look like a Gemini API key.\n` +
        `           Expected one of:\n` +
        `             • Standard key: "AIzaSy…" (39 chars) — legacy, deprecated Sept 2026\n` +
        `             • Auth key:     "AQ.…"              — current AI Studio format\n` +
        `           Create one at https://aistudio.google.com/apikey`
    );
  }
});

if (clients.length === 0) {
  console.warn(
    '[Gemini] No API keys configured. Add GEMINI_API_KEY (and optionally GEMINI_API_KEY_2, _3, …) to server/.env.'
  );
} else if (clients.length === 1) {
  console.log(
    `[Gemini] 1 API key loaded (${clients[0].keyType}). Add GEMINI_API_KEY_2 to enable auto-failover.`
  );
} else {
  const summary = clients.map((c) => c.keyType).join(', ');
  console.log(
    `[Gemini] ${clients.length} API keys loaded (${summary}) — auto-failover enabled.`
  );
}

function getModel(client, name) {
  if (!client.modelCache[name]) {
    if (client.keyType === 'auth' || client.keyType === 'unknown') {
      // Route through direct REST so the AQ. key can travel in the
      // `x-goog-api-key` header. For 'unknown' keys we still try REST
      // because that endpoint gives the clearest error diagnostics.
      client.modelCache[name] = {
        generateContent: (request) => restGenerateContent(client.key, name, request),
      };
    } else {
      client.modelCache[name] = client.genAI.getGenerativeModel({ model: name });
    }
  }
  return client.modelCache[name];
}

function ensureModel() {
  if (clients.length === 0) {
    const err = new Error(
      'Gemini API key not configured. Add GEMINI_API_KEY to your .env file (free key from https://aistudio.google.com/app/apikey). For automatic failover when one account hits its daily limit, also add GEMINI_API_KEY_2 from a second Google account.'
    );
    err.status = 500;
    throw err;
  }
}

// Trim very long PDFs so we stay well within the model's context window
function clampText(text, maxChars = 60000) {
  if (!text) return '';
  return text.length > maxChars ? text.slice(0, maxChars) : text;
}

// ---------------------------------------------------------------------------
// Multi-language support — English / Tamil / Tanglish
// ---------------------------------------------------------------------------
// `lang` is a short code: 'en', 'ta', 'tg'. Anything else falls back to 'en'.
// We append a language directive to every prompt so the model produces output
// in the requested language. JSON keys/structure ALWAYS stay in English so the
// frontend can render them — only the human-readable VALUES are translated.
function normalizeLang(lang) {
  const v = (lang || 'en').toString().toLowerCase().trim();
  if (v.startsWith('ta')) return v.startsWith('tan') || v === 'tg' || v === 'tanglish' ? 'tg' : 'ta';
  if (v === 'tg' || v === 'tanglish') return 'tg';
  if (v === 'en' || v === 'english') return 'en';
  return 'en';
}

function langInstruction(lang) {
  const l = normalizeLang(lang);
  if (l === 'ta') {
    return `LANGUAGE INSTRUCTION:
Write ALL human-readable text values in pure Tamil (தமிழ்) using Tamil script.
Keep technical terms (Deadlock, SQL, JOIN, etc.) in English inside parentheses if useful.
JSON keys and field names MUST remain in English exactly as specified.`;
  }
  if (l === 'tg') {
    return `LANGUAGE INSTRUCTION:
Write ALL human-readable text values in Tanglish — Tamil written in English/Roman letters,
mixed naturally with English technical terms. Example: "Deadlock-na oru process innoru
process-a wait pannitu irukkura situation." Use a casual student-friendly tone.
JSON keys and field names MUST remain in English exactly as specified.`;
  }
  return `LANGUAGE INSTRUCTION:
Write all human-readable text in clear, simple English.`;
}

// Input-language comprehension hint for the CHAT module.
// Unlike `langInstruction` (which controls OUTPUT), this tells the model how to
// PARSE the user's question. Tanglish users often type code-mixed strings like
// "deadlock-na enna?", "concurrency epdi work agum?", "SQL la JOIN explain pannu",
// abbreviations ("pls", "expln"), and casual slang ("bro", "da"). We give the
// model an explicit translation/normalization step before answering.
function chatInputInstruction(lang) {
  const l = normalizeLang(lang);
  if (l === 'tg') {
    return `INPUT LANGUAGE — TANGLISH:
The user's question is in Tanglish (Tamil written in Roman/English letters, mixed
with English technical terms). Before answering:
  1. Mentally translate the Tanglish into a clear English question.
  2. Recognize common Tanglish patterns:
     - Verbs: "pannu" = do, "sollu" = tell/say, "kudu" = give, "iruku/irukku" = is/exists,
       "venum" = need, "theriyuma" = do you know, "puriyala" = I don't understand,
       "varum" = will come/work, "agum" = happens/works, "panna" = to do.
     - Question words: "enna" = what, "epdi/eppadi" = how, "yen/en" = why,
       "yaaru" = who, "evlo" = how much/many, "engey/enga" = where.
     - Particles/suffixes (strip them mentally): "-na" = "means/if",
       "-la/-le" = "in", "-ku/-kku" = "to/for", "-oda" = "of/with",
       "-a/-ah" = question marker, "da/bro/machi" = casual address (ignore).
     - Code-switching: technical terms (deadlock, JOIN, OS, RAM, normalization)
       stay in English — treat them as-is.
     - Common abbreviations: "pls"=please, "thx"=thanks, "expln/expl"=explain,
       "diff"=difference, "imp"=important, "ex"=example.
  3. Examples:
     - "deadlock-na enna?" → "What is a deadlock?"
     - "OS-la process scheduling epdi work agum?" → "How does process scheduling work in an OS?"
     - "normalization-oda types sollu da" → "List the types of normalization."
     - "5 mark ku enna padikkanum?" → "What should I study for 5 marks?"
  4. Answer based on the TRANSLATED English question, but respond in Tanglish
     per the LANGUAGE INSTRUCTION above.`;
  }
  if (l === 'ta') {
    return `INPUT LANGUAGE — TAMIL:
The user may ask in Tamil script, English, or mix both. Mentally translate any
Tamil portions to English, keep technical terms (deadlock, SQL, JOIN, etc.) as-is,
then answer in Tamil per the LANGUAGE INSTRUCTION above.`;
  }
  return '';
}

async function generate(prompt, opts = {}) {
  ensureModel();
  const generationConfig = {
    temperature: opts.temperature ?? 0.4,
    maxOutputTokens: opts.maxOutputTokens ?? 2048,
  };
  // Ask the model to guarantee valid JSON at the API level. Every model in
  // the fallback chain supports this and it dramatically reduces malformed output.
  if (opts.json) generationConfig.responseMimeType = 'application/json';

  // Deduplicate the model list while preserving order.
  const seen = new Set();
  const models = FALLBACK_MODELS.filter((m) => {
    if (seen.has(m)) return false;
    seen.add(m);
    return true;
  });

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  // Extract HTTP status from either the error object or the message text
  // (Gemini SDK sometimes encodes it only in the message, e.g. "[500 ...]").
  const statusOf = (e) => {
    const direct = e?.status || e?.response?.status;
    if (direct) return direct;
    const m = (e?.message || '').match(/\[(\d{3})\b/);
    return m ? parseInt(m[1], 10) : 0;
  };

  // Network errors that aren't a clean HTTP status (DNS, socket reset, etc.).
  const isNetworkError = (e) => {
    const code = e?.code || e?.cause?.code;
    return ['ECONNRESET', 'ETIMEDOUT', 'EAI_AGAIN', 'ENETUNREACH', 'ECONNREFUSED'].includes(code);
  };

  // A "hard" quota signal — daily / per-project cap on this account.
  // Once we see it, we mark the entire key as exhausted and rotate to the
  // next account, because trying more models on the same key won't help.
  const isDailyQuota = (msg) =>
    /per\s*day|daily|RequestsPerDay|TokensPerDay|per\s*project.*day/i.test(msg);

  const now = Date.now();
  // Prefer accounts that are neither disabled nor cooling down after a quota
  // hit. Disabled accounts (bad key / revoked / no permission) are skipped
  // for the process lifetime; quota-exhausted ones come back after ~24h.
  const usable = clients.filter((c) => !c.disabled);
  if (usable.length === 0) {
    const reason = clients.map((c) => `${c.label}: ${c.disabledReason}`).join(' | ');
    const err = new Error(
      `All configured Gemini keys are invalid. ${reason || 'Check your GEMINI_API_KEY* values in server/.env.'}`
    );
    err.status = 500;
    throw err;
  }
  const ready = usable.filter((c) => c.quotaExhaustedUntil <= now);
  const pool = ready.length ? ready : usable;

  let lastErr = null;

  for (const client of pool) {
    // Skip models on THIS client that are still cooling down from a
    // previous per-day quota hit. Each model has its OWN daily counter
    // (metric: "…PerProjectPerModel"), so we can freely try other models
    // on the same key.
    const availableModels = models.filter(
      (m) => (client.modelQuotaUntil[m] || 0) <= now
    );
    if (availableModels.length === 0) {
      // Every model on this account is quota-exhausted for the day. Mark
      // the client itself as exhausted so future requests skip it fast.
      client.quotaExhaustedUntil = Math.max(
        client.quotaExhaustedUntil,
        Math.min(...Object.values(client.modelQuotaUntil))
      );
      continue;
    }

    let quotaFailuresOnClient = 0;

    for (const modelName of availableModels) {
      const model = getModel(client, modelName);
      let modelKilledBy = null; // 'quota' | 'transient' | null

      // Up to 3 attempts per (client, model): handles transient 429-per-minute and 5xx blips.
      for (let attempt = 0; attempt < 3; attempt++) {
        try {
          const result = await model.generateContent({
            contents: [{ role: 'user', parts: [{ text: prompt }] }],
            generationConfig,
          });
          // Success — log if we ended up on anything other than the primary path.
          const isPrimaryClient = client === clients[0];
          const isPrimaryModel = modelName === primaryModel;
          if (!isPrimaryClient || !isPrimaryModel) {
            console.log(`[Gemini] ✓ Served by ${client.label} / ${modelName}`);
          }
          return result.response.text();
        } catch (e) {
          lastErr = e;
          const status = statusOf(e);
          const msg = e?.message || '';

          // 429 — rate limit or quota
          if (status === 429) {
            const isPerMinute = /per\s*minute|RequestsPerMinute/i.test(msg);
            if (isPerMinute && attempt < 2) {
              const m = msg.match(/retry in ([\d.]+)s/i);
              const waitMs = m ? Math.min(parseFloat(m[1]) * 1000 + 500, 8000) : 4000;
              console.warn(
                `[Gemini] ${client.label} / ${modelName} per-minute limit; wait ${waitMs}ms (attempt ${attempt + 1}/3)`
              );
              await sleep(waitMs);
              continue;
            }
            modelKilledBy = 'quota';
            console.warn(
              `[Gemini] ${client.label} / ${modelName} quota hit — trying next model…`
            );
            break; // exit attempt loop, try next model
          }

          // 5xx — transient Google-side error. Retry with exponential back-off,
          // then fall through to the next model.
          if (status >= 500 && status < 600) {
            if (attempt < 2) {
              const waitMs = 800 * Math.pow(2, attempt); // 800ms, 1600ms
              console.warn(
                `[Gemini] ${client.label} / ${modelName} returned ${status}; retry in ${waitMs}ms (attempt ${attempt + 1}/3)`
              );
              await sleep(waitMs);
              continue;
            }
            modelKilledBy = 'transient';
            console.warn(
              `[Gemini] ${client.label} / ${modelName} kept failing with ${status}, trying next model…`
            );
            break;
          }

          // 404 — model was retired by Google ("models/X is no longer available").
          // Skip straight to the next model in the chain; retrying the same one
          // would just 404 again forever.
          if (status === 404) {
            modelKilledBy = 'retired';
            console.warn(
              `[Gemini] ${client.label} / ${modelName} returned 404 (model retired). ` +
                `Trying next model…`
            );
            break;
          }

          // Network glitch — retry on the same model, then move on
          if (isNetworkError(e)) {
            if (attempt < 2) {
              const waitMs = 1000 * (attempt + 1);
              console.warn(
                `[Gemini] ${client.label} / ${modelName} network error ${e.code}; retry in ${waitMs}ms`
              );
              await sleep(waitMs);
              continue;
            }
            modelKilledBy = 'transient';
            console.warn(
              `[Gemini] ${client.label} / ${modelName} network errors persist, trying next model…`
            );
            break;
          }

          // 400 / 401 / 403 — key is bad (invalid / revoked / not authorised
          // for Generative Language API). Disable this whole account for the
          // process lifetime and try the next one.
          if (status === 400 || status === 401 || status === 403) {
            client.disabled = true;
            client.disabledReason =
              status === 400
                ? 'invalid API key format'
                : status === 401
                ? 'unauthorized (key rejected)'
                : 'forbidden (Generative Language API not enabled)';
            console.warn(
              `[Gemini] ✗ Disabling ${client.label} — ${client.disabledReason} (HTTP ${status}). ` +
                `Fix or replace this key in server/.env.`
            );
            modelKilledBy = 'disabled';
            break;
          }

          // Anything else — parse errors etc. — rethrow immediately.
          throw e;
        }
      } // attempt loop

      if (modelKilledBy === 'disabled') {
        // The whole account is bad — don't try more models on it.
        break;
      }

      if (modelKilledBy === 'quota') {
        quotaFailuresOnClient += 1;
        // If this is a *daily* quota signal, mark ONLY THIS MODEL on this
        // account as exhausted for 24h. Other models on the same account
        // have separate per-day counters ("…PerProjectPerModel"), so we
        // still want to try them before rotating to the next account.
        if (isDailyQuota(lastErr?.message || '')) {
          client.modelQuotaUntil[modelName] = now + 24 * 60 * 60 * 1000;
          console.warn(
            `[Gemini] ↳ ${client.label} / ${modelName} daily quota exhausted — trying next model on same account…`
          );
        }
      }
    } // model loop

    // If every model we were allowed to try on this account failed with
    // 429, treat the whole account as exhausted for ~24h and try the
    // next account.
    if (quotaFailuresOnClient === availableModels.length && availableModels.length > 0) {
      client.quotaExhaustedUntil = now + 24 * 60 * 60 * 1000;
      // Also record every model as exhausted so subsequent requests skip
      // this account without wasting network calls.
      for (const m of availableModels) {
        client.modelQuotaUntil[m] = now + 24 * 60 * 60 * 1000;
      }
      if (clients.length > 1) {
        console.warn(
          `[Gemini] ⚠ ${client.label} — all ${availableModels.length} models exhausted; switching to next account.`
        );
      }
    }
  } // client loop

  // Every account × every model exhausted — surface a clear, actionable message.
  const lastStatus = statusOf(lastErr);
  const disabledClients = clients.filter((c) => c.disabled);
  const quotaClients = clients.filter((c) => !c.disabled && c.quotaExhaustedUntil > now);
  const stillHealthy = clients.filter((c) => !c.disabled && c.quotaExhaustedUntil <= now);
  let message;
  let status = 503;

  if (disabledClients.length && stillHealthy.length === 0 && quotaClients.length === 0) {
    // Nothing usable AT ALL — every configured key is bad.
    const list = disabledClients.map((c) => `${c.label}: ${c.disabledReason}`).join('; ');
    message =
      `All configured Gemini keys are invalid. ${list}. ` +
      `Open server/.env and replace the bad key(s) with a real one from ` +
      `https://aistudio.google.com/app/apikey (must start with "AIzaSy" and be 39 chars).`;
    status = 500;
  } else if (disabledClients.length && quotaClients.length && stillHealthy.length === 0) {
    // A mix — some accounts quota-exhausted, others outright invalid.
    const bad = disabledClients.map((c) => c.label).join(', ');
    const exhausted = quotaClients.map((c) => c.label).join(', ');
    message =
      `Auto-failover ran out of usable accounts. ` +
      `Quota-exhausted (will retry after daily reset): ${exhausted}. ` +
      `Invalid key(s) disabled — please fix in server/.env: ${bad}. ` +
      `Use https://aistudio.google.com/app/apikey to create a valid key (must start with "AIzaSy").`;
    status = 429;
  } else if (lastStatus === 429) {
    message =
      clients.length > 1
        ? `All ${clients.length} configured Gemini accounts hit their free-tier quota. Please wait for the daily reset or add another API key (GEMINI_API_KEY_${clients.length + 1}) from a different Google account.`
        : 'All AI models hit their free-tier quota for today. Add GEMINI_API_KEY_2 in server/.env from a different Google account to enable auto-failover, or wait for the daily reset.';
    status = 429;
  } else if (lastStatus >= 500) {
    message = `Google Gemini is currently unavailable (HTTP ${lastStatus}). Please retry in a few seconds.`;
  } else {
    message = `AI request failed: ${lastErr?.message || 'unknown error'}`;
  }
  const err = new Error(message);
  err.status = status;
  err.cause = lastErr;
  throw err;
}

async function summarize(text, lang = 'en') {
  const prompt = `You are an expert study assistant. Read the following study material and produce:
1. A concise overview (4-6 sentences)
2. Key Points as a bulleted list (8-12 bullets)
3. Important Definitions / Formulas (if any)
4. A 5-sentence "Quick Revision" block at the end.

Format the answer in clean Markdown with these headings:
## Overview
## Key points
## Definitions / formulas
## Quick revision

Do NOT return JSON. Do NOT wrap the whole answer in a code fence.

${langInstruction(lang)}

STUDY MATERIAL:
"""
${clampText(text)}
"""`;
  return generate(prompt);
}

async function generateMCQs(text, count = 10, lang = 'en') {
  const prompt = `Generate exactly ${count} multiple-choice questions from the study material below.

Return ONLY valid JSON (no markdown fences, no commentary) matching this schema:
{
  "questions": [
    {
      "question": "string",
      "options": ["A", "B", "C", "D"],
      "answer": "the exact correct option string from options",
      "explanation": "1-2 sentence explanation"
    }
  ]
}

Rules:
- Cover different topics from the material.
- Make distractors plausible.
- "answer" MUST exactly equal one of the strings in "options".

${langInstruction(lang)}

STUDY MATERIAL:
"""
${clampText(text)}
"""`;
  const raw = await generate(prompt);
  return parseJSON(raw);
}

async function chatWithDoc(text, question, history = [], lang = 'en') {
  const historyBlock = history
    .slice(-6)
    .map((m) => `${m.role === 'user' ? 'User' : 'Assistant'}: ${m.content}`)
    .join('\n');

  const l = normalizeLang(lang);
  const notFoundMsg =
    l === 'tg'
      ? '"Inda document-la indha info kedaikala da."'
      : l === 'ta'
      ? '"இந்த ஆவணத்தில் அந்த தகவல் கிடைக்கவில்லை."'
      : '"I couldn\'t find that in this document."';

  const inputHint = chatInputInstruction(lang);

  const prompt = `You are a precise study tutor. Answer ONLY using the provided document.

${inputHint ? inputHint + '\n\n' : ''}STRICT RULES:
1. Match the answer length to the question:
   - Factual / "what is" / "define" → 1-2 short sentences.
   - "List" / "name the" → a short bullet list (max 5 items).
   - "Explain" / "how does" → 3-5 sentences max, or up to 6 short bullets.
   - "Compare" → a tiny markdown table (max 3 rows).
2. NEVER pad with restating the question, disclaimers, or "in conclusion".
3. NEVER dump the entire document or large blocks of original text.
4. NEVER add information that is not in the document.
5. If the answer is not in the document, reply with EXACTLY:
   ${notFoundMsg}
6. Use plain language. Avoid filler words like "basically", "essentially", "it is important to note".
7. Prefer bullets over paragraphs when listing 2+ items.
8. The document is in English. Match document concepts to the user's question even
   if the question is phrased in Tanglish or Tamil — never refuse just because
   the wording doesn't appear verbatim in the document.
9. When addressing the user directly, ALWAYS call them "buddy". NEVER use "bro",
   "dude", "da", "machi", "boss", "friend", "man", or any other casual address —
   in any language, including Tanglish and Tamil. Example (Tanglish):
   ✗ "sari da, indha concept simple bro" → ✓ "sari buddy, indha concept simple".

${langInstruction(lang)}

DOCUMENT:
"""
${clampText(text)}
"""

${historyBlock ? `Recent conversation:\n${historyBlock}\n` : ''}
User question: ${question}

Answer:`;
  let answer = await generate(prompt, { maxOutputTokens: 512, temperature: 0.3 });
  // Defensive trim — remove leading/trailing whitespace and hard-cap runaway responses
  answer = (answer || '').trim();
  if (answer.length > 4000) answer = answer.slice(0, 4000) + '…';
  return answer;
}

async function generateFlashcards(text, count = 10, lang = 'en') {
  const prompt = `Create ${count} study flashcards from the material below.

Return ONLY valid JSON (no markdown fences, no commentary, no trailing text):
{
  "flashcards": [
    { "front": "question or term", "back": "answer or definition" }
  ]
}

Strict rules:
- Escape every double-quote inside strings as \\".
- Do not use smart/curly quotes.
- No trailing commas.
- Keep each front <= 120 chars and each back <= 240 chars so the response fits in one message.

${langInstruction(lang)}

STUDY MATERIAL:
"""
${clampText(text)}
"""`;

  // 10 cards in Tamil/Tanglish can easily exceed 2K tokens; give it room.
  const opts = { json: true, maxOutputTokens: 4096 };

  const tryParseOrSalvage = (raw) => {
    try {
      return parseJSON(raw);
    } catch (e) {
      // Last-resort salvage: pull out every well-formed {"front":..,"back":..}
      const salvaged = extractFlashcardObjects(raw || '');
      if (salvaged.length >= 3) return { flashcards: salvaged };
      throw e;
    }
  };

  let raw = await generate(prompt, opts);
  try {
    return tryParseOrSalvage(raw);
  } catch (e) {
    // One retry with a stricter reminder — usually fixes transient formatting issues.
    const retryPrompt =
      prompt +
      '\n\nIMPORTANT: Your previous reply was not valid JSON. Return ONLY the JSON object above, with no prose, no code fences, and no trailing characters.';
    raw = await generate(retryPrompt, opts);
    return tryParseOrSalvage(raw);
  }
}

async function analyzePerformance(details, score, lang = 'en') {
  const correct = details.filter((d) => d.isCorrect);
  const wrong = details.filter((d) => !d.isCorrect);

  const fmt = (arr) =>
    arr
      .map(
        (d, i) =>
          `${i + 1}. Q: ${d.question}\n   Correct: ${d.correctAnswer}\n   User: ${d.userAnswer || '(no answer)'}`
      )
      .join('\n');

  const prompt = `You are an encouraging study coach. A student just attempted a quiz and scored ${score}%.

CORRECTLY ANSWERED:
${correct.length ? fmt(correct) : '(none)'}

INCORRECTLY ANSWERED / SKIPPED:
${wrong.length ? fmt(wrong) : '(none)'}

Analyze the topics involved and produce personalized feedback.

Return ONLY valid JSON in this exact shape:
{
  "verdict": "one short sentence summarizing overall performance",
  "strengths": ["topic the student is strong in", "..."],
  "weaknesses": ["topic the student needs to work on", "..."],
  "tips": ["concrete improvement tip 1", "tip 2", "tip 3"],
  "motivation": "one warm motivational sentence"
}

Rules:
- 2-4 items in each list, kept short (max ~10 words each).
- If there are no wrong answers, weaknesses can be ["No major weaknesses detected — keep going!"] and tips should focus on next-level mastery.
- Tone: friendly, specific, actionable.

${langInstruction(lang)}`;

  const raw = await generate(prompt);
  return parseJSON(raw);
}

// ---------------------------------------------------------------------------
// Exam Importance Predictor
// ---------------------------------------------------------------------------
async function generateExamImportance(text, lang = 'en') {
  const prompt = `You are an experienced university professor analyzing study material and
predicting the most important examination topics for a final-semester student.

Read the study material below and identify which topics are MOST LIKELY to appear
in the upcoming university examination. Use your professorial judgement based on
how often the concept is repeated, its foundational importance, and how testable it is.

Return ONLY valid JSON (no markdown fences, no commentary) in this EXACT shape:
{
  "topics": [
    {
      "topic": "short topic name",
      "importanceScore": 0-100,
      "difficulty": "Easy" | "Medium" | "Hard",
      "examProbability": "Low" | "Medium" | "High" | "Very High",
      "reason": "1 short sentence on why this is important"
    }
  ],
  "mustStudy": ["topic name", "..."],
  "optionalStudy": ["topic name", "..."],
  "expected2MarkQuestions": ["short question text", "..."],
  "expected5MarkQuestions": ["short question text", "..."],
  "expected10MarkQuestions": ["short question text", "..."],
  "expected16MarkQuestions": ["short question text", "..."],
  "revisionPriority": ["topic name in priority order", "..."]
}

Rules:
- Provide 6-12 topics, sorted by importanceScore DESC.
- "mustStudy" = topics with importanceScore >= 75. "optionalStudy" = below 50.
- 3-6 questions per mark category. Each question must be answerable strictly
  from the study material.
- "revisionPriority" lists topics in the order a student should revise them.
- Keep all strings concise (max ~18 words each).

${langInstruction(lang)}

STUDY MATERIAL:
"""
${clampText(text)}
"""`;
  const raw = await generate(prompt, { maxOutputTokens: 3072 });
  return parseJSON(raw);
}

// ---------------------------------------------------------------------------
// Last Night Study Mode
// ---------------------------------------------------------------------------
async function generateLastNight(text, duration = 60, lang = 'en') {
  const dur = [30, 60, 120, 240].includes(+duration) ? +duration : 60;
  const prompt = `Act as a senior university professor preparing a student to PASS tomorrow's
exam with only ${dur} minutes of study time available tonight.

Be ruthless: pick ONLY the highest-scoring, most exam-worthy concepts from the
study material below. Skip anything low-yield. Your job is to maximize marks per
minute spent.

Return ONLY valid JSON (no markdown fences, no commentary) in this EXACT shape:
{
  "duration": "${dur}",
  "mustKnowConcepts": [
    { "concept": "short name", "summary": "2-3 line crisp explanation", "whyItMatters": "1 line" }
  ],
  "criticalDefinitions": [
    { "term": "term", "definition": "1-2 line exam-ready definition" }
  ],
  "importantFormulas": [
    { "name": "name", "formula": "the formula in plain text or LaTeX-like syntax", "use": "when to use it" }
  ],
  "highProbabilityQuestions": [
    { "question": "exam-style question", "answerHint": "1-2 line answer hint" }
  ],
  "memoryTricks": [
    { "topic": "topic", "trick": "mnemonic or memory aid in 1 line" }
  ],
  "revisionPlan": [
    { "timeBlock": "0-10 mins", "task": "what to do in this block" }
  ]
}

Rules:
- Number of items must scale with duration:
  * 30 min  → 3 concepts, 4 definitions, 2 formulas, 4 questions, 3 tricks, 3 time blocks
  * 60 min  → 5 concepts, 6 definitions, 3 formulas, 6 questions, 4 tricks, 5 time blocks
  * 120 min → 8 concepts, 8 definitions, 4 formulas, 8 questions, 5 tricks, 8 time blocks
  * 240 min → 12 concepts, 12 definitions, 6 formulas, 10 questions, 6 tricks, 12 time blocks
- "revisionPlan" time blocks MUST cover the FULL ${dur} minutes with no gaps.
- If the material has no formulas, return an empty array for "importantFormulas".
- Keep every string short and exam-focused.

${langInstruction(lang)}

STUDY MATERIAL:
"""
${clampText(text)}
"""`;
  const raw = await generate(prompt, { maxOutputTokens: 3072 });
  const data = parseJSON(raw);
  data.duration = String(dur);
  return data;
}

// ---------------------------------------------------------------------------
// AI Study Planner
// ---------------------------------------------------------------------------
async function generateStudyPlan(text, opts = {}) {
  const {
    examDate,
    dailyHours = 2,
    confidence = 'Beginner',
    lang = 'en',
    documentTitle = 'Study Material',
  } = opts;

  // Compute days available
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const exam = new Date(examDate);
  exam.setHours(0, 0, 0, 0);
  const daysAvailable = Math.max(1, Math.round((exam - today) / (1000 * 60 * 60 * 24)));

  const prompt = `Act as an academic mentor and generate a realistic study plan that maximizes
exam success for a student with the following profile:

- Document title: ${documentTitle}
- Days available until exam: ${daysAvailable}
- Daily study hours: ${dailyHours}
- Current confidence level: ${confidence}

Read the study material below, identify all important topics, then design a
day-by-day plan that distributes those topics across ${daysAvailable} days,
reserving the LAST 1-2 days exclusively for revision and mock tests.

Return ONLY valid JSON (no markdown fences, no commentary) in this EXACT shape:
{
  "studyDays": ${daysAvailable},
  "completionProbability": 0-100,
  "dailyPlan": [
    {
      "day": 1,
      "topics": ["topic 1", "topic 2"],
      "hours": ${dailyHours},
      "goal": "what the student should be able to do by end of day",
      "type": "study" | "revision" | "mock" | "final"
    }
  ],
  "revisionDays": [day numbers that are pure revision],
  "mockTestDays": [day numbers reserved for mock tests],
  "finalRevisionDay": last-day-number
}

Rules:
- "dailyPlan" MUST have exactly ${daysAvailable} entries, one per day, days 1..${daysAvailable}.
- "completionProbability" reflects the realistic chance of finishing the syllabus
  given the confidence level (Beginner ~ lower, Advanced ~ higher) and time available.
- For Beginner: schedule lighter topics first and add an extra revision pass.
- For Advanced: focus on harder concepts and more mock tests.
- Each day's "topics" should have 1-4 items, sized to fit ${dailyHours} hours.
- "type" defaults to "study". Use "revision" / "mock" / "final" appropriately.
- Keep every string concise.

${langInstruction(lang)}

STUDY MATERIAL:
"""
${clampText(text)}
"""`;

  const raw = await generate(prompt, { maxOutputTokens: 4096 });
  const data = parseJSON(raw);
  // Defensive: ensure dailyPlan is an array of length = daysAvailable
  if (!Array.isArray(data.dailyPlan)) data.dailyPlan = [];
  data.studyDays = daysAvailable;
  return data;
}

function parseJSON(raw) {
  if (!raw) throw new Error('Empty AI response');
  // Strip code fences if the model added them
  let cleaned = raw.trim();
  cleaned = cleaned.replace(/^```(?:json)?\s*/i, '').replace(/```\s*$/i, '');
  const firstBrace = cleaned.indexOf('{');
  const lastBrace = cleaned.lastIndexOf('}');
  if (firstBrace !== -1 && lastBrace !== -1) {
    cleaned = cleaned.slice(firstBrace, lastBrace + 1);
  }
  // Normalize common LLM formatting quirks that break JSON.parse:
  //  - Smart / curly quotes -> straight quotes
  //  - Trailing commas before } or ]
  cleaned = cleaned
    .replace(/[\u201C\u201D]/g, '"')
    .replace(/[\u2018\u2019]/g, "'")
    .replace(/,\s*([}\]])/g, '$1');
  try {
    return JSON.parse(cleaned);
  } catch (e) {
    const err = new Error('AI returned invalid JSON. Please retry.');
    err.status = 502;
    throw err;
  }
}

// Best-effort recovery for flashcard responses that JSON.parse rejects
// (usually because the model got truncated mid-string). Finds every
// well-formed { "front": "...", "back": "..." } object and returns them.
function extractFlashcardObjects(raw) {
  const objects = [];
  const re = /\{\s*"front"\s*:\s*"((?:\\.|[^"\\])*)"\s*,\s*"back"\s*:\s*"((?:\\.|[^"\\])*)"\s*\}/g;
  let m;
  while ((m = re.exec(raw)) !== null) {
    // Unescape the two most common escapes so display looks clean
    const unescape = (s) => s.replace(/\\"/g, '"').replace(/\\n/g, '\n');
    objects.push({ front: unescape(m[1]), back: unescape(m[2]) });
  }
  return objects;
}

module.exports = {
  summarize,
  generateMCQs,
  chatWithDoc,
  generateFlashcards,
  analyzePerformance,
  generateExamImportance,
  generateLastNight,
  generateStudyPlan,
  normalizeLang,
  isConfigured: () => clients.length > 0,
};
