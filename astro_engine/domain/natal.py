from __future__ import annotations

from astro_engine.domain.subject import HOUSES, PLANETS, HousePosition, PlanetPosition, parse_house_number


def build_planets(subject) -> list[PlanetPosition]:
    items: list[PlanetPosition] = []
    for planet_id, _ in PLANETS:
        point = getattr(subject, planet_id, None)
        if point is None:
            continue
        items.append(
            PlanetPosition(
                id=planet_id,
                longitude=float(getattr(point, "abs_pos", 0.0)),
                house=parse_house_number(getattr(point, "house", None)),
                retrograde=bool(getattr(point, "retrograde", False)),
                speed=float(getattr(point, "speed", 0.0)) if getattr(point, "speed", None) is not None else None,
            )
        )
    return items


def build_houses(subject) -> list[HousePosition]:
    items: list[HousePosition] = []
    for attr_name, house_number in HOUSES:
        point = getattr(subject, attr_name, None)
        if point is None:
            continue
        items.append(
            HousePosition(
                house=house_number,
                longitude=float(getattr(point, "abs_pos", 0.0)),
            )
        )
    return items
