import asyncio
from dotenv import load_dotenv
from agents import Runner, trace

from pipeline.models import HotelRecommendation, ActivityRecommendation, ItineraryRecommendation
from pipeline.agent_handlers import (
    create_hotel_agent, create_activities_agent, create_itinerary_agent,
    create_flight_agent, create_transport_agent,
)
from pipeline.services import build_packages, display_all_packages, prompt_user_choice

load_dotenv()


async def run_travel_pipeline() -> None:
    destination = "Yellowstone National Park"
    days = 3
    budget = 300.0

    print(f"\nPlanning your trip to {destination} ({days} days, budget: ${budget:.0f}/day)...")

    origin = "New York, NY"
    num_travelers = 2

    # Creating agents
    hotel_agent = create_hotel_agent(destination, days)
    activities_agent = create_activities_agent(destination, days)
    flight_agent = create_flight_agent(origin, destination, days, num_travelers)
    transport_agent = create_transport_agent(destination, days)

    # Running all 4 agents in parallel
    with trace("Parallel Execution"):
        results = await asyncio.gather(
            Runner.run(hotel_agent, f"Destination: {destination}\nDays: {days}"),
            Runner.run(activities_agent, f"Destination: {destination}\nDays: {days}"),
            Runner.run(flight_agent, f"Origin: {origin}\nDestination: {destination}\nDays: {days}\nTravellers: {num_travelers}"),
            Runner.run(transport_agent, f"Destination: {destination}\nDays: {days}"),
        )

    hotels: list[HotelRecommendation] = results[0].final_output
    activities: list[ActivityRecommendation] = results[1].final_output
    flights = results[2].final_output
    transports = results[3].final_output

    # Assembling and classifying packages
    within_budget, over_budget = build_packages(hotels, activities, flights, transports, days, budget, num_travelers)

    # Displaying all packages to the user
    display_all_packages(within_budget, over_budget, budget)

    # User picks a package
    selected_package = prompt_user_choice(within_budget, over_budget, budget)

    if selected_package is None:
        print("\nPlease adjust your budget and try again. Goodbye! 👋")
        return

    print(f"\nGreat! Building your itinerary for the {selected_package.tier} package...")

    # Running the itinerary agent for the selected package only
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

    # Printing the final itinerary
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