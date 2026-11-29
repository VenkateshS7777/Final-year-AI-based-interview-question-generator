"""Original UML-style diagrams for the MCA project report."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Circle, Rectangle, Polygon
from matplotlib.lines import Line2D

OUT = Path(__file__).resolve().parent
NAVY = "#1B365D"
TEAL = "#2A6F7F"
GREEN = "#2E7D4F"
ORANGE = "#C45C26"
GOLD = "#B8860B"
BG = "#F7F9FC"
BOX = "#FFFFFF"
INK = "#1A1A1A"
MUTED = "#4A5560"


def _fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=180)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_facecolor("white")
    return fig, ax


def rbox(ax, x, y, w, h, text, fc=BOX, ec=NAVY, fs=8.2, tw=18, bold=False, tc=INK):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.35,rounding_size=1.1",
        linewidth=1.4, facecolor=fc, edgecolor=ec,
    )
    ax.add_patch(p)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs,
        color=tc, wrap=True,
        fontweight="bold" if bold else "normal",
        family="DejaVu Sans",
    )
    return p


def arrow(ax, x1, y1, x2, y2, color=NAVY):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5),
    )


def save(fig, name):
    path = OUT / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


def architecture():
    fig, ax = _fig(13.2, 8.6)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.text(50, 96.4, "Figure 3.3.1  System Architecture — Multilingual PDF Study Companion",
            ha="center", va="center", fontsize=12, color=NAVY, fontweight="bold")

    # Presentation
    ax.add_patch(FancyBboxPatch((3, 72), 94, 21, boxstyle="round,pad=0.3", fc="#E8F1F8", ec=NAVY, lw=1.3))
    ax.text(5, 90.2, "PRESENTATION LAYER  (React 18 + Vite + Tailwind CSS)", fontsize=9, color=NAVY, fontweight="bold")
    pages = [
        (6, 74.5, "Landing /\nLogin / Register"),
        (24.5, 74.5, "Dashboard &\nPDF Upload"),
        (43, 74.5, "Document View\nSummary · Chat · Cards"),
        (61.5, 74.5, "Quiz Engine &\nAnalytics"),
        (80, 74.5, "Study Planner &\nLast-Night Mode"),
    ]
    for x, y, t in pages:
        rbox(ax, x, y, 16, 13.5, t, fc="white", ec="#3D6B99", fs=7.4)

    arrow(ax, 50, 72, 50, 67.2)

    # API
    ax.add_patch(FancyBboxPatch((3, 46.5), 94, 20.5, boxstyle="round,pad=0.3", fc="#EAF6EE", ec=GREEN, lw=1.3))
    ax.text(5, 64.2, "APPLICATION LAYER  (Node.js + Express + JWT)", fontsize=9, color=GREEN, fontweight="bold")
    apis = [
        (6, 48.8, "Auth Routes\n/api/auth"),
        (24.5, 48.8, "Documents\n/api/documents"),
        (43, 48.8, "AI Controller\n/api/ai"),
        (61.5, 48.8, "Quiz Controller\n/api/quiz"),
        (80, 48.8, "Readiness Gate\nDB 503 Fast-fail"),
    ]
    for x, y, t in apis:
        rbox(ax, x, y, 16, 13.2, t, fc="white", ec=GREEN, fs=7.4)

    arrow(ax, 50, 46.5, 50, 41.6)

    # Services
    ax.add_patch(FancyBboxPatch((3, 24.8), 94, 16.6, boxstyle="round,pad=0.3", fc="#FFF4E8", ec=ORANGE, lw=1.3))
    ax.text(5, 38.6, "SERVICE LAYER", fontsize=9, color=ORANGE, fontweight="bold")
    rbox(ax, 7, 26.6, 26, 10.4, "pdf-parse\nIn-memory PDF extraction\n(15 MB cap, MIME filter)", fc="white", ec=ORANGE, fs=7.2)
    rbox(ax, 37, 26.6, 28, 10.4, "geminiService.js\nPrompt contracts + JSON harden\nKey-pool & model fallback", fc="white", ec=ORANGE, fs=7.2)
    rbox(ax, 69, 26.6, 24, 10.4, "Language layer\nen / ta / Tanglish\nPer-language cache", fc="white", ec=ORANGE, fs=7.2)

    arrow(ax, 50, 24.8, 50, 19.8)

    # Data + external
    ax.add_patch(FancyBboxPatch((3, 3.2), 94, 16.4, boxstyle="round,pad=0.3", fc="#F3EEF8", ec="#6B4C9A", lw=1.3))
    ax.text(5, 16.8, "DATA & EXTERNAL SERVICES", fontsize=9, color="#6B4C9A", fontweight="bold")
    rbox(ax, 7, 5, 20, 10, "MongoDB Atlas\nUser · Document\nQuizAttempt · Plan", fc="white", ec="#6B4C9A", fs=7.2)
    rbox(ax, 30, 5, 20, 10, "Google Gemini\nFlash-lite chain\nFree-tier failover", fc="white", ec="#6B4C9A", fs=7.2)
    rbox(ax, 53, 5, 20, 10, "JWT + bcrypt\n7-day session\nPer-user isolation", fc="white", ec="#6B4C9A", fs=7.2)
    rbox(ax, 76, 5, 17, 10, "Vite /api proxy\nlocalhost:5173\n→ :5000", fc="white", ec="#6B4C9A", fs=7.2)
    save(fig, "fig_3_3_1_architecture.png")


def stick(ax, x, y, color, label):
    ax.add_patch(Circle((x, y + 11.5), 1.7, fc=color, ec=color, zorder=5))
    ax.plot([x, x], [y + 9.7, y + 4.8], color=color, lw=2.1, zorder=5)
    ax.plot([x - 2.4, x + 2.4], [y + 8.2, y + 8.2], color=color, lw=2.1, zorder=5)
    ax.plot([x, x - 2.0], [y + 4.8, y + 1.6], color=color, lw=2.1, zorder=5)
    ax.plot([x, x + 2.0], [y + 4.8, y + 1.6], color=color, lw=2.1, zorder=5)
    ax.text(x, y, label, ha="center", va="top", fontsize=8.2, color=INK, fontweight="bold")


def usecase():
    fig, ax = _fig(13.4, 8.8)
    ax.text(50, 96.8, "Figure 3.3.2  Use Case Diagram — Multilingual PDF Study Companion",
            ha="center", fontsize=12, color=NAVY, fontweight="bold")
    ax.add_patch(Rectangle((20, 7), 60, 83, fill=False, lw=1.6, ec=NAVY))
    ax.text(50, 86.8, "Multilingual PDF Study Companion", ha="center", fontsize=9.5, color=NAVY, fontweight="bold")

    stick(ax, 8.2, 46, "#2C6EAA", "Learner")
    stick(ax, 91.8, 64, "#C45C26", "Gemini API")
    stick(ax, 91.8, 18, "#2E7D4F", "MongoDB")

    def oval(x, y, t, fc):
        ax.add_patch(Ellipse((x, y), 21.5, 8.2, fc=fc, ec=NAVY, lw=1.15, zorder=3))
        ax.text(x, y, t, ha="center", va="center", fontsize=7.3, zorder=4)

    learner_cases = [
        (36, 76.5, "Register / Login", "#D7EAF7"),
        (36, 64.8, "Upload lecture PDF", "#D7EAF7"),
        (36, 53.1, "Request AI summary", "#D7EAF7"),
        (36, 41.4, "Chat with the PDF", "#D7EAF7"),
        (36, 29.7, "Attempt MCQ quiz", "#D7EAF7"),
        (36, 18.0, "Create study calendar", "#D7EAF7"),
        (64, 76.5, "Generate flashcards", "#FBE6D4"),
        (64, 64.8, "Rank exam topics", "#FBE6D4"),
        (64, 53.1, "Build last-night plan", "#FBE6D4"),
        (64, 41.4, "View quiz analytics", "#FBE6D4"),
        (64, 29.7, "Switch en / ta / tg", "#FBE6D4"),
        (64, 18.0, "Toggle dark mode", "#FBE6D4"),
    ]
    for x, y, t, fc in learner_cases:
        oval(x, y, t, fc)
        ax.plot([11.4, x - 10.8], [58.0, y], color="#2C6EAA", lw=0.85)

    # Gemini participates in generative use cases
    for y in (53.1, 41.4, 64.8, 76.5, 53.1):
        pass
    for x, y in ((36, 53.1), (36, 41.4), (64, 76.5), (64, 64.8), (64, 53.1)):
        ax.plot([x + 10.8, 88.4], [y, 74.0], color=ORANGE, lw=0.85)

    # MongoDB participates in persistence use cases
    for x, y in ((36, 76.5), (36, 64.8), (36, 29.7), (36, 18.0), (64, 41.4)):
        ax.plot([x + 10.8, 88.4], [y, 28.2], color=GREEN, lw=0.8)

    ax.text(91.8, 56.4, "(external)", ha="center", fontsize=6.5, color=MUTED)
    ax.text(91.8, 10.4, "(external)", ha="center", fontsize=6.5, color=MUTED)
    save(fig, "fig_3_3_2_usecase.png")


def sequence():
    fig, ax = _fig(13.6, 8.4)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.text(50, 96.5, "Figure 3.3.3  Sequence Diagram — PDF Upload and AI Summary",
            ha="center", fontsize=12, color=NAVY, fontweight="bold")

    actors = [
        (10, "Learner\n(Browser)"),
        (30, "React\nClient"),
        (50, "Express\nAPI"),
        (70, "pdf-parse +\nMongoDB"),
        (90, "Gemini\nService"),
    ]
    for x, name in actors:
        rbox(ax, x - 7.5, 86, 15, 8, name, fc="#E8F1F8", ec=NAVY, fs=7.3, bold=True)
        ax.plot([x, x], [86, 8], color="#9AA7B5", lw=1.05, ls="--")

    def msg(y, x1, x2, text, dashed=False):
        style = "->" if x2 > x1 else "<-"
        ax.annotate(
            "", xy=(x2, y), xytext=(x1, y),
            arrowprops=dict(
                arrowstyle="-|>", color=NAVY, lw=1.15,
                linestyle=(0, (4, 2)) if dashed else "solid",
            ),
        )
        mx = (x1 + x2) / 2
        ax.text(mx, y + 1.55, text, ha="center", va="bottom", fontsize=6.8, color=INK)

    # flow
    msg(80, 10, 30, "select PDF + click upload")
    msg(73.5, 30, 50, "POST /api/documents/upload  (JWT)")
    msg(67, 50, 70, "extractText(buffer)")
    msg(60.5, 70, 50, "text + page count", dashed=True)
    msg(54, 50, 70, "Document.create({ user, text })")
    msg(47.5, 70, 50, "document id", dashed=True)
    msg(41, 50, 30, "201 { id, title, pages }", dashed=True)
    msg(34.5, 30, 50, "GET /api/ai/:id/summary?lang=en")
    msg(28, 50, 90, "summarize(text, lang)")
    msg(21.5, 90, 50, "Markdown overview + key points", dashed=True)
    msg(15, 50, 70, "cache summary on Document")
    msg(9.5, 50, 30, "JSON { summary, cached:false }", dashed=True)

    save(fig, "fig_3_3_3_sequence.png")


def er_diagram():
    """Optional supporting figure used in Chapter 3 design notes."""
    fig, ax = _fig(12.8, 7.6)
    ax.text(50, 96, "Figure 3.3.4  Entity Relationship Overview",
            ha="center", fontsize=12, color=NAVY, fontweight="bold")

    def entity(x, y, w, h, title, fields):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2", fc="#F4F7FB", ec=NAVY, lw=1.3))
        ax.add_patch(Rectangle((x, y + h - 7.2), w, 7.2, fc=NAVY, ec=NAVY))
        ax.text(x + w / 2, y + h - 3.6, title, ha="center", va="center", color="white", fontsize=8.4, fontweight="bold")
        ax.text(x + 1.4, y + h - 10.2, fields, ha="left", va="top", fontsize=6.9, family="DejaVu Sans", color=INK)

    entity(6, 52, 26, 36, "User", "user_id  PK\nname\nemail  unique\npassword (bcrypt)\ncreatedAt")
    entity(38, 52, 26, 36, "Document", "doc_id  PK\nuser_id  FK\ntitle, pages, text\nsummary + summaryLang\nexamImportance{}\nlastNight{}")
    entity(70, 58, 24, 30, "QuizAttempt", "attempt_id  PK\nuser_id  FK\ndoc_id  FK\nscore, details[]\nanalysis{}")
    entity(38, 8, 26, 34, "StudyPlan", "plan_id  PK\nuser_id  FK\ndoc_id  FK\nexamDate, dailyHours\nconfidence, dailyPlan[]\nprogress[], completion%")

    ax.annotate("", xy=(38, 74), xytext=(32, 74), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.3))
    ax.text(35, 76.4, "1 : N", fontsize=7, color=MUTED, ha="center")
    ax.annotate("", xy=(70, 74), xytext=(64, 74), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.3))
    ax.text(67, 76.4, "1 : N", fontsize=7, color=MUTED, ha="center")
    ax.annotate("", xy=(51, 42), xytext=(51, 52), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.3))
    ax.text(53.4, 46.6, "1 : N", fontsize=7, color=MUTED)
    ax.annotate("", xy=(38, 22), xytext=(24, 58), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.05))
    ax.text(24.5, 38, "owns", fontsize=7, color=MUTED)

    ax.text(50, 3.4, "Each learner owns documents, quiz attempts and study calendars. AI outputs are cached on Document per language.",
            ha="center", fontsize=7.2, color=MUTED)
    save(fig, "fig_3_3_4_er.png")


if __name__ == "__main__":
    architecture()
    usecase()
    sequence()
    er_diagram()
    print("done")
