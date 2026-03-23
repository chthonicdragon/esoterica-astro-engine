from __future__ import annotations

from fastapi import APIRouter

from astro_engine.domain.subject import NatalChartRequest
from astro_engine.providers.kerykeion_adapter import build_natal_chart_response

router = APIRouter(prefix="/v1")


@router.post("/natal-chart")
def natal_chart(request: NatalChartRequest):
    return build_natal_chart_response(request).model_dump()
