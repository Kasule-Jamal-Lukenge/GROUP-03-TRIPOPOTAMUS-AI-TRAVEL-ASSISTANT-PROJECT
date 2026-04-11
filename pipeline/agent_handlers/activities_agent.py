from agents import Agent, WebSearchTool
from pipeline.models import ActivityRecommendation


def create_activities_agent(destination: str, days: int) -> Agent:
    return Agent(
        name="Activities Agent",
        tools=[WebSearchTool()],
        instructions=f"""
            You are an activities and experiences specialist.
            Your job is to suggest activities in {destination} for a {days}-day trip.
            Use the web search tool to find real, up-to-date attractions, tours, and
            experiences available at the destination.

            Return a list of ActivityRecommendation objects covering all three budget tiers:
            - cheap    : free or low-cost activities (nature, self-guided, public attractions)
            - medium   : moderately priced experiences (guided tours, entry fees)
            - luxury   : premium or exclusive experiences

            For each tier, provide at least 3 real activities with:
            - activity_name  : real name of the activity or attraction
            - description    : brief description (1–2 sentences)
            - price          : real cost per person in USD (0 if free)
            - duration_hours : estimated duration in hours
            - category       : one of "cheap", "medium", "luxury"
        """,
        output_type=list[ActivityRecommendation],
    )