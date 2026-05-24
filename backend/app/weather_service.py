"""
Weather service — OpenWeatherMap API.
Falls back to a "FAST / FIRM" estimate if no API key is configured.
"""

import os
import httpx
from typing import Optional
from .models import WeatherData


OWM_URL = "https://api.openweathermap.org/data/2.5/weather"


async def fetch_weather(lat: float, lon: float) -> Optional[WeatherData]:
    api_key = os.getenv("OPENWEATHER_API_KEY", "")
    if not api_key or api_key == "your_openweathermap_api_key_here":
        return _default_weather()

    params = {"lat": lat, "lon": lon, "appid": api_key, "units": "imperial"}
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(OWM_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
    except Exception:
        return _default_weather()

    temp_f      = data.get("main", {}).get("temp", 70.0)
    humidity    = data.get("main", {}).get("humidity", 50)
    wind_ms     = data.get("wind", {}).get("speed", 0.0)
    wind_mph    = round(wind_ms, 1)
    wind_deg    = data.get("wind", {}).get("deg", 0)
    description = data.get("weather", [{}])[0].get("description", "clear")
    rain_1h     = data.get("rain", {}).get("1h", 0.0)
    snow_1h     = data.get("snow", {}).get("1h", 0.0)
    precip_mm   = rain_1h + snow_1h

    is_raining  = precip_mm > 0 or any(
        kw in description.lower() for kw in ("rain", "drizzle", "shower", "thunder")
    )

    track_cond, turf_cond = _estimate_conditions(temp_f, precip_mm, is_raining, humidity)

    return WeatherData(
        temp_f=round(temp_f, 1),
        description=description.capitalize(),
        wind_mph=wind_mph,
        wind_dir=_deg_to_dir(wind_deg),
        humidity=humidity,
        is_raining=is_raining,
        precip_mm=round(precip_mm, 2),
        track_condition_estimate=track_cond,
        turf_condition_estimate=turf_cond,
    )


def _estimate_conditions(temp_f: float, precip_mm: float, is_raining: bool, humidity: int):
    """Estimate track conditions from weather data."""
    if precip_mm >= 10:
        dirt = "MUDDY"
        turf = "HEAVY"
    elif precip_mm >= 3 or is_raining:
        dirt = "SLOPPY"
        turf = "SOFT"
    elif humidity >= 80 or precip_mm >= 0.5:
        dirt = "GOOD"
        turf = "GOOD"
    else:
        dirt = "FAST"
        turf = "FIRM"

    return dirt, turf


def _deg_to_dir(deg: int) -> str:
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
            "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return dirs[round(deg / 22.5) % 16]


def _default_weather() -> WeatherData:
    return WeatherData(
        temp_f=72.0,
        description="Weather data unavailable — set OPENWEATHER_API_KEY in .env",
        wind_mph=0.0,
        wind_dir="N",
        humidity=50,
        is_raining=False,
        precip_mm=0.0,
        track_condition_estimate="FAST",
        turf_condition_estimate="FIRM",
    )


def is_wet(weather: Optional[WeatherData]) -> bool:
    if not weather:
        return False
    cond = weather.track_condition_estimate.upper()
    return cond in {"SLOPPY", "MUDDY", "GOOD", "WET"}
