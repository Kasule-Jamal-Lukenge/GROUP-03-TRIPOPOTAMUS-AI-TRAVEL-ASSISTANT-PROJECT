import asyncio
from dotenv import load_dotenv
from agents import Runner, trace

from pipeline.models import HotelRecommendation, ActivityRecommendation, ItineraryRecommendation
from pipeline.agent_handlers import create_hotel_agent, create_activities_agent, create_itinerary_agent
from pipeline.services import build_packages, display_all_packages, prompt_user_choice

load_dotenv()


async def run_travel_pipeline() -> None:
    destination = "Yellowstone National Park"
    days = 3
    budget = 300.0

    print(f"\nPlanning your trip to {destination} ({days} days, budget: ${budget:.0f}/day)...")

    # 1. Create agents
    hotel_agent = create_hotel_agent(destination, days)
    activities_agent = create_activities_agent(destination, days)

    # 2. Run hotel + activity agents in parallel
    with trace("Parallel Execution"):
        results = await asyncio.gather(
            Runner.run(hotel_agent, f"Destination: {destination}\nDays: {days}"),
            Runner.run(activities_agent, f"Destination: {destination}\nDays: {days}"),
        )

    hotels: list[HotelRecommendation] = results[0].final_output
    activities: list[ActivityRecommendation] = results[1].final_output

    # 3. Assemble + classify packages
    within_budget, over_budget = build_packages(hotels, activities, days, budget)

    # 4. Display all packages to the user
    display_all_packages(within_budget, over_budget, budget)

    # 5. User picks a package
    selected_package = prompt_user_choice(within_budget, over_budget, budget)

    if selected_package is None:
        print("\nPlease adjust your budget and try again. Goodbye! 👋")
        return  # exit the pipeline gracefully

    print(f"\nGreat! Building your itinerary for the {selected_package.tier} package...")

    # 6. Run itinerary agent for the selected package only
    itinerary_input = f"""
Destination: {destination}
Days: {days}

Selected hotel:
- {selected_package.hotel.hotel_name} in {selected_package.hotel.location}
  ${selected_package.hotel.price_per_night}/night — {selected_package.hotel.description}

Selected activities:
{chr(10).join(
    f"- {a.activity_name} (${a.price}, {a.duration_hours}h) — {a.description}"
    for a in selected_package.activities
)}
"""

    itinerary_agent = create_itinerary_agent()
    with trace("Itinerary Generation"):
        itinerary_result = await Runner.run(itinerary_agent, itinerary_input)

    itinerary: ItineraryRecommendation = itinerary_result.final_output

    # 7. Print final itinerary
    print("\n" + "=" * 60)
    print("  YOUR ITINERARY")
    print("=" * 60)
    print(f"\nDestination : {itinerary.destination}")
    print(f"Total cost  : ${itinerary.total_cost:.0f}")
    print(f"\nDay-by-day plan:")
    for day in itinerary.daily_plan:
        print(f"  {day}")
    print(f"\nSummary:\n  {itinerary.summary}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(run_travel_pipeline())