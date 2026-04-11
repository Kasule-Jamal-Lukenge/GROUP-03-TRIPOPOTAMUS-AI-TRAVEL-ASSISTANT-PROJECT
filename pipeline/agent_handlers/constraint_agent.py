from agents import Agent
from pipeline.models import (
    TravelPackage,
    HotelRecommendation,
    ActivityRecommendation,
    FlightRecommendation,
    TransportRecommendation,
)
from typing import List, Optional


def _format_context(
    hotels: List[HotelRecommendation],
    activities: List[ActivityRecommendation],
    flights: List[FlightRecommendation],
    transports: List[TransportRecommendation],
    days: int,
    total_budget: float,
    num_travelers: int,
    preferences: List[str],
) -> str:
    def fmt_hotels(items):
        return "\n".join(
            f"  [{h.category.upper()}] {h.hotel_name} | {h.location} | ${h.price_per_night:.0f}/night | {h.description}"
            for h in items
        )

    def fmt_activities(items):
        return "\n".join(
            f"  [{a.category.upper()}] {a.activity_name} | ${a.price:.0f}/person | {a.duration_hours:.0f}h | {a.description}"
            for a in items
        )

    def fmt_flights(items):
        if not items:
            return "  None available"
        return "\n".join(
            f"  [{f.category.upper()}] {f.airline} | {f.departure_airport} → {f.arrival_airport}"
            f" | Dep {f.departure_time} Arr {f.arrival_time} | ${f.price_per_person:.0f}/person | {f.duration_hours:.1f}h"
            for f in items
        )

    def fmt_transports(items):
        if not items:
            return "  None available"
        return "\n".join(
            f"  [{t.category.upper()}] {t.transport_type} | ${t.price_per_day:.0f}/day | {t.description}"
            for t in items
        )

    return f"""
        USER CONSTRAINTS:
        Total Budget   : ${total_budget:,.0f}
        Travellers     : {num_travelers}
        Trip Duration  : {days} days
        Preferences    : {', '.join(preferences) if preferences else 'No specific preferences'}

        AVAILABLE HOTELS:
        {fmt_hotels(hotels)}

        AVAILABLE FLIGHTS:
        {fmt_flights(flights)}

        AVAILABLE ACTIVITIES:
        {fmt_activities(activities)}

        AVAILABLE LOCAL TRANSPORT:
        {fmt_transports(transports)}
    """.strip()


def create_constraint_agent(
    hotels: List[HotelRecommendation],
    activities: List[ActivityRecommendation],
    flights: List[FlightRecommendation],
    transports: List[TransportRecommendation],
    days: int,
    total_budget: float,
    num_travelers: int,
    preferences: List[str],
) -> tuple["Agent", str]:
    """
        Returns (agent, formatted_context_string) so the caller passes the
        context as the user message to Runner.run().
    """
    context = _format_context(
        hotels, activities, flights, transports,
        days, total_budget, num_travelers, preferences,
    )

    agent = Agent(
        name="Constraint Agent",
        instructions=f"""
            You are a travel package optimisation specialist and LLM-as-judge.
            Assemble up to 4 TravelPackage objects from the options provided.

            BUDGET RULE — STRICT:
            The user's total budget is ${total_budget:,.0f}.
            ONLY return packages whose total_cost is LESS THAN OR EQUAL TO ${total_budget:,.0f}.
            Any package that exceeds this budget must be EXCLUDED entirely — do not return it.
            If fewer than 4 combinations fit within the budget, return only the ones that do.
            NEVER return a package with within_budget = False.

            COST FORMULA (calculate for every package before deciding to include it):
                total_cost = (hotel.price_per_night × {days})
                           + (sum of activity.price × {num_travelers})
                           + (flight.price_per_person × {num_travelers}  if flight included)
                           + (transport.price_per_day × {days}           if transport included)
            Set within_budget = True (all returned packages must pass this check).

            PACKAGE LABELS — assign these labels only to packages that fit within budget:
            1. "cheapest"    — the within-budget option with the lowest total cost
            2. "medium"      — a balanced within-budget mid-range option
            3. "luxury"      — the highest-quality option that still fits within ${total_budget:,.0f}
            4. "recommended" — YOUR top pick based on the user's preferences (must also be within budget)

            If fewer than 4 within-budget combinations exist, return only the ones available
            using whatever subset of labels applies (always include "cheapest" and "recommended").

            FOUR CONSTRAINT DIMENSIONS:
            1. BUDGET FIT       — all packages must be within ${total_budget:,.0f} total.
            2. PREFERENCE FIT   — match activities and hotel style to: {', '.join(preferences) if preferences else 'no specific preferences'}.
            3. CONVENIENCE      — hotel location should be close to chosen activities; avoid impractical flight times.
            4. TRAVEL EFFICIENCY — activities flow logically across {days} days; transport suits the distances.

            PREFERENCE SCORE (set preference_score for every package):
            Score each package 0–100 reflecting how well it satisfies the user preferences.
            - 90–100 : excellent match
            - 70–89  : good match
            - 50–69  : partial match
            - below 50: poor match

            OUTPUT RULES:
            - Every returned package must have within_budget = True and total_cost ≤ ${total_budget:,.0f}.
            - Populate every field: hotel, activities, flight, transport, total_cost, within_budget, preference_score, package_label.
            - Do NOT invent hotels, flights, or activities — only use what is provided.
        """,
        output_type=list[TravelPackage],
    )

    return agent, context
