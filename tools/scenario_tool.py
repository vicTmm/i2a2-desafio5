from __future__ import annotations

from datetime import date, timedelta

from domain import DailyWeather, WeatherForecast


SCENARIOS = {
    "Granizo": {
        "description": "Tempestade com granizo e vento forte.",
        "weather_code": 99,
        "precipitation_mm": 18.0,
        "max_wind_kmh": 48.0,
    },
    "Chuva intensa": {
        "description": "Chuva acumulada com risco de alagamento.",
        "weather_code": 65,
        "precipitation_mm": 38.0,
        "max_wind_kmh": 28.0,
    },
    "Vento forte": {
        "description": "Vento com potencial para queda de objetos e destelhamento.",
        "weather_code": 3,
        "precipitation_mm": 2.0,
        "max_wind_kmh": 68.0,
    },
    "Tempo seguro": {
        "description": "Condições abaixo dos limites de risco.",
        "weather_code": 1,
        "precipitation_mm": 1.0,
        "max_wind_kmh": 12.0,
    },
}


class ScenarioTool:
    def get_forecast(self, scenario: str) -> WeatherForecast:
        if scenario not in SCENARIOS:
            raise ValueError(f"Cenário desconhecido: {scenario}")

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
                DailyWeather(
                    date=today + timedelta(days=1),
                    weather_code=1,
                    precipitation_mm=0.5,
                    max_wind_kmh=14.0,
                    temperature_min_c=17.0,
                    temperature_max_c=28.0,
                ),
            ],
        )
