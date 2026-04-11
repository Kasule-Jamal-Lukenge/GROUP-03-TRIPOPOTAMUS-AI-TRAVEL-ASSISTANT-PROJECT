"""
Generate project_overview.jpg — App Overview + Project Structure as a styled image.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

FIG_W, FIG_H = 14, 20
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
fig.patch.set_facecolor("#0F172A")
ax.set_facecolor("#0F172A")
ax.set_xlim(0, FIG_W)
ax.set_ylim(0, FIG_H)
ax.axis("off")

C_BG      = "#0F172A"
C_PANEL   = "#1E293B"
C_BORDER  = "#334155"
C_ORANGE  = "#FF6B35"
C_BLUE    = "#3B82F6"
C_GREEN   = "#10B981"
C_PURPLE  = "#8B5CF6"
C_TEAL    = "#06B6D4"
C_YELLOW  = "#F59E0B"
C_TEXT    = "#F1F5F9"
C_MUTED   = "#94A3B8"
C_DIM     = "#64748B"


def panel(x, y, w, h, color=C_PANEL, border=C_BORDER, alpha=1.0):
    r = FancyBboxPatch((x, y), w, h,
                       boxstyle="round,pad=0",
                       linewidth=1.5, edgecolor=border,
                       facecolor=color, alpha=alpha, zorder=2)
    ax.add_patch(r)


def section_bar(x, y, w, color, label, fontsize=9):
    panel(x, y, w, 0.42, color=color, border=color)
    ax.text(x + 0.25, y + 0.21, label,
            va="center", fontsize=fontsize, fontweight="bold",
            color="#FFFFFF", zorder=4)


def body_text(x, y, lines, fontsize=8.5, color=C_TEXT, line_h=0.38):
    for i, line in enumerate(lines):
        ax.text(x, y - i * line_h, line,
                va="center", fontsize=fontsize, color=color,
                fontfamily="monospace" if line.startswith("│") or line.startswith("├") or line.startswith("└") or line.startswith("app") else "sans-serif",
                zorder=4)


# ══════════════════════════════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════════════════════════════
panel(0.3, 18.9, 13.4, 0.9, color="#1B3A5C", border=C_ORANGE)
ax.text(7.0, 19.35, "TRIPOPOTAMUS  —  System Documentation",
        ha="center", va="center", fontsize=15, fontweight="black",
        color=C_ORANGE, zorder=4)
ax.text(7.0, 18.95, "Application Overview  ·  Architecture  ·  Project Structure",
        ha="center", va="center", fontsize=8.5, color=C_MUTED, zorder=4)

# ══════════════════════════════════════════════════════════════════════════════
#  COLUMN 1 — APPLICATION OVERVIEW  (left)
# ══════════════════════════════════════════════════════════════════════════════
COL1_X = 0.3
COL1_W = 6.5
COL1_TOP = 18.55

panel(COL1_X, 2.0, COL1_W, COL1_TOP - 2.0, border=C_BORDER)

section_bar(COL1_X, COL1_TOP - 0.52, COL1_W, C_BLUE, "  APPLICATION OVERVIEW", 9)

overview_lines = [
    "Tripopotamus is an AI-powered, end-to-end travel",
    "planning application built on the OpenAI Agents SDK",
    "and Gradio 6.",
    "",
    "A user enters their destination, origin, travel dates,",
    "budget, traveller count, and preferences. The system",
    "runs four specialised AI agents in parallel:",
    "  Hotel · Flight · Activities · Transport",
    "each generating tiered recommendations.",
    "",
    "A Constraint Agent then acts as an LLM-as-judge,",
    "scoring each package 0–100 against the user's",
    "preferences and assembling up to 4 labelled packages:",
    "  Cheapest · Medium · Luxury · Recommended",
    "All packages are strictly within the user's budget.",
    "",
    "The user selects a package through a conversational",
    "chat interface, after which an Itinerary Agent",
    "generates a detailed day-by-day travel plan.",
    "",
    "The result is presented as an interactive dashboard,",
    "downloadable as a PDF, and optionally emailed via",
    "SendGrid. All trips and conversation history are",
    "persisted in a local SQLite database so sessions",
    "survive across restarts.",
]
body_text(COL1_X + 0.3, COL1_TOP - 1.0, overview_lines, fontsize=8.5, line_h=0.365)

# ── Tech stack pills ──────────────────────────────────────────────────────────
section_bar(COL1_X, 3.65, COL1_W, C_DIM, "  TECH STACK", 9)

stack = [
    (C_PURPLE, "OpenAI Agents SDK"),
    (C_BLUE,   "Gradio 6"),
    (C_GREEN,  "SQLite / SQLiteSession"),
    (C_ORANGE, "fpdf2  (PDF)"),
    (C_TEAL,   "SendGrid  (Email)"),
    (C_YELLOW, "asyncio.gather  (Parallel)"),
]
pill_x, pill_y = COL1_X + 0.25, 3.3
for i, (c, label) in enumerate(stack):
    px = pill_x + (i % 2) * 3.1
    py = pill_y - (i // 2) * 0.46
    r = FancyBboxPatch((px, py - 0.16), 2.85, 0.32,
                       boxstyle="round,pad=0.04",
                       linewidth=1, edgecolor=c,
                       facecolor=c, alpha=0.18, zorder=3)
    ax.add_patch(r)
    ax.text(px + 0.15, py, label, va="center",
            fontsize=8, fontweight="bold", color=c, zorder=4)

# ── Guardrail layers ──────────────────────────────────────────────────────────
section_bar(COL1_X, 2.55, COL1_W, C_TEAL, "  INPUT GUARDRAILS  (3 layers)", 9)
guard_lines = [
    "  Layer 1 — Email format validation (regex)",
    "  Layer 2 — Field checks: past dates · same city",
    "             budget floor · max 90 days · max 20 pax",
    "  Layer 3 — LLM guardrail: real places? prompt injection?",
]
body_text(COL1_X + 0.2, 2.38, guard_lines, fontsize=8, color=C_TEXT, line_h=0.34)

# ══════════════════════════════════════════════════════════════════════════════
#  COLUMN 2 — PROJECT STRUCTURE  (right)
# ══════════════════════════════════════════════════════════════════════════════
COL2_X = 7.1
COL2_W = 6.6

panel(COL2_X, 2.0, COL2_W, COL1_TOP - 2.0, border=C_BORDER)

section_bar(COL2_X, COL1_TOP - 0.52, COL2_W, C_GREEN, "  PROJECT STRUCTURE", 9)

tree_lines = [
    "TRIPOPOTAMUS - PRO/",
    "│",
    "├── app.py                    # Gradio UI + all event wiring",
    "├── main.py                   # CLI entry point",
    "├── .env                      # API keys",
    "├── tripopotamus.db           # SQLite database (auto-created)",
    "├── architecture.jpg          # System flowchart",
    "├── generate_architecture.py  # Diagram generator",
    "│",
    "├── pipeline/",
    "│   │",
    "│   ├── agent_handlers/",
    "│   │   ├── __init__.py           # Re-exports all agents",
    "│   │   ├── hotel_agent.py        # Hotel recs (3 tiers)",
    "│   │   ├── activities_agent.py   # Activity recommendations",
    "│   │   ├── flight_agent.py       # Round-trip flight options",
    "│   │   ├── transport_agent.py    # Local transport options",
    "│   │   ├── constraint_agent.py   # LLM-as-judge + budget filter",
    "│   │   ├── itinerary_agent.py    # Day-by-day plan generation",
    "│   │   ├── email_agent.py        # Preview (LLM) + SendGrid",
    "│   │   └── guardrail_agent.py    # Input validation agent",
    "│   │",
    "│   ├── models/",
    "│   │   └── models.py             # Dataclasses for all types",
    "│   │                             # TravelPackage · Hotel",
    "│   │                             # Flight · Activity · Transport",
    "│   │                             # Itinerary · EmailContent",
    "│   │",
    "│   └── memory/",
    "│       ├── __init__.py",
    "│       ├── session.py            # SQLiteSession per user",
    "│       └── trip_store.py         # save/get trips + HTML render",
    "│",
    "└── pipeline/tools/               # Reserved for future tools",
]

# colour-code the tree
color_map = {
    "app.py": C_ORANGE, "main.py": C_ORANGE,
    ".env": C_YELLOW, "tripopotamus.db": C_GREEN,
    "architecture": C_TEAL,
    "hotel_agent": C_BLUE, "activities_agent": C_BLUE,
    "flight_agent": C_BLUE, "transport_agent": C_BLUE,
    "constraint_agent": C_PURPLE, "itinerary_agent": C_GREEN,
    "email_agent": C_TEAL, "guardrail_agent": C_TEAL,
    "models.py": C_YELLOW,
    "session.py": C_GREEN, "trip_store.py": C_GREEN,
}

y_cursor = COL1_TOP - 1.0
for line in tree_lines:
    c = C_TEXT
    for key, col in color_map.items():
        if key in line:
            c = col
            break
    ax.text(COL2_X + 0.25, y_cursor, line,
            va="center", fontsize=7.8,
            fontfamily="monospace", color=c, zorder=4)
    y_cursor -= 0.345

# ── Agent pipeline flow ───────────────────────────────────────────────────────
section_bar(COL2_X, 3.22, COL2_W, C_PURPLE, "  AGENT PIPELINE FLOW", 9)

flow_steps = [
    (C_BLUE,   "①", "User submits trip form on Dashboard"),
    (C_TEAL,   "②", "3-layer input guardrails validate the request"),
    (C_PURPLE, "③", "4 agents run in parallel (asyncio.gather)"),
    (C_ORANGE, "④", "Constraint Agent scores & labels packages"),
    (C_GREEN,  "⑤", "User picks package via chat interface"),
    (C_GREEN,  "⑥", "Itinerary Agent generates day-by-day plan"),
    (C_TEAL,   "⑦", "PDF generated · Trip saved to SQLite"),
    (C_YELLOW, "⑧", "Email preview generated + sent via SendGrid"),
]
fy = 3.08
for circle_c, num, desc in flow_steps:
    r = FancyBboxPatch((COL2_X + 0.25, fy - 0.14), 0.28, 0.28,
                       boxstyle="round,pad=0.04",
                       linewidth=1, edgecolor=circle_c,
                       facecolor=circle_c, alpha=0.9, zorder=3)
    ax.add_patch(r)
    ax.text(COL2_X + 0.39, fy, num, ha="center", va="center",
            fontsize=7.5, fontweight="bold", color="#FFFFFF", zorder=4)
    ax.text(COL2_X + 0.65, fy, desc, va="center",
            fontsize=8, color=C_TEXT, zorder=4)
    fy -= 0.345

# ══════════════════════════════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════════════════════════════
panel(0.3, 1.55, 13.4, 0.35, color="#1E293B", border=C_BORDER)
ax.text(7.0, 1.725, "Tripopotamus  ·  AI-Powered Travel Planning  ·  OpenAI Agents SDK  ·  Gradio 6  ·  Python 3.14",
        ha="center", va="center", fontsize=7.5, color=C_DIM, zorder=4)

import matplotlib.pyplot as plt
plt.tight_layout(pad=0)
plt.savefig("project_overview.jpg", dpi=180, bbox_inches="tight",
            facecolor=C_BG, edgecolor="none")
print("Saved project_overview.jpg")
