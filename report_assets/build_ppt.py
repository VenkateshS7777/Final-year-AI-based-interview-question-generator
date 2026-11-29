# -*- coding: utf-8 -*-
"""Build MCA-OL viva PPT matching the SkillBridge red-bar template."""
from pathlib import Path
from io import BytesIO

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle, Ellipse, Polygon
from PIL import Image, ImageDraw, ImageFont
from pygments import highlight
from pygments.lexers import JavascriptLexer, XmlLexer
from pygments.formatters import ImageFormatter

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt, Emu
from lxml import etree

ROOT = Path(r"c:\Users\irisuser\Downloads\Final year AI based interview question generator")
ASSETS = ROOT / "report_assets" / "ppt_build"
SHOTS = ROOT / "report_assets" / "ppt_shots" / "bigdoc"
ASSETS.mkdir(parents=True, exist_ok=True)

STUDENT = "VENKATESH S"
RRN = "242812605019"
GUIDE = "MS. MANJULA S"
TITLE = "AI STUDY MATERIAL GENERATOR — A MULTILINGUAL LEARNING SUPPORT SYSTEM"

# Template colours sampled from the SkillBridge deck
RED = RGBColor(0xC0, 0x50, 0x4D)
RED_TITLE = RGBColor(0xC0, 0x00, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
NAVY = "#1B365D"


def _set_run(run, size, bold=False, color=BLACK, font="Times New Roman", italic=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    latin = rPr.get_or_add_latin()
    latin.typeface = font


def _no_margin(tf):
    tf.word_wrap = True
    inset = tf._ttb_xml
    # python-pptx TextFrame
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)


def add_bar(slide, left, top, width, height, fill):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    return sh


def add_header_footer(slide, heading, title_slide=False):
    hdr_h = Inches(1.05 if not title_slide else 1.35)
    color = RED_TITLE if title_slide else RED
    add_bar(slide, Inches(0), Inches(0), Inches(10), hdr_h, color)
    add_bar(slide, Inches(0), Inches(7.05), Inches(10), Inches(0.45), RED)

    box = slide.shapes.add_textbox(Inches(0.2), Inches(0.12), Inches(9.6), hdr_h - Inches(0.18))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = heading
    _set_run(run, 26 if not title_slide else 22, bold=True, color=WHITE)

    left = slide.shapes.add_textbox(Inches(0.2), Inches(7.08), Inches(3.2), Inches(0.38))
    p = left.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = "MCA-OL"
    _set_run(r, 16, bold=True, color=WHITE)

    mid = slide.shapes.add_textbox(Inches(3.2), Inches(7.08), Inches(6.6), Inches(0.38))
    p = mid.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"RRN: {RRN}"
    _set_run(r, 16, bold=True, color=WHITE)
    return hdr_h


def add_body(slide, text, top, height=5.7, size=16, bold=False):
    box = slide.shapes.add_textbox(Inches(0.38), top, Inches(9.24), height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.JUSTIFY
    r = p.add_run()
    r.text = text
    _set_run(r, size, bold=bold)
    return tf


def add_bullets(slide, items, top, height=5.5, size=16, numbered=False):
    box = slide.shapes.add_textbox(Inches(0.5), top, Inches(9.0), height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        p.space_after = Pt(8)
        r = p.add_run()
        r.text = (f"{i + 1}.  {item}" if numbered else f"•  {item}")
        _set_run(r, size)
    return tf


def picture_fit(slide, path, left, top, max_w, max_h):
    im = Image.open(path)
    w, h = im.size
    scale = min(max_w / w, max_h / h)
    slide.shapes.add_picture(str(path), left, top, Inches(w * scale / 96.0) if False else int(Emu(max_w) * 0 + 0) or None)
    # simpler: use inches directly
    # max_w/max_h already Inches objects — convert via .inches
    mw, mh = max_w.inches, max_h.inches
    # assume 96 dpi-ish from screenshot; use pixel ratio
    aspect = w / h
    box_aspect = mw / mh
    if aspect > box_aspect:
        dw, dh = mw, mw / aspect
    else:
        dh, dw = mh, mh * aspect
    # remove the dummy and add properly
    # The previous add_picture with None is invalid — do it cleanly:
    raise RuntimeError("use add_pic")


def add_pic(slide, path, left, top, max_w, max_h):
    im = Image.open(path)
    w, h = im.size
    mw, mh = max_w.inches, max_h.inches
    aspect = w / float(h)
    if aspect > (mw / mh):
        dw, dh = mw, mw / aspect
    else:
        dh, dw = mh, mh * aspect
    return slide.shapes.add_picture(str(path), left, top, Inches(dw), Inches(dh))


def make_table(slide, rows, left, top, width, height, col0_w=0.28):
    gf = slide.shapes.add_table(len(rows), 2, left, top, width, height)
    table = gf.table
    tbl = table._tbl
    tblPr = tbl.find(qn("a:tblPr"))
    if tblPr is not None:
        sid = tblPr.find(qn("a:tableStyleId"))
        if sid is not None:
            tblPr.remove(sid)
    table.columns[0].width = Inches(width.inches * col0_w)
    table.columns[1].width = Inches(width.inches * (1 - col0_w))
    for r_i, (a, b) in enumerate(rows):
        bg = "FFFFFF" if r_i % 2 == 0 else "F7F7F7"
        for c_i, val in enumerate((a, b)):
            cell = table.cell(r_i, c_i)
            cell.text = ""
            try:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if r_i % 2 == 0 else RGBColor(0xF7, 0xF7, 0xF7)
            except Exception:
                pass
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = val
            _set_run(run, 12, bold=(c_i == 0))
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return table


# ---------- diagrams ----------
def rbox(ax, x, y, w, h, text, fs=7.2, fc="#FFFFFF", ec=NAVY):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=0.4",
                                fc=fc, ec=ec, lw=1.15))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#111")


def flowchart():
    fig, ax = plt.subplots(figsize=(11.2, 6.6), dpi=160)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.text(50, 97, "PDF STUDY COMPANION — WORKING FLOW", ha="center", fontsize=12, fontweight="bold")

    rbox(ax, 42, 90, 16, 5.5, "Start", fs=8, fc="#F4E8E8")
    rbox(ax, 38, 81.5, 24, 6, "Open app in browser\n(localhost:5173)", fs=7.2)
    rbox(ax, 38, 72.5, 24, 6.5, "Register / Login\n(JWT + bcrypt)", fs=7.2)
    # diamond
    ax.add_patch(Polygon([(50, 70.8), (62, 66.2), (50, 61.6), (38, 66.2)], closed=True, fc="#FFF6E8", ec=NAVY, lw=1.1))
    ax.text(50, 66.2, "Token\nvalid?", ha="center", va="center", fontsize=7)
    rbox(ax, 8, 63.5, 22, 5.5, "Show login error", fs=7, fc="#F8E6E6")
    rbox(ax, 38, 53.5, 24, 6.2, "Dashboard of own PDFs", fs=7.4, fc="#EAF3FA")
    rbox(ax, 6, 43.5, 22, 7, "Upload PDF\npdf-parse in memory", fs=7, fc="#EAF3FA")
    rbox(ax, 32, 43.5, 18, 7, "Save text in\nlocal MongoDB", fs=7, fc="#EFE8F6")
    rbox(ax, 55, 43.5, 20, 7, "Open document\n5 study tabs", fs=7, fc="#EAF3FA")
    rbox(ax, 78, 43.5, 18, 7, "Start quiz /\nstudy planner", fs=7, fc="#EAF3FA")

    rbox(ax, 4, 27, 18, 10, "Summary\nMCQs\nFlashcards", fs=7, fc="#F7F0E4")
    rbox(ax, 25, 27, 18, 10, "Chat with PDF\n(en / ta / tg)", fs=7, fc="#F7F0E4")
    rbox(ax, 46, 27, 18, 10, "Exam map +\nLast-night sheet", fs=7, fc="#F7F0E4")
    rbox(ax, 67, 27, 29, 10, "Gemini generate()\nkey pool + model fallback\ncache per language", fs=7, fc="#F7F0E4")

    rbox(ax, 20, 12, 28, 8, "Server grades quiz\nstores attempt + tips", fs=7.2, fc="#E8F5EC")
    rbox(ax, 54, 12, 28, 8, "Stats chart +\ncalendar ticks", fs=7.2, fc="#E8F5EC")
    rbox(ax, 40, 2.2, 20, 6, "End / next PDF", fs=8, fc="#F4E8E8")

    def arr(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.05))

    arr(50, 90, 50, 87.5)
    arr(50, 81.5, 50, 79)
    arr(50, 72.5, 50, 70.8)
    arr(38, 66.2, 30, 66.2)
    arr(50, 61.6, 50, 59.7)
    arr(38, 56.5, 28, 50.5)
    arr(50, 53.5, 50, 50.5)
    arr(62, 56.5, 65, 50.5)
    arr(17, 43.5, 17, 37)
    arr(41, 43.5, 34, 37)
    arr(65, 43.5, 55, 37)
    arr(81, 43.5, 81, 37)
    arr(34, 27, 34, 20)
    arr(68, 27, 68, 20)
    arr(34, 12, 50, 8.2)
    arr(68, 12, 50, 8.2)
    path = ASSETS / "flow.png"
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close()
    return path


def dfd_context():
    fig, ax = plt.subplots(figsize=(11.2, 6.4), dpi=160)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.text(50, 95, "Context Level Data Flow Diagram", ha="center", fontsize=13, fontweight="bold")

    ax.add_patch(Rectangle((4, 42), 18, 16, fill=False, lw=1.4, ec="black"))
    ax.text(13, 50, "Learner\n(Student)", ha="center", va="center", fontsize=9, fontweight="bold")

    ax.add_patch(Circle((50, 50), 16, fill=False, lw=1.6, ec="black"))
    ax.text(50, 50, "PDF Study\nCompanion\n(React + Express)", ha="center", va="center", fontsize=8.5, fontweight="bold")

    ax.add_patch(Rectangle((78, 62), 18, 16, fill=False, lw=1.4, ec="black"))
    ax.text(87, 70, "Gemini API\n(external)", ha="center", va="center", fontsize=8.5, fontweight="bold")

    ax.add_patch(Rectangle((40, 8), 20, 12, fill=False, lw=1.4, ec="black"))
    ax.text(50, 14, "MongoDB\n(local)", ha="center", va="center", fontsize=8.5, fontweight="bold")

    ax.annotate("", xy=(34, 50), xytext=(22, 50), arrowprops=dict(arrowstyle="<->", color="black", lw=1.2))
    ax.text(28, 58.5, "PDF, questions,\nlang, answers", ha="center", fontsize=6.5)
    ax.text(28, 39, "summary, chat,\nscore, plan", ha="center", fontsize=6.5)

    ax.annotate("", xy=(66, 58), xytext=(78, 68), arrowprops=dict(arrowstyle="<->", color="black", lw=1.2))
    ax.text(74, 56, "prompt /\nMarkdown+JSON", ha="center", fontsize=6.5)

    ax.annotate("", xy=(50, 34), xytext=(50, 20), arrowprops=dict(arrowstyle="<->", color="black", lw=1.2))
    ax.text(62, 26, "users, docs,\nattempts, plans", fontsize=6.5)
    path = ASSETS / "dfd0.png"
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close()
    return path


def dfd_high():
    fig, ax = plt.subplots(figsize=(11.2, 6.5), dpi=160)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.text(50, 97, "High Level Data Flow Diagram", ha="center", fontsize=13, fontweight="bold")
    ax.add_patch(Rectangle((22, 8), 56, 84, fill=False, lw=1.2, ls="--", ec="#444"))
    ax.text(50, 88.5, "PDF Study Companion", ha="center", fontsize=9, fontweight="bold")

    ax.add_patch(Rectangle((2, 44), 16, 14, fill=False, lw=1.3))
    ax.text(10, 51, "Learner", ha="center", fontsize=9, fontweight="bold")

    procs = [
        (36, 76, "1.0\nAuthentication"),
        (36, 62, "2.0\nPDF Ingestion"),
        (36, 48, "3.0\nAI Study Aids"),
        (36, 34, "4.0\nChat Tutor"),
        (36, 20, "5.0\nQuiz & Stats"),
        (36, 8.5, "6.0\nStudy Planner"),
    ]
    for x, y, t in procs:
        ax.add_patch(FancyBboxPatch((x, y), 18, 9.5, boxstyle="round,pad=0.15", fc="white", ec="black", lw=1.1))
        ax.text(x + 9, y + 4.7, t, ha="center", va="center", fontsize=7.2)

    ax.add_patch(Ellipse((72, 48), 16, 22, fill=False, lw=1.3))
    ax.text(72, 48, "MongoDB\n(local)", ha="center", va="center", fontsize=8, fontweight="bold")

    ax.add_patch(Rectangle((82, 74), 16, 12, fill=False, lw=1.3))
    ax.text(90, 80, "Gemini", ha="center", fontsize=8.5, fontweight="bold")

    ax.annotate("", xy=(36, 80.5), xytext=(18, 54), arrowprops=dict(arrowstyle="-|>", color="black", lw=0.9))
    ax.annotate("", xy=(54, 80), xytext=(66, 55), arrowprops=dict(arrowstyle="<->", color="black", lw=0.9))
    ax.annotate("", xy=(54, 52), xytext=(64, 52), arrowprops=dict(arrowstyle="<->", color="black", lw=0.9))
    ax.annotate("", xy=(54, 38), xytext=(82, 78), arrowprops=dict(arrowstyle="<->", color="black", lw=0.9))
    path = ASSETS / "dfd1.png"
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close()
    return path


def code_png(code, name, two=None):
    """Render JS as a dark screenshot; optional second pane."""
    def one(src):
        lexer = JavascriptLexer()
        fmt = ImageFormatter(
            font_name="Consolas",
            font_size=13,
            line_numbers=False,
            style="monokai",
            image_pad=14,
            line_pad=2,
        )
        data = highlight(src.strip("\n") + "\n", lexer, fmt)
        return Image.open(BytesIO(data)).convert("RGB")

    img = one(code)
    if two:
        img2 = one(two)
        h = max(img.height, img2.height)
        w = img.width + img2.width + 18
        canvas = Image.new("RGB", (w, h), (18, 18, 18))
        canvas.paste(img, (0, 0))
        canvas.paste(img2, (img.width + 18, 0))
        img = canvas
    path = ASSETS / name
    img.save(path)
    return path


def build():
    flow, d0, d1 = flowchart(), dfd_context(), dfd_high()

    # code panes
    c_auth = code_png(
        """// server/src/middleware/auth.js
const jwt = require('jsonwebtoken');

module.exports = function auth(req, res, next) {
  const header = req.headers.authorization || '';
  const token = header.startsWith('Bearer ')
    ? header.slice(7) : null;
  if (!token)
    return res.status(401).json({ message: 'No token provided' });
  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    req.user = { id: decoded.id, email: decoded.email };
    next();
  } catch (e) {
    return res.status(401)
      .json({ message: 'Invalid or expired token' });
  }
};""",
        "code_auth.png",
        """// register — hash, then sign JWT
const hash = await bcrypt.hash(password, 10);
const user = await User.create({
  name, email: email.toLowerCase(), password: hash
});
const token = jwt.sign(
  { id: user._id.toString(), email: user.email },
  process.env.JWT_SECRET,
  { expiresIn: process.env.JWT_EXPIRES_IN || '7d' }
);
res.status(201).json({
  token,
  user: { id: user._id, name: user.name, email: user.email }
});""",
    )

    c_pdf = code_png(
        """// server/src/services/pdfService.js
const pdfParse = require('pdf-parse');

async function extractText(buffer) {
  const data = await pdfParse(buffer);
  return {
    text: (data.text || '').trim(),
    pages: data.numpages || 0,
  };
}
module.exports = { extractText };""",
        "code_pdf.png",
        """// Multer: RAM only, 15 MB, PDF filter
const upload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: 15 * 1024 * 1024 },
  fileFilter: (_req, file, cb) => {
    if (file.mimetype === 'application/pdf' ||
        file.originalname.toLowerCase().endsWith('.pdf')) {
      cb(null, true);
    } else {
      cb(new Error('Only PDF files are allowed'));
    }
  },
});""",
    )

    c_sum = code_png(
        """exports.summary = async (req, res, next) => {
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
};""",
        "code_sum.png",
        """async function summarize(text, lang = 'en') {
  const prompt = `You are a study assistant.
1. Overview (4-6 sentences)
2. Key points (8-12 bullets)
3. Definitions / formulas
4. Five-line quick revision
${langInstruction(lang)}
STUDY MATERIAL:
${clampText(text)}`;
  return generate(prompt);
}""",
    )

    c_chat = code_png(
        """exports.chat = async (req, res, next) => {
  const doc = await loadDoc(req);
  const { question, history } = req.body;
  if (!question)
    return res.status(400).json({ message: 'question is required' });
  const answer = await gemini.chatWithDoc(
    doc.text, question, history || [], getLang(req)
  );
  res.json({ answer });
};""",
        "code_chat.png",
        """function langInstruction(lang) {
  if (normalizeLang(lang) === 'tg') {
    return `Write values in Tanglish —
Tamil in Roman letters, keep SQL/JOIN
in English. JSON keys stay English.`;
  }
  if (normalizeLang(lang) === 'ta') {
    return `Write values in Tamil script.
Keep technical nouns in English.`;
  }
  return `Write in clear, simple English.`;
}""",
    )

    c_fc = code_png(
        """exports.flashcards = async (req, res, next) => {
  const doc = await loadDoc(req);
  const count = Math.min(Math.max(
    parseInt(req.query.count, 10) || 10, 3), 20);
  const data = await gemini.generateFlashcards(
    doc.text, count, getLang(req)
  );
  res.json(data);
};""",
        "code_fc.png",
        """// salvage truncated JSON from the model
function extractFlashcardObjects(raw) {
  const objects = [];
  const re = /\\{\\s*"front"\\s*:\\s*"((?:\\\\.|[^"\\\\])*)"\\s*,\\s*"back"\\s*:\\s*"((?:\\\\.|[^"\\\\])*)"\\s*\\}/g;
  let m;
  while ((m = re.exec(raw)) !== null) {
    objects.push({ front: m[1], back: m[2] });
  }
  return objects;
}""",
    )

    c_exam = code_png(
        """exports.examImportance = async (req, res, next) => {
  const doc = await loadDoc(req);
  const lang = getLang(req);
  const cache = doc.examImportance || {};
  if (cache[lang] && req.query.refresh !== '1') {
    return res.json({ ...cache[lang], cached: true, lang });
  }
  const data = await gemini.generateExamImportance(doc.text, lang);
  doc.examImportance = { ...cache, [lang]: data };
  doc.markModified('examImportance');
  await doc.save();
  res.json({ ...data, cached: false, lang });
};""",
        "code_exam.png",
    )

    c_night = code_png(
        """exports.lastNight = async (req, res, next) => {
  const duration = [30, 60, 120, 240]
    .includes(parseInt(req.query.duration, 10))
    ? parseInt(req.query.duration, 10) : 60;
  const cacheKey = `${lang}-${duration}`;
  if (cache[cacheKey] && req.query.refresh !== '1') {
    return res.json({ ...cache[cacheKey], cached: true, lang });
  }
  const data = await gemini.generateLastNight(doc.text, duration, lang);
  doc.lastNight = { ...cache, [cacheKey]: data };
  await doc.save();
  res.json({ ...data, cached: false, lang });
};""",
        "code_night.png",
    )

    c_plan = code_png(
        """if (examMidnight < today) {
  return res.status(400)
    .json({ message: 'examDate must be today or in the future' });
}
const hours = Math.min(Math.max(parseFloat(dailyHours) || 2, 0.5), 16);
const aiPlan = await gemini.generateStudyPlan(doc.text, {
  examDate: exam, dailyHours: hours, confidence: conf, lang: lng,
});
const plan = await StudyPlan.create({
  user: req.user.id, document: doc._id, examDate: exam,
  dailyPlan, progress: [], completionPercentage: 0,
});""",
        "code_plan.png",
    )

    c_quiz = code_png(
        """const details = questions.map((q, idx) => {
  const userAnswer = answers[idx] || '';
  return {
    question: q.question, options: q.options,
    correctAnswer: q.answer, userAnswer,
    isCorrect: !!(userAnswer && userAnswer === q.answer),
  };
});
const correctAnswers = details.filter(d => d.isCorrect).length;
const score = Math.round((correctAnswers / details.length) * 100);
// Gemini analysis is best-effort — quiz still saves if it fails
let analysis = null;
try { analysis = await gemini.analyzePerformance(details, score, lang); }
catch (e) { analysis = staticFallback(score); }""",
        "code_quiz.png",
    )

    c_db = code_png(
        """const documentSchema = new mongoose.Schema({
  user: { type: ObjectId, ref: 'User', required: true, index: true },
  title: String, text: String, pages: Number,
  summary: String, summaryLang: { type: String, default: 'en' },
  examImportance: { type: Mixed, default: {} },
  lastNight: { type: Mixed, default: {} },
}, { timestamps: true });""",
        "code_db.png",
        """mongoose.set('bufferCommands', false);
app.use('/api', (_req, res, next) => {
  if (mongoose.connection.readyState === 1) return next();
  return res.status(503).json({
    message: 'Database is not connected.',
    db: dbStateName(),
    dbError: lastDbError,
  });
});""",
    )

    c_ui = code_png(
        """function PrivateRoute({ children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return children;
}""",
        "code_ui.png",
        """// client/src/lib/api.js
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
api.interceptors.response.use(r => r, (err) => {
  if (err?.response?.status === 401) {
    localStorage.removeItem('token');
    location.href = '/login';
  }
  return Promise.reject(err);
});""",
    )

    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def slide():
        return prs.slides.add_slide(blank)

    # 1 title
    s = slide()
    add_header_footer(s, TITLE, title_slide=True)
    box = s.shapes.add_textbox(Inches(1.6), Inches(2.15), Inches(6.8), Inches(2.2))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate([STUDENT, RRN, "IV Semester – MCA OL", "Department of CDOE"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = line
        _set_run(r, 22 if i == 0 else 18, bold=True)
    box = s.shapes.add_textbox(Inches(4.6), Inches(4.55), Inches(5.0), Inches(2.1))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(["Under the Guidance of", GUIDE, "Asst. Prof., CDOE MCA", "Department of CDOE"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = line
        _set_run(r, 16, bold=True)

    # 2 abstract
    s = slide()
    h = add_header_footer(s, "ABSTRACT")
    add_body(
        s,
        "Most of us still walk into an exam with a pile of faculty PDFs. Reading them twice is possible; turning them into a summary, a ten-question test and a last-evening timetable by hand is what usually gets skipped. Dropping the same notes into a public chatbot is not a real fix either. The chat is not tied to that file, a doubt typed in Tanglish often comes back as English lecture-speak, and nothing keeps the quiz mark against our login.\n\n"
        "This project is a signed-in browser companion. After register/login, a student uploads one lecture PDF (up to 15 MB). The server reads the text in memory, stores it under that account in local MongoDB, and then reuses the same text for seven Gemini tasks: a Markdown summary, MCQs, flashcards, a document-only chat, an exam-importance ranking, a timed last-night sheet, and a day-wise study calendar. English, Tamil and Tanglish sit on one switch. Quiz scores are counted on the server, not in the browser.\n\n"
        "Keywords: generative AI, prompt contracts, Tamil / Tanglish, PDF extraction, JWT, MongoDB, Gemini free tier, exam revision, MCQ generation.",
        h + Inches(0.12),
        size=15,
    )

    # 3 existing
    s = slide()
    h = add_header_footer(s, "EXISTING SYSTEM WITH LIMITATIONS")
    box = s.shapes.add_textbox(Inches(0.4), h + Inches(0.1), Inches(9.2), Inches(5.7))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = "EXISTING SYSTEM:"; _set_run(r, 18, bold=True)
    p = tf.add_paragraph()
    r = p.add_run()
    r.text = (
        "Preparation still happens in pieces. Students highlight a PDF in a reader, type flashcards in a separate app, "
        "or paste a chapter into ChatGPT / Gemini’s public box. Marks from a self-test, if they exist at all, live in a notebook. "
        "Tamil-medium and Tanglish users usually translate the doubt in their head first. Nothing in that mix treats one uploaded file as the only syllabus for that sitting."
    )
    _set_run(r, 16)
    p = tf.add_paragraph(); p.space_before = Pt(12)
    r = p.add_run(); r.text = "LIMITATIONS:"; _set_run(r, 18, bold=True)
    limits = [
        "One notes PDF is not turned into summary, questions, chat and a calendar in the same login.",
        "Public chat tools are free to answer from the open web and quietly leave the faculty notes.",
        "Tamil script and Tanglish particles are not first-class; students are pushed into English.",
        "Quiz totals, if done in the browser, can be edited; there is no attempt history to reopen.",
        "A demo that hangs on a single Gemini free-tier key is a viva risk.",
        "Image-only scans and very large books are left out of simple copy-paste workflows as well.",
    ]
    for item in limits:
        p = tf.add_paragraph()
        r = p.add_run(); r.text = "•  " + item; _set_run(r, 15)

    # 4 proposed
    s = slide()
    h = add_header_footer(s, "PROPOSED SYSTEM & ADVANTAGES")
    box = s.shapes.add_textbox(Inches(0.4), h + Inches(0.08), Inches(9.2), Inches(5.8))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = "PROPOSED SYSTEM:"; _set_run(r, 18, bold=True)
    p = tf.add_paragraph()
    r = p.add_run()
    r.text = (
        "The companion keeps the uploaded PDF as the only study source for that session. After a JWT login the learner uploads a file; "
        "pdf-parse extracts text; Mongoose writes a Document owned by that user. Buttons on Document View call Express routes that ask Gemini "
        "through one service file. Summaries, exam maps and last-night sheets are cached per language so a second click does not spend another quota unit. "
        "Chat keeps six turns. The planner refuses a past exam date. Dark mode and language survive a refresh. MongoDB in this copy runs on 127.0.0.1; Gemini is the only cloud call."
    )
    _set_run(r, 15)
    p = tf.add_paragraph(); p.space_before = Pt(10)
    r = p.add_run(); r.text = "ADVANTAGES:"; _set_run(r, 18, bold=True)
    for item in [
        "One account, one PDF, several exam-oriented outputs instead of five different websites.",
        "Answers are asked to stay inside the extracted notes; the chat is told to refuse when the page is silent.",
        "English / Tamil / Tanglish without a separate translation product.",
        "Quiz percentage is computed in quizController.js and stored with an optional AI review.",
        "Passwords hashed with bcrypt; every document query checks req.user.id.",
        "Gemini keys can rotate when a daily free-tier counter is spent.",
        "No paid GPU training step; the laboratory run is Node.js + local MongoDB + a browser.",
    ]:
        p = tf.add_paragraph()
        r = p.add_run(); r.text = "•  " + item; _set_run(r, 14)

    # 5 tools
    s = slide()
    h = add_header_footer(s, "IMPLEMENTATION TOOL USED")
    tools = [
        ("REACT 18 + VITE", "Screens, routing and the development server on port 5173; /api is proxied to Express."),
        ("TAILWIND CSS", "Layout, dark mode and repeated controls (cards, buttons, inputs)."),
        ("NODE.JS + EXPRESS", "REST API on port 5000 — auth, documents, AI and quiz routers."),
        ("MONGODB + MONGOOSE", "Local database at 127.0.0.1:27017 for users, PDFs, attempts and plans."),
        ("PDF-PARSE", "Reads text from the uploaded buffer in RAM; no file is written to disk."),
        ("GOOGLE GEMINI", "Free-tier generation with a key pool and flash-lite model fallback."),
        ("JWT + BCRYPT", "Seven-day session token; password hash at cost 10."),
        ("AXIOS + RECHARTS", "JWT header on every call; score line chart on the stats page."),
        ("VS CODE / CURSOR", "Editor used to write and demonstrate the source."),
        ("CHROME / EDGE", "Browser used to run and capture the working screens."),
    ]
    make_table(s, tools, Inches(0.45), h + Inches(0.12), Inches(9.1), Inches(5.7), col0_w=0.26)

    # 6 flow
    s = slide()
    h = add_header_footer(s, "DIAGRAMMATIC FLOW")
    add_pic(s, flow, Inches(0.25), h + Inches(0.05), Inches(9.5), Inches(5.75))

    # 7 modules
    s = slide()
    h = add_header_footer(s, "MODULES")
    add_bullets(s, [
        "AUTHENTICATION MODULE",
        "PDF INGESTION MODULE",
        "AI SUMMARY MODULE",
        "CHAT WITH PDF MODULE",
        "FLASHCARD MODULE",
        "EXAM IMPORTANCE MODULE",
        "LAST-NIGHT REVISION MODULE",
        "STUDY PLANNER MODULE",
        "QUIZ ENGINE MODULE",
        "DATABASE IMPLEMENTATION",
        "QUIZ ANALYTICS MODULE",
    ], h + Inches(0.35), numbered=True, size=18)

    # 8-9 DFD
    s = slide()
    h = add_header_footer(s, "DATA FLOW DIAGRAM")
    box = s.shapes.add_textbox(Inches(0.4), h + Inches(0.02), Inches(9.2), Inches(0.4))
    p = box.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "CONTEXT LEVEL"; _set_run(r, 18, bold=True)
    add_pic(s, d0, Inches(0.35), h + Inches(0.42), Inches(9.3), Inches(5.3))

    s = slide()
    h = add_header_footer(s, "DATA FLOW DIAGRAM")
    box = s.shapes.add_textbox(Inches(0.4), h + Inches(0.02), Inches(9.2), Inches(0.4))
    p = box.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "HIGH LEVEL"; _set_run(r, 18, bold=True)
    add_pic(s, d1, Inches(0.3), h + Inches(0.4), Inches(9.4), Inches(5.35))

    def code_slide(caption, img):
        sl = slide()
        hh = add_header_footer(sl, "SAMPLE CODE")
        tb = sl.shapes.add_textbox(Inches(0.35), hh + Inches(0.04), Inches(9.3), Inches(0.38))
        p = tb.text_frame.paragraphs[0]
        r = p.add_run(); r.text = caption; _set_run(r, 16, bold=True)
        add_pic(sl, img, Inches(0.28), hh + Inches(0.42), Inches(9.45), Inches(5.35))

    code_slide("1. AUTHENTICATION MODULE", c_auth)
    code_slide("2. PDF INGESTION MODULE", c_pdf)
    code_slide("3. AI SUMMARY MODULE", c_sum)
    code_slide("4. CHAT WITH PDF MODULE", c_chat)
    code_slide("5. FLASHCARD MODULE", c_fc)
    code_slide("6. EXAM IMPORTANCE MODULE", c_exam)
    code_slide("7. LAST-NIGHT REVISION MODULE", c_night)
    code_slide("8. STUDY PLANNER MODULE", c_plan)
    code_slide("9. QUIZ ENGINE MODULE", c_quiz)
    code_slide("10. DATABASE IMPLEMENTATION", c_db)
    code_slide("11. CLIENT ROUTING AND API MODULE", c_ui)

    def shots(caption, files, two=False):
        sl = slide()
        hh = add_header_footer(sl, "SCREENSHOTS")
        tb = sl.shapes.add_textbox(Inches(0.3), hh + Inches(0.02), Inches(9.4), Inches(0.36))
        p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = caption; _set_run(r, 16, bold=True)
        paths = [SHOTS / f for f in files]
        if len(paths) == 1:
            add_pic(sl, paths[0], Inches(0.55), hh + Inches(0.4), Inches(8.9), Inches(5.35))
        else:
            add_pic(sl, paths[0], Inches(0.22), hh + Inches(0.4), Inches(4.7), Inches(5.35))
            add_pic(sl, paths[1], Inches(5.08), hh + Inches(0.4), Inches(4.7), Inches(5.35))

    shots("1. AUTHENTICATION RESULTS PAGE", ["image7.png", "image8.png"])
    shots("2. DASHBOARD RESULTS PAGE", ["image9.png"])
    shots("3. PDF UPLOAD RESULTS PAGE", ["image10.png"])
    shots("4. AI SUMMARY RESULTS PAGE", ["image11.png"])
    shots("5. CHAT WITH PDF RESULTS PAGE", ["image13.png"])
    shots("6. FLASHCARDS RESULTS PAGE", ["image12.png"])
    shots("7. EXAM IMPORTANCE RESULTS PAGE", ["image14.png"])
    shots("8. LAST-NIGHT REVISION AND STUDY PLANNER", ["image15.png", "image16.png"])
    shots("9. QUIZ AND ANALYTICS RESULTS PAGE", ["image18.png", "image19.png"])
    shots("10. QUIZ RESULT AND FEEDBACK PAGE", ["image21.png"])

    # conclusion
    s = slide()
    h = add_header_footer(s, "CONCLUSION")
    add_bullets(s, [
        "The running application shows that a lecture PDF can drive summary, questions, chat, an exam map, a last-night sheet and a short calendar from one login, without training a private model.",
        "JWT sessions, per-user document checks and server-side quiz totals were walked through on the local stack (React on 5173, Express on 5000, MongoDB on 127.0.0.1).",
        "Tamil and Tanglish are handled in the prompt, not as a second product. JSON keys stay in English so the React screens do not break when the language switch moves.",
        "Gemini free-tier failures are expected; the service walks other models and other keys before it surfaces 429/503.",
        "What this build does not claim: OCR for photographed pages, and books larger than the clamped prompt window. Those sit in the next-step list.",
    ], h + Inches(0.35), size=16)

    # future
    s = slide()
    h = add_header_footer(s, "FUTURE ENHANCEMENTS")
    add_bullets(s, [
        "OCR so image-only scans become usable text",
        "Chunking plus a vector store once files outgrow the 60,000-character clamp",
        "DOCX export of summary and last-night sheets, besides browser print",
        "Read-aloud for English and Tamil summaries",
        "Shareable quiz links for a class without giving away the source PDF",
        "Mail reminders on study-plan days",
        "Richer Tamil morphology in the chat instruction, drawing on AU-KBC style resources",
        "Optional on-device small model for labs that cannot call Gemini",
    ], h + Inches(0.45), numbered=True, size=18)

    # references
    s = slide()
    h = add_header_footer(s, "REFERENCES")
    refs = [
        'A. Bharati, V. Chaitanya and R. Sangal, Natural Language Processing: A Paninian Perspective. New Delhi: Prentice-Hall of India, 1995.',
        'K. Bali, J. Sharma, M. Choudhury and Y. Vyas, “I am borrowing ya mixing? An analysis of English-Hindi code mixing in Facebook,” in Proc. EMNLP Workshop on Code Switching, 2014.',
        'A. Joshi, A. Prabhu, M. Shrivastava and V. Varma, “Towards sub-word level compositions for sentiment analysis of Hindi-English code mixed text,” in Proc. COLING, 2016. (IIIT Hyderabad.)',
        'A. Kunchukuttan, P. Mehta and P. Bhattacharyya, “The IIT Bombay English-Hindi parallel corpus,” in Proc. LREC, 2018.',
        'V. Gupta and G. S. Lehal, “A survey of text summarization extractive techniques,” JETWI, vol. 2, no. 3, 2010. (Punjabi University.)',
        'A. Ekbal and S. Bandyopadhyay, “Named entity recognition using support vector machine: A language independent approach,” 2010. (IIT Patna / Jadavpur.)',
        'U. Pal and B. B. Chaudhuri, “Indian script character recognition: A survey,” Pattern Recognition, vol. 37, no. 9, 2004. (ISI Kolkata.)',
        'C. V. Jawahar et al., “A bilingual OCR for Hindi-Telugu documents and its applications,” in Proc. ICDAR, 2003. (IIIT Hyderabad.)',
    ]
    add_bullets(s, refs, h + Inches(0.22), numbered=True, size=13)

    # thank you
    s = slide()
    add_header_footer(s, " ")
    box = s.shapes.add_textbox(Inches(0.5), Inches(2.7), Inches(9.0), Inches(1.6))
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "THANK YOU"; _set_run(r, 48, bold=True)

    out1 = ROOT / f"242812605019_VENKATESH S_PDF_STUDY_COMPANION.pptx"
    out2 = Path(r"c:\Users\irisuser\Downloads") / out1.name
    prs.save(str(out1))
    prs.save(str(out2))
    print("slides", len(prs.slides))
    print("saved", out1)
    print("saved", out2)
    print("mb", round(out1.stat().st_size / 1024 / 1024, 2))


if __name__ == "__main__":
    build()
