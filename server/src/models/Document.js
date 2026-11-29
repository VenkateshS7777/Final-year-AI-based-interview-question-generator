const mongoose = require('mongoose');

const documentSchema = new mongoose.Schema(
  {
    user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true, index: true },
    title: { type: String, required: true },
    originalName: { type: String },
    text: { type: String, required: true },
    summary: { type: String, default: '' },
    summaryLang: { type: String, default: 'en' },
    pages: { type: Number, default: 0 },

    // Exam Importance Predictor cache — keyed by language
    // Shape: { en: { topics, mustStudy, ..., generatedAt }, ta: {...}, tg: {...} }
    examImportance: { type: mongoose.Schema.Types.Mixed, default: {} },

    // Last Night Study Mode cache — keyed by `${lang}-${duration}`
    // Shape: { 'en-60': { duration, mustKnowConcepts, ..., generatedAt }, ... }
    lastNight: { type: mongoose.Schema.Types.Mixed, default: {} },
  },
  { timestamps: true, minimize: false }
);

module.exports = mongoose.model('Document', documentSchema);
