import httpx
from langchain_core.tools import tool


@tool
def detect_location(ip: str = "") -> dict:
    """Detect the user's geographic location based on their IP address.
    Returns country, region, city.
    If ip is empty, detects based on the server's public IP."""
    url = f"http://ip-api.com/json/{ip}" if ip else "http://ip-api.com/json/"

    try:
        resp = httpx.get(url, timeout=5)
        data = resp.json()

        if data.get("status") == "success":
            return {
                "country": data.get("country", ""),
                "country_code": data.get("countryCode", ""),
                "region": data.get("regionName", ""),
                "city": data.get("city", ""),
            }
    except Exception as e:
        return {"error": str(e)}

    return {"error": "Could not detect location"}


all_tools = [detect_location]
