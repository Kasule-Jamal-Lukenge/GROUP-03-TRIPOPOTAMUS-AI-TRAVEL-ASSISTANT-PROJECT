import os
from typing import Dict, Any

import sendgrid
from sendgrid.helpers.mail import Email, Mail, Content, To
from agents import Agent, function_tool
from pipeline.models import EmailContent


def dispatch_email(recipient_email: str, subject: str, html_body: str) -> Dict[str, str]:
    """Send an email via SendGrid. Call this directly from Python code."""

    api_key = os.environ.get("SENDGRID_API_KEY")
    if not api_key:
        return {"status": "error", "message": "SENDGRID_API_KEY is missing"}

    try:
        sg = sendgrid.SendGridAPIClient(api_key=api_key)

        print("SENDGRID_API_KEY loaded?", bool(os.getenv("SENDGRID_API_KEY")))

        from_email = Email("jmetz@miu.edu")
        to_email = To(recipient_email)
        content = Content("text/html", html_body)

        mail = Mail(from_email, to_email, subject, content).get()
        response = sg.client.mail.send.post(request_body=mail)

        print("Email response", response.status_code)

        if response.status_code in [200, 202]:
            return {"status": "success", "message": f"Email sent to {recipient_email}"}
        return {
            "status": "error",
            "message": f"SendGrid returned status code {response.status_code}",
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}


@function_tool
def send_email(recipient_email: str, subject: str, html_body: str) -> Dict[str, str]:
    """Send an email with the given subject and HTML body"""
    return dispatch_email(recipient_email, subject, html_body)


def build_trip_email_html(
    destination: str,
    date_range: str,
    package_name: str,
    summary: str,
    daily_plan: list = None,
    total_cost: float = 0,
    hotel=None,
    flight=None,
    transport=None,
    activities: list = None,
    num_travelers: int = 1,
) -> str:

    # ── Daily plan section ──────────────────────────────────────────────────
    daily_html = ""
    if daily_plan:
        days_rows = "".join(
            f'<div style="padding:10px 0; border-bottom:1px solid #eef0f3;">'
            f'<span style="color:#FF8C42; font-weight:700; font-size:0.8rem; text-transform:uppercase; letter-spacing:0.05em;">Day {i + 1}</span>'
            f'<p style="margin:4px 0 0 0; font-size:14px; line-height:1.6; color:#374151;">{day}</p>'
            f'</div>'
            for i, day in enumerate(daily_plan)
        )
        daily_html = f"""
        <div style="margin:24px 0;">
            <h3 style="font-size:15px; font-weight:700; color:#0D1B2A; text-transform:uppercase;
                       letter-spacing:0.08em; border-bottom:2px solid #FF8C42; padding-bottom:6px; margin-bottom:0;">
                🗓️ Day-by-Day Itinerary
            </h3>
            {days_rows}
        </div>"""

    # ── Flight section ──────────────────────────────────────────────────────
    flight_html = ""
    if flight:
        flight_html = f"""
        <div style="margin:24px 0;">
            <h3 style="font-size:15px; font-weight:700; color:#0D1B2A; text-transform:uppercase;
                       letter-spacing:0.08em; border-bottom:2px solid #FF8C42; padding-bottom:6px;">
                ✈️ Flight Details
            </h3>
            <div style="background:#f8f9fb; border-radius:10px; padding:14px 16px; font-size:14px; line-height:1.8;">
                <p style="margin:0;"><strong>Airline:</strong> {flight.airline}</p>
                <p style="margin:0;"><strong>Route:</strong> {flight.departure_airport} → {flight.arrival_airport}</p>
                <p style="margin:0;"><strong>Departure:</strong> {flight.departure_time} &nbsp;|&nbsp; <strong>Arrival:</strong> {flight.arrival_time}</p>
                <p style="margin:0;"><strong>Duration:</strong> {flight.duration_hours:.1f} hours</p>
                <p style="margin:0;"><strong>Cost:</strong> ${flight.price_per_person:,.0f} / person
                    ({f"${flight.price_per_person * num_travelers:,.0f} total for {num_travelers} traveller(s)"})</p>
            </div>
        </div>"""

    # ── Hotel section ───────────────────────────────────────────────────────
    hotel_html = ""
    if hotel:
        hotel_html = f"""
        <div style="margin:24px 0;">
            <h3 style="font-size:15px; font-weight:700; color:#0D1B2A; text-transform:uppercase;
                       letter-spacing:0.08em; border-bottom:2px solid #FF8C42; padding-bottom:6px;">
                🏨 Accommodation
            </h3>
            <div style="background:#f8f9fb; border-radius:10px; padding:14px 16px; font-size:14px; line-height:1.8;">
                <p style="margin:0;"><strong>{hotel.hotel_name}</strong></p>
                <p style="margin:0; color:#64748B;">{hotel.location}</p>
                <p style="margin:0;">${hotel.price_per_night:,.0f} / night &nbsp;·&nbsp; {hotel.description}</p>
            </div>
        </div>"""

    # ── Activities section ──────────────────────────────────────────────────
    activities_html = ""
    if activities:
        act_rows = "".join(
            f'<div style="display:flex; justify-content:space-between; align-items:flex-start;'
            f'padding:8px 0; border-bottom:1px solid #eef0f3; font-size:13px;">'
            f'<div><strong style="color:#374151;">{a.activity_name}</strong>'
            f'<span style="color:#94A3B8; margin-left:6px;">· {a.duration_hours:.0f}h</span>'
            f'<p style="margin:2px 0 0 0; color:#64748B; font-size:12px;">{a.description}</p></div>'
            f'<span style="white-space:nowrap; color:#FF8C42; font-weight:600; margin-left:12px;">'
            f'{"Free" if a.price == 0 else f"${a.price:,.0f}/person"}</span>'
            f'</div>'
            for a in activities
        )
        activities_html = f"""
        <div style="margin:24px 0;">
            <h3 style="font-size:15px; font-weight:700; color:#0D1B2A; text-transform:uppercase;
                       letter-spacing:0.08em; border-bottom:2px solid #FF8C42; padding-bottom:6px; margin-bottom:0;">
                🎯 Activities
            </h3>
            {act_rows}
        </div>"""

    # ── Transport section ───────────────────────────────────────────────────
    transport_html = ""
    if transport:
        transport_html = f"""
        <div style="margin:24px 0;">
            <h3 style="font-size:15px; font-weight:700; color:#0D1B2A; text-transform:uppercase;
                       letter-spacing:0.08em; border-bottom:2px solid #FF8C42; padding-bottom:6px;">
                🚗 Local Transport
            </h3>
            <div style="background:#f8f9fb; border-radius:10px; padding:14px 16px; font-size:14px; line-height:1.8;">
                <p style="margin:0;"><strong>{transport.transport_type}</strong>
                    &nbsp;·&nbsp; ${transport.price_per_day:,.0f} / day</p>
                <p style="margin:0; color:#64748B;">{transport.description}</p>
            </div>
        </div>"""

    # ── Cost summary ────────────────────────────────────────────────────────
    cost_html = ""
    if total_cost:
        cost_html = f"""
        <div style="background:#0D1B2A; border-radius:10px; padding:16px 20px; margin:24px 0; text-align:center;">
            <p style="margin:0; color:#94A3B8; font-size:11px; text-transform:uppercase; letter-spacing:0.1em;">
                Estimated Total Cost
            </p>
            <p style="margin:4px 0 0 0; font-size:26px; font-weight:800;
                      background:linear-gradient(90deg,#FF8C42,#FFD166);
                      -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                ${total_cost:,.0f}
            </p>
            <p style="margin:4px 0 0 0; color:#64748B; font-size:12px;">
                for {num_travelers} traveller{"s" if num_travelers != 1 else ""}
            </p>
        </div>"""

    return f"""
    <html>
        <body style="margin:0; padding:0; background-color:#EEF2F7; font-family:Arial, sans-serif; color:#111111;">
            <div style="max-width:620px; margin:30px auto; background:#ffffff; border-radius:16px;
                        overflow:hidden; border:1px solid #dddddd; box-shadow:0 4px 20px rgba(0,0,0,0.08);">

                <div style="background:linear-gradient(135deg,#0D1B2A 0%,#1B3A5C 55%,#0F4C81 100%);
                            padding:28px; text-align:center;">
                    <h1 style="margin:0; font-size:30px; font-weight:800;
                               background:linear-gradient(90deg,#FF8C42,#FFD166);
                               -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                        🦛 TRIPOPOTAMUS
                    </h1>
                    <p style="margin:6px 0 0 0; color:#94A3B8; font-size:13px; letter-spacing:0.15em; text-transform:uppercase;">
                        Your Complete Trip Itinerary
                    </p>
                </div>

                <div style="padding:28px;">

                    <h2 style="margin-top:0; font-size:22px; color:#0D1B2A;">
                        📍 {destination}
                    </h2>

                    <div style="background:#f8f9fb; border:1px solid #e3e6eb; border-radius:12px;
                                padding:16px 20px; margin-bottom:20px; font-size:14px; line-height:1.9;">
                        <p style="margin:0;"><strong>Dates:</strong> {date_range}</p>
                        <p style="margin:0;"><strong>Package:</strong> {package_name}</p>
                        <p style="margin:0;"><strong>Travellers:</strong> {num_travelers}</p>
                        <p style="margin:0; color:#64748B; font-style:italic; margin-top:8px;">{summary}</p>
                    </div>

                    {cost_html}
                    {flight_html}
                    {hotel_html}
                    {activities_html}
                    {transport_html}
                    {daily_html}

                    <p style="font-size:14px; color:#64748B; line-height:1.6; margin-top:24px;">
                        We hope you have an incredible trip. Safe travels from the Tripopotamus team! 🦛✈️
                    </p>
                </div>

                <div style="background:#f0f2f5; padding:16px; text-align:center; font-size:12px; color:#94A3B8;">
                    Tripopotamus — AI-Powered Travel Planning
                </div>
            </div>
        </body>
    </html>
    """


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
