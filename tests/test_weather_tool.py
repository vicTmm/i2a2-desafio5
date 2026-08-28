import unittest
from unittest.mock import Mock

import requests

from tools.weather_tool import WeatherServiceError, WeatherTool


class WeatherToolTest(unittest.TestCase):
    def test_client_does_not_inherit_environment_proxies(self) -> None:
        tool = WeatherTool()
        self.assertFalse(tool.session.trust_env)

    def test_connection_error_has_a_safe_message(self) -> None:
        session = Mock(spec=requests.Session)
        session.get.side_effect = requests.ConnectionError("proxy details")
        tool = WeatherTool(timeout_seconds=0.01, session=session)

        with self.assertRaisesRegex(WeatherServiceError, "Não foi possível acessar"):
            tool.get_forecast(-23.5, -46.6)

    def test_timeout_has_a_safe_message(self) -> None:
        session = Mock(spec=requests.Session)
        session.get.side_effect = requests.Timeout("timeout")
        tool = WeatherTool(timeout_seconds=0.01, session=session)

        with self.assertRaisesRegex(WeatherServiceError, "demorou mais que o esperado"):
            tool.get_forecast(-23.5, -46.6)

    def test_parse_valid_response(self) -> None:
        result = WeatherTool._parse(
            {
                "timezone": "America/Sao_Paulo",
                "current": {"temperature_2m": 24.5, "wind_speed_10m": 12},
                "daily": {
                    "time": ["2026-08-21", "2026-08-22"],
                    "weather_code": [0, 95],
                    "precipitation_sum": [0, 14],
                    "wind_speed_10m_max": [10, 44],
                    "temperature_2m_min": [15, 16],
                    "temperature_2m_max": [26, 27],
                },
            }
        )
        self.assertEqual(len(result.days), 2)
        self.assertEqual(result.days[1].weather_code, 95)
        self.assertEqual(result.current_temperature_c, 24.5)

    def test_client_rejects_an_unsupported_horizon(self) -> None:
        with self.assertRaisesRegex(ValueError, "Horizonte inválido"):
            WeatherTool().get_forecast(-23.5, -46.6, 4)

    def test_parse_rejects_incomplete_response(self) -> None:
        with self.assertRaises(WeatherServiceError):
            WeatherTool._parse(
                {
                    "daily": {
                        "time": ["2026-08-21"],
                        "weather_code": [],
                        "precipitation_sum": [0],
                        "wind_speed_10m_max": [10],
                    }
                }
            )


if __name__ == "__main__":
    unittest.main()
