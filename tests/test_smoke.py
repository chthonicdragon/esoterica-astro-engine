from fastapi.testclient import TestClient

from astro_engine.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"


def test_natal_chart_contract():
    payload = {
        "subject": {
            "date": "1990-01-01",
            "time": "12:30:00",
            "timezone": "+03:00",
            "lat": 55.7558,
            "lng": 37.6176,
        },
        "options": {
            "zodiac": "tropical",
            "house_system": "placidus",
            "aspects": ["conjunction", "sextile", "square", "trine", "opposition", "quincunx"],
            "transit_at": "2026-03-23T12:00:00+03:00",
        },
    }
    response = client.post("/v1/natal-chart", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["engine"] == "kerykeion-swiss"
    assert "natal" in data
    assert "transits" in data
