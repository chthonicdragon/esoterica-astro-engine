from __future__ import annotations

from fastapi import FastAPI

from astro_engine import __version__
from astro_engine.api.v1.health import router as health_router
from astro_engine.api.v1.natal_chart import router as natal_chart_router

app = FastAPI(
    title="Esoterica Astro Engine",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(health_router)
app.include_router(natal_chart_router)


@app.get("/")
def root():
    return {
        "service": "esoterica-astro-engine",
        "status": "ok",
        "version": __version__,
    }
