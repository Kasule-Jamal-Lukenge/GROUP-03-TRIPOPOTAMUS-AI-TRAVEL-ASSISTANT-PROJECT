import gradio as gr
from pydantic import BaseModel, ValidationError
from datetime import datetime


# -----------------------------
# Simple Pydantic model
# -----------------------------
class TripForm(BaseModel):
    destination: str
    travelers: int
    budget: int
    date_from: str
    date_to: str
    email: str
    preferences: str = ""

    @classmethod
    def validate_dates(cls, date_from, date_to):
        try:
            start = datetime.strptime(date_from, "%d/%m/%Y")
            end = datetime.strptime(date_to, "%d/%m/%Y")
        except ValueError:
            raise ValueError("Dates must be in dd/mm/yyyy format.")
        if end < start:
            raise ValueError("Date To must be after Date From.")


# -----------------------------
# Sample dashboard data
# -----------------------------
dashboard_trips = [
    {"destination": "Paris, France", "dates": "05/05/2026 - 13/05/2026"},
    {"destination": "Istanbul, Turkey", "dates": "23/08/2026 - 26/08/2026"},
    {"destination": "Los Angeles, California", "dates": "01/11/2026 - 04/11/2026"},
]


# -----------------------------
# Helpers
# -----------------------------
def build_dashboard_html(trips):
    cards = ""
    for trip in trips:
        cards += f"""
        <div class="trip-card">
            <div class="trip-title">{trip['destination']}</div>
            <div class="trip-dates">{trip['dates']}</div>
        </div>
        """
    return f"""
    <div class="dashboard-wrap">
        <h1>Dashboard</h1>
        <h2>Welcome back, Sarah</h2>
        <h3>Upcoming Trips</h3>
        {cards}
    </div>
    """


def generate_recommendations(destination, travelers, budget, date_from, date_to, email, preferences):
    try:
        form = TripForm(
            destination=destination,
            travelers=int(travelers),
            budget=int(budget),
            date_from=date_from,
            date_to=date_to,
            email=email,
            preferences=preferences,
        )
        TripForm.validate_dates(form.date_from, form.date_to)
    except (ValidationError, ValueError) as e:
        return f"Input error: {e}", []

    packages = [
        {
            "option": 1,
            "destination": form.destination,
            "dates": f"{form.date_from} - {form.date_to}",
        },
        {
            "option": 2,
            "destination": form.destination,
            "dates": f"{form.date_from} - {form.date_to}",
        },
        {
            "option": 3,
            "destination": form.destination,
            "dates": f"{form.date_from} - {form.date_to}",
        },
    ]

    text = f"""
1. Budget-friendly package for {form.destination} from {form.date_from} to {form.date_to}
2. Comfort package for {form.destination} from {form.date_from} to {form.date_to}
3. Premium experience package for {form.destination} from {form.date_from} to {form.date_to}

Type 1, 2, or 3 in the chat box below to confirm your choice.
""".strip()

    return text, packages


def confirm_package(message, packages, current_dashboard, chat_history):
    if chat_history is None:
        chat_history = []

    if not message.strip():
        chat_history.append(("","Please enter 1, 2, or 3."))
        return chat_history, current_dashboard, build_dashboard_html(current_dashboard), ""

    if message.strip() not in ["1", "2", "3"]:
        chat_history.append((message, "Please enter 1, 2, or 3 to confirm a package."))
        return chat_history, current_dashboard, build_dashboard_html(current_dashboard), ""

    selected = int(message.strip())

    chosen = None
    for pkg in packages:
        if pkg["option"] == selected:
            chosen = pkg
            break

    if not chosen:
        chat_history.append((message, "No package found. Please generate recommendations first."))
        return chat_history, current_dashboard, build_dashboard_html(current_dashboard), ""

    current_dashboard = current_dashboard + [
        {"destination": chosen["destination"], "dates": chosen["dates"]}
    ]

    chat_history.append((message, f"Package {selected} confirmed. Dashboard updated."))

    return chat_history, current_dashboard, build_dashboard_html(current_dashboard), ""


def clear_form():
    return "", 1, 2500, "", "", "", "", "Your recommendations will appear here...", [], []


def show_dashboard():
    return gr.update(visible=False), gr.update(visible=True)


def show_planner():
    return gr.update(visible=True), gr.update(visible=False)


# -----------------------------
# Simple CSS
# -----------------------------
css = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
    background: #f4f4f4;
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border: 2px solid black;
    border-radius: 16px;
    padding: 14px 18px;
    margin-bottom: 20px;
    background: white;
}

.brand {
    font-size: 32px;
    font-weight: 700;
    color: #111;
}

.hero-box, .instructions-box, .form-box, .recommendation-box, .dashboard-wrap {
    background: white;
    border: 2px solid black;
    border-radius: 20px;
    padding: 20px;
    margin-bottom: 20px;
}

.trip-card {
    border: 2px solid black;
    border-radius: 18px;
    padding: 18px;
    margin-top: 18px;
    background: #fafafa;
}

.trip-title {
    font-size: 20px;
    font-weight: 700;
    margin-bottom: 6px;
}

.trip-dates {
    font-size: 18px;
    font-weight: 600;
}

h1, h2, h3 {
    color: #111;
}

#generate_btn button, #send_btn button {
    background: #3f6278 !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
}

#clear_btn button, #dashboard_btn button, #back_btn button {
    background: white !important;
    color: black !important;
    border: 2px solid black !important;
    border-radius: 12px !important;
}
"""


# -----------------------------
# UI
# -----------------------------
with gr.Blocks(title="Tripopotamus") as demo:
    package_state = gr.State([])
    dashboard_state = gr.State(dashboard_trips)

    with gr.Column(visible=True) as planner_page:
        gr.HTML("""
        <div class="topbar">
            <div class="brand">🙂 Tripopotamus</div>
        </div>
        """)

        with gr.Row():
            with gr.Column(scale=8):
                gr.HTML("""
                <div class="hero-box">
                    <h1>Plan your perfect trip!</h1>
                    <p>Enter your preferences and we will create a custom itinerary just for you.</p>
                </div>
                """)
            with gr.Column(scale=2):
                dashboard_btn = gr.Button("Dashboard", elem_id="dashboard_btn")

        gr.HTML("""
        <div class="instructions-box">
            <h3>How to use:</h3>
            <ol>
                <li>Enter the details of your trip.</li>
                <li>Enter any additional preferences that you may have.</li>
                <li>Click "Generate".</li>
                <li>See travel packages in the recommendations box.</li>
                <li>Enter 1, 2, or 3 in the chat to confirm your choice.</li>
                <li>See dashboard for updated travel plans.</li>
            </ol>
        </div>
        """)

        with gr.Group(elem_classes="form-box"):
            with gr.Row():
                destination = gr.Textbox(label="Destination *", placeholder="Example: Paris, France")
                travelers = gr.Number(label="Number of Travelers *", value=1, precision=0)
                budget = gr.Slider(label="Budget *", minimum=100, maximum=10000, value=2500, step=100)

            with gr.Row():
                date_from = gr.Textbox(label="Date From *", placeholder="dd/mm/yyyy")
                date_to = gr.Textbox(label="Date To *", placeholder="dd/mm/yyyy")
                email = gr.Textbox(label="Email Address *", placeholder="someone@example.com")

            preferences = gr.Textbox(label="Preferences", lines=3)

            with gr.Row():
                generate_btn = gr.Button("Generate", elem_id="generate_btn")
                clear_btn = gr.Button("Clear", elem_id="clear_btn")

        with gr.Group(elem_classes="recommendation-box"):
            gr.Markdown("### Tripopotamus Recommendations")

            recommendations = gr.Textbox(
                value="Your recommendations will appear here...",
                lines=10,
                interactive=False
            )

            chatbox = gr.Chatbot(height=220)
            with gr.Row():
                chat_input = gr.Textbox(placeholder="Chat with Tripopotamus", show_label=False)
                send_btn = gr.Button("SEND", elem_id="send_btn")

    with gr.Column(visible=False) as dashboard_page:
        back_btn = gr.Button("Back to Planner", elem_id="back_btn")
        dashboard_html = gr.HTML(build_dashboard_html(dashboard_trips))

    generate_btn.click(
        fn=generate_recommendations,
        inputs=[destination, travelers, budget, date_from, date_to, email, preferences],
        outputs=[recommendations, package_state],
    )

    send_btn.click(
        fn=confirm_package,
        inputs=[chat_input, package_state, dashboard_state, chatbox],
        outputs=[chatbox, dashboard_state, dashboard_html, chat_input],
    )

    chat_input.submit(
        fn=confirm_package,
        inputs=[chat_input, package_state, dashboard_state, chatbox],
        outputs=[chatbox, dashboard_state, dashboard_html, chat_input],
    )

    clear_btn.click(
        fn=clear_form,
        outputs=[destination, travelers, budget, date_from, date_to, email, preferences, recommendations, package_state, chatbox],
    )

    dashboard_btn.click(
        fn=show_dashboard,
        outputs=[planner_page, dashboard_page],
    )

    back_btn.click(
        fn=show_planner,
        outputs=[planner_page, dashboard_page],
    )

demo.launch(css=css)