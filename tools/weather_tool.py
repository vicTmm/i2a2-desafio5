from __future__ import annotations

from typing import Any

import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from domain import DEFAULT_HORIZON_DAYS, SUPPORTED_HORIZONS, DailyWeather, WeatherForecast


class WeatherServiceError(RuntimeError):
    """The weather provider did not return a usable forecast."""


class WeatherTool:
    API_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        session: requests.Session | None = None,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.session = session or requests.Session()
        # Open-Meteo is a public endpoint. Do not inherit stale development
        # proxies (for example, 127.0.0.1:9) from the process environment.
        self.session.trust_env = False

    @retry(
        retry=retry_if_exception_type((requests.RequestException, WeatherServiceError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.5, min=0.5, max=4),
        reraise=True,
    )
    def get_forecast(
        self,
        latitude: float,
        longitude: float,
        horizon_days: int = DEFAULT_HORIZON_DAYS,
    ) -> WeatherForecast:
        if horizon_days not in SUPPORTED_HORIZONS:
            raise ValueError(f"Horizonte inválido: {horizon_days}")
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": ["temperature_2m", "wind_speed_10m"],
            "daily": [
                "weather_code",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "wind_speed_10m_max",
            ],
            "forecast_days": horizon_days,
            "timezone": "auto",
        }
        try:
            response = self.session.get(self.API_URL, params=params, timeout=self.timeout_seconds)
            response.raise_for_status()
            return self._parse(response.json())
        except requests.Timeout as error:
            raise WeatherServiceError(
                "A previsão demorou mais que o esperado. Tente novamente em alguns instantes."
            ) from error
        except requests.ConnectionError as error:
            raise WeatherServiceError(
                "Não foi possível acessar a previsão ao vivo. Verifique sua conexão ou use o modo Simulação."
            ) from error
        except requests.HTTPError as error:
            status = error.response.status_code if error.response is not None else "indisponível"
            raise WeatherServiceError(
                f"O serviço meteorológico respondeu com status {status}. Tente novamente mais tarde."
            ) from error
        except requests.RequestException as error:
            raise WeatherServiceError(
                "O serviço meteorológico está temporariamente indisponível."
            ) from error
        except (KeyError, TypeError, ValueError) as error:
            raise WeatherServiceError("A resposta meteorológica tem dados inválidos.") from error

    @staticmethod
    def _parse(data: dict[str, Any]) -> WeatherForecast:
        daily = data["daily"]
        dates = daily["time"]
        required = ("weather_code", "precipitation_sum", "wind_speed_10m_max")
        if not dates or any(len(daily[field]) != len(dates) for field in required):
            raise WeatherServiceError("A previsão meteorológica está incompleta.")

        days = [
            DailyWeather(
                date=day,
                weather_code=daily["weather_code"][index],
                precipitation_mm=daily["precipitation_sum"][index],
                max_wind_kmh=daily["wind_speed_10m_max"][index],
                temperature_min_c=daily.get("temperature_2m_min", [None] * len(dates))[index],
                temperature_max_c=daily.get("temperature_2m_max", [None] * len(dates))[index],
            )
            for index, day in enumerate(dates)
        ]
        current = data.get("current", {})
        return WeatherForecast(
            timezone=data.get("timezone", "auto"),
            current_temperature_c=current.get("temperature_2m"),
            current_wind_kmh=current.get("wind_speed_10m"),
            days=days,
        )

    def _run(self, latitude: float, longitude: float) -> WeatherForecast:
        """Compatibility wrapper for callers that still use the old method."""
        return self.get_forecast(latitude, longitude)
