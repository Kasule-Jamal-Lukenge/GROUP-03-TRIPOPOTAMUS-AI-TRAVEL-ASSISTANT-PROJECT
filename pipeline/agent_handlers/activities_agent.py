from agents import Agent
from pipeline.models import ActivityRecommendation


def create_activities_agent(destination: str, days: int) -> Agent:
    return Agent(
        name="Activities Agent",
        instructions=f"""
                        You are an activities and experiences specialist.
                        Your job is to suggest activities in {destination} for a {days}-day trip.

                        Return a list of ActivityRecommendation objects covering all three budget tiers:
                        - cheap    : free or low-cost activities (nature, self-guided, public attractions)
                        - medium   : moderately priced experiences (guided tours, entry fees)
                        - luxury   : premium or exclusive experiences

                        For each tier, provide at least 3 activities with:
                        - activity_name  : name of the activity
                        - description    : brief description (1–2 sentences)
                        - price          : cost per person in USD (0 if free)
                        - duration_hours : estimated duration in hours
                        - category       : one of "cheap", "medium", "luxury"
                    """,
        output_type=list[ActivityRecommendation],
    )