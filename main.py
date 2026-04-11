import asyncio
from dotenv import load_dotenv
from agents import Runner, trace

from pipeline.models import ItineraryRecommendation
from pipeline.agent_handlers import (
    create_hotel_agent, create_activities_agent, create_itinerary_agent,
    create_flight_agent, create_transport_agent, create_constraint_agent,
)
from pipeline.services import display_all_packages, prompt_user_choice
from pipeline.memory import init_db, get_session, save_trip

load_dotenv()
init_db()

async def run_travel_pipeline() -> None:
    destination  = "Yellowstone National Park"
    origin       = "New York, NY"
    days         = 3
    total_budget = 3000.0
    num_travelers = 2
    preferences  = ["Nature & Wildlife", "Adventure & Outdoor"]
    user_id      = "cli_user"

    session = get_session(user_id)

    print(f"\nPlanning your trip to {destination} ({days} days, budget: ${total_budget:,.0f} total)...")

    # Running all 4 agents in parallel
    hotel_agent     = create_hotel_agent(destination, days)
    activities_agent = create_activities_agent(destination, days)
    flight_agent    = create_flight_agent(origin, destination, days, num_travelers)
    transport_agent = create_transport_agent(destination, days)

    print("Running Flight, Hotel, Activities and Transport agents in parallel...")
    with trace("Parallel Execution"):
        results = await asyncio.gather(
            Runner.run(hotel_agent,      f"Destination: {destination}\nDays: {days}", session=session),
            Runner.run(activities_agent, f"Destination: {destination}\nDays: {days}"),
            Runner.run(flight_agent,     f"Origin: {origin}\nDestination: {destination}\nDays: {days}\nTravellers: {num_travelers}"),
            Runner.run(transport_agent,  f"Destination: {destination}\nDays: {days}"),
        )

    hotels     = results[0].final_output
    activities = results[1].final_output
    flights    = results[2].final_output
    transports = results[3].final_output

    # Assembling and optimising packages via the Constraint Agent
    print("Running Constraint Agent to assemble optimised packages...")
    constraint_agent, constraint_input = create_constraint_agent(
        hotels, activities, flights, transports,
        days, total_budget, num_travelers, preferences,
    )
    with trace("Constraint Agent"):
        constraint_result = await Runner.run(constraint_agent, constraint_input)

    all_packages = constraint_result.final_output
    within_budget = [p for p in all_packages if p.within_budget]
    over_budget   = [p for p in all_packages if not p.within_budget]

    # Displaying packages and letting the user pick
    display_all_packages(within_budget, over_budget, total_budget)
    selected_package = prompt_user_choice(within_budget, over_budget, total_budget)

    if selected_package is None:
        print("\nPlease adjust your budget and try again. Goodbye! 👋")
        return

    print(f"\nGreat! Building your itinerary for the {selected_package.tier} package...")

    # Running the Itinerary Agent
    flight_lines = ""
    if selected_package.flight:
        f = selected_package.flight
        flight_lines = (
            f"\nFlight: {f.airline} | {f.departure_airport} → {f.arrival_airport}"
            f" | departs {f.departure_time} | ${f.price_per_person:.0f}/person"
        )

    transport_lines = ""
    if selected_package.transport:
        t = selected_package.transport
        transport_lines = f"\nTransport: {t.transport_type} | {t.description} | ${t.price_per_day:.0f}/day"

    itinerary_input = (
        f"Destination: {destination}\n"
        f"Days: {days}\n"
        f"Travellers: {num_travelers}\n"
        f"\nSelected hotel:\n"
        f"  - {selected_package.hotel.hotel_name} in {selected_package.hotel.location}, "
        f"${selected_package.hotel.price_per_night:.0f}/night — {selected_package.hotel.description}"
        f"{flight_lines}"
        f"\nActivities:\n"
        + "\n".join(
            f"  - {a.activity_name} (${a.price:.0f}/person, {a.duration_hours:.0f}h) — {a.description}"
            for a in selected_package.activities
        )
        + transport_lines
    )

    itinerary_agent = create_itinerary_agent()
    with trace("Itinerary Generation"):
        itinerary_result = await Runner.run(itinerary_agent, itinerary_input, session=session)

    itinerary: ItineraryRecommendation = itinerary_result.final_output

    # Persisting the trip
    check_in_str  = ""
    check_out_str = ""
    save_trip(
        user_id=user_id,
        destination=destination,
        origin=origin,
        check_in=check_in_str,
        check_out=check_out_str,
        num_travelers=num_travelers,
        total_budget=total_budget,
        preferences=preferences,
        selected_tier=selected_package.tier,
        hotel_name=selected_package.hotel.hotel_name,
        hotel_location=selected_package.hotel.location,
        total_cost=itinerary.total_cost,
    )

    # will be printing the final itinerary
    print("\n" + "=" * 60)
    print("  YOUR ITINERARY")
    print("=" * 60)
    print(f"\nDestination : {itinerary.destination}")
    print(f"Total cost  : ${itinerary.total_cost:,.0f}")
    print(f"\nDay-by-day plan:")
    for day in itinerary.daily_plan:
        print(f"  {day}")
    print(f"\nSummary:\n  {itinerary.summary}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(run_travel_pipeline())
