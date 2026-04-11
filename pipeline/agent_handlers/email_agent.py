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
) -> str:
    return f"""
    <html>
        <body style="margin:0; padding:0; background-color:#f4f4f4; font-family:Arial, sans-serif; color:#111111;">
            <div style="max-width:600px; margin:30px auto; background:#ffffff; border-radius:16px; overflow:hidden; border:1px solid #dddddd;">

                <div style="background:#3f6278; padding:24px; text-align:center;">
                    <h1 style="margin:0; color:#ffffff; font-size:28px;">Tripopotamus</h1>
                    <p style="margin:8px 0 0 0; color:#f3f3f3; font-size:15px;">Your trip confirmation</p>
                </div>

                <div style="padding:28px;">
                    <h2 style="margin-top:0; font-size:22px; color:#111111;">Your trip is confirmed</h2>

                    <p style="font-size:16px; line-height:1.6;">
                        Thank you for using Tripopotamus. Here are your confirmed trip details:
                    </p>

                    <div style="background:#f8f9fb; border:1px solid #e3e6eb; border-radius:12px; padding:18px; margin:20px 0;">
                        <p style="margin:0 0 10px 0;"><strong>Destination:</strong> {destination}</p>
                        <p style="margin:0 0 10px 0;"><strong>Dates:</strong> {date_range}</p>
                        <p style="margin:0 0 10px 0;"><strong>Package:</strong> {package_name}</p>
                        <p style="margin:0;"><strong>Summary:</strong> {summary}</p>
                    </div>

                    <p style="font-size:15px; line-height:1.6; margin-bottom:0;">
                        We hope you have a great trip.
                    </p>
                </div>

                <div style="background:#f0f2f5; padding:16px; text-align:center; font-size:13px; color:#666666;">
                    Tripopotamus Travel Planner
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
