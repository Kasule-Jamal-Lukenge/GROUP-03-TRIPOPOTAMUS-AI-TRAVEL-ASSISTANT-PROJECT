from agents import Agent, WebSearchTool
from pipeline.models import TransportRecommendation


def create_transport_agent(destination: str, days: int) -> Agent:
    return Agent(
        name="Transport Agent",
        tools=[WebSearchTool()],
        instructions=f"""
            You are a local transportation specialist.
            Your job is to suggest local transport options in {destination} for a {days}-day trip.
            Use the web search tool to find real transport providers, rental companies,
            and current pricing available in {destination}.

            Return a list of TransportRecommendation objects covering all three budget tiers:
            - cheap    : public transit, shared shuttles, or on-foot exploration
            - medium   : economy rental car or rideshare apps
            - luxury   : private car service, SUV rental, or chauffeured transfers

            For each tier, provide one transport option with:
            - transport_type : short name for the mode (e.g. "Economy Rental Car", "Private Driver", "Park Shuttle")
            - description    : brief description of the experience (1–2 sentences)
            - price_per_day  : daily cost in USD (for the whole group, not per person)
            - category       : one of "cheap", "medium", "luxury"
        """,
        output_type=list[TransportRecommendation],
    )
