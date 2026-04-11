"""
Generate agent_io.pdf — Tripopotamus Agent Inputs & Outputs reference.
"""
from fpdf import FPDF, XPos, YPos

# ── Palette ────────────────────────────────────────────────────────────────────
NAVY    = (13,  27,  42)
ORANGE  = (234, 88,  12)
BLUE    = (29,  78,  216)
GREEN   = (6,   95,  70)
PURPLE  = (109, 40,  217)
TEAL    = (14,  116, 144)
AMBER   = (180, 83,  9)
GREY    = (75,  85,  99)
LGREY   = (248, 250, 252)
WHITE   = (255, 255, 255)
BLACK   = (17,  24,  39)
BORDER  = (226, 232, 240)

def safe(text):
    return (str(text)
            .replace("\u2014", "-").replace("\u2013", "-")
            .replace("\u2192", "->").replace("\u2019", "'")
            .replace("\u201c", '"').replace("\u201d", '"')
            .encode("latin-1", errors="replace").decode("latin-1"))

class PDF(FPDF):
    def header(self):
        # Dark banner
        self.set_fill_color(*NAVY)
        self.rect(0, 0, 210, 18, style="F")
        self.set_xy(0, 3)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*ORANGE)
        self.cell(0, 6, "TRIPOPOTAMUS", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(148, 163, 184)
        self.cell(0, 5, "Agent Inputs & Outputs Reference",
                  align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(*GREY)
        self.cell(0, 5,
                  f"Tripopotamus  |  AI-Powered Travel Planner  |  Page {self.page_no()}",
                  align="C")

pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=18)
pdf.set_margins(14, 22, 14)
pdf.add_page()


# ── Helpers ────────────────────────────────────────────────────────────────────
def section_header(title, color):
    pdf.set_fill_color(*color)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(0, 7, f"  {safe(title)}", fill=True,
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)

def row(label, value, label_color=GREY, value_color=BLACK, mono=False):
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(*label_color)
    pdf.cell(36, 6, safe(label.upper()))
    if mono:
        pdf.set_font("Courier", "", 7.5)
    else:
        pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(*value_color)
    pdf.multi_cell(0, 6, safe(value), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(14)

def divider():
    pdf.set_draw_color(*BORDER)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.ln(2)

def tag_row(tags: list, colors: list):
    pdf.set_font("Helvetica", "B", 7)
    for tag, (bg, fg) in zip(tags, colors):
        w = pdf.get_string_width(safe(tag)) + 6
        pdf.set_fill_color(*bg)
        pdf.set_text_color(*fg)
        pdf.cell(w, 5.5, f" {safe(tag)} ", fill=True, new_x=XPos.RIGHT)
        pdf.cell(2, 5.5, "")
    pdf.ln(7)
    pdf.set_x(14)

def agent_block(number, title, accent, content_fn):
    """Render one agent block with coloured left bar."""
    y_start = pdf.get_y()
    pdf.set_fill_color(*LGREY)
    pdf.set_draw_color(*accent)
    # Left accent bar
    left_x = 14
    pdf.set_fill_color(*accent)
    pdf.rect(left_x, y_start, 2.5, 1, style="F")   # placeholder — drawn after

    pdf.set_xy(left_x + 4, y_start)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*accent)
    pdf.cell(6, 7, safe(number))
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*BLACK)
    pdf.cell(0, 7, safe(title), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(left_x + 4)

    content_fn()

    y_end = pdf.get_y()
    # Draw full-height accent bar now we know the height
    pdf.set_fill_color(*accent)
    pdf.rect(left_x, y_start, 2.5, y_end - y_start, style="F")

    pdf.ln(5)
    divider()


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE TITLE
# ══════════════════════════════════════════════════════════════════════════════
pdf.set_font("Helvetica", "B", 16)
pdf.set_text_color(*BLACK)
pdf.cell(0, 8, "Agent Inputs & Outputs",
         new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("Helvetica", "", 9)
pdf.set_text_color(*GREY)
pdf.cell(0, 6,
         "Complete reference for all agents in the Tripopotamus pipeline.",
         new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(4)
divider()


# ══════════════════════════════════════════════════════════════════════════════
#  AGENTS
# ══════════════════════════════════════════════════════════════════════════════

# 1. Hotel Agent
def hotel_content():
    row("Model",   "GPT-4o")
    row("Tool",    "search_hotels  (Geoapify / OpenStreetMap)", mono=True)
    row("Inputs",  "destination: str  |  days: int")
    row("Output",  "list[HotelRecommendation]")
    section_header("Output Fields", BLUE)
    for f, d in [
        ("hotel_name",      "Real hotel name as returned by the search tool"),
        ("description",     "1-2 sentence description of the property"),
        ("price_per_night", "Estimated nightly rate in USD"),
        ("location",        "Address or area from the tool result"),
        ("category",        '"cheap" | "medium" | "luxury"'),
    ]:
        row(f, d, label_color=BLUE, mono=True)
    pdf.ln(1)

agent_block("1.", "Hotel Agent", BLUE, hotel_content)

# 2. Activities Agent
def activities_content():
    row("Model",   "GPT-4o")
    row("Tool",    "None  (knowledge-based)", mono=True)
    row("Inputs",  "destination: str  |  days: int")
    row("Output",  "list[ActivityRecommendation]")
    section_header("Output Fields", TEAL)
    for f, d in [
        ("activity_name",  "Real name of the activity or attraction"),
        ("description",    "1-2 sentence description"),
        ("price",          "Cost per person in USD  (0 if free)"),
        ("duration_hours", "Estimated duration in hours"),
        ("category",       '"cheap" | "medium" | "luxury"'),
    ]:
        row(f, d, label_color=TEAL, mono=True)
    pdf.ln(1)

agent_block("2.", "Activities Agent", TEAL, activities_content)

# 3. Flight Agent
def flight_content():
    row("Model",   "GPT-4o")
    row("Tool",    "None  (knowledge-based)", mono=True)
    row("Inputs",  "origin: str  |  destination: str  |  days: int  |  num_travelers: int")
    row("Output",  "list[FlightRecommendation]")
    section_header("Output Fields", PURPLE)
    for f, d in [
        ("airline",           "Airline name  e.g. \"Delta Airlines\""),
        ("departure_airport", "Origin airport code and city  e.g. \"JFK - New York\""),
        ("arrival_airport",   "Destination airport code and city"),
        ("departure_time",    "Outbound departure time  e.g. \"06:45 AM\""),
        ("arrival_time",      "Outbound arrival time"),
        ("price_per_person",  "Round-trip cost per person in USD"),
        ("duration_hours",    "One-way flight duration in hours"),
        ("category",          '"cheap" | "medium" | "luxury"'),
    ]:
        row(f, d, label_color=PURPLE, mono=True)
    pdf.ln(1)

agent_block("3.", "Flight Agent", PURPLE, flight_content)

# 4. Transport Agent
def transport_content():
    row("Model",   "GPT-4o")
    row("Tool",    "None  (knowledge-based)", mono=True)
    row("Inputs",  "destination: str  |  days: int")
    row("Output",  "list[TransportRecommendation]")
    section_header("Output Fields", AMBER)
    for f, d in [
        ("transport_type", "Mode name  e.g. \"Economy Rental Car\", \"Private Driver\""),
        ("description",    "1-2 sentence description of the experience"),
        ("price_per_day",  "Daily cost in USD for the whole group (not per person)"),
        ("category",       '"cheap" | "medium" | "luxury"'),
    ]:
        row(f, d, label_color=AMBER, mono=True)
    pdf.ln(1)

agent_block("4.", "Transport Agent", AMBER, transport_content)

# 5. Package Builder
def pkgbuilder_content():
    row("Type",    "Pure Python  -  No LLM", mono=True)
    row("Inputs",  "hotels, activities, flights, transports, days, total_budget, num_travelers")
    row("Logic",   "Groups recommendations by tier  |  Picks cheapest hotel + top 3 activities + "
                   "first flight/transport per tier  |  Calculates total_cost per package  |  "
                   "Splits into within-budget and over-budget lists")
    row("Output",  "(within_budget: list[TravelPackage], over_budget: list[TravelPackage])")
    section_header("TravelPackage Fields Set", GREEN)
    for f, d in [
        ("tier",         '"cheap" | "medium" | "luxury"'),
        ("hotel",        "Best-value HotelRecommendation for the tier"),
        ("activities",   "Top 3 ActivityRecommendation objects for the tier"),
        ("flight",       "First FlightRecommendation for the tier  (optional)"),
        ("transport",    "First TransportRecommendation for the tier  (optional)"),
        ("total_cost",   "hotel_cost + activity_cost + flight_cost + transport_cost"),
        ("within_budget","True if total_cost <= total_budget"),
    ]:
        row(f, d, label_color=GREEN, mono=True)
    pdf.ln(1)

agent_block("5.", "Package Builder  (pipeline/services/package_builder.py)", GREEN,
            pkgbuilder_content)

# 6. Constraint Agent
def constraint_content():
    row("Model",   "GPT-4o")
    row("Tool",    "None  (reasoning only)", mono=True)
    row("Inputs",  "hotels, activities, flights, transports, days, total_budget, "
                   "num_travelers, preferences")
    row("Context", "Full formatted string: all available options + user constraints")
    row("Output",  "list[TravelPackage]  (up to 4, all within budget)")
    section_header("Output Fields Added / Set", PURPLE)
    for f, d in [
        ("preference_score", "0-100 score reflecting how well the package matches user preferences"),
        ("package_label",    '"cheapest" | "medium" | "luxury" | "recommended"'),
        ("within_budget",    "Always True  -  over-budget packages are excluded entirely"),
        ("total_cost",       "Recalculated using the strict formula and verified <= total_budget"),
    ]:
        row(f, d, label_color=PURPLE, mono=True)
    section_header("Scoring Guide", PURPLE)
    for band, desc in [
        ("90-100", "Excellent match to user preferences"),
        ("70-89",  "Good match"),
        ("50-69",  "Partial match"),
        ("0-49",   "Poor match"),
    ]:
        row(band, desc, label_color=PURPLE)
    pdf.ln(1)

agent_block("6.", "Constraint Agent  (LLM-as-Judge)", PURPLE, constraint_content)

# 7. Itinerary Agent
def itinerary_content():
    row("Model",   "GPT-4o")
    row("Tool",    "None", mono=True)
    row("Session", "SQLiteSession  -  conversation history persisted per user", mono=True)
    row("Inputs",  "Selected TravelPackage details formatted as a natural language prompt")
    row("Context", "Destination, days, travellers, hotel name/location/price, "
                   "flight details, all activities with prices, transport type")
    row("Output",  "ItineraryRecommendation")
    section_header("Output Fields", GREEN)
    for f, d in [
        ("destination", "Name of the travel destination"),
        ("total_cost",  "Total estimated cost  (hotel + activities combined)"),
        ("daily_plan",  "list[str]  -  one entry per day  e.g. \"Day 1: ...\""),
        ("summary",     "2-3 sentence friendly trip summary"),
    ]:
        row(f, d, label_color=GREEN, mono=True)
    pdf.ln(1)

agent_block("7.", "Itinerary Agent", GREEN, itinerary_content)

# 8. Email Agent
def email_content():
    row("Model",     "GPT-4o-mini")
    row("Tool",      "send_email  (SendGrid API)", mono=True)
    row("Inputs",    "Itinerary + package details formatted as a natural language prompt")
    row("Context",   "Destination, dates, travellers, cost, hotel, flight, transport, "
                     "day-by-day plan, summary")
    row("Output",    "EmailContent")
    section_header("Output Fields", TEAL)
    for f, d in [
        ("subject", "Compelling personalised subject line"),
        ("body",    "Full plain-text email body with labelled sections"),
    ]:
        row(f, d, label_color=TEAL, mono=True)
    section_header("Side Effect  -  Send Button", TEAL)
    row("Function",  "dispatch_email(recipient, subject, html_body)", mono=True)
    row("HTML Body", "Built by build_trip_email_html()  -  styled HTML template", mono=True)
    row("Delivery",  "SendGrid SMTP  -  from jmetz@miu.edu to user's submitted email")
    pdf.ln(1)

agent_block("8.", "Email Agent", TEAL, email_content)

# 9. Guardrail Agent
def guardrail_content():
    row("Model",   "GPT-4o")
    row("Tool",    "None  (reasoning only)", mono=True)
    row("Inputs",  "destination: str  |  origin: str")
    row("Context", "Both place names passed as: \"Destination: X\\nOrigin: Y\"")
    row("Output",  "TravelInputCheck  (Pydantic BaseModel)")
    section_header("Output Fields", ORANGE)
    for f, d in [
        ("is_valid", "True if both places are real and the input is safe"),
        ("reason",   "User-friendly explanation shown in the UI if is_valid = False"),
    ]:
        row(f, d, label_color=ORANGE, mono=True)
    section_header("Rejection Triggers", ORANGE)
    for trigger in [
        "Gibberish, random characters, or clearly made-up place names",
        "Prompt injection or code in either field",
        "Destination and origin are the same place",
        "Content that is offensive or completely unrelated to travel",
    ]:
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(*BLACK)
        pdf.cell(5, 6, "-")
        pdf.cell(0, 6, safe(trigger),
                 new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_x(18)
    pdf.ln(1)

agent_block("9.", "Travel Guardrail Agent", ORANGE, guardrail_content)


# ══════════════════════════════════════════════════════════════════════════════
#  SUMMARY TABLE
# ══════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.set_font("Helvetica", "B", 13)
pdf.set_text_color(*BLACK)
pdf.cell(0, 8, "Quick Reference Summary",
         new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(2)

# Table header
cols = [48, 28, 50, 52]
headers = ["Agent", "Model", "Input", "Output Type"]
accents = [NAVY, NAVY, NAVY, NAVY]
pdf.set_fill_color(*NAVY)
pdf.set_text_color(*WHITE)
pdf.set_font("Helvetica", "B", 8)
for col_w, h in zip(cols, headers):
    pdf.cell(col_w, 7, f"  {h}", fill=True)
pdf.ln()

rows_data = [
    ("Hotel Agent",          "GPT-4o",     "destination, days",                        "list[HotelRecommendation]"),
    ("Activities Agent",     "GPT-4o",     "destination, days",                        "list[ActivityRecommendation]"),
    ("Flight Agent",         "GPT-4o",     "origin, destination, days, num_travelers",  "list[FlightRecommendation]"),
    ("Transport Agent",      "GPT-4o",     "destination, days",                        "list[TransportRecommendation]"),
    ("Package Builder",      "Python",     "hotels, activities, flights, transports,\ndays, budget, num_travelers",
                                                                                        "(within, over) list[TravelPackage]"),
    ("Constraint Agent",     "GPT-4o",     "all recommendations + user constraints",   "list[TravelPackage] (<=4, in budget)"),
    ("Itinerary Agent",      "GPT-4o",     "selected TravelPackage as prompt string",  "ItineraryRecommendation"),
    ("Email Agent",          "GPT-4o-mini","itinerary + package details as prompt",    "EmailContent + SendGrid dispatch"),
    ("Guardrail Agent",      "GPT-4o",     "destination: str, origin: str",            "TravelInputCheck (is_valid, reason)"),
]

accent_colors = [BLUE, TEAL, PURPLE, AMBER, GREEN, PURPLE, GREEN, TEAL, ORANGE]

for i, ((agent, model, inp, out), ac) in enumerate(zip(rows_data, accent_colors)):
    fill = LGREY if i % 2 == 0 else WHITE
    y = pdf.get_y()
    # left accent strip
    pdf.set_fill_color(*ac)
    pdf.rect(14, y, 2, 12, style="F")

    pdf.set_fill_color(*fill)
    pdf.set_text_color(*BLACK)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_x(16)
    pdf.cell(cols[0] - 2, 6, safe(agent), fill=True)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.cell(cols[1], 6, safe(model), fill=True)
    pdf.set_font("Courier", "", 6.8)
    pdf.cell(cols[2], 6, safe(inp.split("\n")[0]), fill=True)
    pdf.cell(cols[3], 6, safe(out), fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    if "\n" in inp:
        pdf.set_x(16 + cols[0] - 2 + cols[1])
        pdf.set_font("Courier", "", 6.8)
        pdf.set_fill_color(*fill)
        pdf.cell(cols[0] - 2 + cols[1], 6, "", fill=True)
        pdf.cell(cols[2], 6, safe(inp.split("\n")[1]), fill=True)
        pdf.cell(cols[3], 6, "", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.ln(8)
pdf.set_font("Helvetica", "I", 7.5)
pdf.set_text_color(*GREY)
pdf.cell(0, 5,
         "All agents use the OpenAI Agents SDK Runner.  "
         "Parallel agents (1-4) run via asyncio.gather.  "
         "Itinerary Agent uses SQLiteSession for memory.",
         new_x=XPos.LMARGIN, new_y=YPos.NEXT)

# ══════════════════════════════════════════════════════════════════════════════
pdf.output("agent_io.pdf")
print("Saved agent_io.pdf")
