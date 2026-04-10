from agents import Agent  # openai-agents SDK
from pipeline.models import HotelRecommendation


def create_hotel_agent(destination: str, days: int) -> Agent:
    return Agent(
        name="Hotel Agent",
        instructions=f"""
            You are a hotel recommendation specialist.
            Your job is to suggest hotels in {destination} for a {days}-day trip.

            Return a list of HotelRecommendation objects covering all three budget tiers:
            - cheap    : budget-friendly, basic amenities
            - medium   : mid-range comfort, good value
            - luxury   : premium experience, top amenities

            For each tier, provide at least one hotel with:
            - hotel_name       : name of the hotel
            - description      : brief description (1–2 sentences)
            - price_per_night  : nightly rate in USD
            - location         : neighbourhood or area within the destination
            - category         : one of "cheap", "medium", "luxury"
        """,
        output_type=list[HotelRecommendation],
    )