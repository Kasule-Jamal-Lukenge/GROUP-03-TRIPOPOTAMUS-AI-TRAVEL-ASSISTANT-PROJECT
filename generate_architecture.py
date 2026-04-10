"""Generate a Tripopotamus architecture diagram and save it as architecture.png"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(14, 20))
ax.set_xlim(0, 14)
ax.set_ylim(0, 20)
ax.axis("off")
fig.patch.set_facecolor("#F0F4F8")

# ── Colour palette ────────────────────────────────────────────────────────────
C = {
    "bg":       "#F0F4F8",
    "header":   "#0D1B2A",
    "ui":       "#2563EB",
    "agent":    "#FF6B35",
    "service":  "#059669",
    "output":   "#7C3AED",
    "parallel": "#FFF7ED",
    "parallel_border": "#FDBA74",
    "arrow":    "#64748B",
    "white":    "#FFFFFF",
    "text_dark":"#0F172A",
    "text_light":"#FFFFFF",
    "text_muted":"#64748B",
}


def box(ax, x, y, w, h, label, sublabel="", bg="#FFFFFF", fg="#0F172A",
        radius=0.35, fontsize=11, subfontsize=8.5, bold=True):
    patch = FancyBboxPatch(
        (x - w/2, y - h/2), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=bg, edgecolor="#CBD5E1", linewidth=1.5,
        zorder=3,
    )
    ax.add_patch(patch)
    weight = "bold" if bold else "normal"
    ty = y + (0.15 if sublabel else 0)
    ax.text(x, ty, label, ha="center", va="center",
            fontsize=fontsize, fontweight=weight, color=fg, zorder=4)
    if sublabel:
        ax.text(x, y - 0.28, sublabel, ha="center", va="center",
                fontsize=subfontsize, color=fg, alpha=0.7, zorder=4)


def arrow(ax, x1, y1, x2, y2, color="#64748B"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>",
            color=color,
            lw=1.8,
            mutation_scale=16,
        ),
        zorder=2,
    )


def section_label(ax, x, y, text, color="#94A3B8"):
    ax.text(x, y, text, ha="left", va="center",
            fontsize=8, color=color, fontweight="bold",
            fontfamily="monospace", zorder=4)


# ══════════════════════════════════════════════════════════════════════════════
# TITLE BANNER
# ══════════════════════════════════════════════════════════════════════════════
banner = FancyBboxPatch((0.4, 18.8), 13.2, 1.0,
                         boxstyle="round,pad=0,rounding_size=0.4",
                         facecolor=C["header"], edgecolor="none", zorder=3)
ax.add_patch(banner)
ax.text(7, 19.42, "🦛  TRIPOPOTAMUS", ha="center", va="center",
        fontsize=20, fontweight="bold", color="#FF8C42", zorder=4)
ax.text(7, 19.08, "End-to-End AI Travel Planner  —  Architecture Overview",
        ha="center", va="center", fontsize=9.5, color="#94A3B8", zorder=4)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 1 — USER INPUT (Gradio UI)
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 18.28, "STEP 1")
box(ax, 7, 17.9, 9.5, 0.85,
    "User Input  (Gradio UI)",
    "Destination · Origin · Dates · Travellers · Budget · Preferences",
    bg=C["ui"], fg=C["text_light"], fontsize=12)

arrow(ax, 7, 17.47, 7, 17.05)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 2 — PARALLEL AGENTS
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 16.72, "STEP 2")

parallel_bg = FancyBboxPatch((0.5, 14.55), 13.0, 2.05,
                              boxstyle="round,pad=0,rounding_size=0.45",
                              facecolor=C["parallel"],
                              edgecolor=C["parallel_border"],
                              linewidth=1.8, linestyle="--", zorder=2)
ax.add_patch(parallel_bg)
ax.text(7, 16.42, "Parallel Execution  (asyncio.gather)",
        ha="center", va="center", fontsize=9, color="#C2410C",
        fontweight="bold", fontstyle="italic", zorder=4)

agents = [
    ("✈️", "Flight\nAgent",     2.3),
    ("🏨", "Hotel\nAgent",      5.1),
    ("🎯", "Activities\nAgent", 7.9),
    ("🚗", "Transport\nAgent",  10.7),
]
for emoji, label, cx in agents:
    box(ax, cx, 15.55, 2.35, 1.5,
        f"{emoji}  {label}", "",
        bg=C["agent"], fg=C["text_light"], fontsize=10.5, radius=0.3)

# Fan-in arrow from user box to parallel block
for cx in [2.3, 5.1, 7.9, 10.7]:
    arrow(ax, 7, 17.03, cx, 16.31, color=C["arrow"])

# Fan-out from parallel block
for cx in [2.3, 5.1, 7.9, 10.7]:
    arrow(ax, cx, 14.79, 7, 14.22, color=C["arrow"])

# ══════════════════════════════════════════════════════════════════════════════
# STEP 3 — PACKAGE BUILDER
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 13.92, "STEP 3")
box(ax, 7, 13.6, 9.5, 0.85,
    "Package Builder",
    "Assembles cheap / mid-range / luxury packages · applies budget constraint",
    bg=C["service"], fg=C["text_light"], fontsize=12)

arrow(ax, 7, 13.17, 7, 12.72)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 4 — USER SELECTION (Gradio UI)
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 12.42, "STEP 4")
box(ax, 7, 12.1, 9.5, 0.85,
    "Package Selection  (Gradio UI)",
    "Displays within-budget & over-budget packages · user picks tier",
    bg=C["ui"], fg=C["text_light"], fontsize=12)

arrow(ax, 7, 11.67, 7, 11.22)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 5 — ITINERARY AGENT
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 10.92, "STEP 5")
box(ax, 7, 10.6, 9.5, 0.85,
    "🗓️  Itinerary Agent",
    "Builds day-by-day plan from selected hotel, activities, flight & transport",
    bg=C["agent"], fg=C["text_light"], fontsize=12)

arrow(ax, 7, 10.17, 7, 9.72)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 6 — TRAVEL DASHBOARD (Gradio UI)
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 9.42, "STEP 6")
box(ax, 7, 9.1, 9.5, 0.85,
    "Travel Dashboard  (Gradio UI)",
    "Renders flight · hotel · activities · transport · day-by-day itinerary",
    bg=C["ui"], fg=C["text_light"], fontsize=12)

arrow(ax, 7, 8.67, 7, 8.22)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 7 — EMAIL AGENT
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 7.92, "STEP 7")
box(ax, 7, 7.6, 9.5, 0.85,
    "📧  Email Agent",
    "Composes a personalised confirmation email from the full itinerary",
    bg=C["agent"], fg=C["text_light"], fontsize=12)

arrow(ax, 7, 7.17, 7, 6.72)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 8 — EMAIL PREVIEW (Gradio UI)
# ══════════════════════════════════════════════════════════════════════════════
section_label(ax, 0.55, 6.42, "STEP 8")
box(ax, 7, 6.1, 9.5, 0.85,
    "Email Preview  (Gradio UI)",
    "Displays formatted subject + body · ready to send",
    bg=C["ui"], fg=C["text_light"], fontsize=12)

# ══════════════════════════════════════════════════════════════════════════════
# LEGEND
# ══════════════════════════════════════════════════════════════════════════════
legend_y = 4.9
ax.text(0.7, legend_y + 0.55, "LEGEND", fontsize=8.5, fontweight="bold",
        color=C["text_muted"], fontfamily="monospace")

legend_items = [
    (C["ui"],      "Gradio UI Layer"),
    (C["agent"],   "AI Agent"),
    (C["service"], "Python Service"),
]
for i, (color, label) in enumerate(legend_items):
    lx = 0.7 + i * 4.2
    patch = FancyBboxPatch((lx, legend_y - 0.15), 0.5, 0.38,
                            boxstyle="round,pad=0,rounding_size=0.1",
                            facecolor=color, edgecolor="none", zorder=3)
    ax.add_patch(patch)
    ax.text(lx + 0.65, legend_y + 0.04, label, fontsize=9,
            va="center", color=C["text_dark"])

# ── Models strip ─────────────────────────────────────────────────────────────
ax.text(0.7, 3.9, "DATA MODELS", fontsize=8.5, fontweight="bold",
        color=C["text_muted"], fontfamily="monospace")

models = [
    "FlightRecommendation",
    "HotelRecommendation",
    "ActivityRecommendation",
    "TransportRecommendation",
    "TravelPackage",
    "ItineraryRecommendation",
    "EmailContent",
]
cols = 4
for i, m in enumerate(models):
    col = i % cols
    row = i // cols
    mx = 1.6 + col * 3.2
    my = 3.3 - row * 0.72
    box(ax, mx, my, 2.85, 0.52, m, "",
        bg="#EFF6FF", fg="#1E40AF", fontsize=8, radius=0.2, bold=False)

plt.tight_layout(pad=0)
plt.savefig("architecture.png", dpi=150, bbox_inches="tight",
            facecolor=fig.get_facecolor())
print("Saved: architecture.png")
