from agents import Agent, WebSearchTool
from pipeline.models import FlightRecommendation


def create_flight_agent(origin: str, destination: str, days: int, num_travelers: int) -> Agent:
    return Agent(
        name="Flight Agent",
        tools=[WebSearchTool()],
        instructions=f"""
            You are a flight recommendation specialist.
            Your job is to suggest round-trip flights from {origin} to {destination} for {num_travelers} traveler(s) on a {days}-day trip.
            Use the web search tool to find real airlines, current routes, and realistic
            pricing between {origin} and {destination}.

            Return a list of FlightRecommendation objects covering all three budget tiers:
            - cheap    : budget airlines, basic economy, possible layovers or red-eyes
            - medium   : standard full-service airlines, economy or premium economy
            - luxury   : business class or first class on a premium airline

            For each tier, provide one flight option with:
            - airline           : name of the airline (e.g. "Delta Airlines")
            - departure_airport : origin airport code and city (e.g. "JFK – New York")
            - arrival_airport   : destination airport code and city (e.g. "YNP – West Yellowstone")
            - departure_time    : outbound departure time (e.g. "06:45 AM")
            - arrival_time      : outbound arrival time (e.g. "09:30 AM")
            - price_per_person  : round-trip cost per person in USD
            - duration_hours    : one-way flight duration in hours
            - category          : one of "cheap", "medium", "luxury"
        """,
        output_type=list[FlightRecommendation],
    )
