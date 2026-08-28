from __future__ import annotations

import unicodedata
import json
from dataclasses import dataclass
from pathlib import Path

from domain import RiskAssessment, RiskEvidence, RiskLevel, WeatherForecast


HAIL_CODES = {96, 99}
STORM_CODES = {95, 96, 99}


@dataclass(frozen=True)
class Thresholds:
    medium_rain: float
    high_rain: float
    medium_wind: float
    high_wind: float


RULES_PATH = Path(__file__).resolve().parent / "data" / "risk_rules.json"


def load_rules(path: Path = RULES_PATH) -> dict[str, Thresholds]:
    with path.open(encoding="utf-8") as file:
        raw_rules = json.load(file)
    return {name: Thresholds(**values) for name, values in raw_rules.items()}


RULES = load_rules()


def _normalize(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(character for character in normalized if not unicodedata.combining(character)).lower()


def _coverages(insurance_type: str) -> list[str]:
    normalized = _normalize(insurance_type)
    return [coverage for coverage in RULES if coverage in normalized]


def assess_risk(insurance_type: str, forecast: WeatherForecast) -> RiskAssessment:
    coverages = _coverages(insurance_type)
    if not coverages:
        return RiskAssessment(
            notify=False,
            level=RiskLevel.BAIXO,
            reason=f"Não há uma regra cadastrada para o seguro {insurance_type}.",
        )

    max_rain = max(day.precipitation_mm for day in forecast.days)
    max_wind = max(day.max_wind_kmh for day in forecast.days)
    codes = {day.weather_code for day in forecast.days}
    level = RiskLevel.BAIXO
    hazards: set[str] = set()
    evidence: list[RiskEvidence] = []

    for coverage in coverages:
        rule = RULES[coverage]
        if max_rain >= rule.high_rain:
            level = max(level, RiskLevel.ALTO)
            hazards.add(f"chuva de até {max_rain:.1f} mm")
            evidence.append(RiskEvidence(coverage=coverage, metric="Chuva máxima", observed_value=max_rain, threshold=rule.high_rain, unit="mm", resulting_level=RiskLevel.ALTO))
        elif max_rain >= rule.medium_rain:
            level = max(level, RiskLevel.MEDIO)
            hazards.add(f"chuva de até {max_rain:.1f} mm")
            evidence.append(RiskEvidence(coverage=coverage, metric="Chuva máxima", observed_value=max_rain, threshold=rule.medium_rain, unit="mm", resulting_level=RiskLevel.MEDIO))

        if max_wind >= rule.high_wind:
            level = max(level, RiskLevel.ALTO)
            hazards.add(f"vento de até {max_wind:.1f} km/h")
            evidence.append(RiskEvidence(coverage=coverage, metric="Vento máximo", observed_value=max_wind, threshold=rule.high_wind, unit="km/h", resulting_level=RiskLevel.ALTO))
        elif max_wind >= rule.medium_wind:
            level = max(level, RiskLevel.MEDIO)
            hazards.add(f"vento de até {max_wind:.1f} km/h")
            evidence.append(RiskEvidence(coverage=coverage, metric="Vento máximo", observed_value=max_wind, threshold=rule.medium_wind, unit="km/h", resulting_level=RiskLevel.MEDIO))

        if coverage == "automovel" and codes & HAIL_CODES:
            level = RiskLevel.ALTO
            hazards.add("possibilidade de granizo")
            evidence.append(RiskEvidence(coverage=coverage, metric="Código meteorológico", observed_value=", ".join(map(str, sorted(codes & HAIL_CODES))), operator="em", threshold="96, 99", resulting_level=RiskLevel.ALTO))
        elif codes & STORM_CODES:
            level = max(level, RiskLevel.MEDIO)
            hazards.add("possibilidade de tempestade")
            evidence.append(RiskEvidence(coverage=coverage, metric="Código meteorológico", observed_value=", ".join(map(str, sorted(codes & STORM_CODES))), operator="em", threshold="95, 96, 99", resulting_level=RiskLevel.MEDIO))

    ordered_hazards = sorted(hazards)
    reason = (
        "Risco identificado: " + ", ".join(ordered_hazards) + "."
        if ordered_hazards
        else "A previsão não ultrapassa os limites da cobertura."
    )
    return RiskAssessment(
        notify=level >= RiskLevel.MEDIO,
        level=level,
        reason=reason,
        hazards=ordered_hazards,
        evidence=evidence,
    )
