from __future__ import annotations

from datetime import datetime, timezone

from kerykeion import AstrologicalSubjectFactory
import swisseph as swe

from astro_engine import __version__
from astro_engine.domain.aspects import build_pairwise_detected_aspects, build_transit_events
from astro_engine.domain.natal import build_houses, build_planets
from astro_engine.domain.subject import (
    HOUSE_SYSTEM_MAP,
    PLANETS,
    NatalChartRequest,
    NatalChartResponse,
    NatalPayload,
    ResponseMeta,
    TransitPayload,
    build_subject_datetime,
    build_transit_datetime,
    resolve_ephemeris_dir,
    source_url,
    to_utc_parts,
)
from astro_engine.domain.transits import build_transit_planets


def configure_ephemeris() -> list[str]:
    warnings: list[str] = []
    ephe_dir = resolve_ephemeris_dir()
    if ephe_dir.exists():
        swe.set_ephe_path(str(ephe_dir))
    else:
        warnings.append(f"Ephemeris directory is not configured: {ephe_dir}")
    return warnings


def build_subject(name: str, request: NatalChartRequest, moment):
    year, month, day, hour, minute, second = to_utc_parts(moment)
    zodiac = "Sidereal" if request.options.zodiac == "sidereal" else "Tropical"
    sidereal_mode = "LAHIRI" if zodiac == "Sidereal" else None
    house_system = HOUSE_SYSTEM_MAP.get(request.options.house_system, "P")
    active_points = [point_name for _, point_name in PLANETS]

    return AstrologicalSubjectFactory.from_birth_data(
        name=name,
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        seconds=second,
        lng=float(request.subject.lng),
        lat=float(request.subject.lat),
        tz_str="UTC",
        online=False,
        zodiac_type=zodiac,
        sidereal_mode=sidereal_mode,
        houses_system_identifier=house_system,
        active_points=active_points,
    )


def build_natal_chart_response(request: NatalChartRequest) -> NatalChartResponse:
    warnings = configure_ephemeris()

    natal_subject = build_subject(
        name="Natal",
        request=request,
        moment=build_subject_datetime(request.subject),
    )
    transit_subject = build_subject(
        name="Transit",
        request=request,
        moment=build_transit_datetime(request),
    )

    natal_planets = build_planets(natal_subject)
    natal_houses = build_houses(natal_subject)
    natal_aspects = build_pairwise_detected_aspects(natal_planets, request.options.aspects)
    transit_planets = build_transit_planets(transit_subject)
    transit_events = build_transit_events(
        natal_planets=natal_planets,
        natal_houses=natal_houses,
        transit_planets=transit_planets,
        requested_aspects=request.options.aspects,
    )

    return NatalChartResponse(
        engine="kerykeion-swiss",
        engine_version=__version__,
        generated_at=datetime.now(timezone.utc).isoformat(),
        natal=NatalPayload(
            planets=natal_planets,
            houses=natal_houses,
            aspects=natal_aspects,
        ),
        transits=TransitPayload(
            planets=transit_planets,
            events=transit_events,
        ),
        meta=ResponseMeta(
            warnings=warnings,
            source_url=source_url(),
        ),
    )
