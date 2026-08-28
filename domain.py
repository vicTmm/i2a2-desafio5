from __future__ import annotations

from datetime import date, datetime
from enum import Enum, IntEnum
from typing import Any

from pydantic import BaseModel, Field


SUPPORTED_HORIZONS = (2, 3, 5, 7)
DEFAULT_HORIZON_DAYS = 3


class Customer(BaseModel):
    id: int
    nome: str = Field(min_length=1)
    cidade: str = Field(min_length=1)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    tipo_seguro: str = Field(min_length=1)
    telefone: str = Field(min_length=8)
    email: str | None = None
    policy_number: str | None = None
    preferred_channel: str | None = None


class DailyWeather(BaseModel):
    date: date
    weather_code: int
    precipitation_mm: float = Field(ge=0)
    max_wind_kmh: float = Field(ge=0)
    temperature_min_c: float | None = None
    temperature_max_c: float | None = None


class WeatherForecast(BaseModel):
    timezone: str
    current_temperature_c: float | None = None
    current_wind_kmh: float | None = Field(default=None, ge=0)
    days: list[DailyWeather] = Field(min_length=1)


class RiskLevel(IntEnum):
    BAIXO = 0
    MEDIO = 1
    ALTO = 2


class RiskEvidence(BaseModel):
    coverage: str
    metric: str
    observed_value: float | str
    operator: str = ">="
    threshold: float | str
    unit: str = ""
    resulting_level: RiskLevel
    matched: bool = True


class RiskAssessment(BaseModel):
    notify: bool
    level: RiskLevel
    reason: str
    hazards: list[str] = Field(default_factory=list)
    evidence: list[RiskEvidence] = Field(default_factory=list)


class DataSource(str, Enum):
    LIVE = "live"
    DEMO = "demo"


class ClimateEvent(BaseModel):
    name: str
    detail: str
    date: date


class CommunicationBundle(BaseModel):
    sms: str = Field(max_length=160)
    whatsapp: str
    email_subject: str
    email_body: str


class CommunicationReview(BaseModel):
    approved: bool
    checks: dict[str, bool]
    issues: list[str] = Field(default_factory=list)


class AgentStep(BaseModel):
    agent: str
    status: str = "concluído"
    summary: str


class PipelineResult(BaseModel):
    customer: Customer
    forecast: WeatherForecast
    risk: RiskAssessment
    source: DataSource = DataSource.LIVE
    source_label: str = "Open-Meteo"
    source_status: str = "Dados obtidos com sucesso"
    analyzed_at: datetime = Field(default_factory=lambda: datetime.now().astimezone())
    scenario: str | None = None
    events: list[ClimateEvent] = Field(default_factory=list)
    communications: CommunicationBundle | None = None
    communication_review: CommunicationReview | None = None
    steps: list[AgentStep] = Field(default_factory=list)
    message: str | None = None
    message_source: str | None = None
    simulated: bool = True


class NotificationAttempt(BaseModel):
    operation_id: str
    customer_id: int
    customer_name: str
    channel: str
    recipient: str
    status: str
    failure_reason: str | None = None
    created_at: datetime
    simulated: bool = True


class CustomerList(BaseModel):
    customers: list[Customer]

    @classmethod
    def from_json_data(cls, data: Any) -> "CustomerList":
        return cls(customers=[Customer.model_validate(item) for item in data])


def mask_phone(phone: str) -> str:
    digits = "".join(character for character in phone if character.isdigit())
    if len(digits) < 4:
        return "••••"
    return f"••••••{digits[-4:]}"


def mask_email(email: str | None) -> str:
    if not email or "@" not in email:
        return "não cadastrado"
    local, domain = email.split("@", 1)
    visible = local[:2] if len(local) > 1 else local[:1]
    return f"{visible}•••@{domain}"
