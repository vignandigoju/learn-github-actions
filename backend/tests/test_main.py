import httpx
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_items():
    response = client.get("/items")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_item_found():
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Learn workflows"


def test_get_item_not_found():
    response = client.get("/items/999")
    assert response.status_code == 404


# The tests below never call the real weather API. They swap in a fake
# function so CI stays fast and does not break if the API is down.

def test_weather_success(monkeypatch):
    def fake_fetch(latitude, longitude):
        return {"current": {"temperature_2m": 21.5, "wind_speed_10m": 9.0, "time": "2026-01-01T12:00"}}

    monkeypatch.setattr(main, "fetch_current_weather", fake_fetch)

    response = client.get("/weather", params={"lat": 10, "lon": 20})
    assert response.status_code == 200
    body = response.json()
    assert body["temperature_c"] == 21.5
    assert body["latitude"] == 10


def test_weather_upstream_failure(monkeypatch):
    def failing_fetch(latitude, longitude):
        raise httpx.ConnectError("network down")

    monkeypatch.setattr(main, "fetch_current_weather", failing_fetch)

    response = client.get("/weather")
    assert response.status_code == 502


def test_weather_rejects_bad_latitude():
    response = client.get("/weather", params={"lat": 500})
    assert response.status_code == 422
