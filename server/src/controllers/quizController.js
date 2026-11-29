const QuizAttempt = require('../models/QuizAttempt');
const Document = require('../models/Document');
const gemini = require('../services/geminiService');

exports.submit = async (req, res, next) => {
  try {
    const { documentId, questions, answers, lang } = req.body;
    if (!documentId || !Array.isArray(questions) || !Array.isArray(answers)) {
      return res.status(400).json({ message: 'documentId, questions and answers are required' });
    }
    const doc = await Document.findOne({ _id: documentId, user: req.user.id });
    if (!doc) return res.status(404).json({ message: 'Document not found' });

    const details = questions.map((q, idx) => {
      const userAnswer = answers[idx] || '';
      const isCorrect = userAnswer && userAnswer === q.answer;
      return {
        question: q.question,
        options: q.options,
        correctAnswer: q.answer,
        userAnswer,
        isCorrect: !!isCorrect,
      };
    });
    const correctAnswers = details.filter((d) => d.isCorrect).length;
    const totalQuestions = details.length;
    const score = totalQuestions ? Math.round((correctAnswers / totalQuestions) * 100) : 0;

    // AI-generated personalized analysis (best-effort; never blocks submission)
    let analysis = null;
    try {
      analysis = await gemini.analyzePerformance(details, score, gemini.normalizeLang(lang || 'en'));
    } catch (e) {
      console.warn('[Quiz] AI analysis failed:', e.message);
      analysis = {
        verdict:
          score >= 80
            ? 'Great job! Strong overall understanding.'
            : score >= 50
            ? 'Decent attempt — keep practicing.'
            : 'Tough one — review the material and try again.',
        strengths: [],
        weaknesses: [],
        tips: ['Re-read the document summary', 'Retake the quiz after revising'],
        motivation: 'Every attempt brings you closer to mastery!',
      };
    }

    const attempt = await QuizAttempt.create({
      user: req.user.id,
      document: doc._id,
      documentTitle: doc.title,
      totalQuestions,
      correctAnswers,
      score,
      details,
      analysis,
    });

    res.status(201).json({ attempt });
  } catch (e) {
    next(e);
  }
};

exports.history = async (req, res, next) => {
  try {
    const attempts = await QuizAttempt.find({ user: req.user.id })
      .select('documentTitle totalQuestions correctAnswers score createdAt document')
      .sort({ createdAt: -1 })
      .limit(50);
    res.json({ attempts });
  } catch (e) {
    next(e);
  }
};

exports.attempt = async (req, res, next) => {
  try {
    const attempt = await QuizAttempt.findOne({ _id: req.params.id, user: req.user.id });
    if (!attempt) return res.status(404).json({ message: 'Attempt not found' });
    res.json({ attempt });
  } catch (e) {
    next(e);
  }
};

exports.stats = async (req, res, next) => {
  try {
    const attempts = await QuizAttempt.find({ user: req.user.id }).select(
      'score totalQuestions correctAnswers createdAt documentTitle'
    );
    const totalAttempts = attempts.length;
    const avgScore = totalAttempts
      ? Math.round(attempts.reduce((s, a) => s + a.score, 0) / totalAttempts)
      : 0;
    const bestScore = attempts.reduce((m, a) => Math.max(m, a.score), 0);
    const totalQuestions = attempts.reduce((s, a) => s + a.totalQuestions, 0);
    const totalCorrect = attempts.reduce((s, a) => s + a.correctAnswers, 0);
    res.json({
      totalAttempts,
      avgScore,
      bestScore,
      totalQuestions,
      totalCorrect,
      recent: attempts
        .slice(-10)
        .map((a) => ({ score: a.score, date: a.createdAt, title: a.documentTitle })),
    });
  } catch (e) {
    next(e);
  }
};
