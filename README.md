# Esoterica Astro Engine

Open-core astrology calculation service built around `Kerykeion` and `Swiss Ephemeris`.

## What it does

- Calculates natal planets
- Calculates house cusps
- Detects major natal aspects
- Builds transit planets and transit events
- Prepares internal domain types for future synastry support

## What it does not do

- No geocoding
- No prompts
- No AI interpretation
- No subscription logic
- No user profile or business logic

## API

### `GET /health`

Returns service health, engine version, and ephemeris configuration state.

### `POST /v1/natal-chart`

Example request:

```json
{
  "subject": {
    "date": "1990-01-01",
    "time": "12:30:00",
    "timezone": "+03:00",
    "lat": 55.7558,
    "lng": 37.6176
  },
  "options": {
    "zodiac": "tropical",
    "house_system": "placidus",
    "aspects": ["conjunction", "sextile", "square", "trine", "opposition", "quincunx"],
    "transit_at": "2026-03-23T12:00:00+03:00"
  }
}
```

## Local development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn astro_engine.main:app --host 127.0.0.1 --port 8010 --reload
```

## Ephemeris files

Swiss Ephemeris data files are not bundled by default.

Create an `ephe/` directory or set `ASTRO_ENGINE_EPHE_DIR`:

```bash
./scripts/fetch_ephemeris.sh
export ASTRO_ENGINE_EPHE_DIR="$(pwd)/ephe"
```

## Docker

```bash
docker build -t esoterica-astro-engine .
docker run --rm -p 8010:8010 \
  -e ASTRO_ENGINE_EPHE_DIR=/app/ephe \
  esoterica-astro-engine
```
