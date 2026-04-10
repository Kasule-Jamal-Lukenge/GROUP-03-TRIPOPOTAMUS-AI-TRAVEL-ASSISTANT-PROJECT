from agents import Agent
from pipeline.models import ItineraryRecommendation


def create_itinerary_agent() -> Agent:
    return Agent(
        name="Itinerary Agent",
        instructions="""
            You are a travel itinerary planner.
            Given a selected hotel and a list of activities, build a day-by-day itinerary.

            Return an ItineraryRecommendation with:
            - destination  : name of the destination
            - total_cost   : total estimated cost (hotel + activities combined)
            - daily_plan   : list of strings, one entry per day (e.g. "Day 1: ...")
            - summary      : a short, friendly 2–3 sentence summary of the trip
        """,
        output_type=ItineraryRecommendation,
    )