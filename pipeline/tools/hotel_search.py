import os
import httpx
from agents import function_tool


@function_tool
async def search_hotels(destination: str, radius_km: int = 15) -> str:
    """
    Search for real hotels at a destination using the Geoapify Places API.
    First geocodes the destination to get coordinates, then queries hotels
    within the given radius. Returns hotel names, addresses, and star ratings.
    """
    api_key = os.getenv("GEOAPIFY_API_KEY")
    if not api_key:
        return "GEOAPIFY_API_KEY is not set. Add it to your .env file."

    async with httpx.AsyncClient(timeout=15.0) as client:

        # ── Step 1: Geocode destination → lat/lon ─────────────────────────────
        geo_resp = await client.get(
            "https://api.geoapify.com/v1/geocode/search",
            params={
                "text":   destination,
                "apiKey": api_key,
                "limit":  1,
            },
        )
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()

        if not geo_data.get("features"):
            return f"Could not geocode destination: '{destination}'. Try a more specific location name."

        coords = geo_data["features"][0]["geometry"]["coordinates"]
        lon, lat = coords[0], coords[1]

        # ── Step 2: Query hotels within radius ────────────────────────────────
        places_resp = await client.get(
            "https://api.geoapify.com/v2/places",
            params={
                "categories": "accommodation.hotel,accommodation.hostel,accommodation.motel",
                "filter":     f"circle:{lon},{lat},{radius_km * 1000}",
                "limit":      20,
                "apiKey":     api_key,
            },
        )
        places_resp.raise_for_status()
        places_data = places_resp.json()

    features = places_data.get("features", [])
    if not features:
        return f"No hotels found within {radius_km}km of {destination}. Try increasing the radius."

    # ── Format results ────────────────────────────────────────────────────────
    lines = [f"Hotels found near {destination} (source: Geoapify / OpenStreetMap):\n"]
    for feature in features:
        props = feature.get("properties", {})
        raw   = props.get("datasource", {}).get("raw", {})

        name    = props.get("name") or raw.get("name", "Unnamed Hotel")
        address = props.get("formatted") or props.get("address_line2", "")
        stars   = raw.get("stars", "")
        website = raw.get("website", "")
        phone   = raw.get("phone", "")

        line = f"  • {name}"
        if address:
            line += f"\n    Address : {address}"
        if stars:
            line += f"\n    Stars   : {stars}"
        if website:
            line += f"\n    Website : {website}"
        if phone:
            line += f"\n    Phone   : {phone}"
        lines.append(line)

    return "\n".join(lines)
