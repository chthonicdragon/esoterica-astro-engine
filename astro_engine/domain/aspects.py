from __future__ import annotations

from astro_engine.domain.subject import AspectEntry, PlanetPosition, TransitEvent

MAJOR_ASPECTS = [
    {"type": "conjunction", "angle": 0, "orb": 3},
    {"type": "sextile", "angle": 60, "orb": 5},
    {"type": "square", "angle": 90, "orb": 5},
    {"type": "trine", "angle": 120, "orb": 5},
    {"type": "quincunx", "angle": 150, "orb": 4},
    {"type": "opposition", "angle": 180, "orb": 5},
]


def normalize_circular_distance(left: float, right: float) -> float:
    diff = abs(left - right) % 360
    return 360 - diff if diff > 180 else diff


def detect_requested_aspect(left_longitude: float, right_longitude: float, requested_aspects: list[str] | None = None):
    allowed = set(requested_aspects or [aspect["type"] for aspect in MAJOR_ASPECTS])
    distance = normalize_circular_distance(left_longitude, right_longitude)
    for aspect in MAJOR_ASPECTS:
        if aspect["type"] not in allowed:
            continue
        orb = abs(distance - aspect["angle"])
        if orb <= aspect["orb"]:
            return {"type": aspect["type"], "orb": orb}
    return None


def build_pairwise_detected_aspects(planets: list[PlanetPosition], requested_aspects: list[str] | None = None) -> list[AspectEntry]:
    aspects: list[AspectEntry] = []
    for left_index, left in enumerate(planets):
        for right in planets[left_index + 1 :]:
            aspect = detect_requested_aspect(left.longitude, right.longitude, requested_aspects)
            if not aspect:
                continue
            aspects.append(
                AspectEntry(
                    id=f"{left.id}-{aspect['type']}-{right.id}",
                    source=left.id,
                    target=right.id,
                    type=aspect["type"],
                    orb=aspect["orb"],
                    applying=None,
                )
            )
    return aspects


def resolve_house_by_longitude(longitude: float, houses: list) -> int | None:
    if not houses:
        return None
    sorted_houses = sorted(houses, key=lambda item: item.house)
    normalized = longitude % 360
    for index, current in enumerate(sorted_houses):
        next_house = sorted_houses[(index + 1) % len(sorted_houses)]
        start = current.longitude % 360
        end = next_house.longitude % 360
        in_range = start <= normalized < end if start < end else normalized >= start or normalized < end
        if in_range:
            return current.house
    return sorted_houses[0].house


def build_transit_events(
    natal_planets: list[PlanetPosition],
    natal_houses: list,
    transit_planets: list[PlanetPosition],
    requested_aspects: list[str] | None = None,
) -> list[TransitEvent]:
    events: list[TransitEvent] = []
    for transit_planet in transit_planets:
        for natal_planet in natal_planets:
            aspect = detect_requested_aspect(transit_planet.longitude, natal_planet.longitude, requested_aspects)
            if aspect:
                events.append(
                    TransitEvent(
                        id=f"{transit_planet.id}-{aspect['type']}-{natal_planet.id}",
                        transit_planet=transit_planet.id,
                        target=natal_planet.id,
                        type=aspect["type"],
                    )
                )

        house = resolve_house_by_longitude(transit_planet.longitude, natal_houses)
        if house:
            events.append(
                TransitEvent(
                    id=f"{transit_planet.id}-house-{house}",
                    transit_planet=transit_planet.id,
                    target=f"house:{house}",
                    type="house_ingress",
                )
            )
    return events
