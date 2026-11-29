const mongoose = require('mongoose');

const dailyTaskSchema = new mongoose.Schema(
  {
    day: { type: Number, required: true },
    date: { type: String }, // ISO yyyy-mm-dd (computed from createdAt + day-1)
    topics: [{ type: String }],
    hours: { type: Number, default: 0 },
    goal: { type: String, default: '' },
    type: { type: String, default: 'study' }, // study | revision | mock | final
  },
  { _id: false }
);

const studyPlanSchema = new mongoose.Schema(
  {
    user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true, index: true },
    document: { type: mongoose.Schema.Types.ObjectId, ref: 'Document', required: true, index: true },
    documentTitle: { type: String },

    // Inputs
    examDate: { type: Date, required: true },
    dailyHours: { type: Number, required: true, min: 0.5, max: 16 },
    confidence: { type: String, enum: ['Beginner', 'Intermediate', 'Advanced'], default: 'Beginner' },
    lang: { type: String, default: 'en' },

    // AI-generated plan
    studyDays: { type: Number, default: 0 },
    completionProbability: { type: Number, default: 0 }, // %
    dailyPlan: [dailyTaskSchema],
    revisionDays: [{ type: Number }],
    mockTestDays: [{ type: Number }],
    finalRevisionDay: { type: Number },

    // User progress — array of completed day numbers
    progress: [{ type: Number }],
    completionPercentage: { type: Number, default: 0 }, // % of days completed
  },
  { timestamps: true }
);

studyPlanSchema.methods.recomputeCompletion = function () {
  const total = this.dailyPlan?.length || 0;
  const done = (this.progress || []).filter((d) => d >= 1 && d <= total).length;
  this.completionPercentage = total ? Math.round((done / total) * 100) : 0;
};

module.exports = mongoose.model('StudyPlan', studyPlanSchema);
