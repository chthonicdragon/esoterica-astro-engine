from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

PLANETS = [
    ("sun", "Sun"),
    ("moon", "Moon"),
    ("mercury", "Mercury"),
    ("venus", "Venus"),
    ("mars", "Mars"),
    ("jupiter", "Jupiter"),
    ("saturn", "Saturn"),
    ("uranus", "Uranus"),
    ("neptune", "Neptune"),
    ("pluto", "Pluto"),
]

HOUSES = [
    ("first_house", 1),
    ("second_house", 2),
    ("third_house", 3),
    ("fourth_house", 4),
    ("fifth_house", 5),
    ("sixth_house", 6),
    ("seventh_house", 7),
    ("eighth_house", 8),
    ("ninth_house", 9),
    ("tenth_house", 10),
    ("eleventh_house", 11),
    ("twelfth_house", 12),
]

HOUSE_NAME_TO_NUMBER = {
    "First_House": 1,
    "Second_House": 2,
    "Third_House": 3,
    "Fourth_House": 4,
    "Fifth_House": 5,
    "Sixth_House": 6,
    "Seventh_House": 7,
    "Eighth_House": 8,
    "Ninth_House": 9,
    "Tenth_House": 10,
    "Eleventh_House": 11,
    "Twelfth_House": 12,
}

HOUSE_SYSTEM_MAP = {
    "placidus": "P",
    "whole-sign": "W",
    "equal": "A",
}

DEFAULT_ASPECTS = [
    "conjunction",
    "sextile",
    "square",
    "trine",
    "opposition",
    "quincunx",
]


class SubjectInput(BaseModel):
    date: str
    time: str
    timezone: str = "+00:00"
    lat: float
    lng: float


class ChartOptions(BaseModel):
    zodiac: Literal["tropical", "sidereal"] = "tropical"
    house_system: Literal["placidus", "whole-sign", "equal"] = "placidus"
    aspects: list[Literal["conjunction", "sextile", "square", "trine", "opposition", "quincunx"]] = Field(
        default_factory=lambda: list(DEFAULT_ASPECTS)
    )
    transit_at: str | None = None


class NatalChartRequest(BaseModel):
    subject: SubjectInput
    options: ChartOptions = Field(default_factory=ChartOptions)


class PlanetPosition(BaseModel):
    id: Literal["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
    longitude: float
    house: int | None
    retrograde: bool = False
    speed: float | None = None


class HousePosition(BaseModel):
    house: int
    longitude: float


class AspectEntry(BaseModel):
    id: str
    type: Literal["conjunction", "sextile", "square", "trine", "opposition", "quincunx"]
    source: Literal["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
    target: Literal["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
    orb: float
    applying: bool | None = None


class TransitEvent(BaseModel):
    id: str
    transit_planet: Literal["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
    target: str
    type: Literal["conjunction", "sextile", "square", "trine", "opposition", "quincunx", "house_ingress"]
    starts_at: str | None = None
    exact_at: str | None = None
    ends_at: str | None = None


class NatalPayload(BaseModel):
    planets: list[PlanetPosition]
    houses: list[HousePosition]
    aspects: list[AspectEntry]


class TransitPayload(BaseModel):
    planets: list[PlanetPosition]
    events: list[TransitEvent]


class ResponseMeta(BaseModel):
    warnings: list[str] = Field(default_factory=list)
    source_url: str


class NatalChartResponse(BaseModel):
    engine: str
    engine_version: str
    generated_at: str
    natal: NatalPayload
    transits: TransitPayload
    meta: ResponseMeta


def parse_offset(raw: str | None) -> timezone:
    value = (raw or "").strip() or "+00:00"
    if value == "Z":
        value = "+00:00"
    sign = -1 if value.startswith("-") else 1
    parts = value[1:].split(":")
    hours = int(parts[0] or "0")
    minutes = int(parts[1] or "0") if len(parts) > 1 else 0
    return timezone(sign * timedelta(hours=hours, minutes=minutes))


def build_subject_datetime(subject: SubjectInput) -> datetime:
    birth_time = subject.time if len(subject.time) == 8 else f"{subject.time}:00"
    offset = parse_offset(subject.timezone)
    return datetime.fromisoformat(f"{subject.date}T{birth_time}").replace(tzinfo=offset)


def build_transit_datetime(request: NatalChartRequest) -> datetime:
    raw = str(request.options.transit_at or "").strip()
    if not raw:
        return build_subject_datetime(request.subject)
    if raw.endswith("Z"):
        raw = raw.replace("Z", "+00:00")
    if "+" not in raw[10:] and "-" not in raw[10:]:
        raw = f"{raw}{request.subject.timezone}"
    return datetime.fromisoformat(raw)


def to_utc_parts(value: datetime) -> tuple[int, int, int, int, int, int]:
    utc_value = value.astimezone(timezone.utc)
    return (
        utc_value.year,
        utc_value.month,
        utc_value.day,
        utc_value.hour,
        utc_value.minute,
        utc_value.second,
    )


def parse_house_number(raw_house: str | None) -> int | None:
    if not raw_house:
        return None
    return HOUSE_NAME_TO_NUMBER.get(str(raw_house))


def resolve_ephemeris_dir() -> Path:
    configured = str(os.getenv("ASTRO_ENGINE_EPHE_DIR") or "").strip()
    if configured:
        return Path(configured).expanduser().resolve()
    return Path(__file__).resolve().parents[2] / "ephe"


def source_url() -> str:
    return str(os.getenv("ASTRO_ENGINE_SOURCE_URL") or "https://github.com/your-org/esoterica-astro-engine").strip()
