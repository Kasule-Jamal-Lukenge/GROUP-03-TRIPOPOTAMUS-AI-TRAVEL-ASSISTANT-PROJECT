"""
Generate sys-design.jpg — Full Tripopotamus system design diagram.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.patheffects as pe

FIG_W, FIG_H = 20, 26
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
BG = "#F7F8FA"
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, FIG_W)
ax.set_ylim(0, FIG_H)
ax.axis("off")

# ── Dot grid ───────────────────────────────────────────────────────────────────
for gx in [i * 0.45 for i in range(int(FIG_W / 0.45) + 2)]:
    for gy in [i * 0.45 for i in range(int(FIG_H / 0.45) + 2)]:
        ax.plot(gx, gy, ".", color="#D4D8DF", markersize=1.4, zorder=0)

# ── Palette ────────────────────────────────────────────────────────────────────
BLACK   = "#111827"
ORANGE  = "#EA580C"
BLUE    = "#1D4ED8"
GREEN   = "#065F46"
PURPLE  = "#6D28D9"
TEAL    = "#0E7490"
AMBER   = "#B45309"
GREY    = "#4B5563"
LBLUE   = "#EFF6FF"
LGREEN  = "#ECFDF5"
LPURPLE = "#F5F3FF"
LTEAL   = "#ECFEFF"
LORANGE = "#FFF7ED"
LAMBER  = "#FFFBEB"
LGREY   = "#F9FAFB"
WHITE   = "#FFFFFF"

LW_THICK = 2.8
LW_MED   = 2.0
LW_THIN  = 1.4

# ── Helpers ────────────────────────────────────────────────────────────────────
def box(cx, cy, w, h, face=WHITE, edge=BLACK, lw=LW_THICK, radius=0.0, zorder=3):
    style = f"round,pad=0" if radius == 0 else f"round,pad={radius}"
    r = FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                       boxstyle=style, linewidth=lw,
                       edgecolor=edge, facecolor=face, zorder=zorder)
    ax.add_patch(r)

def label(cx, cy, text, color=BLACK, size=10, weight="bold", style="normal", zorder=5):
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=size, fontweight=weight, fontstyle=style,
            color=color, zorder=zorder)

def sublabel(cx, cy, text, color=GREY, size=7.5, zorder=5):
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=size, color=color, zorder=zorder, style="italic")

def arrow(x1, y1, x2, y2, color=BLACK, lw=LW_MED):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color,
                                lw=lw, mutation_scale=16), zorder=6)

def hline(x1, x2, y, color=BLACK, lw=LW_MED):
    ax.plot([x1, x2], [y, y], color=color, lw=lw, zorder=5)

def vline(x, y1, y2, color=BLACK, lw=LW_MED):
    ax.plot([x, x], [y1, y2], color=color, lw=lw, zorder=5)

def arrowhead(x, y, color=BLACK, lw=LW_MED):
    ax.annotate("", xy=(x, y), xytext=(x, y + 0.02),
                arrowprops=dict(arrowstyle="-|>", color=color,
                                lw=lw, mutation_scale=14), zorder=6)

def tag(cx, cy, text, face, edge, tcolor=WHITE, size=7, zorder=4):
    tw = len(text) * 0.075 + 0.3
    r = FancyBboxPatch((cx - tw/2, cy - 0.14), tw, 0.28,
                       boxstyle="round,pad=0.04",
                       linewidth=1.2, edgecolor=edge,
                       facecolor=face, zorder=zorder)
    ax.add_patch(r)
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=size, fontweight="bold", color=tcolor, zorder=zorder+1)

def section_divider(y, label_text, color):
    ax.plot([0.4, FIG_W - 0.4], [y, y], color=color, lw=1.2,
            linestyle="--", alpha=0.5, zorder=2)
    ax.text(0.5, y + 0.12, label_text, fontsize=7, fontweight="bold",
            color=color, alpha=0.85, va="bottom", zorder=4)

# ══════════════════════════════════════════════════════════════════════════════
#  TITLE BANNER
# ══════════════════════════════════════════════════════════════════════════════
box(FIG_W/2, 25.2, FIG_W - 0.6, 1.2, face="#0D1B2A", edge="#0D1B2A", lw=0)
ax.text(FIG_W/2, 25.42, "TRIPOPOTAMUS", ha="center", va="center",
        fontsize=26, fontweight="black", color=ORANGE)
ax.text(FIG_W/2, 24.92, "END-TO-END AI TRAVEL PLANNER  —  SYSTEM DESIGN",
        ha="center", va="center", fontsize=10, color="#94A3B8",
        fontweight="bold")

# ══════════════════════════════════════════════════════════════════════════════
#  LAYER LABELS (left margin)
# ══════════════════════════════════════════════════════════════════════════════
LAYER_X = 0.65
layers = [
    (23.2, "UI LAYER",        BLUE),
    (20.7, "GUARDRAILS",      TEAL),
    (17.8, "AGENT LAYER",     PURPLE),
    (14.6, "ASSEMBLY",        AMBER),
    (12.3, "LLM JUDGE",       PURPLE),
    (9.8,  "SELECTION",       ORANGE),
    (7.3,  "GENERATION",      GREEN),
    (4.5,  "OUTPUT",          BLUE),
    (2.1,  "PERSISTENCE",     GREEN),
]
for ly, ltxt, lc in layers:
    ax.text(LAYER_X, ly, ltxt, ha="center", va="center",
            fontsize=7, fontweight="bold", color=lc, rotation=90,
            bbox=dict(facecolor=lc, alpha=0.1, edgecolor=lc,
                      boxstyle="round,pad=0.3", linewidth=1), zorder=4)

# ══════════════════════════════════════════════════════════════════════════════
#  MEMORY / PERSISTENCE COLUMN  (right side)
# ══════════════════════════════════════════════════════════════════════════════
MX = 17.5
section_divider(24.4, "", "#334155")

box(MX, 22.5, 4.2, 3.3, face="#F0FDF4", edge=GREEN, lw=LW_THIN, zorder=2)
ax.text(MX, 24.0, "PERSISTENCE LAYER", ha="center", va="center",
        fontsize=8.5, fontweight="bold", color=GREEN, zorder=4)

mem_items = [
    ("tripopotamus.db",       "SQLite database"),
    ("trips table",           "All user trips"),
    ("user_profiles table",   "Name · destinations · tier"),
    ("SQLiteSession",         "Conversation history per user"),
]
for i, (title, sub) in enumerate(mem_items):
    my = 23.3 - i * 0.62
    box(MX, my, 3.6, 0.48, face=WHITE, edge="#6EE7B7", lw=1.2, zorder=3)
    ax.text(MX - 0.1, my + 0.08, title, ha="center", va="center",
            fontsize=8, fontweight="bold", color=GREEN, zorder=5)
    ax.text(MX - 0.1, my - 0.1, sub, ha="center", va="center",
            fontsize=6.5, color=GREY, zorder=5)

# Config box
box(MX, 20.6, 4.2, 1.2, face=LAMBER, edge=AMBER, lw=LW_THIN, zorder=2)
ax.text(MX, 21.15, "CONFIGURATION", ha="center", va="center",
        fontsize=8.5, fontweight="bold", color=AMBER, zorder=4)
ax.text(MX, 20.72, "OPENAI_API_KEY  ·  SENDGRID_API_KEY",
        ha="center", va="center", fontsize=8, color=GREY, zorder=4)
ax.text(MX, 20.40, ".env  ·  GPT-4o  ·  GPT-4o-mini",
        ha="center", va="center", fontsize=8, color=GREY, zorder=4)

# Models box
box(MX, 19.0, 4.2, 1.3, face=LPURPLE, edge=PURPLE, lw=LW_THIN, zorder=2)
ax.text(MX, 19.58, "DATA MODELS  (pipeline/models)", ha="center", va="center",
        fontsize=8.5, fontweight="bold", color=PURPLE, zorder=4)
for i, m in enumerate(["TravelPackage · HotelRecommendation",
                        "FlightRecommendation · ActivityRecommendation",
                        "TransportRecommendation · ItineraryRecommendation"]):
    ax.text(MX, 19.18 - i * 0.28, m, ha="center", va="center",
            fontsize=7, color=GREY, zorder=4)

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN PIPELINE  (centre column)
# ══════════════════════════════════════════════════════════════════════════════
CX   = 8.5   # centre x
BW   = 9.0   # standard box width
BH   = 1.3   # standard box height
GAP  = 0.55  # gap between boxes

# ── 1. DASHBOARD PAGE ─────────────────────────────────────────────────────────
Y_DASH = 23.2
box(CX, Y_DASH, BW, BH, face=LBLUE, edge=BLUE, lw=LW_THICK)
label(CX, Y_DASH + 0.24, "DASHBOARD  (Landing Page)", color=BLUE, size=11)
sublabel(CX, Y_DASH - 0.1, "User enters Name + Email  ·  Loads trip history from SQLite  ·  \"Plan a New Trip →\" navigates to Planner")
tag(CX - 3.5, Y_DASH + 0.24, "Gradio 6  gr.Group", BLUE, BLUE, size=6.5)

# ── 2. INPUT GUARDRAILS ───────────────────────────────────────────────────────
Y_GUARD = 21.5
arrow(CX, Y_DASH - BH/2, CX, Y_GUARD + BH/2 + 0.05)
box(CX, Y_GUARD, BW, BH, face=LTEAL, edge=TEAL, lw=LW_THICK)
label(CX, Y_GUARD + 0.3, "INPUT GUARDRAILS  (3 Layers)", color=TEAL, size=11)
guard_cols = [
    (CX - 2.8, "Layer 1\nEmail format\n(regex)"),
    (CX,       "Layer 2\nField checks: past dates\nbudget floor · same city"),
    (CX + 2.8, "Layer 3\nLLM Guardrail\nreal places? injection?"),
]
for gx, gtxt in guard_cols:
    ax.text(gx, Y_GUARD - 0.15, gtxt, ha="center", va="center",
            fontsize=7.2, color=TEAL, zorder=5, multialignment="center")

# ── 3. TRIP PLANNER (form) ────────────────────────────────────────────────────
Y_FORM = 19.8
arrow(CX, Y_GUARD - BH/2, CX, Y_FORM + BH/2 + 0.05)
box(CX, Y_FORM, BW, BH, face=LBLUE, edge=BLUE, lw=LW_THICK)
label(CX, Y_FORM + 0.26, "PLANNER PAGE  (Trip Form)", color=BLUE, size=11)
sublabel(CX, Y_FORM - 0.08, "Destination  ·  Origin  ·  Check-in / Check-out  ·  No. of Travellers  ·  Budget (slider)  ·  Preferences")
tag(CX + 3.4, Y_FORM + 0.26, "Step 1", BLUE, BLUE, size=6.5)

# ── 4. PARALLEL AGENTS ────────────────────────────────────────────────────────
Y_AGENTS = 18.0
arrow(CX, Y_FORM - BH/2, CX, Y_AGENTS + BH/2 + 0.4)

AGENT_DATA = [
    (CX - 3.4, "Hotel\nAgent",      LPURPLE, PURPLE, "3 tiers\ncheap/mid/luxury"),
    (CX - 1.1, "Activities\nAgent", LPURPLE, PURPLE, "Category-tagged\nactivities"),
    (CX + 1.1, "Flight\nAgent",     LPURPLE, PURPLE, "Round-trip\nroutes"),
    (CX + 3.4, "Transport\nAgent",  LPURPLE, PURPLE, "Local\ntransport"),
]
AW, AH = 1.9, 1.6
for ax_, albl, af, ae, asub in AGENT_DATA:
    box(ax_, Y_AGENTS, AW, AH, face=af, edge=ae, lw=LW_MED)
    label(ax_, Y_AGENTS + 0.32, albl, color=PURPLE, size=9)
    sublabel(ax_, Y_AGENTS - 0.3, asub, size=7)

# fan-out arrow from planner to agents
FAN1_Y = (Y_FORM - BH/2 + Y_AGENTS + AH/2) / 2
vline(CX, Y_FORM - BH/2, FAN1_Y)
hline(CX - 3.4, CX + 3.4, FAN1_Y)
for ax_ in [CX - 3.4, CX - 1.1, CX + 1.1, CX + 3.4]:
    vline(ax_, FAN1_Y, Y_AGENTS + AH/2)
    arrowhead(ax_, Y_AGENTS + AH/2, color=PURPLE)

# asyncio.gather badge
ax.text(CX, FAN1_Y + 0.15, "asyncio.gather  —  runs in parallel",
        ha="center", va="center", fontsize=7.5, color=PURPLE,
        fontweight="bold",
        bbox=dict(facecolor=LPURPLE, edgecolor=PURPLE,
                  boxstyle="round,pad=0.25", linewidth=1), zorder=6)

# fan-in from agents
FAN2_Y = Y_AGENTS - AH/2 - 0.25
hline(CX - 3.4, CX + 3.4, FAN2_Y)
for ax_ in [CX - 3.4, CX - 1.1, CX + 1.1, CX + 3.4]:
    vline(ax_, Y_AGENTS - AH/2, FAN2_Y)

# ── 5. PACKAGE BUILDER ────────────────────────────────────────────────────────
Y_PKG = 15.7
vline(CX, FAN2_Y, Y_PKG + BH/2 + 0.1)
arrowhead(CX, Y_PKG + BH/2, color=AMBER)
box(CX, Y_PKG, BW, BH, face=LAMBER, edge=AMBER, lw=LW_THICK)
label(CX, Y_PKG + 0.28, "PACKAGE BUILDER  (pipeline/services/package_builder.py)", color=AMBER, size=10)
sublabel(CX, Y_PKG - 0.08, "Assembles 3 tier-based packages (cheap / medium / luxury)  ·  Calculates total_cost per package  ·  Pre-filters over-budget")
tag(CX + 3.5, Y_PKG + 0.28, "Pure Python", AMBER, AMBER, size=6.5)

# ── 6. CONSTRAINT AGENT ───────────────────────────────────────────────────────
Y_CONS = 14.0
arrow(CX, Y_PKG - BH/2, CX, Y_CONS + BH/2 + 0.05)
box(CX, Y_CONS, BW, BH, face=LPURPLE, edge=PURPLE, lw=LW_THICK)
label(CX, Y_CONS + 0.28, "CONSTRAINT AGENT  (LLM-as-Judge)", color=PURPLE, size=11)
sublabel(CX, Y_CONS - 0.08, "Scores packages 0–100 on preference fit  ·  Labels: cheapest / medium / luxury / recommended  ·  Hard rejects over-budget")
tag(CX + 3.5, Y_CONS + 0.28, "GPT-4o", PURPLE, PURPLE, size=6.5)

# ── 7. PACKAGE CARDS ─────────────────────────────────────────────────────────
Y_CARDS = 12.3
arrow(CX, Y_CONS - BH/2, CX, Y_CARDS + BH/2 + 0.05)
box(CX, Y_CARDS, BW, BH, face=LBLUE, edge=BLUE, lw=LW_THICK)
label(CX, Y_CARDS + 0.28, "PACKAGE CARDS  (Step 2 — UI Display)", color=BLUE, size=11)
sublabel(CX, Y_CARDS - 0.08, "4 cards shown with preference score bar  ·  Cheapest  ·  Medium  ·  Luxury  ·  Recommended (Top Pick)")
tag(CX + 3.5, Y_CARDS + 0.28, "Step 2", BLUE, BLUE, size=6.5)

# ── 8. CHAT / USER SELECTION ─────────────────────────────────────────────────
Y_CHAT = 10.55
arrow(CX, Y_CARDS - BH/2, CX, Y_CHAT + BH/2 + 0.05)
box(CX, Y_CHAT, BW, BH, face=LORANGE, edge=ORANGE, lw=LW_THICK)
label(CX, Y_CHAT + 0.28, "CHAT INTERFACE  —  User Selection  (Step 3)", color=ORANGE, size=11)
sublabel(CX, Y_CHAT - 0.08, "User types number 1–4 or package name  ·  \"recommended\" · \"cheapest\" · \"medium\" · \"luxury\"")
tag(CX + 3.5, Y_CHAT + 0.28, "gr.Chatbot", ORANGE, ORANGE, size=6.5)

# ── 9. ITINERARY AGENT ────────────────────────────────────────────────────────
Y_ITIN = 8.8
arrow(CX, Y_CHAT - BH/2, CX, Y_ITIN + BH/2 + 0.05)
box(CX, Y_ITIN, BW, BH, face=LGREEN, edge=GREEN, lw=LW_THICK)
label(CX, Y_ITIN + 0.28, "ITINERARY AGENT  (Step 4)", color=GREEN, size=11)
sublabel(CX, Y_ITIN - 0.08, "Generates day-by-day plan  ·  Travel tips  ·  Trip summary  ·  Uses SQLiteSession (conversation memory)")
tag(CX + 3.5, Y_ITIN + 0.28, "GPT-4o", GREEN, GREEN, size=6.5)

# ── 10. OUTPUT LAYER ─────────────────────────────────────────────────────────
Y_OUT = 6.8
arrow(CX, Y_ITIN - BH/2, CX, Y_OUT + BH/2 + 0.35)

OUT_DATA = [
    (CX - 3.0, "HTML\nDashboard",   LBLUE,   BLUE,   "Interactive\nUI display"),
    (CX - 0.9, "PDF\nDownload",     LGREEN,  GREEN,  "fpdf2\n.pdf file"),
    (CX + 1.2, "Email\nPreview",    LTEAL,   TEAL,   "LLM-generated\npreview"),
    (CX + 3.2, "Send to\nEmail",    LAMBER,  AMBER,  "SendGrid\ndelivery"),
]
OW, OH = 1.75, 1.5
FAN3_Y = Y_OUT + OH/2 + 0.2
vline(CX, Y_ITIN - BH/2, FAN3_Y)
hline(CX - 3.0, CX + 3.2, FAN3_Y)
for ox_, _, _, _, _ in OUT_DATA:
    vline(ox_, FAN3_Y, Y_OUT + OH/2)
    arrowhead(ox_, Y_OUT + OH/2)

for ox_, olbl, of, oe, osub in OUT_DATA:
    box(ox_, Y_OUT, OW, OH, face=of, edge=oe, lw=LW_MED)
    label(ox_, Y_OUT + 0.28, olbl, color=oe, size=9)
    sublabel(ox_, Y_OUT - 0.22, osub, size=7)

# ── 11. PERSISTENCE ROW ──────────────────────────────────────────────────────
Y_DB = 4.7
arrow(CX - 3.0, Y_OUT - OH/2, CX - 3.0, Y_DB + BH/2 + 0.4)
arrow(CX - 0.9, Y_OUT - OH/2, CX - 0.9, Y_DB + BH/2 + 0.4)

STORE_DATA = [
    (CX - 3.2, "Trip Store\n(SQLite)",    LGREEN, GREEN, "save_trip · get_trips\nuser_profiles"),
    (CX,        "Session Memory\n(SQLite)", LGREEN, GREEN, "SQLiteSession\nconversation history"),
    (CX + 3.2,  "User Profile\n(SQLite)",  LGREEN, GREEN, "frequent_destinations\npreferred_tier"),
]
FAN4_Y = Y_DB + BH/2 + 0.3
hline(CX - 3.2, CX + 3.2, FAN4_Y)
for sx_, _, _, _, _ in STORE_DATA:
    vline(sx_, FAN4_Y, Y_DB + BH/2)
    arrowhead(sx_, Y_DB + BH/2, color=GREEN)

for sx_, slbl, sf, se, ssub in STORE_DATA:
    box(sx_, Y_DB, 2.8, BH, face=sf, edge=se, lw=LW_MED)
    label(sx_, Y_DB + 0.28, slbl, color=GREEN, size=9)
    sublabel(sx_, Y_DB - 0.15, ssub, size=7.2)

# ── 12. BACK-ARROW: session → itinerary (memory) ─────────────────────────────
ax.annotate("", xy=(CX + 4.6, Y_ITIN),
            xytext=(CX + 4.6, Y_DB),
            arrowprops=dict(arrowstyle="-|>", color=GREEN,
                            lw=1.4, mutation_scale=12,
                            connectionstyle="arc3,rad=0"), zorder=5)
vline(CX + 3.6, Y_DB, Y_DB + BH/2 + 0.3)
hline(CX + 3.6, CX + 4.6, Y_DB)
hline(CX + 4.5, CX + 4.6, Y_ITIN)
ax.text(CX + 4.9, (Y_ITIN + Y_DB) / 2, "memory\nread / write",
        ha="left", va="center", fontsize=6.5, color=GREEN, style="italic", zorder=6)

# ══════════════════════════════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════════════════════════════
box(FIG_W/2, 0.5, FIG_W - 0.6, 0.65, face="#0D1B2A", edge="#0D1B2A", lw=0)
ax.text(FIG_W/2, 0.5,
        "OpenAI Agents SDK  ·  Gradio 6  ·  GPT-4o  ·  fpdf2  ·  SendGrid  ·  SQLite  ·  Python 3.14",
        ha="center", va="center", fontsize=8, color="#64748B", zorder=4)

# ══════════════════════════════════════════════════════════════════════════════
plt.tight_layout(pad=0)
plt.savefig("sys-design.jpg", dpi=180, bbox_inches="tight",
            facecolor=BG, edgecolor="none")
print("Saved sys-design.jpg")
