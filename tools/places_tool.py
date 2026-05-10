"""
ARIA — Places Tool
Uses Google Places API for detailed business information,
with mock data fallback for demo mode.
"""

from langchain_core.tools import tool
from config import GOOGLE_API_KEY


@tool
def find_places(query: str, location: str = "Austin, TX") -> str:
    """
    Find detailed information about restaurants, services, and businesses
    near a specific location using Google Places.

    Args:
        query: What to search for (e.g., "Italian restaurants", "dentist office")
        location: The location to search near (defaults to user's location)

    Returns:
        Detailed business information including ratings, hours, and contact info.
    """
    if not GOOGLE_API_KEY:
        return _mock_places(query, location)

    try:
        import googleapiclient.discovery

        service = googleapiclient.discovery.build(
            "places", "v1", developerKey=GOOGLE_API_KEY
        )

        # Use Text Search
        response = service.places().searchText(
            body={
                "textQuery": f"{query} in {location}",
                "maxResultCount": 5,
            },
            fields="places.displayName,places.formattedAddress,places.rating,"
                   "places.priceLevel,places.currentOpeningHours,places.nationalPhoneNumber"
        ).execute()

        results = []
        for place in response.get("places", []):
            name = place.get("displayName", {}).get("text", "Unknown")
            address = place.get("formattedAddress", "N/A")
            rating = place.get("rating", "N/A")
            phone = place.get("nationalPhoneNumber", "N/A")
            results.append(
                f"• **{name}** ⭐ {rating}\n"
                f"  📍 {address}\n"
                f"  📞 {phone}\n"
            )

        return "\n".join(results) if results else _mock_places(query, location)

    except Exception as e:
        return f"Places API note: {str(e)}\n\n" + _mock_places(query, location)


def _mock_places(query: str, location: str) -> str:
    """Fallback mock for Places API."""
    query_lower = query.lower()

    if "italian" in query_lower:
        return f"""
📍 Top Italian Places near {location}:

1. **Carbone** ⭐ 4.8 | 💰💰💰
   📍 181 Thompson St, {location}
   ⏰ Open: Tue-Sun 5pm-11pm
   📞 (512) 555-0190
   🏷️ Classic Italian fine dining, quiet atmosphere

2. **L'Oca d'Oro** ⭐ 4.6 | 💰💰
   📍 1900 Simond Ave, {location}
   ⏰ Open: Mon-Sat 5pm-10pm
   📞 (512) 555-0234
   🏷️ Modern Italian, farm-to-table

3. **Intero** ⭐ 4.7 | 💰💰
   📍 2612 E Cesar Chavez St, {location}
   ⏰ Open: Wed-Sun 5pm-10pm
   📞 (512) 555-0345
   🏷️ Rustic Italian, intimate setting
"""

    if "korean" in query_lower:
        return f"""
📍 Top Korean Places near {location}:

1. **Uchi** ⭐ 4.9 | 💰💰💰
   📍 801 S Lamar Blvd, {location}
   📞 (512) 555-0567
   🏷️ Korean-Japanese fusion, upscale

2. **Korea House** ⭐ 4.5 | 💰
   📍 2700 W Anderson Ln, {location}
   📞 (512) 555-0678
   🏷️ Traditional Korean, casual
"""

    return f"""
📍 Search results for "{query}" near {location}:

Multiple options found. I recommend narrowing your search
with cuisine type, budget range, or specific service needed.
"""
