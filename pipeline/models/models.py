from dataclasses import dataclass
from typing import List, Optional


@dataclass
class FlightRecommendation:
    airline: str
    departure_airport: str
    arrival_airport: str
    departure_time: str
    arrival_time: str
    price_per_person: float
    duration_hours: float
    category: str  


@dataclass
class HotelRecommendation:
    hotel_name: str
    description: str
    price_per_night: float
    location: str
    category: str  


@dataclass
class ActivityRecommendation:
    activity_name: str
    description: str
    price: float
    duration_hours: float
    category: str  


@dataclass
class TransportRecommendation:
    transport_type: str
    description: str
    price_per_day: float
    category: str  


@dataclass
class TravelPackage:
    tier: str
    hotel: HotelRecommendation
    activities: List[ActivityRecommendation]
    total_cost: float
    within_budget: bool
    flight: Optional[FlightRecommendation] = None
    transport: Optional[TransportRecommendation] = None
    preference_score: float = 0.0   # 0–100 score based on user preferences
    package_label: str = ""         # "cheapest" | "medium" | "luxury" | "recommended"


@dataclass
class ItineraryRecommendation:
    destination: str
    total_cost: float
    daily_plan: List[str]
    summary: str


@dataclass
class EmailContent:
    subject: str
    body: str
