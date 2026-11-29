const Document = require('../models/Document');
const StudyPlan = require('../models/StudyPlan');
const gemini = require('../services/geminiService');

async function loadDoc(req) {
  const doc = await Document.findOne({ _id: req.params.id, user: req.user.id });
  if (!doc) {
    const err = new Error('Document not found');
    err.status = 404;
    throw err;
  }
  return doc;
}

function getLang(req) {
  return gemini.normalizeLang(req.query.lang || req.body?.lang || 'en');
}

exports.summary = async (req, res, next) => {
  try {
    const doc = await loadDoc(req);
    const lang = getLang(req);
    const sameLang = (doc.summaryLang || 'en') === lang;
    if (doc.summary && sameLang && req.query.refresh !== '1') {
      return res.json({ summary: doc.summary, cached: true, lang });
    }
    const summary = await gemini.summarize(doc.text, lang);
    doc.summary = summary;
    doc.summaryLang = lang;
    await doc.save();
    res.json({ summary, cached: false, lang });
  } catch (e) {
    next(e);
  }
};

exports.mcqs = async (req, res, next) => {
  try {
    const doc = await loadDoc(req);
    const count = Math.min(Math.max(parseInt(req.query.count, 10) || 10, 3), 20);
    const data = await gemini.generateMCQs(doc.text, count, getLang(req));
    res.json({ ...data, documentTitle: doc.title });
  } catch (e) {
    next(e);
  }
};

exports.flashcards = async (req, res, next) => {
  try {
    const doc = await loadDoc(req);
    const count = Math.min(Math.max(parseInt(req.query.count, 10) || 10, 3), 20);
    const data = await gemini.generateFlashcards(doc.text, count, getLang(req));
    res.json(data);
  } catch (e) {
    next(e);
  }
};

exports.chat = async (req, res, next) => {
  try {
    const doc = await loadDoc(req);
    const { question, history } = req.body;
    if (!question) return res.status(400).json({ message: 'question is required' });
    const answer = await gemini.chatWithDoc(doc.text, question, history || [], getLang(req));
    res.json({ answer });
  } catch (e) {
    next(e);
  }
};

// ---------------------------------------------------------------------------
// Exam Importance Predictor
// ---------------------------------------------------------------------------
exports.examImportance = async (req, res, next) => {
  try {
    const doc = await loadDoc(req);
    const lang = getLang(req);
    const cache = doc.examImportance || {};
    if (cache[lang] && req.query.refresh !== '1') {
      return res.json({ ...cache[lang], cached: true, lang });
    }
    const data = await gemini.generateExamImportance(doc.text, lang);
    const payload = { ...data, generatedAt: new Date().toISOString() };
    doc.examImportance = { ...cache, [lang]: payload };
    doc.markModified('examImportance');
    await doc.save();
    res.json({ ...payload, cached: false, lang });
  } catch (e) {
    next(e);
  }
};

// ---------------------------------------------------------------------------
// Last Night Study Mode
// ---------------------------------------------------------------------------
exports.lastNight = async (req, res, next) => {
  try {
    const doc = await loadDoc(req);
    const lang = getLang(req);
    const duration = [30, 60, 120, 240].includes(parseInt(req.query.duration, 10))
      ? parseInt(req.query.duration, 10)
      : 60;
    const cacheKey = `${lang}-${duration}`;
    const cache = doc.lastNight || {};
    if (cache[cacheKey] && req.query.refresh !== '1') {
      return res.json({ ...cache[cacheKey], cached: true, lang });
    }
    const data = await gemini.generateLastNight(doc.text, duration, lang);
    const payload = { ...data, generatedAt: new Date().toISOString() };
    doc.lastNight = { ...cache, [cacheKey]: payload };
    doc.markModified('lastNight');
    await doc.save();
    res.json({ ...payload, cached: false, lang });
  } catch (e) {
    next(e);
  }
};

// ---------------------------------------------------------------------------
// AI Study Planner
// ---------------------------------------------------------------------------
exports.createStudyPlan = async (req, res, next) => {
  try {
    const { documentId, examDate, dailyHours, confidence, lang } = req.body;
    if (!documentId || !examDate) {
      return res.status(400).json({ message: 'documentId and examDate are required' });
    }
    const doc = await Document.findOne({ _id: documentId, user: req.user.id });
    if (!doc) return res.status(404).json({ message: 'Document not found' });

    const exam = new Date(examDate);
    if (Number.isNaN(exam.getTime())) {
      return res.status(400).json({ message: 'Invalid examDate' });
    }
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const examMidnight = new Date(exam);
    examMidnight.setHours(0, 0, 0, 0);
    if (examMidnight < today) {
      return res.status(400).json({ message: 'examDate must be today or in the future' });
    }

    const hours = Math.min(Math.max(parseFloat(dailyHours) || 2, 0.5), 16);
    const conf = ['Beginner', 'Intermediate', 'Advanced'].includes(confidence)
      ? confidence
      : 'Beginner';
    const lng = gemini.normalizeLang(lang || 'en');

    const aiPlan = await gemini.generateStudyPlan(doc.text, {
      examDate: exam,
      dailyHours: hours,
      confidence: conf,
      lang: lng,
      documentTitle: doc.title,
    });

    // Annotate dailyPlan with concrete dates
    const startDate = new Date(today);
    const dailyPlan = (aiPlan.dailyPlan || []).map((d, idx) => {
      const date = new Date(startDate);
      date.setDate(startDate.getDate() + idx);
      return {
        day: d.day || idx + 1,
        date: date.toISOString().slice(0, 10),
        topics: Array.isArray(d.topics) ? d.topics : [],
        hours: typeof d.hours === 'number' ? d.hours : hours,
        goal: d.goal || '',
        type: ['study', 'revision', 'mock', 'final'].includes(d.type) ? d.type : 'study',
      };
    });

    const plan = await StudyPlan.create({
      user: req.user.id,
      document: doc._id,
      documentTitle: doc.title,
      examDate: exam,
      dailyHours: hours,
      confidence: conf,
      lang: lng,
      studyDays: aiPlan.studyDays || dailyPlan.length,
      completionProbability: Math.min(Math.max(aiPlan.completionProbability || 0, 0), 100),
      dailyPlan,
      revisionDays: Array.isArray(aiPlan.revisionDays) ? aiPlan.revisionDays : [],
      mockTestDays: Array.isArray(aiPlan.mockTestDays) ? aiPlan.mockTestDays : [],
      finalRevisionDay: aiPlan.finalRevisionDay,
      progress: [],
      completionPercentage: 0,
    });

    res.status(201).json({ plan });
  } catch (e) {
    next(e);
  }
};

exports.listStudyPlans = async (req, res, next) => {
  try {
    const plans = await StudyPlan.find({ user: req.user.id })
      .select('documentTitle examDate dailyHours confidence studyDays completionPercentage createdAt')
      .sort({ createdAt: -1 });
    res.json({ plans });
  } catch (e) {
    next(e);
  }
};

exports.getStudyPlan = async (req, res, next) => {
  try {
    const plan = await StudyPlan.findOne({ _id: req.params.id, user: req.user.id });
    if (!plan) return res.status(404).json({ message: 'Study plan not found' });
    res.json({ plan: enrichPlan(plan) });
  } catch (e) {
    next(e);
  }
};

exports.updateStudyPlanProgress = async (req, res, next) => {
  try {
    const { day, completed } = req.body;
    if (typeof day !== 'number') {
      return res.status(400).json({ message: 'day (number) is required' });
    }
    const plan = await StudyPlan.findOne({ _id: req.params.id, user: req.user.id });
    if (!plan) return res.status(404).json({ message: 'Study plan not found' });
    const set = new Set(plan.progress || []);
    if (completed) set.add(day);
    else set.delete(day);
    plan.progress = Array.from(set).sort((a, b) => a - b);
    plan.recomputeCompletion();
    await plan.save();
    res.json({ plan: enrichPlan(plan) });
  } catch (e) {
    next(e);
  }
};

exports.deleteStudyPlan = async (req, res, next) => {
  try {
    const plan = await StudyPlan.findOneAndDelete({ _id: req.params.id, user: req.user.id });
    if (!plan) return res.status(404).json({ message: 'Study plan not found' });
    res.json({ ok: true });
  } catch (e) {
    next(e);
  }
};

// Adds derived readiness fields without persisting them
function enrichPlan(plan) {
  const obj = plan.toObject();
  const total = obj.dailyPlan?.length || 0;
  const completedDays = (obj.progress || []).filter((d) => d >= 1 && d <= total).length;
  const remainingDays = Math.max(0, total - completedDays);
  const remainingHours = (obj.dailyPlan || [])
    .filter((d) => !obj.progress?.includes(d.day))
    .reduce((sum, d) => sum + (d.hours || 0), 0);

  // Projected readiness: blend of completion% and AI completionProbability
  const completionPct = total ? (completedDays / total) * 100 : 0;
  const projectedReadiness = Math.round(
    completionPct * 0.7 + (obj.completionProbability || 0) * 0.3
  );

  // Days until exam
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const exam = new Date(obj.examDate);
  exam.setHours(0, 0, 0, 0);
  const daysUntilExam = Math.max(0, Math.round((exam - today) / (1000 * 60 * 60 * 24)));

  return {
    ...obj,
    readiness: {
      completedDays,
      remainingDays,
      remainingHours,
      examReadinessScore: completionPct ? Math.round(completionPct) : 0,
      projectedReadiness,
      daysUntilExam,
    },
  };
}
