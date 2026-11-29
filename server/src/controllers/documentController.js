const Document = require('../models/Document');
const pdfService = require('../services/pdfService');

exports.upload = async (req, res, next) => {
  try {
    if (!req.file) return res.status(400).json({ message: 'No PDF file uploaded (field: file)' });
    const title = (req.body.title || req.file.originalname || 'Untitled').replace(/\.pdf$/i, '');
    const { text, pages } = await pdfService.extractText(req.file.buffer);
    if (!text || text.length < 20) {
      return res.status(400).json({ message: 'Could not extract readable text from this PDF.' });
    }
    const doc = await Document.create({
      user: req.user.id,
      title,
      originalName: req.file.originalname,
      text,
      pages,
    });
    res.status(201).json({
      document: {
        id: doc._id,
        title: doc.title,
        pages: doc.pages,
        characters: text.length,
        createdAt: doc.createdAt,
      },
    });
  } catch (e) {
    next(e);
  }
};

exports.list = async (req, res, next) => {
  try {
    const docs = await Document.find({ user: req.user.id })
      .select('title pages summary createdAt')
      .sort({ createdAt: -1 });
    res.json({ documents: docs });
  } catch (e) {
    next(e);
  }
};

exports.get = async (req, res, next) => {
  try {
    const doc = await Document.findOne({ _id: req.params.id, user: req.user.id });
    if (!doc) return res.status(404).json({ message: 'Document not found' });
    res.json({
      document: {
        id: doc._id,
        title: doc.title,
        pages: doc.pages,
        summary: doc.summary,
        textPreview: doc.text.slice(0, 2000),
        createdAt: doc.createdAt,
      },
    });
  } catch (e) {
    next(e);
  }
};

exports.remove = async (req, res, next) => {
  try {
    const doc = await Document.findOneAndDelete({ _id: req.params.id, user: req.user.id });
    if (!doc) return res.status(404).json({ message: 'Document not found' });
    res.json({ ok: true });
  } catch (e) {
    next(e);
  }
};
