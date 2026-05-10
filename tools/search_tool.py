"""
ARIA — Search Tool
Uses Tavily API for intelligent web search tailored for finding
restaurants, services, and appointments.
"""

from langchain_core.tools import tool
from config import TAVILY_API_KEY


@tool
def search_web(query: str) -> str:
    """
    Search the web for restaurants, services, appointments, or any information.
    Use this when you need to find places, check availability, read reviews,
    or gather information about businesses and services.

    Args:
        query: A natural language search query. Be specific — include location,
               type of place, and any filters like budget or rating.

    Returns:
        Structured search results with relevant information.
    """
    if not TAVILY_API_KEY:
        return _mock_search(query)

    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=TAVILY_API_KEY)
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=5,
            include_answer=True,
        )

        # Format results
        results = []
        if response.get("answer"):
            results.append(f"Summary: {response['answer']}\n")

        for r in response.get("results", []):
            results.append(
                f"• {r.get('title', 'No title')}\n"
                f"  {r.get('content', '')[:200]}\n"
                f"  URL: {r.get('url', '')}\n"
            )

        return "\n".join(results) if results else "No results found."

    except Exception as e:
        return f"Search error: {str(e)}. Using fallback data.\n" + _mock_search(query)


def _mock_search(query: str) -> str:
    """Fallback mock search for demo/offline mode."""
    query_lower = query.lower()

    if "italian" in query_lower and ("restaurant" in query_lower or "dinner" in query_lower):
        return """
🔍 Search Results — Italian Restaurants in Austin, TX:

1. **Carbone** ⭐ 4.8
   📍 181 Thompson St, Austin, TX
   💰 $65-90 per person | 🍝 Classic Italian
   🔇 Quiet, intimate atmosphere
   📞 (512) 555-0190
   ✅ Reservations available Friday 7pm, 7:30pm, 8pm

2. **L'Oca d'Oro** ⭐ 4.6
   📍 1900 Simond Ave, Austin, TX
   💰 $50-75 per person | 🍝 Modern Italian
   🔇 Moderate noise level
   📞 (512) 555-0234
   ✅ Reservations available Friday 6:30pm, 8pm

3. **Intero** ⭐ 4.7
   📍 2612 E Cesar Chavez St, Austin, TX
   💰 $55-80 per person | 🍝 Rustic Italian
   🔇 Cozy and quiet
   📞 (512) 555-0345
   ✅ Reservations available Friday 7pm, 8:30pm
"""

    if "korean" in query_lower and ("restaurant" in query_lower or "dinner" in query_lower):
        return """
🔍 Search Results — Korean Restaurants in Austin, TX:

1. **Uchi** ⭐ 4.9
   📍 801 S Lamar Blvd, Austin, TX
   💰 $60-90 per person | 🇰🇷 Korean-Japanese Fusion
   📞 (512) 555-0567
   ✅ Reservations available

2. **Korea House** ⭐ 4.5
   📍 2700 W Anderson Ln, Austin, TX
   💰 $30-50 per person | 🇰🇷 Traditional Korean
   📞 (512) 555-0678
   ✅ Walk-in available
"""

    if "dentist" in query_lower:
        return """
🔍 Search Results — Dentists in Austin, TX:

1. **Dr. Sarah Smith, DDS** ⭐ 4.8
   📍 450 Medical Pkwy, Austin, TX
   💰 Accepts most insurance
   ⏰ Morning slots: Mon 9am, Wed 10am, Thu 9:30am
   📞 (512) 555-0123

2. **Austin Dental Care** ⭐ 4.6
   📍 1200 Congress Ave, Austin, TX
   💰 Accepts most insurance
   ⏰ Morning slots: Tue 8:30am, Fri 9am
   📞 (512) 555-0789
"""

    if "haircut" in query_lower or "salon" in query_lower or "barber" in query_lower:
        return """
🔍 Search Results — Hair Salons in Austin, TX:

1. **StyleCo Salon** ⭐ 4.7
   📍 820 S Congress Ave, Austin, TX
   💰 $35-55 | ✂️ Men's & Women's cuts
   ⏰ Available: Sun 2pm, Mon 10am, Wed 11am
   📞 (512) 555-0456

2. **Birds Barbershop** ⭐ 4.5
   📍 2110 S Lamar Blvd, Austin, TX
   💰 $30-45 | ✂️ Walk-ins welcome
   📞 (512) 555-0891
"""

    # Generic fallback
    return f"""
🔍 Search Results for "{query}":

Found several options in Austin, TX area.
Please provide more specific details (type of service, budget, preferred time)
so I can narrow down the best matches for you.
"""
