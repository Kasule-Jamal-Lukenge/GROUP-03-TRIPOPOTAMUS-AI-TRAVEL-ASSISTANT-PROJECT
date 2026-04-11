from typing import List, Tuple, Optional
from pipeline.models import (
    HotelRecommendation,
    ActivityRecommendation,
    FlightRecommendation,
    TransportRecommendation,
    TravelPackage,
)


def build_packages(
    hotels: List[HotelRecommendation],
    activities: List[ActivityRecommendation],
    flights: Optional[List[FlightRecommendation]],
    transports: Optional[List[TransportRecommendation]],
    days: int,
    total_budget: float,
    num_travelers: int = 1,
) -> Tuple[List[TravelPackage], List[TravelPackage]]:
    """
        Assemble one package per tier (cheap / medium / luxury).
        Each package pairs the best-value hotel, top 3 activities, a flight, and
        a transport option from the same tier, then classifies it as within or
        over the total_budget.

        Returns (within_budget_packages, over_budget_packages).
    """
    tiers = ["cheap", "medium", "luxury"]
    within_budget: List[TravelPackage] = []
    over_budget: List[TravelPackage] = []

    flights = flights or []
    transports = transports or []

    for tier in tiers:
        tier_hotels = [h for h in hotels if h.category == tier]
        tier_activities = [a for a in activities if a.category == tier]
        tier_flights = [f for f in flights if f.category == tier]
        tier_transports = [t for t in transports if t.category == tier]

        if not tier_hotels or not tier_activities:
            continue

        hotel = min(tier_hotels, key=lambda h: h.price_per_night)
        selected_activities = tier_activities[:3]
        flight = tier_flights[0] if tier_flights else None
        transport = tier_transports[0] if tier_transports else None

        hotel_cost = hotel.price_per_night * days
        activity_cost = sum(a.price for a in selected_activities) * num_travelers
        flight_cost = (flight.price_per_person * num_travelers) if flight else 0.0
        transport_cost = (transport.price_per_day * days) if transport else 0.0
        total_cost = round(hotel_cost + activity_cost + flight_cost + transport_cost, 2)

        package = TravelPackage(
            tier=tier,
            hotel=hotel,
            activities=selected_activities,
            flight=flight,
            transport=transport,
            total_cost=total_cost,
            within_budget=total_cost <= total_budget,
        )

        if package.within_budget:
            within_budget.append(package)
        else:
            over_budget.append(package)

    return within_budget, over_budget
