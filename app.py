from datetime import datetime
from multiprocessing import Value
from signal import strsignal
from typing import Any

import gradio as gr 
from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

LOGO_PATH = "assets/logo.png"
BACKGROUND_IMAGE_PATH = "assets/travel_bg.jpg"


class TripRequest(BaseModel):
    destination: str = Field(..., min_length = 2)
    travelers: int = Field(..., ge=1, le=20)
    budget: int = Field(..., ge=100, le=20000)
    date_from: str
    date_to: str
    email: EmailStr
    preferences: str = Field(default="")


    @field_validator("destination")
    @classmethod
    def validate_destination(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Destination is required.")
        return value

    @field_validator("date_from", "date_to")
    @classmethod
    def validate_date_format(cls, value: str) -> str:
        value = value.strip()
        try:
            datetime.strptime(value, "%d/%m/%Y")
        except ValueError:
            raise ValueError("Dates must use dd/mm/yyyy format.")
        return value

    @field_validator("preferences")
    @classmethod
    def normalize_preferences(cls, value: str) -> str:
        return value.strip()

    
    @field_validator("date_to")
    @classmethod
    def validate_date_order(cls, value: str, info: Any) -> str:
        data = info.data
        start_raw = data.get("date_from")
        if start_raw:
            start_date = datetime.strptime(start_raw,"%d/%m/%Y")
            end_date = datetime.strptime(value, "%d/%m/%Y")
            if end_date < start_date:
                raise ValueError("Date To Must be the same as or after Date From")
        return value

    

class TripPackage(BaseModel):
    option_number: int
    destination: str
    start_date: str
    end_date: str
    summary: str

class DashboardTrip(BaseModel):
    destination: str
    date_range: str
    summary: str


###Add mock UI layer helpers here




####Add event handlers
def generate_recommendations(
    destination: str,
    travelers: int,
    budget: int,
    date_from: str,
    date_to: str,
    email: str,
    preferences: str,
):
    try: 
        request= TripRequest(
            destination=destination,
            travelers=travelers,
            budget=budget,
            date_from=date_from,
            date_to=date_to,
            email=email,
            preferences=preferences,
        )
    except ValidationError as exc:
        first_error = exc.errors()[0]
        return (
            gr.update(value=f"Input error: {first_error['msg']}"),
            [],
            gr.update(value=""),
        )
    
    packages = build_mock_packages(request)
    recommendations= format_packages_for_display(packages)
    return recommendations, [pkg.model_dump() for pkg in packages], ""


    def clear_form():
        return(
            "",
        1,
        2500,
        "",
        "",
        "",
        "",
        "Your recommendations will appear here...",
        [],
        "",
        )


    def send_chat_message(message: str, packages_state: list[dict], dashboard_state: list[dict]):
        message = (message or "").strip()
        dashboard_state = dashboard_state or []
        packages_state = packages_state or []

        if not message:
            return [], dashboard_stat, render_dashboard_html(
                [DashboardTrip(**trip) for trip in dashboard_state]
            ), ""

        chat_history: list[dict[str, str]] = []
        chat_history.append({"role": "user", "content": message})

        if message not in {"1", "2", "3"}:
            chat_history.append(
                {
                    "role": "assistant",
                    "content": "Please send 1, 2, or 3 to confirm one of the displayed packages.",
                }
            )
            return (
                chat_history,
                dashboard_state,
                render_dashboard_html([DashboardTrip(**trip) for trip in dashboard_state]),
                "",
            )
        selection_option = int(message)
        matching_package = None
        for pkg in packages_state:
            if pkg.get("option_number") == selected_option:
                matching_package = pkg
                break

        if matching_package is None






CUSTOM_CSS = f"""
:root{{
    --tp-black: #111111;
    --tp-steel: #3f6278;
    --tp-steel-dark: #2f4d60;
    --tp-orange: #d8782d;
    --tp-orange-soft: #e89a58;
    --tp-cream: #f6f4ef;
    --tp-card: rgba(255, 255, 255, 0.86);
    --tp-border: rgba(17, 17, 17, 0.14);
    --tp-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
}}

.gradio-container{{
    max-width: 1280px !important;
    margin: 0 auto !important;
    padding: 20px !important;
    background:
        linear-gradient(rgba(246, 244, 239, 0.78), rgba(246, 244, 239, 0.84)),
        url('{BACKGROUND_IMAGE_PATH}') center center / cover no-repeat fixed;
}}

body{{
    background: #e9ecef;
}}

#planner_view, #dashboard_view{{
    border-radius: 28px;
    padding: 22px;
    backdrop-filter: blur(3px);
}}

.tp-navbar{{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 20px;
    background: rgba(255,255,255,0.84);
    border: 1px solid var(--tp-border);
    border-radius: 24px;
    padding: 16px 18px;
    box-shadow: var(--tp-shadow);
    margin-bottom: 18px;
}}


.tp-brand{{
    display: flex;
    align-items: center;
    gap: 14px;
}}


.tp-logo{{
    width: 58px;
    height: 58px;
    border-radius: 50%;
    border: 2px solid rgba(17,17,17,0.18);
    background: linear-gradient(135deg, var(--tp-orange-soft), #ffd27a);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    overflow: hidden;
}}

.tp-logo img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
}}

.tp-brand-text{{
    font-size: 2rem;
    font-weight: 800;
    color: var(--tp-black);
    line-height: 1;
}}

.tp-hero{{
    background: rgba(255,255,255,0.84);
    border: 1px solid var(--tp-border);
    border-radius: 28px;
    padding: 28px;
    box-shadow: var(--tp-shadow);
    margin-bottom: 18px;
}}

.tp-hero h1{{
    margin: 0 0 10px 0;
    font-size: 2.3rem;
    color: var(--tp-black);
}}

.tp-hero p{{
    margin: 0;
    font-size: 1.12rem;
    color: #2a2a2a;
}}


.tp-instructions{{
    background: rgba(255,255,255,0.88);
    border: 1px solid var(--tp-border);
    border-radius: 24px;
    padding: 20px 22px;
    box-shadow: var(--tp-shadow);
    margin-bottom: 18px;
}}

.tp-instructions h3{{
    margin: 0 0 10px 0;
    font-size: 1.15rem;
}}

.tp-instructions ol{{
    margin: 0;
    padding-left: 22px;
    line-height: 1.8;
}}

.tp-form-shell,
.tp-recommendation-shell,
.dashboard-shell {{
    background: rgba(255,255,255,0.86);
    border: 1px solid var(--tp-border);
    border-radius: 28px;
    padding: 22px;
    box-shadow: var(--tp-shadow);
}}

.tp-section-title{{
    font-size/; 1.2rem;
    font-weight: 800;
    color: var(--tp-black);
    margin-bottom: 8px;
}}

.tp-actions-row{{
    gap: 12px;
}}

#recommendations_box textarea{{
    min-height: 260px !important;
}}


#chat_input textarea{{
    min-height: 56px !important;
}}

.trip-card{{
    border: 1px solid var(--tp-border);
    border-left: 8px solid var(--tp-orange);
    border-radius: 22px;
    background: rgba(255,255,255,0.92);
    padding: 20px;
    margin-top: 16px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
}}

.trip-destination{{
    font-size: 1.65rem;
    font-weight: 800;
    color: var(--tp-black);
    margin-bottom: 8px;
}}

.trip-dates{{
    font-size: 1.18rem;
    font-weight: 600;
    color: #222;
}}

.trip-summary{{
    ############################################################################## FILL IN!!!!!!!!!!!
}}

.dashboard-title{{
    font-size: 3.2rem;
    font-weight: 900;
    margin: 0 0 12px 0;
    color: var(--tp-black);
}}

.dashboard-subtitle{{
    font-size: 2rem;
    font-weight: 800;
    margin-bottom: 28px;
    color: var(--tp-black);
}}

.dashboard-section-title{{
    font-size: 1.85rem;
    font-weight: 800;
    margin-bottom: 8px;
    color: var(--tp-black);
}}

.empty-dashboard{{
    margin-top: 16px;
    padding: 22px;
    border: 1px dashed rgba(17,17,17,0.22);
    border-radius: 20px;
    font-size: 1rem;
    color: #444;
    background: rgba(255,255,255,0.75);
}}

#to_dashboard_btn button,
#to_planner_btn button,
#generate_btn button,
#clear_btn button,
#send_btn button {{
    border-radius: 18px !important;
    border: 1px solid rgba(17,17,17,0.15) !important;
    font-weight: 700 !important;
    min-height: 52px !important;
    box-shadow: 0 6px 18px rgba(0,0,0,0.08);
}}

#generate_btn button,
#send_btn button {{
    background: linear-gradient(135deg, var(--tp-steel), var(--tp-steel-dark)) !important;
    color: white !important;
}}

#clear_btn button,
#to_dashboard_btn button,
#to_planner_btn button {{
    background: white !important;
    color: var(--tp-black) !important;
}}

@media (max-width: 900px) {{
    .tp-brand-text {{
        font-size: 1.5rem;
    }}

    .tp-hero h1 {{
        font-size: 1.8rem;
    }}

    .dashboard-title {{
        font-size: 2.4rem;
    }}

    .dashboard-subtitle {{
        font-size: 1.5rem;
    }}
}}
"""


#================================================================================================================================================
# HTML Fragments
#=================================================================================================================================================

NAV_HTML = f"""
<div class='tp-navbar'>
    <div class='tp-brand'>
        <div class='tp-logo'>
            <img src='{LOGO_PATH}' alt='Tripopotamus logo' onerror="this.style.display='none'; this.parentNode.innerHTML='✈️';">
        </div>
        <div class='tp-brand-text'>Tripopotamus</div>
    </div>
</div>
"""

HERO_HTML = """
<div class='tp-hero'>
    <h1>Design Your Dream Getaway!</h1>
    <p>Enter your preferences and Tripopotamus will prepare a custom itinerary just for you.</p>
</div>
"""

INSTRUCTIONS_HTML = """
<div class='tp-instructions'>
    <h3>How to use:</h3>
    <ol>
        <li>Enter the details of your trip.</li>
        <li>Enter any additional preferences that you may have.</li>
        <li>Click <strong>Generate</strong>.</li>
        <li>See travel packages under <strong>Tripopotamus Recommendations</strong>.</li>
        <li>Enter <strong>1</strong>, <strong>2</strong>, or <strong>3</strong> in chat to confirm your choice.</li>
        <li>Open the dashboard to view updated trip plans.</li>
    </ol>
</div>
"""



#================================================================================================================================================
# UI BUILD
#=================================================================================================================================================
with gr.Blocks(css=CUSTOM_CSS, title="Tripopotamus") as demo:
    #### FIGURE OUT THE STATE THING ANS IF IT IS NECESSARY BECAUSE I NEEDED IT TO BE MORE PLACEHOLDERS

    with gr.Column(visible=True, elem_id="planner_view") as planner_view:
        gr.HTML(NAV_HTML)
        with gr.Row():
            with gr.Column(scale=8):
                gr.HTML(HERO_HTML)
            with gr.Column(scale=2, min_width=180):
                gr.Button("Dashboard", elem_id="to_dashboard_btn")
        gr.HTML(INSTRUCTIONS_HTML)

        with gr.Group(elem_classes=["tp-form-shell"]):
            gr.Markdown("### Trip Details")

            with gr.Row():
                destination = gr.Textbox(
                    label="Destination *",
                    placeholder="Example: Paris, France",
                )
                travelers = gr.Number(
                    label="Number of Travelers *",
                    value=1,
                    precision=0,
                    minimum=1,
                )
                budget = gr.Slider(
                    label="Budget *",
                    minimum=100,
                    maximum=50000,
                    value=2500,
                    step=100,
                )

            with gr.Row():
                date_from = gr.Textbox(
                    label="Date From *",
                    placeholder="dd/mm/yyyy",
                )
                date_to = gr.Textbox(
                    label="Date To *",
                    placeholder="dd/mm/yyyy",
                )
                email = gr.Textbox(
                    label="Email Address *",
                    placeholder="someone@example.com",
                )

            preferences = gr.Textbox(
                label="Preferences",
                placeholder="Window seat, walkable hotel area, museums, nightlife, family friendly, vegetarian options, etc.",
                lines=4,
            )

            with gr.Row(elem_classes=["tp-actions-row"]):
                generate_btn = gr.Button("Generate", elem_id="generate_btn")
                clear_btn = gr.Button("Clear", elem_id="clear_btn")
        
        with gr.Group(elem_classes=["tp-recommendation-shell"]):
            gr.Markdown("### Tripopotamus Recommendations")
            recommendations_box = gr.Textbox(
                value="Your recommendations will appear here...",
                lines=14,
                interactive=False,
                elem_id="recommendations_box",
                show_copy_button=True,
            )

            chatbot = gr.Chatbot(
                label="Tripopotamus Chat",
                type="messages",
                height=250,
            )

            with gr.Row():
                chat_input = gr.Textbox(
                    placeholder="Chat with Tripopotamus",
                    lines=2,
                    elem_id="chat_input",
                    scale=8,
                    show_label=False,
                )
                send_btn = gr.Button("Send", elem_id="send_btn", scale=1)

    with gr.Column(visible=False, elem_id="dashboard_view") as dashboard_view:
        gr.HTML(NAV_HTML)
        with gr.Row():
            with gr.Column(scale=8):
                gr.HTML("<div></div>")
            with gr.Column(scale=2, min_width=180):
                to_planner_btn = gr.Button("Back to Planner", elem_id="to_planner_btn")

        dashboard_html = gr.HTML(
            value=render_dashboard_html([DashboardTrip(**trip) for trip in dashboard_state.value])
        )

    # --------------------------------------------------------
    # Wiring
    # --------------------------------------------------------
    generate_btn.click(
        fn=generate_recommendations,
        inputs=[destination, travelers, budget, date_from, date_to, email, preferences],
        outputs=[recommendations_box, packages_state, chat_input],
    )

    clear_btn.click(
        fn=clear_form,
        inputs=None,
        outputs=[
            destination,
            travelers,
            budget,
            date_from,
            date_to,
            email,
            preferences,
            recommendations_box,
            packages_state,
            chat_input,
        ],
    )

    send_btn.click(
        fn=send_chat_message,
        inputs=[chat_input, packages_state, dashboard_state],
        outputs=[chatbot, dashboard_state, dashboard_html, chat_input],
    )

    chat_input.submit(
        fn=send_chat_message,
        inputs=[chat_input, packages_state, dashboard_state],
        outputs=[chatbot, dashboard_state, dashboard_html, chat_input],
    )

    gr.Button("Dashboard", visible=False)  # keeps naming simple if you inspect later

    def show_dashboard():
        return gr.update(visible=False), gr.update(visible=True)

    def show_planner():
        return gr.update(visible=True), gr.update(visible=False)

    # The real button instances used above
    for component in demo.blocks.values():
        if getattr(component, "elem_id", None) == "to_dashboard_btn":
            component.click(fn=show_dashboard, inputs=None, outputs=[planner_view, dashboard_view])
        if getattr(component, "elem_id", None) == "to_planner_btn":
            component.click(fn=show_planner, inputs=None, outputs=[planner_view, dashboard_view])


if __name__ == "__main__":
    demo.launch()