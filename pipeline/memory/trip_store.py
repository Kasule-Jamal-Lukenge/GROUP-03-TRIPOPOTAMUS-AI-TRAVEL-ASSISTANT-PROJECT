import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any

from pipeline.memory.session import DB_PATH


def init_db() -> None:
    """Create all required tables on first run."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id             TEXT PRIMARY KEY,
                display_name        TEXT,
                frequent_destinations TEXT DEFAULT '[]',
                preferred_tier      TEXT,
                last_active         TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS trips (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         TEXT NOT NULL,
                destination     TEXT,
                origin          TEXT,
                check_in        TEXT,
                check_out       TEXT,
                num_travelers   INTEGER,
                total_budget    REAL,
                preferences     TEXT DEFAULT '[]',
                selected_tier   TEXT,
                hotel_name      TEXT,
                hotel_location  TEXT,
                total_cost      REAL,
                status          TEXT DEFAULT 'planned',
                created_at      TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES user_profiles(user_id)
            )
        """)
        conn.commit()


def upsert_user(user_id: str, destination: str, tier: str, display_name: str = "") -> None:
    """Create or update a user profile, updating frequent destinations."""
    # Deriving a readable display name when none is provided
    if not display_name:
        display_name = user_id.split("@")[0].replace(".", " ").replace("_", " ").title()

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT frequent_destinations, preferred_tier FROM user_profiles WHERE user_id = ?",
            (user_id,),
        ).fetchone()

        if row:
            freq = json.loads(row[0] or "[]")
            if destination not in freq:
                freq.append(destination)
            conn.execute(
                """UPDATE user_profiles
                   SET display_name = ?, frequent_destinations = ?, preferred_tier = ?, last_active = ?
                   WHERE user_id = ?""",
                (display_name, json.dumps(freq[-10:]), tier, datetime.now().isoformat(), user_id),
            )
        else:
            conn.execute(
                """INSERT INTO user_profiles
                   (user_id, display_name, frequent_destinations, preferred_tier, last_active)
                   VALUES (?, ?, ?, ?, ?)""",
                (user_id, display_name, json.dumps([destination]), tier, datetime.now().isoformat()),
            )
        conn.commit()


def save_trip(
    user_id: str,
    destination: str,
    origin: str,
    check_in: str,
    check_out: str,
    num_travelers: int,
    total_budget: float,
    preferences: list,
    selected_tier: str,
    hotel_name: str,
    hotel_location: str,
    total_cost: float,
    display_name: str = "",
) -> int:
    """Persist a planned trip and return its row ID."""
    upsert_user(user_id, destination, selected_tier, display_name)
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """INSERT INTO trips
               (user_id, destination, origin, check_in, check_out, num_travelers,
                total_budget, preferences, selected_tier, hotel_name, hotel_location, total_cost)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, destination, origin, check_in, check_out, num_travelers,
             total_budget, json.dumps(preferences), selected_tier,
             hotel_name, hotel_location, total_cost),
        )
        conn.commit()
        return cursor.lastrowid


def get_trips(user_id: str) -> List[Dict[str, Any]]:
    """Return all trips for a user, newest first."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM trips WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
    trips = []
    for row in rows:
        t = dict(row)
        t["preferences"] = json.loads(t.get("preferences") or "[]")
        trips.append(t)
    return trips


def get_upcoming_trips(user_id: str) -> List[Dict[str, Any]]:
    """Return future planned trips for a user, ordered by check-in date."""
    today = datetime.now().strftime("%Y-%m-%d")
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT * FROM trips
               WHERE user_id = ? AND check_in >= ? AND status = 'planned'
               ORDER BY check_in ASC""",
            (user_id, today),
        ).fetchall()
    trips = []
    for row in rows:
        t = dict(row)
        t["preferences"] = json.loads(t.get("preferences") or "[]")
        trips.append(t)
    return trips

# will be defining colours for the packages
TIER_COLORS = {
    "cheap":  {"bg": "#D1FAE5", "text": "#065F46", "border": "#6EE7B7"},
    "medium": {"bg": "#DBEAFE", "text": "#1E40AF", "border": "#93C5FD"},
    "luxury": {"bg": "#EDE9FE", "text": "#5B21B6", "border": "#C4B5FD"},
}


def render_trips_html(trips: List[Dict[str, Any]], section_title: str) -> str:
    if not trips:
        return f'<div style="color:#94A3B8;font-size:0.875rem;padding:1rem 0;">{section_title}: none yet.</div>'

    cards = ""
    for t in trips:
        tier   = t.get("selected_tier", "medium")
        colors = TIER_COLORS.get(tier, TIER_COLORS["medium"])
        prefs  = ", ".join(t.get("preferences", [])) or "—"
        nights = ""
        try:
            from datetime import date
            d1 = date.fromisoformat(t["check_in"])
            d2 = date.fromisoformat(t["check_out"])
            nights = f"{(d2 - d1).days} nights"
        except Exception:
            nights = ""

        cards += f"""
        <div style="background:white;border-radius:12px;padding:1.25rem 1.5rem;
                    margin-bottom:0.85rem;box-shadow:0 2px 8px rgba(0,0,0,0.06);
                    border-left:4px solid {colors['border']};">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.5rem;">
                <div>
                    <div style="font-size:1rem;font-weight:700;color:#0F172A;">
                        📍 {t.get('destination', '—')}
                    </div>
                    <div style="font-size:0.8rem;color:#64748B;margin-top:0.2rem;">
                        {t.get('check_in','—')} → {t.get('check_out','—')}
                        {f'&nbsp;·&nbsp; {nights}' if nights else ''}
                        &nbsp;·&nbsp; {t.get('num_travelers','?')} traveller(s)
                    </div>
                </div>
                <span style="background:{colors['bg']};color:{colors['text']};
                             padding:0.25rem 0.75rem;border-radius:9999px;
                             font-size:0.72rem;font-weight:700;text-transform:uppercase;
                             letter-spacing:0.08em;">
                    {tier}
                </span>
            </div>
            <div style="margin-top:0.85rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:0.5rem;">
                <div style="font-size:0.8rem;color:#374151;">
                    <span style="color:#94A3B8;font-weight:600;font-size:0.7rem;text-transform:uppercase;">Hotel</span><br/>
                    {t.get('hotel_name','—')}
                </div>
                <div style="font-size:0.8rem;color:#374151;">
                    <span style="color:#94A3B8;font-weight:600;font-size:0.7rem;text-transform:uppercase;">Total Cost</span><br/>
                    ${t.get('total_cost', 0):,.0f}
                </div>
                <div style="font-size:0.8rem;color:#374151;">
                    <span style="color:#94A3B8;font-weight:600;font-size:0.7rem;text-transform:uppercase;">Preferences</span><br/>
                    {prefs}
                </div>
            </div>
        </div>"""

    return f"""
    <div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;
                letter-spacing:0.12em;color:#94A3B8;margin-bottom:0.75rem;">
        {section_title}
    </div>
    {cards}"""
