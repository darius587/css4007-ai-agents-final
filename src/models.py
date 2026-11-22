from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class PartialRequest(BaseModel):
    """Что модель смогла извлечь из текста. Всё необязательное."""
    destination: str | None = None
    days: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    budget: float | None = None
    currency: str = "USD"
    interests: list[str] = Field(default_factory=list)

    @field_validator("destination")
    @classmethod
    def clean_destination(cls, v):
        v = (v or "").strip()
        return v or None

    @model_validator(mode="after")
    def derive_days(self):
        if self.days is None and self.start_date and self.end_date:
            self.days = (self.end_date - self.start_date).days + 1
        return self


class TravelRequest(BaseModel):
    """Полный валидный запрос."""
    destination: str = Field(min_length=2)
    days: int = Field(ge=1, le=14)
    budget: float = Field(gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    start_date: date | None = None
    interests: list[str] = Field(default_factory=list)


class Activity(BaseModel):
    name: str = Field(min_length=2)
    time_of_day: Literal["morning", "afternoon", "evening"]
    estimated_cost: float = Field(ge=0)


class DayPlan(BaseModel):
    day: int = Field(ge=1)
    title: str = Field(min_length=2)
    activities: list[Activity] = Field(min_length=1)


class Itinerary(BaseModel):
    destination: str
    currency: str
    days: list[DayPlan] = Field(min_length=1)

    @property
    def total_cost(self) -> float:
        return sum(a.estimated_cost for d in self.days for a in d.activities)