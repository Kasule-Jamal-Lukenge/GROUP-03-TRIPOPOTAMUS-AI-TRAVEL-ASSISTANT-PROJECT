import asyncio
from datetime import date, timedelta, datetime

import gradio as gr
from dotenv import load_dotenv
from agents import Runner, trace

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
)
from pipeline.services import build_packages

load_dotenv()

# ══════════════════════════════════════════════════════════════════════════════
#  CSS
# ══════════════════════════════════════════════════════════════════════════════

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
"""

# ══════════════════════════════════════════════════════════════════════════════
#  HTML Renderers
# ══════════════════════════════════════════════════════════════════════════════

TIER_META = {
    "cheap":  {"label": "Budget",    "emoji": "💚", "cls": "cheap"},
    "medium": {"label": "Mid-Range", "emoji": "💙", "cls": "medium"},
    "luxury": {"label": "Luxury",    "emoji": "💜", "cls": "luxury"},
}


def _render_package_card(pkg: TravelPackage, total_budget: float) -> str:
    meta = TIER_META.get(pkg.tier, TIER_META["medium"])
    within = pkg.within_budget

    budget_badge = (
        '<span class="budget-badge ok">✓ Within Budget</span>'
        if within else
        f'<span class="budget-badge over">↑ ${pkg.total_cost - total_budget:,.0f} over budget</span>'
    )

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

    return f"""
<div class="pkg-card">
    <div class="pkg-header {meta['cls']}">
        <div class="pkg-tier-label">{meta['emoji']} {meta['label']} Package</div>
        <div class="pkg-price">${pkg.total_cost:,.0f}</div>
        <div class="pkg-price-sub">estimated total trip cost</div>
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
        {budget_badge}
    </div>
</div>"""


def render_packages_html(
    within_budget: list,
    over_budget: list,
    total_budget: float,
) -> str:
    if not within_budget and not over_budget:
        return '<div class="tp-loading"><div>No packages could be assembled. Please try again.</div></div>'

    sections = ""

    if within_budget:
        cards = "".join(_render_package_card(p, total_budget) for p in within_budget)
        sections += f"""
        <div class="pkg-section-label">✅ Recommended — within your budget</div>
        <div class="pkg-grid">{cards}</div>"""

    if over_budget:
        cards = "".join(_render_package_card(p, total_budget) for p in over_budget)
        sections += f"""
        <div class="pkg-section-label" style="margin-top:1.5rem;">⚠️ Over budget</div>
        <div class="pkg-grid">{cards}</div>"""

    return sections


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
    <div class="tp-loading-label">Running AI agents in parallel…</div>
    <div class="tp-loading-sub">Searching flights, hotels, activities, and local transport — this usually takes 15–30 seconds.</div>
    <div class="tp-agents">
        <span class="tp-agent-pill active">✈️ Flight Agent</span>
        <span class="tp-agent-pill active">🏨 Hotel Agent</span>
        <span class="tp-agent-pill active">🎯 Activities Agent</span>
        <span class="tp-agent-pill active">🚗 Transport Agent</span>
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


def _validate_inputs(destination, origin, check_in, check_out, num_travelers, total_budget):
    if not destination or not destination.strip():
        return None, None, '<div class="tp-alert-error">⚠️ Please enter a destination.</div>'
    if not origin or not origin.strip():
        return None, None, '<div class="tp-alert-error">⚠️ Please enter your departure city.</div>'
    try:
        d1 = datetime.strptime(check_in.strip(), "%Y-%m-%d").date()
        d2 = datetime.strptime(check_out.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None, None, '<div class="tp-alert-error">⚠️ Invalid date format. Use YYYY-MM-DD.</div>'
    days = (d2 - d1).days
    if days <= 0:
        return None, None, '<div class="tp-alert-error">⚠️ Check-out date must be after check-in date.</div>'
    if num_travelers < 1:
        return None, None, '<div class="tp-alert-error">⚠️ Number of travellers must be at least 1.</div>'
    if total_budget <= 0:
        return None, None, '<div class="tp-alert-error">⚠️ Total budget must be greater than $0.</div>'
    return d1, days, None


async def run_planning_pipeline(
    destination, origin, check_in, check_out,
    num_travelers, total_budget, preferences,
):
    # ── Validate ──────────────────────────────────────────────────────────────
    _, days, err = _validate_inputs(
        destination, origin, check_in, check_out, num_travelers, total_budget
    )
    if err:
        yield (
            {"within": [], "over": [], "budget": 0, "days": 0},
            "",
            gr.update(visible=False),
            gr.update(visible=False),
            err,
        )
        return

    prefs_str = ", ".join(preferences) if preferences else "general travel"

    # ── Show loading ──────────────────────────────────────────────────────────
    yield (
        {"within": [], "over": [], "budget": total_budget, "days": days},
        LOADING_HTML,
        gr.update(visible=True),
        gr.update(visible=False),
        "",
    )

    # ── Run 4 agents in parallel ──────────────────────────────────────────────
    hotel_agent = create_hotel_agent(destination, days)
    activities_agent = create_activities_agent(destination, days)
    flight_agent = create_flight_agent(origin, destination, days, int(num_travelers))
    transport_agent = create_transport_agent(destination, days)

    prompt_context = (
        f"Destination: {destination}\n"
        f"Origin: {origin}\n"
        f"Days: {days}\n"
        f"Travellers: {int(num_travelers)}\n"
        f"Preferences: {prefs_str}"
    )

    with trace("Tripopotamus — Parallel Planning"):
        results = await asyncio.gather(
            Runner.run(hotel_agent, prompt_context),
            Runner.run(activities_agent, prompt_context),
            Runner.run(flight_agent, prompt_context),
            Runner.run(transport_agent, prompt_context),
        )

    hotels = results[0].final_output
    activities = results[1].final_output
    flights = results[2].final_output
    transports = results[3].final_output

    # ── Build packages ────────────────────────────────────────────────────────
    within_budget, over_budget = build_packages(
        hotels, activities, flights, transports,
        days, total_budget, int(num_travelers),
    )

    packages_state = {
        "within": within_budget,
        "over": over_budget,
        "budget": total_budget,
        "days": days,
        "num_travelers": int(num_travelers),
        "destination": destination,
        "origin": origin,
        "check_in": check_in,
        "check_out": check_out,
    }

    packages_html_content = render_packages_html(within_budget, over_budget, total_budget)

    all_pkgs = within_budget + over_budget
    available_tiers = [p.tier for p in all_pkgs]

    yield (
        packages_state,
        packages_html_content,
        gr.update(visible=True),
        gr.update(visible=False),
        "",
    )


async def generate_itinerary(tier_choice, packages_state):
    if not packages_state or (not packages_state.get("within") and not packages_state.get("over")):
        yield (
            None,
            '<div class="tp-alert-error">⚠️ No packages available. Please run the planner first.</div>',
            gr.update(visible=False),
        )
        return

    all_pkgs = packages_state.get("within", []) + packages_state.get("over", [])
    pkg_map = {p.tier: p for p in all_pkgs}

    if not tier_choice or tier_choice not in pkg_map:
        yield (
            None,
            '<div class="tp-alert-error">⚠️ Please select a package tier above.</div>',
            gr.update(visible=False),
        )
        return

    selected = pkg_map[tier_choice]

    # ── Show loading ──────────────────────────────────────────────────────────
    yield (
        None,
        ITINERARY_LOADING_HTML,
        gr.update(visible=True),
    )

    # ── Build itinerary prompt ────────────────────────────────────────────────
    acts_lines = "\n".join(
        f"  - {a.activity_name} (${a.price:.0f}/person, {a.duration_hours:.0f}h) — {a.description}"
        for a in selected.activities
    )
    flight_lines = ""
    if selected.flight:
        f = selected.flight
        flight_lines = (
            f"\nFlight:\n"
            f"  - {f.airline}: {f.departure_airport} → {f.arrival_airport}, "
            f"departs {f.departure_time}, ${f.price_per_person:.0f}/person"
        )
    transport_lines = ""
    if selected.transport:
        t = selected.transport
        transport_lines = f"\nLocal Transport:\n  - {t.transport_type}: {t.description}, ${t.price_per_day:.0f}/day"

    itinerary_input = (
        f"Destination: {packages_state['destination']}\n"
        f"Days: {packages_state['days']}\n"
        f"Travellers: {packages_state['num_travelers']}\n"
        f"\nSelected hotel:\n"
        f"  - {selected.hotel.hotel_name} in {selected.hotel.location}, "
        f"${selected.hotel.price_per_night:.0f}/night — {selected.hotel.description}"
        f"{flight_lines}"
        f"\nActivities:\n{acts_lines}"
        f"{transport_lines}"
    )

    itinerary_agent = create_itinerary_agent()
    with trace("Tripopotamus — Itinerary Generation"):
        result = await Runner.run(itinerary_agent, itinerary_input)

    itinerary: ItineraryRecommendation = result.final_output

    itin_html = render_itinerary_html(
        itinerary,
        selected,
        packages_state.get("check_in", ""),
        packages_state.get("check_out", ""),
        packages_state.get("num_travelers", 1),
    )

    itinerary_state = {
        "itinerary": itinerary,
        "package": selected,
    }

    yield (
        itinerary_state,
        itin_html,
        gr.update(visible=True),
    )


async def generate_email(itinerary_state, packages_state):
    if not itinerary_state:
        yield '<div class="tp-alert-error">⚠️ Please generate an itinerary first.</div>'
        return

    yield EMAIL_LOADING_HTML

    itinerary: ItineraryRecommendation = itinerary_state["itinerary"]
    package: TravelPackage = itinerary_state["package"]

    email_input = (
        f"Destination: {itinerary.destination}\n"
        f"Check-in: {packages_state.get('check_in', '')}\n"
        f"Check-out: {packages_state.get('check_out', '')}\n"
        f"Travellers: {packages_state.get('num_travelers', 1)}\n"
        f"Total Cost: ${itinerary.total_cost:,.0f}\n"
        f"Package Tier: {package.tier}\n"
        f"Hotel: {package.hotel.hotel_name}, {package.hotel.location}\n"
    )
    if package.flight:
        email_input += (
            f"Flight: {package.flight.airline} from {package.flight.departure_airport} "
            f"to {package.flight.arrival_airport}\n"
        )
    if package.transport:
        email_input += f"Transport: {package.transport.transport_type}\n"

    email_input += f"\nDay-by-day plan:\n" + "\n".join(itinerary.daily_plan)
    email_input += f"\n\nSummary: {itinerary.summary}"

    email_agent = create_email_agent()
    with trace("Tripopotamus — Email Generation"):
        result = await Runner.run(email_agent, email_input)

    email_content: EmailContent = result.final_output
    yield render_email_html(email_content)


# ══════════════════════════════════════════════════════════════════════════════
#  Gradio UI
# ══════════════════════════════════════════════════════════════════════════════

today = date.today()
default_check_in = (today + timedelta(days=30)).strftime("%Y-%m-%d")
default_check_out = (today + timedelta(days=33)).strftime("%Y-%m-%d")

with gr.Blocks(css=CSS, title="Tripopotamus – AI Travel Planner") as demo:

    # ── Persistent state ──────────────────────────────────────────────────────
    packages_data = gr.State({"within": [], "over": [], "budget": 0, "days": 0})
    itinerary_data = gr.State(None)

    # ── Header ────────────────────────────────────────────────────────────────
    gr.HTML("""
    <div class="tp-header">
        <h1>🦛 TRIPOPOTAMUS</h1>
        <p>AI-Powered End-to-End Travel Planner</p>
    </div>
    """)

    # ── Step 1 · Trip Details ─────────────────────────────────────────────────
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

        # Hidden textboxes receive values from the HTML date pickers below
        check_in_in = gr.Textbox(value=default_check_in, elem_id="check_in_hidden", visible=False)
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
                value=2,
                minimum=1,
                maximum=20,
                precision=0,
                scale=1,
            )

        budget_in = gr.Slider(
            label="Total Trip Budget (USD)",
            minimum=500,
            maximum=50000,
            step=100,
            value=3000,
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
            plan_btn = gr.Button("✈️  Find My Perfect Trip", variant="primary", size="lg", scale=3)
            clear_btn = gr.Button("🗑️  Clear", variant="secondary", size="lg", scale=1)
        plan_status = gr.HTML()

    # ── Step 2 · Package Selection ────────────────────────────────────────────
    with gr.Group(elem_classes="tp-card", visible=False) as packages_section:
        gr.HTML('<div class="tp-section-title">🧳 Step 2 — Choose Your Package</div>')
        packages_html = gr.HTML()

        with gr.Row():
            tier_radio = gr.Radio(
                choices=["cheap", "medium", "luxury"],
                label="Select Package Tier",
                info="Choose the tier that suits your style and budget.",
            )
            select_btn = gr.Button("🗓️  Build My Itinerary →", variant="primary", scale=0)

    # ── Step 3 · Itinerary Dashboard ──────────────────────────────────────────
    with gr.Group(elem_classes="tp-card", visible=False) as dashboard_section:
        gr.HTML('<div class="tp-section-title">🗺️ Step 3 — Your Travel Dashboard</div>')
        dashboard_html = gr.HTML()

        gr.HTML('<div style="height:1.5rem;"></div>')
        gr.HTML('<div class="tp-section-title">📧 Step 4 — Get Your Itinerary by Email</div>')
        with gr.Row():
            email_btn = gr.Button("📧  Generate Email Preview", variant="secondary", scale=0)
        email_html = gr.HTML()

    # ── Event wiring ──────────────────────────────────────────────────────────
    plan_btn.click(
        fn=run_planning_pipeline,
        inputs=[
            destination_in, origin_in, check_in_in, check_out_in,
            travelers_in, budget_in, preferences_in,
        ],
        outputs=[
            packages_data,
            packages_html,
            packages_section,
            dashboard_section,
            plan_status,
        ],
    )

    select_btn.click(
        fn=generate_itinerary,
        inputs=[tier_radio, packages_data],
        outputs=[itinerary_data, dashboard_html, dashboard_section],
    )

    email_btn.click(
        fn=generate_email,
        inputs=[itinerary_data, packages_data],
        outputs=[email_html],
    )

    clear_btn.click(
        fn=lambda: (
            "", "", default_check_in, default_check_out,
            2, 3000, [],
            {"within": [], "over": [], "budget": 0, "days": 0},
            None,
            "", "", "",
            gr.update(visible=False),
            gr.update(visible=False),
        ),
        inputs=[],
        outputs=[
            destination_in, origin_in, check_in_in, check_out_in,
            travelers_in, budget_in, preferences_in,
            packages_data, itinerary_data,
            packages_html, dashboard_html, email_html,
            packages_section, dashboard_section,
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
    demo.launch(show_error=True)
