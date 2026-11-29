# -*- coding: utf-8 -*-
"""Replace Chapter 7 in the student's Word report with essential listings only."""
from pathlib import Path
import shutil
from datetime import datetime

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(r"c:\Users\irisuser\Downloads\Final year AI based interview question generator")
DOC_PATH = ROOT / "AI STUDY MATERIAL GENERATOR A MULTILINGUAL LEARNING SUPPORT SYSTEM USING GENERATIVE AI.docx"
NAVY = RGBColor(0x1B, 0x36, 0x5D)


def set_run_font(run, name="Times New Roman", size=14, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)


def read_src(rel, start=None, end=None):
    path = ROOT / rel
    lines = path.read_text(encoding="utf-8").splitlines()
    if start is not None:
        lines = lines[start - 1 : end]
    return "\n".join(lines).rstrip() + "\n"


class ChapterWriter:
    def __init__(self, doc, anchor_el):
        self.doc = doc
        self.cursor = None
        self.anchor = anchor_el

    def _new_p(self):
        new_p = OxmlElement("w:p")
        if self.cursor is None:
            self.anchor.addprevious(new_p)
        else:
            self.cursor.addnext(new_p)
        self.cursor = new_p
        return Paragraph(new_p, self.doc)

    def text(self, text, size=14, bold=False, italic=False, align="justify", space_after=8, space_before=0):
        p = self._new_p()
        run = p.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic)
        mapping = {
            "left": WD_ALIGN_PARAGRAPH.LEFT,
            "center": WD_ALIGN_PARAGRAPH.CENTER,
            "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        }
        p.alignment = mapping.get(align, WD_ALIGN_PARAGRAPH.JUSTIFY)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.line_spacing = 1.15
        return p

    def heading(self, text, level=1):
        p = self._new_p()
        p.style = self.doc.styles[f"Heading {level}"]
        # style may wipe runs; ensure text
        if p.runs:
            p.runs[0].text = text
            set_run_font(p.runs[0], size=16 if level == 1 else 14, bold=True, color=NAVY)
        else:
            run = p.add_run(text)
            set_run_font(run, size=16 if level == 1 else 14, bold=True, color=NAVY)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(6)
        return p

    def code(self, code):
        lines = code.replace("\r\n", "\n").split("\n")
        chunk = 180
        for i in range(0, max(len(lines), 1), chunk):
            piece = "\n".join(lines[i : i + chunk]).rstrip() + "\n"
            if i:
                self.text(
                    f"… continued (lines {i + 1}–{min(i + chunk, len(lines))})",
                    size=10,
                    italic=True,
                    align="left",
                    space_after=2,
                )
            p = self._new_p()
            run = p.add_run(piece)
            set_run_font(run, name="Consolas", size=8)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.line_spacing = 1.0
            pPr = p._p.get_or_add_pPr()
            shd = OxmlElement("w:shd")
            shd.set(qn("w:fill"), "F4F4F4")
            shd.set(qn("w:val"), "clear")
            pPr.append(shd)

    def listing(self, rel, start=None, end=None, note=None, heading=None):
        self.heading(heading or rel, level=3)
        if note:
            self.text(note, size=12, italic=True, align="left", space_after=4)
        self.code(read_src(rel, start, end))


def find_chapter_elements(doc):
    start = end = None
    for p in doc.paragraphs:
        t = p.text.strip()
        if t == "CHAPTER 7":
            start = p._element
        elif t == "CHAPTER 8" and start is not None:
            end = p._element
            break
    if start is None or end is None:
        raise RuntimeError("Could not find CHAPTER 7 / CHAPTER 8 markers")
    return start, end


def delete_between(start_el, end_el):
    el = start_el
    n = 0
    while el is not None and el is not end_el:
        nxt = el.getnext()
        el.getparent().remove(el)
        n += 1
        el = nxt
    return n


def write_chapter7(doc, end_el):
    w = ChapterWriter(doc, end_el)
    w.text("CHAPTER 7", size=16, bold=True, align="center", space_after=4, space_before=8)
    w.heading("7.  CODING", level=1)
    w.text(
        "This chapter lists only the source that an examiner needs in order to follow the system: "
        "how the server starts, how a user is authenticated, how a PDF is stored, how Gemini is called, "
        "how a quiz is marked, and how the React client reaches those APIs. UI chrome, CSS, package files "
        "and repeated page forms are kept in the project folder and are not reprinted here."
    )
    w.text(
        "Omitted on purpose: node_modules, lockfiles, server/.env (secrets), package.json, Vite/Tailwind "
        "config, index.css, Landing/Login/Register/Dashboard/Upload screens, Layout, Loader, theme context, "
        "AttemptDetail, QuizStats and the full Study Planner pages. Those modules are described in Chapter 4 "
        "and shown in the screenshots."
    )

    w.listing("server/src/app.js")
    w.listing("server/src/middleware/auth.js")
    w.listing("server/src/models/User.js")
    w.listing("server/src/models/Document.js")
    w.listing("server/src/models/QuizAttempt.js")
    w.listing("server/src/models/StudyPlan.js")
    w.listing("server/src/services/pdfService.js")

    w.heading("server/src/services/geminiService.js (selected functions)", level=3)
    w.text(
        "The full file is about 988 lines. Reprinted below are the parts that define the project: "
        "multi-key collection, language / Tanglish instructions, the generate() entry, one complete prompt "
        "(summarize), JSON hardening, and the exported API. Flashcards, MCQs, exam-importance, last-night "
        "revision, study-plan and quiz analysis reuse the same generate() helper with different prompts.",
        size=12,
        italic=True,
        align="left",
    )
    w.text("Key pool and model fallback chain", size=13, bold=True, align="left", space_after=4)
    w.code(read_src("server/src/services/geminiService.js", 17, 79))
    w.text("Language instruction (output) and Tanglish input hint", size=13, bold=True, align="left", space_after=4)
    w.code(read_src("server/src/services/geminiService.js", 215, 283))
    w.text(
        "generate() — start of the failover loop (quota / 429 / model walk). The remainder of the function, "
        "still in the repository, retries other models and other API keys before throwing 429 or 503.",
        size=13,
        bold=True,
        align="left",
        space_after=4,
    )
    w.code(read_src("server/src/services/geminiService.js", 285, 360))
    w.text("One complete prompt: summarize()", size=13, bold=True, align="left", space_after=4)
    w.code(read_src("server/src/services/geminiService.js", 558, 574))
    w.text("JSON fence stripping used by MCQ / flashcard / planner responses", size=13, bold=True, align="left", space_after=4)
    w.code(read_src("server/src/services/geminiService.js", 935, 987))

    w.listing("server/src/controllers/authController.js")
    w.listing("server/src/controllers/documentController.js")
    w.listing("server/src/controllers/aiController.js")
    w.listing("server/src/controllers/quizController.js")
    w.listing("server/src/routes/documentRoutes.js")
    w.listing("server/src/routes/aiRoutes.js")
    w.listing("client/src/App.jsx")
    w.listing("client/src/lib/api.js")
    w.listing(
        "client/src/pages/DocumentView.jsx",
        start=1,
        end=123,
        heading="client/src/pages/DocumentView.jsx (tabs + summary fetch)",
        note=(
            "Only the tab shell, keep-alive via the hidden attribute, and the summary fetch are printed. "
            "Chat, flashcards, exam-importance and last-night panels in the same file follow the same api.get / api.post pattern."
        ),
    )
    w.text(
        "End of essential listings. The complete source remains in the project repository under client/ and server/src/.",
        size=12,
        italic=True,
        align="left",
        space_before=6,
    )


def main():
    if not DOC_PATH.exists():
        raise SystemExit(f"Missing: {DOC_PATH}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = DOC_PATH.with_name(DOC_PATH.stem + f"__backup_full_code_{stamp}.docx")
    shutil.copy2(DOC_PATH, backup)
    print("backup", backup)

    doc = Document(str(DOC_PATH))
    start, end = find_chapter_elements(doc)
    removed = delete_between(start, end)
    print("removed_blocks", removed)
    write_chapter7(doc, end)

    targets = [
        DOC_PATH,
        DOC_PATH.with_name(DOC_PATH.stem + " — essential code.docx"),
        Path(r"c:\Users\irisuser\Downloads") / (DOC_PATH.stem + " — essential code.docx"),
    ]
    saved = []
    for target in targets:
        try:
            doc.save(str(target))
            print("saved", target)
            print("size_mb", round(target.stat().st_size / 1024 / 1024, 2))
            saved.append(target)
        except OSError as e:
            print("skip", target.name, type(e).__name__, e)
    if not saved:
        raise SystemExit("Could not write any output file. Close Word and run again.")
    print("ok", len(saved), "file(s)")


if __name__ == "__main__":
    main()
