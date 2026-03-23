from __future__ import annotations

from fastapi import APIRouter

from astro_engine import __version__
from astro_engine.domain.subject import resolve_ephemeris_dir, source_url

router = APIRouter()


@router.get("/health")
def health():
    ephe_dir = resolve_ephemeris_dir()
    return {
        "status": "ok",
        "engine": "kerykeion-swiss",
        "engine_version": __version__,
        "ephemeris_dir": str(ephe_dir),
        "ephemeris_configured": ephe_dir.exists(),
        "source_url": source_url(),
    }
