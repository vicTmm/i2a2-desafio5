from __future__ import annotations

from datetime import date, timedelta

from domain import DEFAULT_HORIZON_DAYS, SUPPORTED_HORIZONS, DailyWeather, WeatherForecast


SCENARIOS = {
    "Granizo": {
        "description": "Tempestade com granizo localizado.",
        "weather_code": 96,
        "precipitation_mm": 8.0,
        "max_wind_kmh": 35.0,
    },
    "Chuva moderada": {
        "description": "Chuva moderada com impacto diferente por cobertura.",
        "weather_code": 61,
        "precipitation_mm": 12.0,
        "max_wind_kmh": 18.0,
    },
    "Chuva intensa": {
        "description": "Chuva acumulada com risco de alagamento.",
        "weather_code": 65,
        "precipitation_mm": 25.0,
        "max_wind_kmh": 28.0,
    },
    "Vento moderado": {
        "description": "Rajadas moderadas com impacto diferente por cobertura.",
        "weather_code": 3,
        "precipitation_mm": 1.0,
        "max_wind_kmh": 38.0,
    },
    "Vento forte": {
        "description": "Vento com potencial para queda de objetos e destelhamento.",
        "weather_code": 3,
        "precipitation_mm": 2.0,
        "max_wind_kmh": 52.0,
    },
    "Tempo seguro": {
        "description": "Condições abaixo dos limites de risco.",
        "weather_code": 1,
        "precipitation_mm": 1.0,
        "max_wind_kmh": 12.0,
    },
}


class ScenarioTool:
    def get_forecast(
        self,
        scenario: str,
        horizon_days: int = DEFAULT_HORIZON_DAYS,
    ) -> WeatherForecast:
        if scenario not in SCENARIOS:
            raise ValueError(f"Cenário desconhecido: {scenario}")
        if horizon_days not in SUPPORTED_HORIZONS:
            raise ValueError(f"Horizonte inválido: {horizon_days}")

        values = SCENARIOS[scenario]
        today = date.today()
        return WeatherForecast(
            timezone="America/Sao_Paulo",
            current_temperature_c=24.0,
            current_wind_kmh=values["max_wind_kmh"] * 0.6,
            days=[
                DailyWeather(
                    date=today,
                    weather_code=values["weather_code"],
                    precipitation_mm=values["precipitation_mm"],
                    max_wind_kmh=values["max_wind_kmh"],
                    temperature_min_c=18.0,
                    temperature_max_c=27.0,
                ),
                *[
                DailyWeather(
                    date=today + timedelta(days=offset),
                    weather_code=1,
                    precipitation_mm=0.5,
                    max_wind_kmh=14.0,
                    temperature_min_c=17.0,
                    temperature_max_c=28.0,
                )
                for offset in range(1, horizon_days)
                ],
            ],
        )
