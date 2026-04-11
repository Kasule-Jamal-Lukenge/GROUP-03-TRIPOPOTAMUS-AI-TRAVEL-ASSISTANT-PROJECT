"""
Generate architecture.jpg — hand-drawn sketch style (matches reference).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

# ── Canvas ─────────────────────────────────────────────────────────────────────
FIG_W, FIG_H = 9, 17
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
fig.patch.set_facecolor("#F9F9F9")
ax.set_facecolor("#F9F9F9")
ax.set_xlim(0, FIG_W)
ax.set_ylim(0, FIG_H)
ax.axis("off")

# ── Dot grid ───────────────────────────────────────────────────────────────────
DOT_SPACE = 0.38
xs = [i * DOT_SPACE for i in range(int(FIG_W / DOT_SPACE) + 2)]
ys = [i * DOT_SPACE for i in range(int(FIG_H / DOT_SPACE) + 2)]
for gx in xs:
    for gy in ys:
        ax.plot(gx, gy, ".", color="#CECECE", markersize=1.3, zorder=0)

# ── Helpers ────────────────────────────────────────────────────────────────────
LW = 2.5  # box line width
ALW = 2.2  # arrow line width

def plain_box(cx, cy, w, h):
    r = FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                       boxstyle="square,pad=0",
                       linewidth=LW, edgecolor="#111111",
                       facecolor="#FFFFFF", zorder=3)
    ax.add_patch(r)

def rotated_label(cx, cy, main, sub="", main_color="#E07B00", sub_color="#333333"):
    """Text rotated 90° — reads bottom-to-top, as in the sketch."""
    offset = 0.22 if sub else 0
    ax.text(cx - offset, cy, main,
            ha="center", va="center", rotation=90,
            fontsize=10, fontweight="bold", color=main_color, zorder=5)
    if sub:
        ax.text(cx + 0.28, cy, sub,
                ha="center", va="center", rotation=90,
                fontsize=6.5, color=sub_color, zorder=5, style="italic")

def upright_label(cx, cy, main, sub="",
                  main_color="#111111", sub_color="#444444",
                  main_size=10, sub_size=7):
    offset = 0.22 if sub else 0
    ax.text(cx, cy + offset, main,
            ha="center", va="center",
            fontsize=main_size, fontweight="bold", color=main_color, zorder=5)
    if sub:
        ax.text(cx, cy - 0.28, sub,
                ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=5, style="italic")

def arrow_down(x, y_top, y_bot):
    ax.annotate("", xy=(x, y_bot), xytext=(x, y_top),
                arrowprops=dict(arrowstyle="-|>", color="#111111",
                                lw=ALW, mutation_scale=16), zorder=6)

def hline(x1, x2, y):
    ax.plot([x1, x2], [y, y], color="#111111", lw=ALW, zorder=5)

def vline(x, y1, y2):
    ax.plot([x, x], [y1, y2], color="#111111", lw=ALW, zorder=5)

def arrowhead(x, y_arrive):
    ax.annotate("", xy=(x, y_arrive), xytext=(x, y_arrive + 0.01),
                arrowprops=dict(arrowstyle="-|>", color="#111111",
                                lw=ALW, mutation_scale=14), zorder=6)

# ── Title block (right margin, vertical) ──────────────────────────────────────
TX = 8.45
ax.text(TX, 13.5, "TRIPOPOTAMUS", ha="center", va="center",
        rotation=90, fontsize=18, fontweight="black",
        color="#FF6B35", zorder=6)
ax.text(TX, 10.5, "END TO END FLOW", ha="center", va="center",
        rotation=90, fontsize=11, fontweight="bold",
        color="#06B6D4", zorder=6)
ax.text(TX, 7.8, "TRAVEL PLANNER", ha="center", va="center",
        rotation=90, fontsize=11, fontweight="bold",
        color="#0D1B2A", zorder=6)

# ══════════════════════════════════════════════════════════════════════════════
#  NODES
# ══════════════════════════════════════════════════════════════════════════════

# ── 1. User (UI) ───────────────────────────────────────────────────────────────
UI_CX, UI_CY = 3.8, 15.5
UI_W, UI_H   = 3.6, 1.4
plain_box(UI_CX, UI_CY, UI_W, UI_H)
upright_label(UI_CX, UI_CY,
              "User (UI)", "Enter destination, dates, budget\n# of travellers, location, preferences",
              main_color="#1A7A1A", sub_color="#555555", main_size=11, sub_size=7.5)

# ── 2. Four parallel agents ────────────────────────────────────────────────────
AGENT_Y  = 12.8
AGENT_W  = 1.35
AGENT_H  = 2.2
AGENT_XS = [1.2, 2.7, 4.8, 6.3]
AGENT_LABELS = [
    ("Transport\nAgent", ""),
    ("Activities\nAgent", ""),
    ("Hotel\nAgent", ""),
    ("Flight\nAgent", ""),
]
for ax_, (lbl, sub) in zip(AGENT_XS, AGENT_LABELS):
    plain_box(ax_, AGENT_Y, AGENT_W, AGENT_H)
    rotated_label(ax_, AGENT_Y, lbl, sub)

# ── 3. Constraint Agent ────────────────────────────────────────────────────────
CONS_CX, CONS_CY = 3.8, 10.4
CONS_W,  CONS_H  = 3.6, 1.5
plain_box(CONS_CX, CONS_CY, CONS_W, CONS_H)
upright_label(CONS_CX, CONS_CY,
              "Constraint Agent",
              "Budget filter · LLM-as-Judge · Scores & labels packages",
              main_color="#7C3AED", sub_color="#555555", main_size=11, sub_size=7)

# ── 4. Itinerary Generator ─────────────────────────────────────────────────────
ITIN_CX, ITIN_CY = 3.8, 8.3
ITIN_W,  ITIN_H  = 3.6, 1.5
plain_box(ITIN_CX, ITIN_CY, ITIN_W, ITIN_H)
upright_label(ITIN_CX, ITIN_CY,
              "Itinerary Generator",
              "Day-by-day plan · Tips · Summary",
              main_color="#E07B00", sub_color="#555555", main_size=11, sub_size=7.5)

# ── 5. User Selection ──────────────────────────────────────────────────────────
SEL_CX, SEL_CY = 3.8, 6.2
SEL_W,  SEL_H  = 3.6, 1.5
plain_box(SEL_CX, SEL_CY, SEL_W, SEL_H)
upright_label(SEL_CX, SEL_CY,
              "User Selection",
              "Chat interface — choose package",
              main_color="#E07B00", sub_color="#555555", main_size=11, sub_size=7.5)

# ── 6. Outputs ─────────────────────────────────────────────────────────────────
OUT_Y  = 4.0
OUT_W  = 2.8
OUT_H  = 1.5
EMAIL_CX    = 2.0
DASH_CX     = 5.6

plain_box(EMAIL_CX, OUT_Y, OUT_W, OUT_H)
upright_label(EMAIL_CX, OUT_Y,
              "Email Agent", "Preview + SendGrid delivery",
              main_color="#E07B00", sub_color="#555555", main_size=10, sub_size=7)

plain_box(DASH_CX, OUT_Y, OUT_W, OUT_H)
upright_label(DASH_CX, OUT_Y,
              "Travel Dashboard",
              "(UI output)",
              main_color="#1A7A1A", sub_color="#555555", main_size=10, sub_size=7)

# ══════════════════════════════════════════════════════════════════════════════
#  ARROWS
# ══════════════════════════════════════════════════════════════════════════════

# User UI → fan to 4 agents
UI_BOT  = UI_CY  - UI_H / 2
FAN_Y   = (UI_BOT + AGENT_Y + AGENT_H / 2) / 2
vline(UI_CX, UI_BOT, FAN_Y)
hline(AGENT_XS[0], AGENT_XS[-1], FAN_Y)
for ax_ in AGENT_XS:
    vline(ax_, FAN_Y, AGENT_Y + AGENT_H / 2)
    arrowhead(ax_, AGENT_Y + AGENT_H / 2)

# 4 agents → fan into Constraint Agent
AGENT_BOT = AGENT_Y - AGENT_H / 2
FAN2_Y    = (AGENT_BOT + CONS_CY + CONS_H / 2) / 2
hline(AGENT_XS[0], AGENT_XS[-1], FAN2_Y)
for ax_ in AGENT_XS:
    vline(ax_, AGENT_BOT, FAN2_Y)
vline(CONS_CX, FAN2_Y, CONS_CY + CONS_H / 2)
arrowhead(CONS_CX, CONS_CY + CONS_H / 2)

# Constraint → Itinerary
arrow_down(CONS_CX, CONS_CY - CONS_H / 2, ITIN_CY + ITIN_H / 2)

# Itinerary → User Selection
arrow_down(ITIN_CX, ITIN_CY - ITIN_H / 2, SEL_CY + SEL_H / 2)

# User Selection → two outputs
SEL_BOT  = SEL_CY - SEL_H / 2
SPLIT_Y  = (SEL_BOT + OUT_Y + OUT_H / 2) / 2
vline(SEL_CX, SEL_BOT, SPLIT_Y)
hline(EMAIL_CX, DASH_CX, SPLIT_Y)
vline(EMAIL_CX, SPLIT_Y, OUT_Y + OUT_H / 2)
vline(DASH_CX,  SPLIT_Y, OUT_Y + OUT_H / 2)
arrowhead(EMAIL_CX, OUT_Y + OUT_H / 2)
arrowhead(DASH_CX,  OUT_Y + OUT_H / 2)

# ══════════════════════════════════════════════════════════════════════════════
#  SAVE
# ══════════════════════════════════════════════════════════════════════════════
plt.tight_layout(pad=0.3)
plt.savefig("architecture.jpg", dpi=180, bbox_inches="tight",
            facecolor="#F9F9F9", edgecolor="none")
print("Saved architecture.jpg")
