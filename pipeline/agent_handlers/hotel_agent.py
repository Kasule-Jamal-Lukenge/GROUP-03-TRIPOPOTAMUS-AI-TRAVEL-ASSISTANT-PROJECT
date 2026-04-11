from agents import Agent, WebSearchTool
from pipeline.models import HotelRecommendation
from pipeline.tools import search_hotels


def create_hotel_agent(destination: str, days: int) -> Agent:
    return Agent(
        name="Hotel Agent",
        tools=[search_hotels, WebSearchTool()],
        instructions=f"""
            You are a hotel recommendation specialist.
            Use the search_hotels tool to find REAL hotels in {destination} for a {days}-day trip.
            Call the tool with destination="{destination}" to retrieve hotel names, addresses, and star ratings
            from Geoapify (sourced from OpenStreetMap).

            Using the results returned by the tool, build a list of HotelRecommendation objects
            covering all three budget tiers:
            - cheap    : hostels, motels, or low-star hotels (1–2 stars)
            - medium   : mid-range hotels (3 stars)
            - luxury   : upscale or boutique hotels (4–5 stars)

            For each tier, provide at least one real hotel with:
            - hotel_name       : real name exactly as returned by the tool
            - description      : brief description (1–2 sentences) based on the listing
            - price_per_night  : realistic estimated nightly rate in USD for that star level
            - location         : address or area returned by the tool
            - category         : one of "cheap", "medium", "luxury"
        """,
        output_type=list[HotelRecommendation],
    )
