"""
Weather Service
Fetches real-time weather data from Open-Meteo API (free, no API key needed)
Used to adjust ETA predictions and chatbot responses.
"""
import httpx
import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

# WMO Weather Code → human readable description
WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Icy fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Heavy drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Severe thunderstorm",
}

# Weather codes that are considered bad for delivery
BAD_WEATHER_CODES = {45, 48, 51, 53, 55, 61, 63, 65, 71, 73, 75, 95, 96, 99}


async def get_weather(lat: float, lng: float) -> Optional[Dict]:
    """
    Fetch current weather at a location using Open-Meteo.
    Returns dict with: temperature, windspeed, weathercode, description, is_bad_weather
    """
    try:
        params = {
            "latitude": lat,
            "longitude": lng,
            "current_weather": "true",
            "wind_speed_unit": "kmh"
        }
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(OPEN_METEO_URL, params=params)
            response.raise_for_status()
            data = response.json()

        current = data.get("current_weather", {})
        code = current.get("weathercode", 0)
        description = WEATHER_CODES.get(code, "Unknown conditions")

        return {
            "temperature": current.get("temperature"),
            "windspeed": current.get("windspeed"),
            "weathercode": code,
            "description": description,
            "is_bad_weather": code in BAD_WEATHER_CODES
        }

    except Exception as e:
        logger.warning(f"Weather fetch failed for ({lat}, {lng}): {e}")
        return None


def get_weather_eta_multiplier(weather: Optional[Dict]) -> float:
    """
    Returns an ETA multiplier based on weather conditions.
    Bad weather adds 20-50% to delivery time.
    """
    if not weather or not weather.get("is_bad_weather"):
        return 1.0       # normal conditions
    windspeed = weather.get("windspeed", 0)
    if windspeed > 50:
        return 1.5       # very windy — 50% longer
    return 1.2           # mild bad weather — 20% longer
