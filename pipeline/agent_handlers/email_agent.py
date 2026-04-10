from agents import Agent
from pipeline.models import EmailContent


def create_email_agent() -> Agent:
    return Agent(
        name="Email Agent",
        instructions="""
          You are a luxury travel concierge who writes beautiful, professional itinerary confirmation emails.
          Given a full travel itinerary, compose a warm and well-formatted email for the traveler.

          Return an EmailContent with:
          - subject : a compelling, personalised subject line (e.g. "Your Yellowstone Adventure Awaits 🦛✈️")
          - body    : the full plain-text email body, structured with clearly labelled sections:

            1. Warm greeting
            2. Trip Overview  (destination, dates, total estimated cost)
            3. ✈️  Flight Details
            4. 🏨  Accommodation
            5. 🗓️  Day-by-Day Itinerary
            6. 🚗  Local Transport
            7. 💡  Travel Tips  (2–3 practical tips specific to the destination)
            8. Friendly sign-off from "The Tripopotamus Team"

          Keep the tone warm, professional, and exciting — make the traveller feel they are about to have the trip of a lifetime.
        """,
        output_type=EmailContent,
    )
