require('dotenv').config();
const dns = require('dns');
// Use public DNS resolvers so MongoDB Atlas SRV lookups work behind ISPs
// or networks that block DNS SRV queries on the default resolver.
dns.setServers(['8.8.8.8', '1.1.1.1', '8.8.4.4']);

const express = require('express');
const cors = require('cors');
const mongoose = require('mongoose');

const authRoutes = require('./routes/authRoutes');
const documentRoutes = require('./routes/documentRoutes');
const aiRoutes = require('./routes/aiRoutes');
const quizRoutes = require('./routes/quizRoutes');

const app = express();

app.use(cors());
app.use(express.json({ limit: '10mb' }));

// ---------------------------------------------------------------------------
// DB readiness tracking
// ---------------------------------------------------------------------------
// Why: when MongoDB is unreachable, Mongoose queries silently buffer for
// `bufferTimeoutMS` (default 10s) and then throw a generic "buffering timed
// out" error. That hides the *real* cause (bad auth / IP not whitelisted /
// cluster paused). We disable buffering and add an explicit readiness guard
// so every API call gets a fast, actionable 503 instead.
mongoose.set('bufferCommands', false);
mongoose.set('strictQuery', true);

let lastDbError = null;

function dbStateName() {
  // 0 disconnected, 1 connected, 2 connecting, 3 disconnecting
  return ['disconnected', 'connected', 'connecting', 'disconnecting'][mongoose.connection.readyState] || 'unknown';
}

app.get('/', (_req, res) => {
  res.json({
    ok: true,
    name: 'AI Study Material Generator API',
    db: dbStateName(),
    dbError: lastDbError || undefined,
  });
});

// Short-circuit any /api/* call if the DB isn't ready — fail fast with a
// clear message instead of letting Mongoose buffer for 10s.
app.use('/api', (_req, res, next) => {
  if (mongoose.connection.readyState === 1) return next();
  return res.status(503).json({
    message:
      'Database is not connected. Check the backend logs — most common causes: bad MongoDB credentials, IP not whitelisted in Atlas, or the cluster is paused/restarting.',
    db: dbStateName(),
    dbError: lastDbError,
  });
});

app.use('/api/auth', authRoutes);
app.use('/api/documents', documentRoutes);
app.use('/api/ai', aiRoutes);
app.use('/api/quiz', quizRoutes);

// Centralized error handler
app.use((err, _req, res, _next) => {
  console.error('[Error]', err);
  res.status(err.status || 500).json({
    message: err.message || 'Internal Server Error',
  });
});

const PORT = process.env.PORT || 5000;
const MONGO_URI = process.env.MONGO_URI;

// ---------------------------------------------------------------------------
// Mongo connection with auto-retry & self-healing
// ---------------------------------------------------------------------------
// On startup we kick off a connection attempt; if it fails we keep retrying
// in the background with exponential back-off (capped). Fatal errors like
// bad credentials are also retried so the moment you fix .env + nodemon
// reloads, or the moment you fix the password in Atlas, the next attempt
// succeeds — no manual `rs` needed.
const RETRY_BASE_MS = 3000;
const RETRY_MAX_MS = 30000;
let retryAttempt = 0;
let retryTimer = null;

mongoose.connection.on('connected', () => {
  retryAttempt = 0;
  lastDbError = null;
  console.log('[DB] Connected to MongoDB');
});
mongoose.connection.on('disconnected', () => {
  console.warn('[DB] Disconnected — will retry…');
  scheduleReconnect();
});
mongoose.connection.on('error', (e) => {
  lastDbError = e && e.message ? e.message : String(e);
  console.error('[DB] Error event:', lastDbError);
});

function scheduleReconnect() {
  if (retryTimer || mongoose.connection.readyState === 1 || mongoose.connection.readyState === 2) return;
  const delay = Math.min(RETRY_BASE_MS * Math.pow(2, retryAttempt), RETRY_MAX_MS);
  retryAttempt += 1;
  console.log(`[DB] Reconnect attempt #${retryAttempt} in ${delay}ms`);
  retryTimer = setTimeout(() => {
    retryTimer = null;
    connectDb();
  }, delay);
}

async function connectDb() {
  if (!MONGO_URI) {
    lastDbError = 'MONGO_URI is not set in .env';
    console.error('[DB] ' + lastDbError);
    return;
  }
  try {
    await mongoose.connect(MONGO_URI, {
      serverSelectionTimeoutMS: 8000,
      socketTimeoutMS: 45000,
    });
  } catch (err) {
    lastDbError = err && err.message ? err.message : String(err);
    console.error('[DB] Connection failed:', lastDbError);
    scheduleReconnect();
  }
}

// Start HTTP server immediately so the frontend can reach /api/* and receive
// a proper 503 with diagnostic info while the DB is reconnecting.
app.listen(PORT, () => {
  console.log(`[Server] Running on http://localhost:${PORT}`);
  connectDb();
});
