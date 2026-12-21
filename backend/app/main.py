import logging
import os

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

app = FastAPI(title="Learning GitHub Actions")

VERIFY_SSL = os.getenv("WEATHER_VERIFY_SSL", "true").strip().lower() != "false"

# Comma-separated list of frontend URLs allowed to call this API.
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins if origin.strip()],
    allow_methods=["GET"],
    allow_headers=["*"],
)

ITEMS = [
    {"id": 1, "name": "Learn workflows", "done": True},
    {"id": 2, "name": "Add a matrix build", "done": False},
    {"id": 3, "name": "Schedule a job", "done": False},
]

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/items")
def list_items() -> list[dict]:
    return ITEMS


@app.get("/items/{item_id}")
def get_item(item_id: int) -> dict:
    for item in ITEMS:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")


def fetch_current_weather(latitude: float, longitude: float) -> dict:
    """Call the free Open-Meteo API (no key needed). Tests replace this function."""
    # inside fetch_current_weather
    response = httpx.get(
        OPEN_METEO_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,wind_speed_10m",
        },
        timeout=10,
        verify=VERIFY_SSL,
    )
    response.raise_for_status()
    return response.json()


@app.get("/weather")
def weather(
    lat: float = Query(52.52, ge=-90, le=90),
    lon: float = Query(13.41, ge=-180, le=180),
) -> dict:
    try:
        data = fetch_current_weather(lat, lon)
    except httpx.HTTPStatusError as exc:
        logger.error("Open-Meteo returned %s: %s", exc.response.status_code, exc.response.text)
        raise HTTPException(status_code=502, detail="Weather service unavailable") from exc
    except httpx.HTTPError as exc:
        logger.exception("Could not reach Open-Meteo: %s")
        raise HTTPException(status_code=502, detail="Weather service unavailable") from exc
        

    current = data.get("current", {})
    return {
        "latitude": lat,
        "longitude": lon,
        "temperature_c": current.get("temperature_2m"),
        "wind_speed_kmh": current.get("wind_speed_10m"),
        "time": current.get("time"),
    }
