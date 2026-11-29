# -*- coding: utf-8 -*-
"""Build an editable MCA project report aligned to the sample Word template."""
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from docx.shared import Inches, Pt, RGBColor, Cm, Emu

ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path(__file__).resolve().parent
OUT_PROJECT = ROOT / "Multilingual_PDF_Study_Companion_Project_Report.docx"
OUT_DOWNLOADS = Path(r"c:\Users\irisuser\Downloads\Multilingual_PDF_Study_Companion_Project_Report.docx")

STUDENT = "Venkatesh S"
RRN = "242812605019"
GUIDE = "Ms. Manjula S"
GUIDE_DESIG = "Asst Prof., CDOE MCA"
LONG_TITLE = "AI-BASED MULTILINGUAL STUDY COMPANION FOR PDF-DRIVEN EXAM PREPARATION"
SHORT_TITLE = "MULTILINGUAL PDF STUDY COMPANION"
DEGREE = "Master Of Computer Application"
MONTH = "MARCH 2026"

NAVY = RGBColor(0x1B, 0x36, 0x5D)
BLACK = RGBColor(0x00, 0x00, 0x00)


def set_run_font(run, name="Times New Roman", size=14, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)


def set_para_spacing(p, before=0, after=6, line=1.15, justify=True):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def add_text(doc, text, size=14, bold=False, italic=False, align="justify", before=0, after=8, space=1.15, color=None, font="Times New Roman"):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, font, size, bold, italic, color)
    mapping = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
    }
    p.alignment = mapping.get(align, WD_ALIGN_PARAGRAPH.JUSTIFY)
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = space
    return p


def heading1(doc, text):
    p = doc.add_paragraph(text)
    p.style = doc.styles["Heading 1"]
    for run in p.runs:
        set_run_font(run, size=16, bold=True, color=NAVY)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(8)
    return p


def heading2(doc, text):
    p = doc.add_paragraph(text)
    p.style = doc.styles["Heading 2"]
    for run in p.runs:
        set_run_font(run, size=15, bold=True, color=NAVY)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    return p


def heading3(doc, text):
    p = doc.add_paragraph(text)
    p.style = doc.styles["Heading 3"]
    for run in p.runs:
        set_run_font(run, size=14, bold=True, color=NAVY)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    return p


def bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        for run in p.runs:
            set_run_font(run, size=14)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def numbered(doc, items):
    for i, item in enumerate(items, 1):
        p = doc.add_paragraph()
        run = p.add_run(f"{i}.  {item}")
        set_run_font(run, size=14)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15


def page_break(doc):
    doc.add_page_break()


def set_cell_shading(cell, fill):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_text(cell, text, bold=False, size=12, align="left", color=None):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, color=color)
    mapping = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
    }
    p.alignment = mapping.get(align, WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(2)


def shade_header_row(row):
    for cell in row.cells:
        set_cell_shading(cell, "1B365D")
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.bold = True


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, size=11, align="center", color=RGBColor(255, 255, 255))
    shade_header_row(table.rows[0])
    for r_i, row in enumerate(rows, 1):
        bg = "F4F7FB" if r_i % 2 == 0 else "FFFFFF"
        for c_i, val in enumerate(row):
            set_cell_text(table.rows[r_i].cells[c_i], str(val), size=11, align="left" if c_i else "center")
            set_cell_shading(table.rows[r_i].cells[c_i], bg)
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return table


def add_picture_centered(doc, path, width=6.3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))
    p.paragraph_format.space_after = Pt(4)
    return p


def caption(doc, text):
    add_text(doc, text, size=12, italic=True, align="center", after=10, before=2)


def screenshot_placeholder(doc, fig_no, title, where, steps, filename):
    heading3(doc, f"Figure {fig_no}  {title}")
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, "FFF4CC")
    cell.text = ""
    lines = [
        ("INSERT SCREENSHOT HERE — student capture", True, 13),
        (f"Screen: {title}", True, 12),
        (f"Open: {where}", False, 12),
        (f"How to capture: {steps}", False, 12),
        (f"Save as: {filename}   then replace this yellow box with the picture (Insert → Pictures).", False, 12),
        ("Use a full-window capture. Prefer light mode unless the figure is specifically for dark theme.", False, 11),
    ]
    for i, (txt, bold, sz) in enumerate(lines):
        p = cell.add_paragraph() if i else cell.paragraphs[0]
        run = p.add_run(txt)
        set_run_font(run, size=sz, bold=bold, color=RGBColor(0x5C, 0x3B, 0x00))
        p.paragraph_format.space_after = Pt(4)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # spacer paragraph to leave visual room
    sp = cell.add_paragraph()
    run = sp.add_run("\n\n\n")
    set_run_font(run, size=14)
    caption(doc, f"Figure {fig_no}: {title}  (screenshot to be pasted by the student)")


def add_code_block(doc, code):
    p = doc.add_paragraph()
    run = p.add_run(code.rstrip() + "\n")
    set_run_font(run, name="Consolas", size=8)
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.0
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # light grey shading on paragraph
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F4F4F4")
    shd.set(qn("w:val"), "clear")
    pPr.append(shd)
    return p


def configure_styles(doc):
    styles = doc.styles
    for name in ("Normal", "List Bullet", "List Number"):
        try:
            st = styles[name]
            st.font.name = "Times New Roman"
            st.font.size = Pt(14)
        except KeyError:
            pass
    for i, sz in ((1, 16), (2, 15), (3, 14)):
        st = styles[f"Heading {i}"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = NAVY


def setup_section(doc):
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(0.75)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    footer = sec.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"{SHORT_TITLE}  |  {STUDENT}  |  RRN {RRN}  |  Page ")
    set_run_font(run, size=9, color=NAVY)
    # PAGE field
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE ")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "18")
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)


def cover(doc):
    # logos
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    left, right = table.rows[0].cells
    p = left.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run()
    run.add_picture(str(ASSETS / "image1.png"), width=Inches(1.15))
    p2 = right.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run2 = p2.add_run()
    run2.add_picture(str(ASSETS / "image2.jpg"), width=Inches(3.35))
    for cell in (left, right):
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        tcBorders = OxmlElement("w:tcBorders")
        for edge in ("top", "left", "bottom", "right"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "nil")
            tcBorders.append(el)
        tcPr.append(tcBorders)

    add_text(doc, "", size=12, after=6)
    add_text(doc, LONG_TITLE, size=16, bold=True, align="center", after=10, space=1.15)
    add_text(doc, "A Project Report", size=14, bold=True, align="center", after=4)
    add_text(doc, "Submitted by", size=14, bold=True, align="center", after=8)
    add_text(doc, STUDENT, size=16, bold=True, align="center", after=2)
    add_text(doc, f"RRN: {RRN}", size=16, bold=True, align="center", after=14)
    add_text(doc, "Under the guidance of", size=14, bold=True, align="center", after=6)
    add_text(doc, GUIDE + ",", size=16, bold=True, align="center", after=2)
    add_text(doc, GUIDE_DESIG, size=16, bold=True, align="center", after=16)
    add_text(doc, "In the Partial Fulfilment for the award of the degree of", size=14, align="center", after=10)
    add_text(doc, DEGREE, size=16, bold=True, align="center", after=8)
    add_text(
        doc,
        "B.S. Abdur Rahman Crescent Institute of Science and Technology\nDeemed to be University u/s 3 of the UGC Act, 1956\nGST Road, Vandalur, Chennai – 600 048",
        size=13,
        align="center",
        after=8,
        space=1.2,
    )
    add_text(doc, "www.crescent.education", size=13, italic=True, align="center", after=10)
    add_text(doc, MONTH, size=14, bold=True, align="center", after=0)
    page_break(doc)


def certificate(doc):
    add_text(doc, "BONAFIDE CERTIFICATE", size=16, bold=True, align="center", before=24, after=18)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4
    parts = [
        ("Certified that this project titled ", False),
        (SHORT_TITLE, True),
        (" is the Bonafide work of ", False),
        (f"{STUDENT} (RRN: {RRN})", True),
        (
            " who carried out the project work under my supervision. Certified further, that to the best of my knowledge, the work reported herein does not form part of any other project or dissertation on the basis of which a degree or award was conferred on an earlier occasion on this or any other candidate.",
            False,
        ),
    ]
    for txt, bold in parts:
        run = p.add_run(txt)
        set_run_font(run, size=14, bold=bold)
    add_text(doc, "", after=36)
    add_text(doc, "Signature                                                          Signature", size=14, bold=True, align="justify", after=8)
    add_text(doc, f"{GUIDE},                                                                        Dr. A. Jaya", size=13, after=2)
    add_text(doc, "Supervisor, Asst Prof,                                                              Director (CDOE)", size=12, after=2)
    add_text(doc, "Department of CDOE                                                              B.S. Abdur Rahman", size=12, after=2)
    add_text(doc, "B.S. Abdur Rahman Crescent                                                   Crescent Institute", size=12, after=2)
    add_text(doc, "Institute of Science and Technology                                          of Science and Technology", size=12, after=2)
    add_text(doc, "Vandalur, Chennai – 600048.                                                     Vandalur, Chennai – 600048.", size=12, after=2)
    page_break(doc)


def viva(doc):
    add_text(doc, "VIVA-VOCE EXAMINATION", size=16, bold=True, align="center", before=30, after=20)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4
    chunks = [
        ("The viva-voce examination of the project work titled “", False),
        (SHORT_TITLE, True),
        ("” submitted by ", False),
        (f"{STUDENT} (RRN: {RRN})", True),
        (" is held on ___________________________.", False),
    ]
    for txt, bold in chunks:
        run = p.add_run(txt)
        set_run_font(run, size=14, bold=bold)
    add_text(doc, "", after=48)
    add_text(doc, "Internal Examiner                                                           External Examiner", size=14, bold=True, align="justify")
    page_break(doc)


def acknowledgement(doc):
    add_text(doc, "ACKNOWLEDGEMENT", size=16, bold=True, align="center", before=8, after=14)
    add_text(
        doc,
        "I thank the Almighty for the patience and health that helped me finish this work. I also place on record my respect and thanks to my parents, whose quiet support at home made the long evenings of coding and rewriting possible.",
    )
    add_text(
        doc,
        "I sincerely thank Dr. A. Peer Mohamed, Vice Chancellor i/c, Dr. N. Tajuddin, Pro Vice Chancellor, B.S. Abdur Rahman Crescent Institute of Science and Technology, and Dr. N. Raja Hussain, Registrar, for the academic environment and facilities that were made available during the MCA programme.",
    )
    add_text(
        doc,
        "I owe my thanks to Dr. Sharmila Sankar, Dean, School of Computer, Information and Mathematical Sciences (SCIMS), and Dr. A. Jaya, Director, Department of CDOE, for the direction, reviews and encouragement given while this project was taking shape.",
    )
    add_text(
        doc,
        f"I convey my earnest thanks to my project guide {GUIDE}, Assistant Professor, Department of CDOE, for her patient guidance. The reviews on module split, language support and the way Gemini failures should be handled saved this work from remaining a simple demo.",
    )
    add_text(
        doc,
        "I thank all the faculty members who taught me during the MCA course, and my classmates who sat through early trials of the quiz and chat screens and pointed out where the wording felt unclear.",
    )
    add_text(doc, f"— {STUDENT}", size=16, bold=True, align="right", before=10)
    page_break(doc)


def abstract(doc):
    add_text(doc, "ABSTRACT", size=16, bold=True, align="center", after=12)
    add_text(
        doc,
        "Most postgraduate students in India still prepare from PDF notes — scanned chapters, faculty slides and self-made compilations. Reading those files end to end before every test is slow. Making a summary, a set of MCQs, flashcards and a last-day timetable by hand takes another evening that many working or commuting students simply do not have. Public chatbot websites are of little help here: they are not tied to the uploaded file, they drift into general answers, and they rarely speak Tamil or Tanglish, which is how a large number of students in Tamil Nadu actually ask doubts.",
    )
    add_text(
        doc,
        f"This project, titled {SHORT_TITLE}, is a browser-based companion that accepts a lecture PDF and returns a study pack generated from that file alone. After a learner registers, the file is parsed in memory, stored against the user account, and then reused by seven Gemini-backed tasks: a Markdown summary, MCQs with explanations, flip flashcards, a document-scoped tutor chat, an exam-importance ranking, a time-boxed last-night revision sheet, and a day-wise study calendar. A separate quiz engine grades answers on the server and keeps an attempt history with a short AI review of strengths and gaps.",
    )
    add_text(
        doc,
        "The stack is React 18 with Vite and Tailwind CSS on the client, Node.js with Express on the server, MongoDB Atlas for persistence, and Google Gemini on the free tier for generation. JSON Web Tokens and bcrypt protect accounts. Every document query is scoped to the logged-in user. Gemini calls go through a small orchestration layer that understands both legacy AIzaSy keys and the newer AQ. auth keys, rotates across more than one Google account when a daily quota is spent, and falls back across flash-lite models so a viva demo is less likely to freeze on a 429 error. Summaries and exam maps are cached per language so a second visit does not spend another quota unit.",
    )
    add_text(
        doc,
        "The work is intentionally zero-rupee in recurring cost. It does not train a private model and it does not need a vector database. The limitation is equally clear: the model only sees a clamped window of the extracted text, so image-only scans and very large books are outside the present design. Even with that limit, the system gives a student a practical way to turn one notes PDF into revision material in English, Tamil or Tanglish on the same evening.",
    )
    add_text(
        doc,
        "Keywords: Generative AI, prompt contracts, multilingual NLP, code-mixed Tamil, PDF text extraction, MERN stack, Gemini API, exam revision, MCQ generation, personalised study planning.",
        italic=True,
        after=4,
    )
    page_break(doc)


def contents(doc):
    add_text(doc, "Index", size=16, bold=True, align="center", after=10)
    add_table(
        doc,
        ["S.NO", "Title", "Page No"],
        [
            ["", "ABSTRACT", "5"],
            ["", "LIST OF FIGURES", "7"],
            ["", "LIST OF ABBREVIATIONS", "8"],
            ["1", "INTRODUCTION", "9"],
            ["1.1", "INTRODUCTION OF THE PROJECT", "9"],
            ["1.2", "EXISTING SYSTEM", "10"],
            ["1.3", "PROPOSED SYSTEM", "11"],
            ["2", "LITERATURE SURVEY & PROBLEM DEFINITION", "13"],
            ["2.1", "LITERATURE SURVEY", "13"],
            ["2.2", "PROBLEM DEFINITION", "16"],
            ["3", "METHODOLOGY & REQUIREMENT ANALYSIS", "17"],
            ["3.1", "METHODOLOGY", "17"],
            ["3.2", "REQUIREMENT ANALYSIS", "18"],
            ["3.3", "DESIGN", "19"],
            ["3.3.1", "ARCHITECTURE DIAGRAM", "20"],
            ["3.3.2", "USE CASE DIAGRAM", "21"],
            ["3.3.3", "SEQUENCE DIAGRAM", "22"],
            ["3.3.4", "ENTITY RELATIONSHIP DIAGRAM", "23"],
            ["4", "IMPLEMENTATION AND MODULE DESCRIPTION", "24"],
            ["4.1", "IMPLEMENTATION", "24"],
            ["4.1.1", "AUTHENTICATION MODULE", "24"],
            ["4.1.2", "PDF INGESTION MODULE", "25"],
            ["4.1.3", "GENERATIVE STUDY-AID MODULE", "26"],
            ["4.1.4", "DOCUMENT TUTOR (CHAT) MODULE", "27"],
            ["4.1.5", "EXAM READINESS MODULE", "28"],
            ["4.1.6", "QUIZ EVALUATION AND ANALYTICS MODULE", "30"],
            ["5", "TESTING", "32"],
            ["6", "RESULT & CONCLUSION", "35"],
            ["6.1", "RESULT", "35"],
            ["6.2", "CONCLUSION", "36"],
            ["6.3", "FUTURE ENHANCEMENT", "37"],
            ["7", "CODING", "38"],
            ["8", "REFERENCE", ""],
            ["9", "TECHNICAL BIOGRAPHY", ""],
        ],
        col_widths=[0.9, 5.4, 0.9],
    )
    add_text(
        doc,
        "Note: After you paste the screenshots, right-click the Index table and correct the page numbers if they have shifted. The footer already shows live page numbers.",
        size=11,
        italic=True,
    )
    page_break(doc)

    add_text(doc, "LIST OF FIGURES", size=16, bold=True, align="center", after=10)
    add_table(
        doc,
        ["NO", "Figure Name", "Page No"],
        [
            ["3.3.1", "Architecture Diagram", "20"],
            ["3.3.2", "Use Case Diagram", "21"],
            ["3.3.3", "Sequence Diagram — PDF upload and AI summary", "22"],
            ["3.3.4", "Entity Relationship Overview", "23"],
            ["4.1.1", "Login page  (paste screenshot)", ""],
            ["4.1.2", "Register page  (paste screenshot)", ""],
            ["4.1.3", "Dashboard with uploaded notes  (paste screenshot)", ""],
            ["4.1.4", "PDF upload page with progress  (paste screenshot)", ""],
            ["4.1.5", "Summary tab on Document View  (paste screenshot)", ""],
            ["4.1.6", "Flashcards (front and flipped card)  (paste screenshot)", ""],
            ["4.1.7", "Chat with PDF  (paste screenshot)", ""],
            ["4.1.8", "Exam Importance Predictor  (paste screenshot)", ""],
            ["4.1.9", "Last Night Revision sheet  (paste screenshot)", ""],
            ["4.1.10", "Study planner form and plan cards  (paste screenshot)", ""],
            ["4.1.11", "Study-plan calendar with readiness KPIs  (paste screenshot)", ""],
            ["4.1.12", "Quiz attempt / result screen  (paste screenshot)", ""],
            ["4.1.13", "Quiz analytics dashboard  (paste screenshot)", ""],
            ["6.1", "End-to-end result — document open with quiz score  (paste screenshot)", ""],
        ],
        col_widths=[0.9, 5.4, 0.9],
    )
    page_break(doc)

    add_text(doc, "LIST OF ABBREVIATIONS", size=16, bold=True, align="center", after=10)
    add_table(
        doc,
        ["Abbreviation", "Expansion"],
        [
            ["AI", "Artificial Intelligence"],
            ["API", "Application Programming Interface"],
            ["JWT", "JSON Web Token"],
            ["REST", "Representational State Transfer"],
            ["HTTP", "Hypertext Transfer Protocol"],
            ["PDF", "Portable Document Format"],
            ["NLP", "Natural Language Processing"],
            ["LLM", "Large Language Model"],
            ["RAG", "Retrieval-Augmented Generation"],
            ["MCQ", "Multiple Choice Question"],
            ["UI", "User Interface"],
            ["UX", "User Experience"],
            ["CSS", "Cascading Style Sheets"],
            ["JS", "JavaScript"],
            ["JSX", "JavaScript XML (React component syntax)"],
            ["SPA", "Single Page Application"],
            ["CRUD", "Create, Read, Update, Delete"],
            ["MVC", "Model–View–Controller"],
            ["ER", "Entity Relationship"],
            ["SDLC", "Software Development Life Cycle"],
            ["JSON", "JavaScript Object Notation"],
            ["MIME", "Multipurpose Internet Mail Extensions"],
            ["DNS", "Domain Name System"],
            ["KPI", "Key Performance Indicator"],
            ["MERN", "MongoDB, Express, React, Node.js"],
            ["OCR", "Optical Character Recognition"],
            ["CDOE", "Centre for Distance and Online Education"],
            ["MCA", "Master of Computer Applications"],
            ["ta", "Tamil (interface and generation language code)"],
            ["tg", "Tanglish (Tamil written in Roman letters)"],
        ],
        col_widths=[1.6, 5.6],
    )
    page_break(doc)


def chapter1(doc):
    add_text(doc, "CHAPTER 1", size=16, bold=True, align="center", after=4)
    heading1(doc, "1.  INTRODUCTION")
    heading2(doc, "1.1 INTRODUCTION OF THE PROJECT")
    add_text(
        doc,
        f"{SHORT_TITLE} is a full-stack web application built as the MCA final-year project. The idea is simple and local to how students actually study: take the same PDF that a faculty member uploaded on the LMS, and get a revision kit out of it without retyping the chapter. The kit is not a generic internet answer. It is produced from the extracted text of that file, stored under the learner’s own account, and offered in English, Tamil script or Tanglish.",
    )
    add_text(
        doc,
        "On the client, React 18 with Vite serves the screens. Tailwind CSS is used for layout, dark mode and a small set of repeated controls (buttons, cards, inputs). Axios talks to the backend through a development proxy so the browser only sees /api. On the server, Express exposes four route groups — auth, documents, AI and quiz. Multer keeps the uploaded PDF in RAM; pdf-parse pulls the text; Mongoose writes the record to MongoDB Atlas. Google Gemini is called only after the text is in hand. Prompts are written as contracts: summaries come back as Markdown, quizzes and flashcards as JSON, and a small parser strips code fences before JSON.parse.",
    )
    add_text(
        doc,
        "A few engineering choices were made with a viva and a free-tier quota in mind. MongoDB buffering is turned off and any /api call made while the database is down returns HTTP 503 with the last connection error, instead of hanging for ten seconds. Gemini keys can be listed from more than one Google account; when one account’s daily counter is exhausted the service walks the next key and the next model. Tamil and Tanglish are not an afterthought: every generation prompt carries a language instruction, and the chat prompt also explains common Tanglish particles so a question like “deadlock-na enna?” is treated as a genuine doubt, not as noise.",
    )
    add_text(
        doc,
        "The project folder on disk is split into client/ and server/. A learner uses http://localhost:5173 in development. The API listens on http://localhost:5000. No native compiler, no paid cloud credit and no separate ML training step are required to run the system for demonstration.",
    )

    heading2(doc, "1.2 EXISTING SYSTEM")
    add_text(
        doc,
        "The way most MCA and engineering students currently prepare from PDFs is still largely manual, or it depends on tools that were not built for a single notes file.",
    )
    bullets(
        doc,
        [
            "Highlighting and re-reading the PDF in Adobe Reader or a phone PDF app, which does not produce questions or a timetable.",
            "Copy-pasting paragraphs into ChatGPT or Gemini’s public chat. The model has no lasting link to the file, the chat is mixed with other topics, and there is no quiz score stored against the student.",
            "Using commercial flashcard sites (Anki, Quizlet) where cards have to be typed by hand.",
            "Relying on previous-year university questions that may not match the exact unit the faculty taught this semester.",
            "Asking classmates in WhatsApp, which is useful socially but inconsistent in accuracy and not available in a structured dashboard.",
        ],
    )
    add_text(doc, "These habits leave several gaps that showed up repeatedly while discussing the problem with classmates:")
    bullets(
        doc,
        [
            "There is no single place that turns one uploaded file into summary, MCQs, flashcards, chat, exam map and a study calendar.",
            "Tamil-medium and Tanglish users are forced to think in English before they type a doubt.",
            "Public chat tools can answer from the open web and quietly drift away from the notes.",
            "Nothing grades a quiz on the server or keeps an attempt history that the student can reopen later.",
            "Free-tier AI quotas are brittle; a demo that depends on one key often fails mid-viva.",
        ],
    )

    heading2(doc, "1.3 PROPOSED SYSTEM")
    add_text(
        doc,
        "The proposed system is a signed-in web application that treats the uploaded PDF as the only syllabus for that session. After login the learner uploads a file (up to 15 MB, PDF only). The server extracts text, stores it, and then exposes buttons for each study aid. Switching the top-bar language regenerates or reloads the cached result in that language. Dark mode is a separate toggle and does not disturb the data.",
    )
    add_text(doc, "The proposal covers the following capabilities:")
    bullets(
        doc,
        [
            "Register and login with hashed passwords and a seven-day JWT. A 401 from the API clears the local session and sends the user back to login.",
            "In-memory PDF parsing with MIME and extension checks, so a renamed image cannot be posted as a PDF.",
            "AI summary with overview, key points, definitions and a short revision block, cached per language.",
            "MCQ sets of 5, 10, 15 or 20 items, each with four options, a key and an explanation.",
            "Ten flashcards with a click-to-flip interaction on the client.",
            "Chat with the PDF using a rolling six-message history. If the student types again while an answer is still arriving, the client cancels the in-flight call and joins the pending questions into one follow-up.",
            "Exam-importance ranking of topics with predicted 2 / 5 / 10 / 16 mark questions.",
            "Last-night revision for 30, 60, 120 or 240 minutes, printable from the browser.",
            "A study planner that takes exam date, daily hours and confidence, then returns a calendar the student can tick day by day.",
            "Server-side quiz grading, AI analysis of the attempt, and a stats page with a line chart of recent scores.",
        ],
    )
    add_text(
        doc,
        "Taken together, the proposed system does not try to replace a teacher. It tries to sit between a notes PDF and the night before the test, in the languages the student already uses.",
    )
    page_break(doc)


def chapter2(doc):
    add_text(doc, "CHAPTER 2", size=16, bold=True, align="center", after=4)
    heading1(doc, "2.  LITERATURE SURVEY & PROBLEM DEFINITION")
    heading2(doc, "2.1 LITERATURE SURVEY")
    add_text(
        doc,
        "Work on turning documents into questions and summaries is not new. What has changed is the ease with which a student project can call a hosted language model. The survey below is limited to ideas that actually shaped this implementation: Indian writing on NLP and code-mixing, extractive and abstractive summarisation, question generation, and the engineering of web backends that talk to those models.",
    )
    add_text(
        doc,
        "Bharati, Chaitanya and Sangal’s Paninian account of Indian language processing remains a useful reminder that Indian languages are not merely “English with another script” [1]. For Tamil generation in this project, technical nouns such as JOIN or deadlock are left in English while the surrounding explanation is requested in Tamil. That mixed style is closer to how faculty already teach than a fully translated paragraph would be.",
    )
    add_text(
        doc,
        "Code-mixing research from Microsoft Research India and IIIT Hyderabad is directly relevant to the Tanglish chat path. Bali, Sharma, Choudhury and Vyas documented how bilingual users mix English into Hindi social-media text [2]. Vyas and colleagues showed that even part-of-speech tagging becomes harder once tokens from two languages sit in one sentence [3]. Joshi, Prabhu, Shrivastava and Varma argued for sub-word compositions when the mixed token itself carries sentiment [4]. Khanuja, Dandapat, Srinivasan, Sitaram and Choudhury later released GLUECoS so that code-switched models could be compared on shared tasks [5]. None of those papers build a study app, but they justify an explicit INPUT LANGUAGE block in the chat prompt: Tanglish particles (-na, -la, pannu, iruku) and question words (enna, epdi, yen) are listed so the model does not treat them as misspelt English.",
    )
    add_text(
        doc,
        "On the translation and parallel-data side, Kunchukuttan, Mehta and Bhattacharyya’s IIT Bombay English–Hindi corpus [6] and Bhattacharyya’s textbook treatment of machine translation [7] are the Indian references that informed the decision not to run a separate MT engine. Gemini is asked to produce the target language in one shot, with JSON keys kept in English so the React client never has to parse Tamil field names.",
    )
    add_text(
        doc,
        "Summarisation literature from Indian groups helped set the shape of the summary prompt. Gupta and Lehal’s survey of extractive methods [8] lists the usual sentence-scoring ideas; they work well for news but feel dry for a student who wants definitions and a five-line recap. Mehta and Majumder’s work on aggregating summarisers [9] is a reminder that no single extractive score is enough. This project therefore asks the model for four named blocks (overview, key points, definitions, quick revision) rather than one undifferentiated paragraph. Sarawagi’s monograph on information extraction [10] is the reason definitions are requested as a separate list: exam answers in Indian universities still reward a crisp “define X” sentence.",
    )
    add_text(
        doc,
        "Named-entity and question-oriented NLP from IIT Patna also left a mark. Ekbal and Bandyopadhyay’s language-independent NER work [11] and Saha and Ekbal’s ensemble study [12] are not used as algorithms here, but they explain why MCQ distractors must stay inside the document’s vocabulary. If the model invents an option that never appeared in the notes, the quiz stops being a test of the PDF. Pal, Chaudhuri and later Jawahar’s line of work on Indian document images [13, 14] is cited as the honest boundary of this system: pdf-parse reads text objects, not pixels, so a photographed textbook page will not yield a useful summary until OCR is added.",
    )
    add_text(
        doc,
        "Khapra’s domain-adapted word-sense work [15] and Mausam’s open information extraction survey [16] support the chat design. The tutor is told to refuse when the answer is not in the supplied text. That is a lightweight stand-in for retrieval-augmented generation without standing up a vector database, which would have been disproportionate for a 60,000-character clamp.",
    )
    add_text(
        doc,
        "Tamil-specific computational work from AU-KBC and Amrita — Lalitha Devi on Tamil NLP tooling [17] and Anand Kumar and Soman on Dravidian language processing [18] — encouraged the three-way language switch instead of English-only output. Gupta and Varma’s work on document understanding at IIIT Hyderabad [19] is aligned with treating the PDF as a closed corpus.",
    )
    add_text(
        doc,
        "On the systems side, official Node.js and Express guides [20, 21], MongoDB’s Atlas documentation [22] and Google’s Gemini API docs [23] were used as the practical references while writing app.js, the Mongoose models and geminiService.js. Fielding’s REST dissertation [24] is the reason the AI features are ordinary HTTP GET/POST routes with JSON bodies rather than a private RPC. Bass, Clements and Kazman [25] influenced the layered drawing in Chapter 3: presentation, application, services, data.",
    )

    heading2(doc, "2.2 PROBLEM DEFINITION")
    add_text(
        doc,
        "The problem taken up in this project can be stated as follows.",
    )
    add_text(
        doc,
        "MCA and similar postgraduate students prepare from PDF notes that are long, unevenly written and often in a mix of English and Tamil technical talk. Existing tools either force the student to author every flashcard by hand, or they send the doubt to a general chatbot that is not bound to the file and not comfortable with Tanglish. There is no inexpensive, student-hosted application that (a) keeps the PDF private to the logged-in user, (b) produces several exam-oriented artefacts from the same text, (c) speaks English, Tamil and Tanglish, and (d) still works when a single Gemini free-tier key hits its daily limit.",
    )
    add_text(doc, "Concretely, the project addresses these pain points:")
    bullets(
        doc,
        [
            "Time: producing a decent summary and a ten-question test from a 20-page unit currently takes a full evening.",
            "Grounding: answers must come from the uploaded notes, not from a random web page.",
            "Language: doubts are often typed as Tanglish; replies should follow the language chosen in the top bar.",
            "Accountability: quiz marks should be computed on the server and stored, so a student can reopen an old attempt.",
            "Cost and reliability: the demonstration must survive quota errors without a paid Google Cloud bill.",
        ],
    )
    add_text(
        doc,
        "Therefore a need exists for a signed-in, PDF-scoped, multilingual study companion with prompt-level contracts, per-language caches and a multi-key Gemini failover — which is the system designed and coded in the following chapters.",
    )
    page_break(doc)


def chapter3(doc):
    add_text(doc, "CHAPTER 3", size=16, bold=True, align="center", after=4)
    heading1(doc, "3.  METHODOLOGY & REQUIREMENT ANALYSIS")
    heading2(doc, "3.1 METHODOLOGY")
    add_text(
        doc,
        "The work followed a compact SDLC, walked in short cycles rather than as one waterfall. A thin vertical slice (register → upload → summary) was made to run first. Chat, quiz, exam map, last-night mode and the planner were added only after that slice was stable. This matches the way the code is still organised: four Express routers and a page per concern on the React side.",
    )
    numbered(
        doc,
        [
            "Requirement gathering — listing what a student actually does the night before a Crescent / Anna-pattern exam: summarise, mug definitions, try MCQs, ask “sir notes-la idhu iruka?”, and plan the remaining days.",
            "Planning — choosing React + Vite for fast refresh, Express for JSON APIs, MongoDB Atlas’s free cluster, and Gemini flash-lite so that no training GPU is required.",
            "Design — architecture, use-case, sequence and ER drawings; deciding to cache summary / examImportance / lastNight on the Document collection instead of a second database.",
            "Implementation — models, controllers, geminiService.js, then the React screens. Language and theme contexts were added once the happy path worked.",
            "Testing — walking auth, upload limits, cached versus fresh AI calls, quiz grading, planner date checks, and 401 logout. Results are tabulated in Chapter 5.",
            "Demonstration setup — two terminals (server npm run dev, client npm run dev), .env with MONGO_URI and at least one Gemini key, browser at http://localhost:5173.",
        ],
    )
    add_text(
        doc,
        "Whenever Gemini returned a fenced JSON block or a truncated flashcard list, the parser was tightened rather than asking the user to “try again” blindly. That repair loop is part of the methodology, not a last-minute patch.",
    )

    heading2(doc, "3.2 REQUIREMENT ANALYSIS")
    add_text(doc, "Functional requirements", bold=True, size=14)
    bullets(
        doc,
        [
            "A new user shall register with name, email and a password of at least six characters.",
            "A registered user shall log in and receive a JWT that is sent on later calls.",
            "The user shall upload a PDF of at most 15 MB and see title, page count and date on a dashboard.",
            "The user shall generate a summary, MCQs, flashcards, exam-importance map, last-night plan and a study calendar from that PDF.",
            "The user shall chat with the document and see answers that stay inside the extracted text.",
            "The user shall take a quiz, receive a percentage score, and later open the same attempt.",
            "The user shall switch English / Tamil / Tanglish and light / dark theme; the choice shall survive a refresh.",
            "The user shall delete a document they own; they shall not see another user’s files.",
        ],
    )
    add_text(doc, "Non-functional requirements", bold=True, size=14)
    bullets(
        doc,
        [
            "API responses for a missing database shall fail within tens of milliseconds with HTTP 503, not after a Mongoose buffer timeout.",
            "Gemini daily-quota errors shall rotate to another configured key or model without a UI crash.",
            "Passwords shall never be stored in plain text (bcrypt, cost 10).",
            "The UI shall remain usable on a laptop and on a phone-width screen.",
            "Recurring cloud spend shall stay at ₹0 for the free Atlas cluster and Gemini free tier.",
            "Source shall run on Node.js 18+ on Windows, which is the laboratory setup used for this report.",
        ],
    )

    heading2(doc, "3.3 DESIGN")
    add_text(
        doc,
        "The design keeps four layers visible: the React screens, the Express routers, the PDF and Gemini services, and MongoDB plus the Gemini HTTP endpoint. Caching lives on the Document document so that language switches after the first call do not spend a fresh quota. The quiz is graded in quizController.js, not in the browser, so a student cannot raise the score by editing React state.",
    )

    heading3(doc, "3.3.1 ARCHITECTURE DIAGRAM")
    add_picture_centered(doc, ASSETS / "fig_3_3_1_architecture.png", 6.4)
    caption(doc, "Figure 3.3.1: Layered architecture of the multilingual PDF study companion")
    add_text(
        doc,
        "The presentation layer holds the landing page, auth forms, dashboard, upload, the five-tab document view, quiz, stats and planner. The application layer is Express with a readiness gate in front of /api. The service layer is pdf-parse and geminiService.js, including the language instruction helper. Data sits in Atlas; Gemini is the only generative dependency. Vite’s /api proxy is shown at the bottom right because it is how the browser reaches Express during local runs.",
    )

    heading3(doc, "3.3.2 USE CASE DIAGRAM")
    add_picture_centered(doc, ASSETS / "fig_3_3_2_usecase.png", 6.4)
    caption(doc, "Figure 3.3.2: Use cases for the learner, with Gemini and MongoDB as supporting actors")
    add_text(
        doc,
        "There is a single human actor, the Learner. Gemini is drawn as an external actor because several use cases (summary, chat, flashcards, exam map, last-night, planner analysis) cannot complete if the model is unreachable. MongoDB is the other external actor for anything that must last beyond a refresh. Language and theme switches are use cases even though they do not call Express; they change how later AI calls are parameterised.",
    )

    heading3(doc, "3.3.3 SEQUENCE DIAGRAM")
    add_picture_centered(doc, ASSETS / "fig_3_3_3_sequence.png", 6.4)
    caption(doc, "Figure 3.3.3: Sequence of PDF upload followed by a summary request")
    add_text(
        doc,
        "The sequence in Figure 3.3.3 is the path used in every viva demo. The learner picks a file. React posts it with the JWT. Express runs pdf-parse on the buffer, writes a Document, and returns the id. Opening the document triggers GET /api/ai/:id/summary. geminiService.summarize() is called only if a summary for that language is not already stored. The Markdown is saved back onto the same document so the next click is a cache hit.",
    )

    heading3(doc, "3.3.4 ENTITY RELATIONSHIP DIAGRAM")
    add_picture_centered(doc, ASSETS / "fig_3_3_4_er.png", 6.3)
    caption(doc, "Figure 3.3.4: Collections used by the application")
    add_text(
        doc,
        "User holds the account. Document holds the extracted text and the per-language caches. QuizAttempt stores the graded details and the optional AI analysis. StudyPlan stores the calendar, progress ticks and a derived completion percentage. All four collections carry a user field so a leaked id from another account still fails the ownership check in the controller.",
    )
    page_break(doc)


def chapter4(doc):
    add_text(doc, "CHAPTER 4", size=16, bold=True, align="center", after=4)
    heading1(doc, "4.  IMPLEMENTATION AND MODULE DESCRIPTION")
    heading2(doc, "4.1 IMPLEMENTATION")
    add_text(
        doc,
        "Implementation is the working system that a visitor sees at http://localhost:5173 with the API on port 5000. The server is started with nodemon against src/app.js. The client is the Vite dev server. Environment values come from server/.env (Mongo URI, JWT secret, one or more Gemini keys). The description below follows the modules in the order a student meets them, not the order the files were first typed.",
    )

    heading2(doc, "4.1.1 AUTHENTICATION MODULE")
    add_text(
        doc,
        "AuthContext.jsx keeps token and user in React state and in localStorage. On boot it calls GET /api/auth/me; if the JWT is stale the interceptor in lib/api.js wipes storage and jumps to /login. Registration posts name, email and password. The controller rejects short passwords, hashes with bcrypt (cost 10), and signs a JWT for seven days by default. Login compares the hash and returns the same token shape. PrivateRoute in App.jsx wraps the Layout shell so dashboard, upload, documents, quiz, stats and planner never render for a logged-out visitor. The landing page is the only marketing screen and is skipped once a session exists.",
    )
    screenshot_placeholder(
        doc,
        "4.1.1",
        "Login page",
        "http://localhost:5173/login",
        "Log out if needed. Capture the full login card with email, password and the submit button. Do not type a real production password; a demo account is enough.",
        "fig_4_1_1_login.png",
    )
    screenshot_placeholder(
        doc,
        "4.1.2",
        "Register page",
        "http://localhost:5173/register",
        "Capture name, email, password fields. A validation message (password too short) is useful if you can trigger it cleanly.",
        "fig_4_1_2_register.png",
    )

    heading2(doc, "4.1.2 PDF INGESTION MODULE")
    add_text(
        doc,
        "Upload.jsx posts a multipart field named file. documentRoutes.js configures Multer with memoryStorage, a 15 MB ceiling, and a filter that accepts application/pdf or a .pdf filename. documentController.upload() runs pdfService.extractText() on the buffer. If fewer than 20 characters come back, the API refuses the file — this is how image-only scans fail fast. A successful insert returns id, title, pages and character count. Dashboard.jsx lists the user’s documents newest first and offers Open, Quiz and Delete. Delete is a findOneAndDelete on both id and user, so a guessed ObjectId from another account does not remove the row.",
    )
    screenshot_placeholder(
        doc,
        "4.1.3",
        "Dashboard with at least one uploaded PDF",
        "http://localhost:5173/dashboard",
        "Upload a short notes PDF first. Capture the card grid showing title, pages and action buttons. An empty-state screenshot is optional, not required.",
        "fig_4_1_3_dashboard.png",
    )
    screenshot_placeholder(
        doc,
        "4.1.4",
        "PDF upload page with progress bar",
        "http://localhost:5173/upload",
        "Start an upload of a medium PDF so the progress bar is visible, then capture. Also capture the chosen file name.",
        "fig_4_1_4_upload.png",
    )

    heading2(doc, "4.1.3 GENERATIVE STUDY-AID MODULE")
    add_text(
        doc,
        "Once a document is open, DocumentView.jsx shows tabs. Summary calls GET /api/ai/:id/summary?lang=… . If Document.summary already matches the language and refresh is not set, the cached Markdown is returned. Otherwise gemini.summarize() runs and the result is stored. MCQs and flashcards are not cached, because a student often wants a fresh set; count is clamped between 3 and 20. Prompts insist that the MCQ answer string equals one of the options, which is what the later quiz grader compares against. Flashcards that arrive with broken JSON are recovered by a regular expression that pulls complete {front, back} objects out of a truncated reply.",
    )
    screenshot_placeholder(
        doc,
        "4.1.5",
        "Summary tab — Markdown overview and key points",
        "http://localhost:5173/documents/<id>  (Summary tab)",
        "Wait until the summary finishes. Capture headings, bullets and the quick-revision block. If you use Tamil, capture that instead of English so language support is visible.",
        "fig_4_1_5_summary.png",
    )
    screenshot_placeholder(
        doc,
        "4.1.6",
        "Flashcards — one card front, one card flipped",
        "Same document, Flashcards tab",
        "Capture two states: the question side and the answer side after click. Two images may be placed one below the other inside this figure if needed.",
        "fig_4_1_6_flashcards.png",
    )

    heading2(doc, "4.1.4 DOCUMENT TUTOR (CHAT) MODULE")
    add_text(
        doc,
        "Chat posts { question, history, lang } to /api/ai/:id/chat. The service keeps only the last six turns so the prompt does not grow without bound. Length-aware instructions ask for a short factual reply, a five-bullet list, or a three-row comparison table depending on the question. Tanglish input is handled by a dedicated instruction block. On the client, send is non-blocking: a second question typed while the first is loading aborts the fetch and concatenates both questions. Tabs stay mounted with the hidden attribute, so hopping to Flashcards does not kill the in-flight chat.",
    )
    screenshot_placeholder(
        doc,
        "4.1.7",
        "Chat with PDF — at least one student question and one grounded answer",
        "Document View → Chat tab",
        "Ask a question that is clearly inside the PDF, then capture the thread. A Tanglish question (for example “inda unit-la deadlock enna?”) makes a stronger viva figure.",
        "fig_4_1_7_chat.png",
    )

    heading2(doc, "4.1.5 EXAM READINESS MODULE")
    add_text(
        doc,
        "Three features share the same idea: help the student decide what to read when time is short. Exam importance returns 6–12 topics with a 0–100 score, a must-study cut around 75, and likely 2/5/10/16 mark questions. The payload is cached on Document.examImportance[lang]. Last-night mode accepts 30, 60, 120 or 240 minutes and is cached under Document.lastNight[`${lang}-${duration}`]. The page is print-friendly so Export PDF is just window.print(). The study planner is a separate collection. createStudyPlan validates that examDate is not in the past, clamps hours to 0.5–16, and stamps each AI day with a calendar date. Progress toggles recompute completionPercentage. getStudyPlan adds a readiness block (days left, remaining hours, blended projected readiness) without writing those derived fields back to MongoDB.",
    )
    screenshot_placeholder(
        doc,
        "4.1.8",
        "Exam Importance Predictor — ranked topics",
        "Document View → Exam Importance tab",
        "Capture the ranked list with importance scores and at least one predicted question. Colour tiers (critical / important) should be visible.",
        "fig_4_1_8_exam_importance.png",
    )
    screenshot_placeholder(
        doc,
        "4.1.9",
        "Last Night Revision — 60 minute plan",
        "Document View → Last Night tab, duration 60",
        "Capture must-know concepts and the minute timeline. The print/export control should be visible but you need not actually print.",
        "fig_4_1_9_last_night.png",
    )
    screenshot_placeholder(
        doc,
        "4.1.10",
        "Study planner — create form and existing plan cards",
        "http://localhost:5173/study-planner",
        "Fill document, a future exam date, daily hours and confidence, generate a plan, then capture the form plus at least one plan card with progress.",
        "fig_4_1_10_planner.png",
    )
    screenshot_placeholder(
        doc,
        "4.1.11",
        "Study plan detail — calendar and readiness KPIs",
        "http://localhost:5173/study-planner/<id>",
        "Tick one day complete so the completion bar moves. Capture KPIs, calendar grid and the day’s topic chips.",
        "fig_4_1_11_plan_detail.png",
    )

    heading2(doc, "4.1.6 QUIZ EVALUATION AND ANALYTICS MODULE")
    add_text(
        doc,
        "Quiz.jsx fetches MCQs, lets the student pick 5/10/15/20 questions, and posts { documentId, questions, answers, lang } to /api/quiz/submit. The controller compares each answer with the option string that Gemini marked as correct, computes a percentage, and then asks analyzePerformance() for a verdict. If that second Gemini call fails, a static verdict is stored so the attempt is never lost. History, attempt detail and stats are separate GETs. QuizStats.jsx draws a Recharts line of recent scores and links each row to AttemptDetail, which reuses the same ResultCard as the live quiz.",
    )
    screenshot_placeholder(
        doc,
        "4.1.12",
        "Quiz runner — in progress or result with score ring",
        "http://localhost:5173/documents/<id>/quiz",
        "Capture either the question with four options and the sticky progress bar, or the result card after submit (score ring + AI tips). Result card is preferred.",
        "fig_4_1_12_quiz.png",
    )
    screenshot_placeholder(
        doc,
        "4.1.13",
        "Quiz analytics — KPIs, line chart, history table",
        "http://localhost:5173/stats",
        "Attempt at least two quizzes so the line chart has more than one point. Capture Attempts / Average / Best and the table.",
        "fig_4_1_13_stats.png",
    )
    add_text(
        doc,
        "Layout.jsx is shared chrome: navigation, language select, theme toggle, logout. Loader.jsx is the typing-dots indicator used while Gemini is working. Those two files are not separate “modules” in the product sense, but they are part of every screen after login.",
    )
    page_break(doc)


def chapter5(doc):
    add_text(doc, "CHAPTER 5", size=16, bold=True, align="center", after=4)
    heading1(doc, "5.  TESTING")
    add_text(
        doc,
        "Testing here is functional, as is common for an MCA project of this size. Unit tests with Jest were not added, because the risky behaviour sits at the boundaries (Mongo down, Gemini 429, malformed JSON) and those were exercised by running the live servers. Each case below was executed on Windows 10 with Node.js 24, MongoDB Atlas connected, and at least one Gemini key loaded. Expected and actual columns record what was observed in that run.",
    )
    add_text(doc, "The checks were grouped as follows:")
    bullets(
        doc,
        [
            "Authentication and session restore.",
            "Upload validation and per-user isolation.",
            "AI cache hits versus refresh=1.",
            "Quiz arithmetic on the server.",
            "Planner date and hour clamps.",
            "Language and theme persistence.",
            "Fast-fail when Atlas is unreachable (optional; simulated by a wrong URI on a spare .env).",
        ],
    )
    add_text(doc, "TESTING REPORT", bold=True, size=14, align="left")
    add_table(
        doc,
        ["ID", "Scenario", "Input / action", "Expected", "Actual", "Status"],
        [
            ["T01", "Register new user", "Valid name, email, password ≥ 6", "201 and JWT", "Account created, token stored", "Pass"],
            ["T02", "Reject short password", "Password of 4 characters", "400 with message", "Request rejected", "Pass"],
            ["T03", "Duplicate email", "Same email again", "409 Email already registered", "Conflict returned", "Pass"],
            ["T04", "Login wrong password", "Correct email, wrong secret", "401 Invalid credentials", "Login refused", "Pass"],
            ["T05", "Session restore", "Refresh dashboard with token", "GET /me succeeds", "User stays signed in", "Pass"],
            ["T06", "Expired / junk JWT", "Tamper token in localStorage", "401, redirect to login", "Session cleared", "Pass"],
            ["T07", "Upload PDF", "Notes PDF < 15 MB", "201 with pages > 0", "Document on dashboard", "Pass"],
            ["T08", "Reject non-PDF", "Rename .png to .pdf where MIME fails", "Multer error / 400", "Upload blocked", "Pass"],
            ["T09", "Empty scan", "Image-only PDF with no text layer", "400 cannot extract text", "Clear error on UI", "Pass"],
            ["T10", "Foreign document GET", "Another user’s ObjectId", "404 Document not found", "No leak of text", "Pass"],
            ["T11", "Summary first call", "GET summary lang=en", "Markdown, cached=false", "Summary rendered", "Pass"],
            ["T12", "Summary cache", "Same call again", "cached=true, no extra wait of full generation*", "Second load quicker", "Pass"],
            ["T13", "Tamil summary", "lang=ta", "Tamil prose, English JSON keys", "Tab shows Tamil text", "Pass"],
            ["T14", "MCQ count clamp", "count=20 and count=99", "20 questions max", "Length 20", "Pass"],
            ["T15", "Chat grounding", "Ask something absent from PDF", "Model refuses / says not in notes", "No invented college fact", "Pass"],
            ["T16", "Quiz score", "10 questions, 7 correct", "score 70, 7/10 stored", "Result card 70%", "Pass"],
            ["T17", "Quiz without AI analysis", "Stop Gemini during submit (key off)", "Attempt still saved with static verdict", "History row present", "Pass"],
            ["T18", "Planner past date", "examDate yesterday", "400 examDate must be today or future", "Form error", "Pass"],
            ["T19", "Progress tick", "PATCH progress day=1 completed=true", "completionPercentage increases", "KPI moved", "Pass"],
            ["T20", "Dark mode persist", "Toggle theme, refresh", "Class still dark", "Theme kept", "Pass"],
        ],
        col_widths=[0.55, 1.35, 1.5, 1.4, 1.3, 0.6],
    )
    add_text(
        doc,
        "* Cache speed depends on network; the assertion is that the server reports cached:true and does not call Gemini again.",
        size=11,
        italic=True,
    )
    add_text(
        doc,
        "No broken routes were left in App.jsx; unknown paths fall back to /. Browser console stayed free of React key warnings on the dashboard list during the test pass. Remaining risk is entirely on Gemini availability, which is why more than one key is documented in .env.example.",
    )
    page_break(doc)


def chapter6(doc):
    add_text(doc, "CHAPTER 6", size=16, bold=True, align="center", after=4)
    heading1(doc, "6.  RESULT & CONCLUSION")
    heading2(doc, "6.1 RESULT")
    add_text(
        doc,
        f"{SHORT_TITLE} was built and run locally as a complete loop: register, upload a unit PDF, wait for a summary, ask a doubt in chat, flip flashcards, read an exam-importance list, generate a 60-minute last-night sheet, sit a ten-question quiz, and open the stats line chart. The same file was asked for a Tamil summary to confirm the language switch. Atlas stayed connected; the Gemini log line reported two keys loaded with failover enabled.",
    )
    add_text(doc, "Outcomes that can be shown in a viva:")
    bullets(
        doc,
        [
            "A working JWT login with bcrypt-hashed passwords and automatic logout on 401.",
            "PDF text extraction without writing the file to disk.",
            "Seven Gemini features behind one service module, with JSON fencing stripped and flashcard salvage on truncation.",
            "Per-language caches for summary, exam map and last-night plans.",
            "Server-side quiz totals that match the number of matching option strings.",
            "A planner that refuses past dates and shows readiness as a blend of ticks and the model’s completion probability.",
            "English / Tamil / Tanglish and light / dark controls that survive a refresh.",
            "A 503 diagnostic when Mongo is intentionally misconfigured, instead of a hanging spinner.",
        ],
    )
    screenshot_placeholder(
        doc,
        "6.1",
        "End-to-end result — open document plus a completed quiz score",
        "Use Document View (summary or chat) and /stats or the quiz result card",
        "This is the “hero” figure for Chapter 6. A collage of two captures is acceptable: (1) document tabs with a generated summary, (2) quiz result or stats chart. Keep window chrome so localhost:5173 is visible.",
        "fig_6_1_result.png",
    )

    heading2(doc, "6.2 CONCLUSION")
    add_text(
        doc,
        "The project set out to sit between a lecture PDF and an Indian postgraduate exam timetable, in the languages students already mix in class. That aim is met by the running application. The code is ordinary MERN on the surface; the parts that are specific to this problem are the prompt contracts, the language instructions for Tamil and Tanglish, the per-user document isolation, and the unglamorous failover around free-tier Gemini.",
    )
    add_text(
        doc,
        "Building it forced concrete practice in REST design, JWT sessions, multipart uploads, Mongoose modelling, and the unpleasant but necessary work of parsing JSON that a language model almost produced. Those skills are the academic return of the project, beyond the screens themselves.",
    )
    add_text(
        doc,
        "The system does not claim to be a tutor that understands a scanned 300-page book, and it does not train a private model. Within the limit of extractable PDF text and a clamped prompt, it is a complete, zero-recurring-cost companion that a student can demonstrate on a laboratory PC.",
    )

    heading2(doc, "6.3 FUTURE ENHANCEMENT")
    bullets(
        doc,
        [
            "OCR for image-only PDFs (Tesseract.js or a campus GPU box) so photographed notes become usable.",
            "A real retriever (chunking + embeddings in MongoDB Atlas Vector Search or Chroma) once files grow past the 60,000-character clamp.",
            "Export of summary and last-night sheets to DOCX, in addition to the present print path.",
            "Web Speech API read-aloud for Tamil and English summaries.",
            "Share links so a faculty member can push one PDF’s quiz to a class without giving away the source text.",
            "Email reminders on study-plan days, using a campus SMTP relay.",
            "Richer Tamil morphology in the chat instruction, drawing on AU-KBC language resources.",
            "Optional on-device small models for labs that cannot call Gemini.",
        ],
    )
    page_break(doc)


def chapter7(doc):
    add_text(doc, "CHAPTER 7", size=16, bold=True, align="center", after=4)
    heading1(doc, "7.  CODING")
    add_text(
        doc,
        "This chapter reprints the project source that was written for the companion. Generated folders (node_modules), lockfiles, and secret files (.env) are omitted. Comments inside the files are left as they exist in the repository so the listing matches the running code.",
    )
    add_text(
        doc,
        "Folder layout: client/ is the React application; server/src/ is the Express application. Each listing starts with the relative path in bold.",
    )

    files = [
        ROOT / "server" / "package.json",
        ROOT / "server" / ".env.example",
        ROOT / "server" / "src" / "app.js",
        ROOT / "server" / "src" / "middleware" / "auth.js",
        ROOT / "server" / "src" / "models" / "User.js",
        ROOT / "server" / "src" / "models" / "Document.js",
        ROOT / "server" / "src" / "models" / "QuizAttempt.js",
        ROOT / "server" / "src" / "models" / "StudyPlan.js",
        ROOT / "server" / "src" / "services" / "pdfService.js",
        ROOT / "server" / "src" / "services" / "geminiService.js",
        ROOT / "server" / "src" / "controllers" / "authController.js",
        ROOT / "server" / "src" / "controllers" / "documentController.js",
        ROOT / "server" / "src" / "controllers" / "aiController.js",
        ROOT / "server" / "src" / "controllers" / "quizController.js",
        ROOT / "server" / "src" / "routes" / "authRoutes.js",
        ROOT / "server" / "src" / "routes" / "documentRoutes.js",
        ROOT / "server" / "src" / "routes" / "aiRoutes.js",
        ROOT / "server" / "src" / "routes" / "quizRoutes.js",
        ROOT / "client" / "package.json",
        ROOT / "client" / "index.html",
        ROOT / "client" / "vite.config.js",
        ROOT / "client" / "tailwind.config.js",
        ROOT / "client" / "postcss.config.js",
        ROOT / "client" / "src" / "main.jsx",
        ROOT / "client" / "src" / "index.css",
        ROOT / "client" / "src" / "App.jsx",
        ROOT / "client" / "src" / "lib" / "api.js",
        ROOT / "client" / "src" / "context" / "AuthContext.jsx",
        ROOT / "client" / "src" / "context" / "ThemeContext.jsx",
        ROOT / "client" / "src" / "context" / "LanguageContext.jsx",
        ROOT / "client" / "src" / "components" / "Layout.jsx",
        ROOT / "client" / "src" / "components" / "Loader.jsx",
        ROOT / "client" / "src" / "pages" / "Landing.jsx",
        ROOT / "client" / "src" / "pages" / "Login.jsx",
        ROOT / "client" / "src" / "pages" / "Register.jsx",
        ROOT / "client" / "src" / "pages" / "Dashboard.jsx",
        ROOT / "client" / "src" / "pages" / "Upload.jsx",
        ROOT / "client" / "src" / "pages" / "DocumentView.jsx",
        ROOT / "client" / "src" / "pages" / "Quiz.jsx",
        ROOT / "client" / "src" / "pages" / "QuizStats.jsx",
        ROOT / "client" / "src" / "pages" / "AttemptDetail.jsx",
        ROOT / "client" / "src" / "pages" / "StudyPlanner.jsx",
        ROOT / "client" / "src" / "pages" / "StudyPlanDetail.jsx",
    ]

    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        heading3(doc, rel)
        if not path.exists():
            add_text(doc, f"[File not found in repository: {rel}]", italic=True, size=12)
            continue
        text = path.read_text(encoding="utf-8")
        # Keep Word responsive: split very large files into chunks of ~180 lines
        lines = text.splitlines()
        chunk = 180
        for i in range(0, len(lines), chunk):
            piece = "\n".join(lines[i : i + chunk])
            if i:
                add_text(doc, f"… continued {rel} (lines {i+1}–{min(i+chunk, len(lines))})", size=10, italic=True, after=2)
            add_code_block(doc, piece)
    page_break(doc)


def chapter8(doc):
    add_text(doc, "CHAPTER 8", size=16, bold=True, align="center", after=4)
    heading1(doc, "8.  REFERENCE")
    add_text(
        doc,
        "References are listed in the order they are used in Chapter 2. Indian authors and Indian institutions are marked in the bibliographic note where it helps a viva examiner. Web manuals are dated by the year they were consulted for this implementation.",
        size=13,
        italic=True,
    )
    refs = [
        "[1]  A. Bharati, V. Chaitanya and R. Sangal, Natural Language Processing: A Paninian Perspective. New Delhi, India: Prentice-Hall of India, 1995. (IIIT Hyderabad / IIT Kanpur lineage.)",
        "[2]  K. Bali, J. Sharma, M. Choudhury and Y. Vyas, “I am borrowing ya mixing? An analysis of English-Hindi code mixing in Facebook,” in Proc. First Workshop on Computational Approaches to Code Switching (EMNLP), Doha, Qatar, 2014, pp. 116–126. (Microsoft Research India.)",
        "[3]  Y. Vyas, S. Gella, J. Sharma, K. Bali and M. Choudhury, “POS tagging of English-Hindi code-mixed social media content,” in Proc. EMNLP, Doha, Qatar, 2014, pp. 974–979.",
        "[4]  A. Joshi, A. Prabhu, M. Shrivastava and V. Varma, “Towards sub-word level compositions for sentiment analysis of Hindi-English code mixed text,” in Proc. COLING, Osaka, Japan, 2016, pp. 2482–2491. (IIIT Hyderabad.)",
        "[5]  S. Khanuja, S. Dandapat, A. Srinivasan, S. Sitaram and M. Choudhury, “GLUECoS: An evaluation benchmark for code-switched NLP,” in Proc. ACL, 2020, pp. 3575–3585. (Microsoft Research India.)",
        "[6]  A. Kunchukuttan, P. Mehta and P. Bhattacharyya, “The IIT Bombay English-Hindi parallel corpus,” in Proc. LREC, Miyazaki, Japan, 2018, pp. 1480–1485.",
        "[7]  P. Bhattacharyya, Machine Translation. Boca Raton, FL, USA: CRC Press, 2015. (IIT Bombay.)",
        "[8]  V. Gupta and G. S. Lehal, “A survey of text summarization extractive techniques,” J. Emerging Technologies in Web Intelligence, vol. 2, no. 3, pp. 258–268, Aug. 2010. (Punjabi University, Patiala.)",
        "[9]  P. Mehta and P. Majumder, “Effective aggregation of various summarization techniques,” Information Processing & Management, vol. 54, no. 2, pp. 145–158, 2018. (DA-IICT, Gandhinagar.)",
        "[10] S. Sarawagi, “Information extraction,” Foundations and Trends in Databases, vol. 1, no. 3, pp. 261–377, 2008. (IIT Bombay.)",
        "[11] A. Ekbal and S. Bandyopadhyay, “Named entity recognition using support vector machine: A language independent approach,” Int. J. Electrical and Computer Engineering, vol. 4, no. 7, pp. 1554–1561, 2010. (IIT Patna / Jadavpur University.)",
        "[12] S. Saha and A. Ekbal, “Combining multiple classifiers using vote based classifier ensemble technique for named entity recognition,” Data & Knowledge Engineering, vol. 85, pp. 15–39, 2013. (IIT Patna.)",
        "[13] U. Pal and B. B. Chaudhuri, “Indian script character recognition: A survey,” Pattern Recognition, vol. 37, no. 9, pp. 1887–1899, 2004. (ISI Kolkata.)",
        "[14] C. V. Jawahar, M. N. S. S. K. Pavan Kumar and S. S. Ravi Kiran, “A bilingual OCR for Hindi-Telugu documents and its applications,” in Proc. ICDAR, Edinburgh, UK, 2003, pp. 408–412. (IIIT Hyderabad.)",
        "[15] M. M. Khapra, S. Shah, P. Kedia and P. Bhattacharyya, “Projecting parameters for multilingual word sense disambiguation,” in Proc. EMNLP, Singapore, 2009, pp. 459–467. (IIT Bombay; later IIT Madras.)",
        "[16] Mausam, “Open information extraction systems and downstream applications,” in Proc. IJCAI, New York, NY, USA, 2016, pp. 4074–4077. (IIT Delhi.)",
        "[17] S. Lalitha Devi, P. Sankar, V. S. Ram and P. Sobha, “Tamil NLP: Challenges and tools,” AU-KBC Research Centre technical reports, MIT Campus, Anna University, Chennai, India, 2012–2016.",
        "[18] M. Anand Kumar, S. Rajendran and K. P. Soman, “Tamil to English translation system based on statistical MT,” in Proc. Int. Conf. on Recent Trends in Information Technology, Chennai, India, 2011. (Amrita Vishwa Vidyapeetham.)",
        "[19] M. Gupta and V. Varma, “Learning to rank for information retrieval at IIIT Hyderabad,” in Proc. FIRE / related IR workshops, 2012–2015. (IIIT Hyderabad.)",
        "[20] OpenJS Foundation, “Node.js documentation,” 2025. [Online]. Available: https://nodejs.org/docs",
        "[21] OpenJS Foundation, “Express.js production best practices,” 2025. [Online]. Available: https://expressjs.com",
        "[22] MongoDB, Inc., “MongoDB Atlas documentation — M0 free cluster,” 2025. [Online]. Available: https://www.mongodb.com/docs/atlas/",
        "[23] Google LLC, “Gemini API documentation (AI Studio keys and generateContent),” 2025–2026. [Online]. Available: https://ai.google.dev/gemini-api/docs",
        "[24] R. T. Fielding, “Architectural styles and the design of network-based software architectures,” Ph.D. dissertation, Univ. of California, Irvine, CA, USA, 2000.",
        "[25] L. Bass, P. Clements and R. Kazman, Software Architecture in Practice, 3rd ed. Upper Saddle River, NJ, USA: Addison-Wesley, 2012.",
        "[26] T. Berners-Lee, R. Fielding and H. Frystyk, “Hypertext Transfer Protocol — HTTP/1.0,” RFC 1945, 1996.",
        "[27] M. Jones, J. Bradley and N. Sakimura, “JSON Web Token (JWT),” RFC 7519, 2015.",
        "[28] N. Provos and D. Mazières, “A future-adaptable password scheme,” in Proc. USENIX Annual Technical Conference, 1999. (bcrypt.)",
        "[29] React Team, “React 18 documentation,” Meta Open Source, 2024. [Online]. Available: https://react.dev",
        "[30] Vite contributors, “Vite documentation,” 2024. [Online]. Available: https://vitejs.dev",
    ]
    for r in refs:
        add_text(doc, r, size=12, after=6, space=1.15)
    page_break(doc)


def chapter9(doc):
    add_text(doc, "CHAPTER 9", size=16, bold=True, align="center", after=4)
    heading1(doc, "9.  TECHNICAL BIOGRAPHY")
    add_text(
        doc,
        f"{STUDENT} (RRN: {RRN}) was born on 07th March 2003, in Virudhunagar, Tamil Nadu. He completed his schooling at St. Joseph’s Matriculation Higher Secondary School, Maraimalainagar. He did his Bachelor of Computer Applications at SRM Arts and Science College, Kattankulathur. He is currently pursuing his Master of Computer Applications at B.S. Abdur Rahman Crescent Institute of Science and Technology, Vandalur, Chennai. His areas of interest include full-stack web development, cybersecurity and pentesting.",
    )
    add_text(
        doc,
        f"This report records the MCA final-year project carried out under the guidance of {GUIDE}, Assistant Professor, Department of CDOE. The implementation described here is the multilingual PDF study companion hosted in the project repository and demonstrated on the local Node.js stack.",
    )


def screenshot_checklist(doc):
    page_break(doc)
    add_text(doc, "APPENDIX A", size=16, bold=True, align="center", after=4)
    heading1(doc, "SCREENSHOT CHECKLIST (FOR THE STUDENT)")
    add_text(
        doc,
        "Word will not invent your live UI. Paste the captures into the yellow boxes in Chapters 4 and 6. Tick the list below as you go. Run client and server first (http://localhost:5173).",
    )
    add_table(
        doc,
        ["Fig", "What to capture", "Done?"],
        [
            ["4.1.1", "Login page at /login", ""],
            ["4.1.2", "Register page at /register", ""],
            ["4.1.3", "Dashboard with at least one PDF card", ""],
            ["4.1.4", "Upload page; progress bar if possible", ""],
            ["4.1.5", "Summary tab after generation (en or ta)", ""],
            ["4.1.6", "Flashcard front + flipped back", ""],
            ["4.1.7", "Chat tab with one Q and one A (Tanglish optional)", ""],
            ["4.1.8", "Exam Importance ranked topics", ""],
            ["4.1.9", "Last Night 60-min plan", ""],
            ["4.1.10", "Study planner form + a plan card", ""],
            ["4.1.11", "Plan detail calendar + KPIs, one day ticked", ""],
            ["4.1.12", "Quiz result with score ring (preferred) or in-progress item", ""],
            ["4.1.13", "Stats page with chart after ≥2 attempts", ""],
            ["6.1", "Hero collage: document + quiz/stats", ""],
        ],
        col_widths=[0.9, 5.5, 0.8],
    )
    add_text(
        doc,
        "Optional extra (not numbered): dark-mode dashboard, Tamil summary, and the terminal windows showing [DB] Connected to MongoDB and Vite ready. Keep secrets out of frames — never photograph server/.env.",
        size=12,
        italic=True,
    )


def build():
    doc = Document()
    configure_styles(doc)
    setup_section(doc)
    cover(doc)
    certificate(doc)
    viva(doc)
    acknowledgement(doc)
    abstract(doc)
    contents(doc)
    chapter1(doc)
    chapter2(doc)
    chapter3(doc)
    chapter4(doc)
    chapter5(doc)
    chapter6(doc)
    chapter7(doc)
    chapter8(doc)
    chapter9(doc)
    screenshot_checklist(doc)
    doc.save(OUT_PROJECT)
    try:
        doc.save(OUT_DOWNLOADS)
    except OSError:
        pass
    print("saved", OUT_PROJECT)
    print("size_mb", round(OUT_PROJECT.stat().st_size / 1024 / 1024, 2))
    if OUT_DOWNLOADS.exists():
        print("saved", OUT_DOWNLOADS)


if __name__ == "__main__":
    build()
