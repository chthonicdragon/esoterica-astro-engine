from __future__ import annotations

from pydantic import BaseModel, Field


class SynastrySubject(BaseModel):
    label: str = "subject"
    date: str
    time: str
    timezone: str = "+00:00"
    lat: float
    lng: float


class CompatibilityPoint(BaseModel):
    source_id: str
    target_id: str
    score: float = 0.0
    note: str | None = None


class SynastryPreparation(BaseModel):
    subject_a: SynastrySubject
    subject_b: SynastrySubject
    compatibility_points: list[CompatibilityPoint] = Field(default_factory=list)
