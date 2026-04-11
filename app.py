import asyncio
import dataclasses
import tempfile
from datetime import date, timedelta, datetime

import gradio as gr
from dotenv import load_dotenv
from agents import Runner, trace

from pipeline.memory import init_db, get_session, save_trip, get_upcoming_trips, get_trips
from pipeline.memory.trip_store import render_trips_html

from pipeline.models import (
    HotelRecommendation,
    ActivityRecommendation,
    ItineraryRecommendation,
    FlightRecommendation,
    TransportRecommendation,
    TravelPackage,
    EmailContent,
)
from pipeline.agent_handlers import (
    create_hotel_agent,
    create_activities_agent,
    create_itinerary_agent,
    create_flight_agent,
    create_transport_agent,
    create_email_agent,
    create_constraint_agent,
    dispatch_email,
    build_trip_email_html,
    run_travel_guardrail,
)

load_dotenv()
init_db()


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Base ── */
.gradio-container {
    font-family: 'Inter', sans-serif !important;
    background: #EEF2F7 !important;
    max-width: 1140px !important;
    margin: 0 auto !important;
    padding: 1.5rem !important;
}

/* ── Header ── */
.tp-header {
    background: linear-gradient(135deg, #0D1B2A 0%, #1B3A5C 55%, #0F4C81 100%);
    padding: 2.5rem 2rem 2rem;
    border-radius: 20px;
    text-align: center;
    margin-bottom: 1.75rem;
    box-shadow: 0 20px 40px -10px rgba(13,27,42,0.45);
}
.tp-header h1 {
    font-size: 3rem;
    font-weight: 800;
    margin: 0 0 0.3rem;
    background: linear-gradient(90deg, #FF8C42 0%, #FFD166 50%, #FF8C42 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-size: 200% auto;
    letter-spacing: -0.02em;
}
.tp-header p {
    color: #94A3B8;
    font-size: 0.9rem;
    margin: 0;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    font-weight: 500;
}

/* ── Section wrapper ── */
.tp-card {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06), 0 0 0 1px rgba(0,0,0,0.04);
    margin-bottom: 1.5rem;
}
.tp-section-title {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #94A3B8;
    margin-bottom: 1.25rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid #F1F5F9;
}

/* ── Loading ── */
.tp-loading {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 1rem;
    padding: 3rem;
    color: #64748B;
}
.tp-spinner {
    width: 40px; height: 40px;
    border: 3px solid #E2E8F0;
    border-top-color: #FF6B35;
    border-radius: 50%;
    animation: tpspin 0.75s linear infinite;
}
@keyframes tpspin { to { transform: rotate(360deg); } }
.tp-loading-label {
    font-size: 0.9rem;
    font-weight: 500;
    color: #475569;
}
.tp-loading-sub {
    font-size: 0.8rem;
    color: #94A3B8;
    text-align: center;
    max-width: 340px;
    line-height: 1.6;
}

/* ── Agent status pills ── */
.tp-agents {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    justify-content: center;
    margin-top: 0.5rem;
}
.tp-agent-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: #F1F5F9;
    color: #475569;
    border-radius: 9999px;
    padding: 0.3rem 0.85rem;
    font-size: 0.75rem;
    font-weight: 600;
    border: 1px solid #E2E8F0;
}
.tp-agent-pill.active {
    background: #FFF7ED;
    color: #C2410C;
    border-color: #FDBA74;
}

/* ── Package Grid ── */
.pkg-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 1.25rem;
    margin: 0.5rem 0 1.5rem;
}
.pkg-card {
    background: #FFFFFF;
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 4px 14px rgba(0,0,0,0.08);
    border: 2px solid transparent;
    transition: transform 0.2s, box-shadow 0.2s;
}
.pkg-card:hover { transform: translateY(-3px); box-shadow: 0 8px 24px rgba(0,0,0,0.13); }

.pkg-header {
    padding: 1.35rem 1.5rem 1.1rem;
    color: white;
}
.pkg-header.cheap   { background: linear-gradient(135deg, #047857, #10B981); }
.pkg-header.medium  { background: linear-gradient(135deg, #1D4ED8, #3B82F6); }
.pkg-header.luxury  { background: linear-gradient(135deg, #6D28D9, #8B5CF6); }

.pkg-tier-label {
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    opacity: 0.8;
    margin-bottom: 0.2rem;
}
.pkg-price { font-size: 1.7rem; font-weight: 800; margin-bottom: 0.15rem; }
.pkg-price-sub { font-size: 0.75rem; opacity: 0.75; }

.pkg-body { padding: 1.25rem 1.5rem; }
.pkg-row {
    display: flex;
    align-items: flex-start;
    gap: 0.7rem;
    margin-bottom: 0.85rem;
    font-size: 0.85rem;
    color: #374151;
}
.pkg-icon { font-size: 1rem; width: 18px; flex-shrink: 0; margin-top: 1px; }
.pkg-label {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #9CA3AF;
    display: block;
    margin-bottom: 0.15rem;
}
.pkg-value { color: #111827; font-weight: 500; line-height: 1.5; display: block; }
.pkg-activities-list { margin-top: 0.25rem; }
.pkg-act-item {
    font-size: 0.8rem;
    color: #6B7280;
    padding: 0.15rem 0;
    padding-left: 0.5rem;
    border-left: 2px solid #E5E7EB;
    margin-bottom: 0.2rem;
}

.budget-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    padding: 0.3rem 0.8rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 0.75rem;
}
.budget-badge.ok   { background: #D1FAE5; color: #065F46; }
.budget-badge.over { background: #FEE2E2; color: #991B1B; }

.pkg-section-label {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #94A3B8;
    margin: 1.25rem 0 0.5rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.pkg-section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #F1F5F9;
}

/* ── Selection row ── */
.tp-select-row {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
}

/* ── Itinerary Dashboard ── */
.itin-hero {
    background: linear-gradient(135deg, #0D1B2A 0%, #1B3A5C 100%);
    color: white;
    border-radius: 16px;
    padding: 2rem 2.25rem;
    margin-bottom: 1.5rem;
}
.itin-hero-dest {
    font-size: 1.6rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FF8C42, #FFD166);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.25rem;
}
.itin-hero-sub { color: #94A3B8; font-size: 0.85rem; margin-bottom: 1.25rem; }
.itin-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 0.85rem;
}
.itin-stat {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 10px;
    padding: 0.85rem 1rem;
}
.itin-stat-label {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #64748B;
    margin-bottom: 0.25rem;
}
.itin-stat-value { font-size: 1rem; font-weight: 700; color: #F1F5F9; }

.itin-section {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.itin-section-title {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #94A3B8;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.itin-detail-row {
    display: flex;
    gap: 2rem;
    flex-wrap: wrap;
    font-size: 0.875rem;
    color: #374151;
}
.itin-detail-item { display: flex; flex-direction: column; gap: 0.15rem; }
.itin-detail-label { font-size: 0.7rem; font-weight: 600; color: #9CA3AF; text-transform: uppercase; }
.itin-detail-value { font-weight: 500; color: #111827; }

.day-card {
    background: #F8FAFC;
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.65rem;
    border-left: 3px solid #FF6B35;
    font-size: 0.875rem;
    line-height: 1.65;
    color: #374151;
}
.day-number {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #FF6B35;
    margin-bottom: 0.2rem;
}

.summary-box {
    background: linear-gradient(135deg, #FFF7ED, #FFFBEB);
    border: 1px solid #FDE68A;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    font-size: 0.9rem;
    line-height: 1.7;
    color: #78350F;
}

/* ── Email Preview ── */
.email-preview {
    background: #FAFAFA;
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    padding: 1.5rem;
    font-size: 0.875rem;
    line-height: 1.8;
    color: #374151;
    white-space: pre-wrap;
    max-height: 420px;
    overflow-y: auto;
    font-family: 'Georgia', serif;
}
.email-subject {
    background: white;
    border: 1px solid #E5E7EB;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    font-size: 0.875rem;
    font-weight: 600;
    color: #111827;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ── Date Pickers ── */
.tp-date-wrap {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1.25rem;
    flex: 2;
}
.tp-field-label {
    display: block;
    font-size: 0.85rem;
    font-weight: 600;
    color: #374151;
    margin-bottom: 0.4rem;
}
.tp-date-input {
    width: 100%;
    padding: 0.55rem 0.75rem;
    border: 1px solid #D1D5DB;
    border-radius: 8px;
    font-size: 0.875rem;
    color: #111827;
    background: white;
    outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
    font-family: 'Inter', sans-serif;
    cursor: pointer;
    box-sizing: border-box;
}
.tp-date-input:focus {
    border-color: #FF6B35;
    box-shadow: 0 0 0 3px rgba(255,107,53,0.12);
}
.tp-date-input::-webkit-calendar-picker-indicator { cursor: pointer; opacity: 0.6; }

/* ── Error / Info alerts ── */
.tp-alert-error {
    background: #FEF2F2;
    border: 1px solid #FECACA;
    border-radius: 10px;
    padding: 0.85rem 1.25rem;
    color: #991B1B;
    font-size: 0.875rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.tp-alert-success {
    background: #F0FDF4;
    border: 1px solid #BBF7D0;
    border-radius: 10px;
    padding: 0.85rem 1.25rem;
    color: #065F46;
    font-size: 0.875rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ── Score Badge ── */
.score-badge {
    margin-top: 0.85rem;
    padding: 0.6rem 1rem;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    font-size: 0.8rem;
    color: #374151;
}
.score-label {
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #9CA3AF;
    margin-bottom: 0.35rem;
}
.score-bar-wrap {
    background: #E2E8F0;
    border-radius: 9999px;
    height: 6px;
    margin-top: 0.3rem;
    overflow: hidden;
}
.score-bar-fill {
    height: 100%;
    border-radius: 9999px;
    background: linear-gradient(90deg, #FF8C42, #FFD166);
}
.pkg-top-tag {
    display: inline-block;
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    background: rgba(255,255,255,0.25);
    border-radius: 4px;
    padding: 0.15rem 0.5rem;
    margin-bottom: 0.4rem;
}

/* ── Chat Area ── */
.chat-wrap { display: flex; flex-direction: column; gap: 0.75rem; }
.tp-chat-input-row { display: flex; gap: 0.6rem; align-items: flex-end; }

/* ── My Trips ── */
.trips-empty {
    color: #94A3B8;
    font-size: 0.875rem;
    padding: 1.5rem 0;
    text-align: center;
}
.trips-saved-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: #D1FAE5;
    color: #065F46;
    border-radius: 9999px;
    padding: 0.3rem 0.9rem;
    font-size: 0.75rem;
    font-weight: 600;
    margin-bottom: 1rem;
}

/* ── Dashboard welcome hero ── */
.tp-dash-welcome {
    background: linear-gradient(135deg, #0D1B2A 0%, #1B3A5C 55%, #0F4C81 100%);
    border-radius: 16px;
    padding: 2.5rem 2.5rem 2rem;
    margin-bottom: 1.25rem;
    text-align: center;
}
.tp-dash-welcome h2 {
    font-size: 1.6rem;
    font-weight: 800;
    margin: 0 0 0.4rem;
    background: linear-gradient(90deg, #FF8C42, #FFD166);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.tp-dash-welcome p {
    color: #94A3B8;
    font-size: 0.875rem;
    margin: 0 0 1.5rem;
    line-height: 1.6;
}
.tp-dash-stats {
    display: flex;
    justify-content: center;
    gap: 2rem;
    flex-wrap: wrap;
    margin-bottom: 0;
}
.tp-dash-stat {
    text-align: center;
}
.tp-dash-stat-value {
    font-size: 1.6rem;
    font-weight: 800;
    color: #FF8C42;
}
.tp-dash-stat-label {
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #64748B;
    margin-top: 0.1rem;
}

/* ── Planner top nav ── */
.tp-planner-nav {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 1.25rem;
    padding: 0.75rem 1.25rem;
    background: white;
    border-radius: 12px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.tp-planner-nav-title {
    font-size: 1rem;
    font-weight: 700;
    color: #0D1B2A;
    flex: 1;
}
.tp-planner-nav-sub {
    font-size: 0.78rem;
    color: #94A3B8;
}

/* ── Page containers — strip all Gradio group styling ── */
.tp-page {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    box-shadow: none !important;
}
.tp-page > .form,
.tp-page > div > .form {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    box-shadow: none !important;
    gap: 0.75rem !important;
}

/* ── User identity chip ── */
.tp-user-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: #F1F5F9;
    border: 1px solid #E2E8F0;
    border-radius: 9999px;
    padding: 0.35rem 1rem 0.35rem 0.6rem;
    font-size: 0.8rem;
    font-weight: 600;
    color: #334155;
    margin-bottom: 1rem;
}
"""

# ══════════════════════════════════════════════════════════════════════════════
#  HTML Renderers
# ══════════════════════════════════════════════════════════════════════════════

TIER_META = {
    "cheap":  {"label": "Budget",    "emoji": "💚", "cls": "cheap"},
    "medium": {"label": "Mid-Range", "emoji": "💙", "cls": "medium"},
    "luxury": {"label": "Luxury",    "emoji": "💜", "cls": "luxury"},
}

LABEL_META = {
    "cheapest":    {"title": "Cheapest",         "tag": "BEST VALUE",  "emoji": "💚"},
    "medium":      {"title": "Medium Budget",    "tag": "BALANCED",    "emoji": "💙"},
    "luxury":      {"title": "Most Luxurious",   "tag": "PREMIUM",     "emoji": "💜"},
    "recommended": {"title": "Most Recommended", "tag": "TOP PICK ★",  "emoji": "🏆"},
}


def _render_package_card(pkg: TravelPackage, number: int) -> str:
    tier_meta  = TIER_META.get(pkg.tier, TIER_META["medium"])
    label_meta = LABEL_META.get(pkg.package_label, {"title": pkg.package_label.title(), "tag": "", "emoji": tier_meta["emoji"]})

    score = max(0, min(100, pkg.preference_score))
    score_color = "#10B981" if score >= 70 else ("#F59E0B" if score >= 50 else "#EF4444")

    flight_html = ""
    if pkg.flight:
        flight_html = f"""
        <div class="pkg-row">
            <span class="pkg-icon">✈️</span>
            <div>
                <span class="pkg-label">Flight</span>
                <span class="pkg-value">{pkg.flight.airline}</span>
                <span class="pkg-value" style="color:#6B7280;font-size:0.8rem;">
                    {pkg.flight.departure_airport} → {pkg.flight.arrival_airport}
                    &nbsp;·&nbsp; ${pkg.flight.price_per_person:,.0f}/person
                </span>
            </div>
        </div>"""

    transport_html = ""
    if pkg.transport:
        transport_html = f"""
        <div class="pkg-row">
            <span class="pkg-icon">🚗</span>
            <div>
                <span class="pkg-label">Local Transport</span>
                <span class="pkg-value">{pkg.transport.transport_type}</span>
                <span class="pkg-value" style="color:#6B7280;font-size:0.8rem;">
                    ${pkg.transport.price_per_day:,.0f}/day
                </span>
            </div>
        </div>"""

    acts_html = "".join(
        f'<div class="pkg-act-item">'
        f'{"Free" if a.price == 0 else f"${a.price:.0f}"} · {a.activity_name}'
        f'</div>'
        for a in pkg.activities
    )

    budget_note = (
        '<span style="color:#10B981;font-size:0.75rem;font-weight:600;">✓ Within budget</span>'
        if pkg.within_budget else
        '<span style="color:#EF4444;font-size:0.75rem;font-weight:600;">↑ Over budget</span>'
    )

    return f"""
<div class="pkg-card" style="position:relative;">
    <div class="pkg-header {tier_meta['cls']}">
        <div class="pkg-top-tag">{number}. {label_meta['tag']}</div>
        <div class="pkg-tier-label">{label_meta['emoji']} {label_meta['title']}</div>
        <div class="pkg-price">${pkg.total_cost:,.0f}</div>
        <div class="pkg-price-sub">estimated total trip cost &nbsp;·&nbsp; {budget_note}</div>
    </div>
    <div class="pkg-body">
        {flight_html}
        <div class="pkg-row">
            <span class="pkg-icon">🏨</span>
            <div>
                <span class="pkg-label">Hotel</span>
                <span class="pkg-value">{pkg.hotel.hotel_name}</span>
                <span class="pkg-value" style="color:#6B7280;font-size:0.8rem;">
                    {pkg.hotel.location} · ${pkg.hotel.price_per_night:,.0f}/night
                </span>
            </div>
        </div>
        <div class="pkg-row">
            <span class="pkg-icon">🎯</span>
            <div>
                <span class="pkg-label">Activities</span>
                <div class="pkg-activities-list">{acts_html}</div>
            </div>
        </div>
        {transport_html}
        <div class="score-badge">
            <div class="score-label">🎯 Ranking Based on User Preferences</div>
            <div style="display:flex;align-items:center;gap:0.75rem;margin-top:0.35rem;">
                <div class="score-bar-wrap" style="flex:1;">
                    <div class="score-bar-fill" style="width:{score}%;background:linear-gradient(90deg,{score_color},{score_color}cc);"></div>
                </div>
                <span style="font-size:0.85rem;font-weight:700;color:{score_color};min-width:3rem;text-align:right;">{score:.0f}/100</span>
            </div>
        </div>
    </div>
</div>"""


def render_packages_html(packages: list) -> str:
    if not packages:
        return '<div class="tp-loading"><div>No packages could be assembled. Please try again.</div></div>'

    order = ["recommended", "cheapest", "medium", "luxury"]
    pkg_map = {p.package_label: p for p in packages}
    sorted_pkgs = [pkg_map[lbl] for lbl in order if lbl in pkg_map]
    # Append any extras not in the expected labels
    for p in packages:
        if p not in sorted_pkgs:
            sorted_pkgs.append(p)

    cards = "".join(_render_package_card(p, i + 1) for i, p in enumerate(sorted_pkgs))
    return f'<div class="pkg-grid">{cards}</div>'


def render_itinerary_html(
    itinerary: ItineraryRecommendation,
    package: TravelPackage,
    check_in: str,
    check_out: str,
    num_travelers: int,
) -> str:
    days_html = ""
    for i, day in enumerate(itinerary.daily_plan, 1):
        text = day.replace(f"Day {i}:", "").strip() if day.lower().startswith(f"day {i}") else day
        days_html += f"""
        <div class="day-card">
            <div class="day-number">Day {i}</div>
            {text}
        </div>"""

    flight_section = ""
    if package.flight:
        f = package.flight
        flight_section = f"""
        <div class="itin-section">
            <div class="itin-section-title">✈️ Flight Details</div>
            <div class="itin-detail-row">
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Airline</span>
                    <span class="itin-detail-value">{f.airline}</span>
                </div>
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Route</span>
                    <span class="itin-detail-value">{f.departure_airport} → {f.arrival_airport}</span>
                </div>
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Departure</span>
                    <span class="itin-detail-value">{f.departure_time}</span>
                </div>
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Arrival</span>
                    <span class="itin-detail-value">{f.arrival_time}</span>
                </div>
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Duration</span>
                    <span class="itin-detail-value">{f.duration_hours:.1f}h</span>
                </div>
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Cost/Person</span>
                    <span class="itin-detail-value">${f.price_per_person:,.0f}</span>
                </div>
            </div>
        </div>"""

    transport_section = ""
    if package.transport:
        t = package.transport
        transport_section = f"""
        <div class="itin-section">
            <div class="itin-section-title">🚗 Local Transport</div>
            <div class="itin-detail-row">
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Mode</span>
                    <span class="itin-detail-value">{t.transport_type}</span>
                </div>
                <div class="itin-detail-item">
                    <span class="itin-detail-label">Cost/Day</span>
                    <span class="itin-detail-value">${t.price_per_day:,.0f}</span>
                </div>
                <div class="itin-detail-item" style="flex:1;min-width:200px;">
                    <span class="itin-detail-label">Details</span>
                    <span class="itin-detail-value">{t.description}</span>
                </div>
            </div>
        </div>"""

    acts_rows = "".join(
        f'<div class="itin-detail-row" style="margin-bottom:0.6rem;padding-bottom:0.6rem;border-bottom:1px solid #F1F5F9;">'
        f'<div class="itin-detail-item" style="flex:1;min-width:180px;">'
        f'<span class="itin-detail-label">Activity</span>'
        f'<span class="itin-detail-value">{a.activity_name}</span>'
        f'</div>'
        f'<div class="itin-detail-item">'
        f'<span class="itin-detail-label">Duration</span>'
        f'<span class="itin-detail-value">{a.duration_hours:.0f}h</span>'
        f'</div>'
        f'<div class="itin-detail-item">'
        f'<span class="itin-detail-label">Cost/Person</span>'
        f'<span class="itin-detail-value">{"Free" if a.price == 0 else f"${a.price:,.0f}"}</span>'
        f'</div>'
        f'</div>'
        for a in package.activities
    )

    tier_meta = TIER_META.get(package.tier, TIER_META["medium"])

    return f"""
<div class="itin-hero">
    <div class="itin-hero-dest">📍 {itinerary.destination}</div>
    <div class="itin-hero-sub">{tier_meta['emoji']} {tier_meta['label']} Package &nbsp;·&nbsp; {check_in} → {check_out} &nbsp;·&nbsp; {num_travelers} traveller{'s' if num_travelers != 1 else ''}</div>
    <div class="itin-stats">
        <div class="itin-stat">
            <div class="itin-stat-label">Total Cost</div>
            <div class="itin-stat-value">${itinerary.total_cost:,.0f}</div>
        </div>
        <div class="itin-stat">
            <div class="itin-stat-label">Hotel</div>
            <div class="itin-stat-value">{package.hotel.hotel_name}</div>
        </div>
        <div class="itin-stat">
            <div class="itin-stat-label">Nights</div>
            <div class="itin-stat-value">{len(itinerary.daily_plan)}</div>
        </div>
        <div class="itin-stat">
            <div class="itin-stat-label">Activities</div>
            <div class="itin-stat-value">{len(package.activities)}</div>
        </div>
    </div>
</div>

{flight_section}

<div class="itin-section">
    <div class="itin-section-title">🏨 Accommodation</div>
    <div class="itin-detail-row">
        <div class="itin-detail-item" style="flex:1;min-width:200px;">
            <span class="itin-detail-label">Hotel</span>
            <span class="itin-detail-value">{package.hotel.hotel_name}</span>
        </div>
        <div class="itin-detail-item">
            <span class="itin-detail-label">Location</span>
            <span class="itin-detail-value">{package.hotel.location}</span>
        </div>
        <div class="itin-detail-item">
            <span class="itin-detail-label">Rate</span>
            <span class="itin-detail-value">${package.hotel.price_per_night:,.0f}/night</span>
        </div>
    </div>
    <div style="margin-top:0.75rem;font-size:0.85rem;color:#6B7280;">{package.hotel.description}</div>
</div>

<div class="itin-section">
    <div class="itin-section-title">🎯 Activities</div>
    {acts_rows}
</div>

{transport_section}

<div class="itin-section">
    <div class="itin-section-title">🗓️ Day-by-Day Itinerary</div>
    {days_html}
</div>

<div class="summary-box">
    💡 <strong>Trip Summary</strong><br><br>{itinerary.summary}
</div>"""


def render_email_html(email: EmailContent) -> str:
    return f"""
<div class="email-subject">📧 Subject: {email.subject}</div>
<div class="email-preview">{email.body}</div>"""


# ══════════════════════════════════════════════════════════════════════════════
#  Pipeline Handlers
# ══════════════════════════════════════════════════════════════════════════════

LOADING_HTML = """
<div class="tp-loading">
    <div class="tp-spinner"></div>
    <div class="tp-loading-label">Running AI agents — searching the web for real results…</div>
    <div class="tp-loading-sub">4 agents run in parallel, then the Constraint Agent assembles the best packages. This usually takes 30–60 seconds.</div>
    <div class="tp-agents">
        <span class="tp-agent-pill active">✈️ Flight Agent</span>
        <span class="tp-agent-pill active">🏨 Hotel Agent</span>
        <span class="tp-agent-pill active">🎯 Activities Agent</span>
        <span class="tp-agent-pill active">🚗 Transport Agent</span>
        <span class="tp-agent-pill active">⚖️ Constraint Agent</span>
    </div>
</div>"""

ITINERARY_LOADING_HTML = """
<div class="tp-loading">
    <div class="tp-spinner"></div>
    <div class="tp-loading-label">Building your personalised itinerary…</div>
    <div class="tp-loading-sub">The Itinerary Agent is crafting your day-by-day plan.</div>
</div>"""

EMAIL_LOADING_HTML = """
<div class="tp-loading">
    <div class="tp-spinner"></div>
    <div class="tp-loading-label">Composing your itinerary email…</div>
</div>"""


import re as _re

def _validate_inputs(destination, origin, check_in, check_out, num_travelers, total_budget):
    # ── Required fields ────────────────────────────────────────────────────────
    if not destination or not destination.strip():
        return None, None, '<div class="tp-alert-error">⚠️ Please enter a destination.</div>'
    if not origin or not origin.strip():
        return None, None, '<div class="tp-alert-error">⚠️ Please enter your departure city.</div>'

    # Same origin / destination     if destination.strip().lower() == origin.strip().lower():
        return None, None, '<div class="tp-alert-error">⚠️ Destination and departure city cannot be the same.</div>'

    # Dates
    try:
        d1 = datetime.strptime(check_in.strip(), "%Y-%m-%d").date()
        d2 = datetime.strptime(check_out.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None, None, '<div class="tp-alert-error">⚠️ Invalid date format. Use YYYY-MM-DD.</div>'

    today = datetime.now().date()
    if d1 < today:
        return None, None, '<div class="tp-alert-error">⚠️ Check-in date cannot be in the past.</div>'
    days = (d2 - d1).days
    if days <= 0:
        return None, None, '<div class="tp-alert-error">⚠️ Check-out date must be after check-in date.</div>'
    if days > 90:
        return None, None, '<div class="tp-alert-error">⚠️ Trip duration cannot exceed 90 days.</div>'

    # ── Travellers ────────────────────────────────────────────────────────────
    if num_travelers < 1:
        return None, None, '<div class="tp-alert-error">⚠️ Number of travellers must be at least 1.</div>'
    if num_travelers > 20:
        return None, None, '<div class="tp-alert-error">⚠️ This planner supports up to 20 travellers.</div>'

    # ── Budget ────────────────────────────────────────────────────────────────
    min_budget = 50 * num_travelers * days
    if total_budget <= 0:
        return None, None, '<div class="tp-alert-error">⚠️ Total budget must be greater than $0.</div>'
    if total_budget < min_budget:
        return None, None, (
            f'<div class="tp-alert-error">⚠️ Budget of ${total_budget:,.0f} is too low for '
            f'{num_travelers} traveller(s) over {days} days. '
            f'Minimum recommended: ${min_budget:,.0f}.</div>'
        )

    return d1, days, None


def _validate_email(email: str) -> str | None:
    """Return an error string if email is invalid, else None."""
    if not email or not email.strip():
        return '<div class="tp-alert-error">⚠️ Please enter your email address to track your session.</div>'
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    if not _re.match(pattern, email.strip()):
        return '<div class="tp-alert-error">⚠️ Please enter a valid email address (e.g. name@example.com).</div>'
    return None


def _build_initial_chat(packages: list) -> str:
    order = ["recommended", "cheapest", "medium", "luxury"]
    pkg_map = {p.package_label: p for p in packages}
    lines = []
    num = 1
    for label in order:
        if label not in pkg_map:
            continue
        p = pkg_map[label]
        meta = LABEL_META.get(label, {"emoji": "📦", "title": label.title()})
        budget_note = "within budget" if p.within_budget else "over budget"
        lines.append(
            f"{meta['emoji']} **{num}. {meta['title']}** — {p.hotel.hotel_name}, "
            f"${p.total_cost:,.0f} total ({budget_note}) · Preference score: {p.preference_score:.0f}/100"
        )
        num += 1
    options = "\n".join(lines)
    return (
        f"Your 4 travel packages are ready! Here's how I ranked them based on your preferences:\n\n"
        f"{options}\n\n"
        f"Which package would you like to proceed with?\n"
        f"Type a number **1–4** or the package name (e.g. *recommended*, *cheapest*, *medium*, *luxury*)."
    )


def _parse_selection(message: str, packages: list):
    msg = message.lower().strip()
    pkg_map = {p.package_label: p for p in packages}
    if any(x in msg for x in ["1", "recommend", "top pick"]):
        return pkg_map.get("recommended")
    if any(x in msg for x in ["2", "cheap", "budget", "afford", "value"]):
        return pkg_map.get("cheapest")
    if any(x in msg for x in ["3", "medium", "mid", "balance"]):
        return pkg_map.get("medium")
    if any(x in msg for x in ["4", "luxury", "luxur", "premium"]):
        return pkg_map.get("luxury")
    return None


def _make_download_file(itinerary: ItineraryRecommendation, package: TravelPackage, packages_state: dict) -> str:
    from fpdf import FPDF, XPos, YPos

    def _safe(text):
        return (str(text)
                .replace("\u2014", "-").replace("\u2013", "-")
                .replace("\u2192", "->").replace("\u00b7", ".")
                .replace("\u2019", "'").replace("\u2018", "'")
                .replace("\u201c", '"').replace("\u201d", '"')
                .encode("latin-1", errors="replace").decode("latin-1"))

    label_meta = LABEL_META.get(package.package_label, {"title": package.package_label.title(), "emoji": ""})

    # Colour palette
    NAVY   = (13,  27,  42)
    ORANGE = (255, 107, 53)
    LIGHT  = (241, 245, 249)
    GREY   = (100, 116, 135)
    BLACK  = (15,  23,  42)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_margins(20, 20, 20)

    # ── Header banner ──────────────────────────────────────────────────────────
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 38, style="F")
    pdf.set_xy(20, 8)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(255, 140, 66)
    pdf.cell(0, 10, "TRIPOPOTAMUS", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_xy(20, 20)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 6, "AI-POWERED TRAVEL PLANNER  |  YOUR PERSONALISED ITINERARY", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(14)

    # ── Package label pill ────────────────────────────────────────────────────
    pdf.set_fill_color(*ORANGE)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(0, 7, f"  {_safe(label_meta['title']).upper()}  PACKAGE", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
    pdf.ln(4)

    # ── Trip summary box ──────────────────────────────────────────────────────
    pdf.set_fill_color(*LIGHT)
    pdf.set_draw_color(*LIGHT)
    pdf.rect(20, pdf.get_y(), 170, 44, style="F")
    pdf.set_xy(24, pdf.get_y() + 3)

    def kv(label, value):
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*GREY)
        pdf.cell(40, 6, _safe(label.upper()))
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*BLACK)
        pdf.cell(0, 6, _safe(value), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_x(24)

    kv("Destination",  itinerary.destination)
    kv("Hotel",        f"{package.hotel.hotel_name} - {package.hotel.location}")
    kv("Check-in",     packages_state.get("check_in", "-"))
    kv("Check-out",    packages_state.get("check_out", "-"))
    kv("Travellers",   packages_state.get("num_travelers", 1))
    kv("Total Cost",   f"${itinerary.total_cost:,.0f}")
    pdf.ln(6)

    def section_title(title):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*ORANGE)
        pdf.cell(0, 8, _safe(title), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_draw_color(*ORANGE)
        pdf.line(20, pdf.get_y(), 190, pdf.get_y())
        pdf.ln(3)
        pdf.set_text_color(*BLACK)

    # ── Flight ────────────────────────────────────────────────────────────────
    if package.flight:
        f = package.flight
        section_title("FLIGHT DETAILS")
        pdf.set_font("Helvetica", "", 9)
        kv("Airline",     f.airline)
        kv("Route",       f"{f.departure_airport} -> {f.arrival_airport}")
        kv("Departure",   f.departure_time)
        kv("Arrival",     f.arrival_time)
        kv("Duration",    f"{f.duration_hours:.1f} hours")
        kv("Cost/Person", f"${f.price_per_person:,.0f}")
        pdf.ln(4)

    # ── Transport ─────────────────────────────────────────────────────────────
    if package.transport:
        t = package.transport
        section_title("LOCAL TRANSPORT")
        pdf.set_font("Helvetica", "", 9)
        kv("Mode",      t.transport_type)
        kv("Cost/Day",  f"${t.price_per_day:,.0f}")
        kv("Details",   t.description)
        pdf.ln(4)

    # ── Activities ────────────────────────────────────────────────────────────
    section_title("ACTIVITIES")
    pdf.set_font("Helvetica", "", 9)
    for act in package.activities:
        price_str = "Free" if act.price == 0 else f"${act.price:,.0f}/person"
        pdf.set_text_color(*ORANGE)
        pdf.cell(4, 6, "-")
        pdf.set_text_color(*BLACK)
        pdf.cell(0, 6, _safe(f"{act.activity_name}  |  {price_str}  |  {act.duration_hours:.0f}h"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)

    # ── Day-by-day plan ───────────────────────────────────────────────────────
    section_title("DAY-BY-DAY ITINERARY")
    pdf.set_font("Helvetica", "", 9)
    for day in itinerary.daily_plan:
        pdf.multi_cell(0, 6, _safe(day))
        pdf.ln(1)
    pdf.ln(3)

    # ── Summary box ───────────────────────────────────────────────────────────
    section_title("TRIP SUMMARY")
    pdf.set_fill_color(255, 247, 237)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(120, 53, 15)
    pdf.multi_cell(0, 6, _safe(itinerary.summary), fill=True)
    pdf.ln(6)

    # ── Footer ────────────────────────────────────────────────────────────────
    pdf.set_y(-20)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(*GREY)
    pdf.cell(0, 5, "Generated by Tripopotamus  |  AI-Powered Travel Planning", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    tmp.close()
    pdf.output(tmp.name)
    return tmp.name


def _rebuild_pkg(d: dict) -> TravelPackage:
    hotel = HotelRecommendation(**d["hotel"])
    acts  = [ActivityRecommendation(**a) for a in d["activities"]]
    flt   = FlightRecommendation(**d["flight"]) if d.get("flight") else None
    trn   = TransportRecommendation(**d["transport"]) if d.get("transport") else None
    return TravelPackage(
        tier=d["tier"], hotel=hotel, activities=acts, total_cost=d["total_cost"],
        within_budget=d["within_budget"], flight=flt, transport=trn,
        preference_score=d.get("preference_score", 0.0),
        package_label=d.get("package_label", ""),
    )


async def run_planning_pipeline(
    destination, origin, check_in, check_out,
    num_travelers, total_budget, preferences, user_state,
):
    user_id      = (user_state or {}).get("email", "").strip()
    display_name = (user_state or {}).get("name", "").strip()

    # ── Layer 1: email format ──────────────────────────────────────────────────
    email_err = _validate_email(user_id)
    if email_err:
        yield ({"packages": [], "budget": 0, "days": 0}, "", gr.update(visible=False),
               gr.update(visible=False), email_err, [], gr.update(visible=False))
        return

    # ── Layer 2: field-level Python checks ────────────────────────────────────
    _, days, err = _validate_inputs(
        destination, origin, check_in, check_out, num_travelers, total_budget
    )
    if err:
        yield ({"packages": [], "budget": 0, "days": 0}, "", gr.update(visible=False),
               gr.update(visible=False), err, [], gr.update(visible=False))
        return

    prefs_str = ", ".join(preferences) if preferences else "general travel"
    uid  = user_id.strip().lower() if user_id and user_id.strip() else "guest"
    name = display_name.strip() if display_name and display_name.strip() else ""

    # ── Layer 3: LLM guardrail — are destination & origin real places? ─────────
    yield ({"packages": [], "budget": total_budget, "days": days},
           '<div class="tp-alert-info" style="text-align:center;padding:1rem;">🔍 Validating your travel details…</div>',
           gr.update(visible=True), gr.update(visible=False), "", [], gr.update(visible=False))

    check = await run_travel_guardrail(destination, origin)
    if not check.is_valid:
        yield ({"packages": [], "budget": 0, "days": 0}, "", gr.update(visible=False),
               gr.update(visible=False),
               f'<div class="tp-alert-error">⚠️ {check.reason}</div>',
               [], gr.update(visible=False))
        return

    yield ({"packages": [], "budget": total_budget, "days": days}, LOADING_HTML,
           gr.update(visible=True), gr.update(visible=False), "", [], gr.update(visible=False))

    hotel_agent     = create_hotel_agent(destination, days)
    activities_agent = create_activities_agent(destination, days)
    flight_agent    = create_flight_agent(origin, destination, days, int(num_travelers))
    transport_agent = create_transport_agent(destination, days)

    prompt_context = (
        f"Destination: {destination}\nOrigin: {origin}\nDays: {days}\n"
        f"Travellers: {int(num_travelers)}\nPreferences: {prefs_str}"
    )
    session = get_session(uid)

    with trace("Tripopotamus — Parallel Planning"):
        results = await asyncio.gather(
            Runner.run(hotel_agent, prompt_context, session=session),
            Runner.run(activities_agent, prompt_context),
            Runner.run(flight_agent, prompt_context),
            Runner.run(transport_agent, prompt_context),
        )

    hotels, activities, flights, transports = (r.final_output for r in results)

    constraint_agent, constraint_input = create_constraint_agent(
        hotels, activities, flights, transports,
        days, total_budget, int(num_travelers), preferences or [],
    )
    with trace("Tripopotamus — Constraint Agent"):
        constraint_result = await Runner.run(constraint_agent, constraint_input)

    # Hard filter: discard any over-budget packages the LLM may have returned anyway
    all_packages = [p for p in constraint_result.final_output if p.total_cost <= total_budget]

    if not all_packages:
        yield (
            {"packages": [], "budget": total_budget, "days": days},
            '<div class="tp-alert-error">⚠️ No packages could be assembled within your budget of '
            f'${total_budget:,.0f}. Try increasing your budget or adjusting your dates.</div>',
            gr.update(visible=True),
            gr.update(visible=False),
            "",
            [],
            gr.update(visible=False),
        )
        return

    packages_state = {
        "packages":     [dataclasses.asdict(p) for p in all_packages],
        "budget":       total_budget,
        "days":         days,
        "num_travelers": int(num_travelers),
        "destination":  destination,
        "origin":       origin,
        "check_in":     check_in,
        "check_out":    check_out,
        "user_id":      uid,
        "display_name": name,
        "preferences":  preferences or [],
    }

    initial_chat = [{"role": "assistant", "content": _build_initial_chat(all_packages)}]

    yield (
        packages_state,
        render_packages_html(all_packages),
        gr.update(visible=True),
        gr.update(visible=False),
        "",
        initial_chat,
        gr.update(visible=True),
    )


async def chat_and_generate(user_message, chat_history, packages_state):
    if not packages_state or not packages_state.get("packages"):
        history = (chat_history or []) + [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": "⚠️ No packages found. Please run the planner first."},
        ]
        yield (history, None, "", gr.update(visible=False), None, "")
        return

    all_pkgs = [_rebuild_pkg(d) for d in packages_state["packages"]]
    history  = (chat_history or []) + [{"role": "user", "content": user_message}]
    selected = _parse_selection(user_message, all_pkgs)

    if not selected:
        history.append({"role": "assistant", "content":
            "I couldn't quite catch that. Please type a number **1–4** or one of: "
            "*recommended*, *cheapest*, *medium*, *luxury*."})
        yield (history, None, "", gr.update(visible=False), None, "")
        return

    meta = LABEL_META.get(selected.package_label, {"emoji": "📦", "title": selected.package_label.title()})
    history.append({"role": "assistant", "content":
        f"Great choice! Generating your **{meta['emoji']} {meta['title']}** itinerary… ✈️\n\n"
        f"This usually takes 15–30 seconds."})
    yield (history, None, ITINERARY_LOADING_HTML, gr.update(visible=True), None, "")

    acts_lines = "\n".join(
        f"  - {a.activity_name} (${a.price:.0f}/person, {a.duration_hours:.0f}h) — {a.description}"
        for a in selected.activities
    )
    flight_lines = ""
    if selected.flight:
        f = selected.flight
        flight_lines = (f"\nFlight:\n  - {f.airline}: {f.departure_airport} → {f.arrival_airport}, "
                        f"departs {f.departure_time}, ${f.price_per_person:.0f}/person")
    transport_lines = ""
    if selected.transport:
        t = selected.transport
        transport_lines = f"\nLocal Transport:\n  - {t.transport_type}: {t.description}, ${t.price_per_day:.0f}/day"

    itinerary_input = (
        f"Destination: {packages_state['destination']}\nDays: {packages_state['days']}\n"
        f"Travellers: {packages_state['num_travelers']}\n\nSelected hotel:\n"
        f"  - {selected.hotel.hotel_name} in {selected.hotel.location}, "
        f"${selected.hotel.price_per_night:.0f}/night — {selected.hotel.description}"
        f"{flight_lines}\nActivities:\n{acts_lines}{transport_lines}"
    )

    uid     = packages_state.get("user_id", "guest")
    session = get_session(uid)
    itinerary_agent = create_itinerary_agent()
    with trace("Tripopotamus — Itinerary Generation"):
        result = await Runner.run(itinerary_agent, itinerary_input, session=session)

    itinerary: ItineraryRecommendation = result.final_output
    itin_html = render_itinerary_html(
        itinerary, selected,
        packages_state.get("check_in", ""), packages_state.get("check_out", ""),
        packages_state.get("num_travelers", 1),
    )
    itinerary_state = {"itinerary": dataclasses.asdict(itinerary), "package": dataclasses.asdict(selected)}
    download_path   = _make_download_file(itinerary, selected, packages_state)

    trips_html = ""
    try:
        save_trip(
            user_id=uid,
            destination=packages_state.get("destination", ""),
            origin=packages_state.get("origin", ""),
            check_in=packages_state.get("check_in", ""),
            check_out=packages_state.get("check_out", ""),
            num_travelers=packages_state.get("num_travelers", 1),
            total_budget=packages_state.get("budget", 0),
            preferences=packages_state.get("preferences", []),
            selected_tier=selected.tier,
            hotel_name=selected.hotel.hotel_name,
            hotel_location=selected.hotel.location,
            total_cost=itinerary.total_cost,
            display_name=packages_state.get("display_name", ""),
        )
        upcoming = get_upcoming_trips(uid)
        past     = get_trips(uid)
        trips_html = (
            '<div class="trips-saved-badge">✓ Trip saved to your profile</div>'
            + render_trips_html(upcoming, "Upcoming Trips")
            + render_trips_html(past, "All Trips")
        )
    except Exception:
        pass

    history.append({"role": "assistant", "content":
        f"🎉 Your **{meta['title']}** itinerary is ready! "
        f"Scroll down to view your day-by-day plan and use the **Download** button to save a copy."})

    yield (history, itinerary_state, itin_html, gr.update(visible=True),
           gr.update(value=download_path, visible=True), trips_html)


async def generate_email(itinerary_state, packages_state):
    if not itinerary_state:
        yield '<div class="tp-alert-error">⚠️ Please generate an itinerary first.</div>'
        return

    yield EMAIL_LOADING_HTML

    itin_d   = itinerary_state["itinerary"]
    itinerary = ItineraryRecommendation(**itin_d)
    package   = _rebuild_pkg(itinerary_state["package"])

    email_input = (
        f"Destination: {itinerary.destination}\n"
        f"Check-in: {packages_state.get('check_in', '')}\n"
        f"Check-out: {packages_state.get('check_out', '')}\n"
        f"Travellers: {packages_state.get('num_travelers', 1)}\n"
        f"Total Cost: ${itinerary.total_cost:,.0f}\n"
        f"Package: {package.package_label} ({package.tier})\n"
        f"Hotel: {package.hotel.hotel_name}, {package.hotel.location}\n"
    )
    if package.flight:
        email_input += (f"Flight: {package.flight.airline} from {package.flight.departure_airport} "
                        f"to {package.flight.arrival_airport}\n")
    if package.transport:
        email_input += f"Transport: {package.transport.transport_type}\n"
    email_input += "\nDay-by-day plan:\n" + "\n".join(itinerary.daily_plan)
    email_input += f"\n\nSummary: {itinerary.summary}"

    email_agent = create_email_agent()
    with trace("Tripopotamus — Email Generation"):
        result = await Runner.run(email_agent, email_input)

    email_content: EmailContent = result.final_output
    yield render_email_html(email_content)


async def send_trip_email(itinerary_state, packages_state):
    if not itinerary_state:
        yield '<div class="tp-alert-error">⚠️ Please generate an itinerary first.</div>'
        return

    recipient = packages_state.get("user_id", "")
    if not recipient or "@" not in recipient:
        yield '<div class="tp-alert-error">⚠️ No valid email address found. Please enter your email before planning.</div>'
        return

    itin_d    = itinerary_state["itinerary"]
    itinerary = ItineraryRecommendation(**itin_d)
    package   = _rebuild_pkg(itinerary_state["package"])

    check_in  = packages_state.get("check_in", "")
    check_out = packages_state.get("check_out", "")
    date_range = f"{check_in} → {check_out}" if check_in and check_out else "—"
    label_meta = LABEL_META.get(package.package_label, {"title": package.package_label.title(), "emoji": ""})
    package_name = f"{label_meta['emoji']} {label_meta['title']}".strip()

    html_body = build_trip_email_html(
        destination=itinerary.destination,
        date_range=date_range,
        package_name=package_name,
        summary=itinerary.summary,
    )
    subject = f"Your {itinerary.destination} Trip Confirmation — Tripopotamus"

    yield '<div style="color:#64748B;font-size:0.9rem;padding:0.5rem 0;">Sending email…</div>'

    result = dispatch_email(recipient, subject, html_body)

    if result.get("status") == "success":
        yield f'<div class="tp-alert-success">✅ Confirmation email sent to <strong>{recipient}</strong>.</div>'
    else:
        yield f'<div class="tp-alert-error">❌ Failed to send email: {result.get("message", "Unknown error")}</div>'


# ══════════════════════════════════════════════════════════════════════════════
#  Gradio UI
# ══════════════════════════════════════════════════════════════════════════════

today = date.today()
default_check_in = (today + timedelta(days=30)).strftime("%Y-%m-%d")
default_check_out = (today + timedelta(days=33)).strftime("%Y-%m-%d")

def load_user_trips(user_id: str) -> str:
    """Load and render trips HTML for a given user."""
    uid = user_id.strip() if user_id and user_id.strip() else ""
    if not uid:
        return ""
    try:
        upcoming = get_upcoming_trips(uid)
        past = get_trips(uid)
        if not upcoming and not past:
            return '<div class="trips-empty">No trips planned yet. Start planning above!</div>'
        return (
            render_trips_html(upcoming, "Upcoming Trips")
            + render_trips_html(past, "All Trips")
        )
    except Exception:
        return ""


with gr.Blocks(title="Tripopotamus - AI Travel Planner") as demo:

    # ── Persistent state ──────────────────────────────────────────────────────
    packages_data  = gr.State({"packages": [], "budget": 0, "days": 0})
    itinerary_data = gr.State(None)
    user_state     = gr.State({"name": "", "email": ""})

    # ══════════════════════════════════════════════════════════════════════════
    #  PAGE 1 — DASHBOARD  (landing page)
    # ══════════════════════════════════════════════════════════════════════════
    with gr.Group(visible=True, elem_classes="tp-page") as dashboard_page:

        gr.HTML("""
        <div class="tp-header">
            <h1>🦛 TRIPOPOTAMUS</h1>
            <p>AI-Powered End-to-End Travel Planner</p>
        </div>
        """)

        with gr.Group(elem_classes="tp-card"):
            gr.HTML("""
            <div class="tp-dash-welcome">
                <h2>Where to next?</h2>
                <p>Enter your details below to personalise your experience,<br>
                   view your past trips, and start planning a new adventure.</p>
            </div>
            """)

            with gr.Row():
                dash_name_in = gr.Textbox(
                    label="Your Name",
                    placeholder="e.g. Alex Johnson",
                    scale=2,
                )
                dash_email_in = gr.Textbox(
                    label="Email",
                    placeholder="e.g. alex@example.com",
                    scale=2,
                )

            dash_status = gr.HTML()

            gr.HTML('<div style="height:0.75rem"></div>')
            go_planner_btn = gr.Button(
                "✈️  Plan a New Trip →",
                variant="primary",
                size="lg",
            )

        with gr.Group(elem_classes="tp-card", visible=False) as dash_trips_section:
            gr.HTML('<div class="tp-section-title">🗂️ My Trips</div>')
            dash_trips_html = gr.HTML()

    # ══════════════════════════════════════════════════════════════════════════
    #  PAGE 2 — PLANNER
    # ══════════════════════════════════════════════════════════════════════════
    with gr.Group(visible=False, elem_classes="tp-page") as planner_page:

        # ── Navigation bar ─────────────────────────────────────────────────
        with gr.Row(elem_classes="tp-planner-nav"):
            back_btn = gr.Button("← Dashboard", variant="secondary", scale=0, size="sm")
            gr.HTML("""
            <div style="flex:1;padding:0 0.5rem;">
                <div class="tp-planner-nav-title">🦛 Tripopotamus — Trip Planner</div>
                <div class="tp-planner-nav-sub">AI-Powered End-to-End Travel Planning</div>
            </div>
            """)
            planner_user_chip = gr.HTML()

        # ── Step 1 · Trip Details ───────────────────────────────────────────
        with gr.Group(elem_classes="tp-card"):
            gr.HTML('<div class="tp-section-title">✈️ Step 1 — Plan Your Trip</div>')

            with gr.Row():
                destination_in = gr.Textbox(
                    label="Destination",
                    placeholder="e.g. Yellowstone National Park",
                    scale=2,
                )
                origin_in = gr.Textbox(
                    label="Departing From",
                    placeholder="e.g. New York, NY",
                    scale=2,
                )

            check_in_in  = gr.Textbox(value=default_check_in,  elem_id="check_in_hidden",  visible=False)
            check_out_in = gr.Textbox(value=default_check_out, elem_id="check_out_hidden", visible=False)

            with gr.Row():
                gr.HTML(f"""
                <div class="tp-date-wrap">
                    <div>
                        <label class="tp-field-label">📅 Date From</label>
                        <input type="date" class="tp-date-input" id="check_in_picker" value="{default_check_in}"
                            oninput="var el=document.querySelector('#check_in_hidden textarea');if(el){{el.value=this.value;el.dispatchEvent(new Event('input',{{bubbles:true}}));}}"
                        />
                    </div>
                    <div>
                        <label class="tp-field-label">📅 Date To</label>
                        <input type="date" class="tp-date-input" id="check_out_picker" value="{default_check_out}"
                            oninput="var el=document.querySelector('#check_out_hidden textarea');if(el){{el.value=this.value;el.dispatchEvent(new Event('input',{{bubbles:true}}));}}"
                        />
                    </div>
                </div>
                """, scale=2)
                travelers_in = gr.Number(
                    label="Number of Travellers",
                    value=2, minimum=1, maximum=20, precision=0,
                    scale=1,
                )

            budget_in = gr.Slider(
                label="Total Trip Budget (USD)",
                minimum=500, maximum=50000, step=100, value=3000,
                info="The total amount you are willing to spend for the entire trip (all travellers combined).",
            )

            preferences_in = gr.CheckboxGroup(
                choices=[
                    "Adventure & Outdoor", "Culture & History", "Food & Dining",
                    "Relaxation & Wellness", "Nature & Wildlife", "Shopping",
                    "Nightlife & Entertainment", "Family-Friendly",
                ],
                label="Travel Preferences (optional)",
            )

            with gr.Row():
                plan_btn  = gr.Button("✈️  Find My Perfect Trip", variant="primary", size="lg", scale=3)
                clear_btn = gr.Button("🗑️  Clear",                variant="secondary", size="lg", scale=1)
            plan_status = gr.HTML()

        # ── Step 2 · Package Cards ──────────────────────────────────────────
        with gr.Group(elem_classes="tp-card", visible=False) as packages_section:
            gr.HTML('<div class="tp-section-title">🧳 Step 2 — Your Travel Packages</div>')
            packages_html = gr.HTML()

        # ── Step 2b · Chat Selection ────────────────────────────────────────
        with gr.Group(elem_classes="tp-card", visible=False) as chat_section:
            gr.HTML('<div class="tp-section-title">💬 Step 3 — Choose Your Package</div>')
            chatbot = gr.Chatbot(height=300, show_label=False)
            with gr.Row(elem_classes="tp-chat-input-row"):
                chat_input = gr.Textbox(
                    placeholder='Type your choice, e.g. "1", "recommended", "cheapest"…',
                    show_label=False, scale=5,
                )
                chat_send_btn = gr.Button("Send →", variant="primary", scale=1)

        # ── Step 3 · Itinerary ──────────────────────────────────────────────
        with gr.Group(elem_classes="tp-card", visible=False) as itinerary_section:
            gr.HTML('<div class="tp-section-title">🗺️ Step 4 — Your Travel Dashboard</div>')
            dashboard_html = gr.HTML()

            gr.HTML('<div style="height:1rem;"></div>')
            with gr.Row():
                download_file = gr.File(label="📥 Download Itinerary (.pdf)", visible=False, scale=0)

            gr.HTML('<div style="height:1rem;"></div>')
            gr.HTML('<div class="tp-section-title">📧 Step 5 — Get Your Itinerary by Email</div>')
            with gr.Row():
                email_btn      = gr.Button("📧  Generate Email Preview", variant="secondary", scale=0)
                send_email_btn = gr.Button("✉️  Send to My Email",        variant="primary",   scale=0)
            email_html  = gr.HTML()
            send_status = gr.HTML()

        # ── My Trips (inline in planner, updated after itinerary saved) ────
        with gr.Group(elem_classes="tp-card", visible=False) as my_trips_section:
            gr.HTML('<div class="tp-section-title">🗂️ My Trips</div>')
            my_trips_html = gr.HTML()

    # ══════════════════════════════════════════════════════════════════════════
    #  Event wiring
    # ══════════════════════════════════════════════════════════════════════════

    # Dashboard: load trips when email changes
    dash_email_in.change(
        fn=lambda email: (
            load_user_trips(email.strip().lower()),
            gr.update(visible=bool(email and email.strip())),
        ),
        inputs=[dash_email_in],
        outputs=[dash_trips_html, dash_trips_section],
    )

    # Go to planner: save user identity, swap pages, show chip
    def _go_to_planner(name, email):
        chip = ""
        if name or email:
            label = name.strip() or email.strip()
            chip = f'<div class="tp-user-chip">👤 {label}</div>'
        return (
            {"name": name.strip(), "email": email.strip()},
            gr.update(visible=False),   # hide dashboard
            gr.update(visible=True),    # show planner
            chip,
        )

    go_planner_btn.click(
        fn=_go_to_planner,
        inputs=[dash_name_in, dash_email_in],
        outputs=[user_state, dashboard_page, planner_page, planner_user_chip],
    )

    # Back to dashboard: swap pages, refresh trips
    def _go_to_dashboard(us):
        email = (us or {}).get("email", "").strip().lower()
        trips_html = load_user_trips(email) if email else ""
        show_trips = bool(email)
        return (
            gr.update(visible=True),    # show dashboard
            gr.update(visible=False),   # hide planner
            trips_html,
            gr.update(visible=show_trips),
        )

    back_btn.click(
        fn=_go_to_dashboard,
        inputs=[user_state],
        outputs=[dashboard_page, planner_page, dash_trips_html, dash_trips_section],
    )

    # Plan button
    plan_btn.click(
        fn=run_planning_pipeline,
        inputs=[
            destination_in, origin_in, check_in_in, check_out_in,
            travelers_in, budget_in, preferences_in, user_state,
        ],
        outputs=[
            packages_data, packages_html, packages_section,
            itinerary_section, plan_status, chatbot, chat_section,
        ],
    )

    # Chat
    chat_send_btn.click(
        fn=chat_and_generate,
        inputs=[chat_input, chatbot, packages_data],
        outputs=[chatbot, itinerary_data, dashboard_html, itinerary_section, download_file, my_trips_html],
    ).then(fn=lambda: "", outputs=[chat_input])

    chat_input.submit(
        fn=chat_and_generate,
        inputs=[chat_input, chatbot, packages_data],
        outputs=[chatbot, itinerary_data, dashboard_html, itinerary_section, download_file, my_trips_html],
    ).then(fn=lambda: "", outputs=[chat_input])

    # Email
    email_btn.click(
        fn=generate_email,
        inputs=[itinerary_data, packages_data],
        outputs=[email_html],
    )

    send_email_btn.click(
        fn=send_trip_email,
        inputs=[itinerary_data, packages_data],
        outputs=[send_status],
    )

    # Clear (resets planner form, stays on planner page)
    clear_btn.click(
        fn=lambda: (
            "", "", default_check_in, default_check_out, 2, 3000, [],
            {"packages": [], "budget": 0, "days": 0}, None,
            "", [], "", "", None,
            gr.update(visible=False), gr.update(visible=False),
            gr.update(visible=False), gr.update(visible=False), "",
        ),
        inputs=[],
        outputs=[
            destination_in, origin_in, check_in_in, check_out_in,
            travelers_in, budget_in, preferences_in,
            packages_data, itinerary_data,
            packages_html, chatbot, dashboard_html, email_html, download_file,
            packages_section, chat_section,
            itinerary_section, my_trips_section, my_trips_html,
        ],
        js=f"""
        () => {{
            const ci = document.getElementById('check_in_picker');
            const co = document.getElementById('check_out_picker');
            if (ci) ci.value = '{default_check_in}';
            if (co) co.value = '{default_check_out}';
        }}
        """,
    )


if __name__ == "__main__":
    demo.launch(show_error=True, share=True, css=CSS)
