import unittest

from domain import DailyWeather, RiskLevel, WeatherForecast
from risk_engine import assess_risk


def forecast(*, rain: float = 0, wind: float = 0, code: int = 0) -> WeatherForecast:
    return WeatherForecast(
        timezone="America/Sao_Paulo",
        days=[
            DailyWeather(
                date="2026-08-21",
                weather_code=code,
                precipitation_mm=rain,
                max_wind_kmh=wind,
            )
        ],
    )


class RiskEngineTest(unittest.TestCase):
    def test_low_risk_does_not_notify(self) -> None:
        result = assess_risk("Automóvel", forecast(rain=2, wind=10))
        self.assertEqual(result.level, RiskLevel.BAIXO)
        self.assertFalse(result.notify)

    def test_automobile_rain_limit_is_high(self) -> None:
        result = assess_risk("Automóvel", forecast(rain=10))
        self.assertEqual(result.level, RiskLevel.ALTO)
        self.assertTrue(result.notify)
        self.assertEqual(result.evidence[0].metric, "Chuva máxima")
        self.assertEqual(result.evidence[0].observed_value, 10)
        self.assertEqual(result.evidence[0].threshold, 10)

    def test_hail_is_high_for_automobile(self) -> None:
        result = assess_risk("Automóvel", forecast(code=96))
        self.assertEqual(result.level, RiskLevel.ALTO)
        self.assertIn("possibilidade de granizo", result.hazards)

    def test_combined_insurance_uses_both_rules(self) -> None:
        result = assess_risk("Residencial e Automóvel", forecast(rain=10))
        self.assertEqual(result.level, RiskLevel.ALTO)

    def test_business_rules_are_supported(self) -> None:
        result = assess_risk("Empresarial", forecast(wind=50))
        self.assertEqual(result.level, RiskLevel.ALTO)

    def test_unknown_insurance_does_not_create_a_false_alert(self) -> None:
        result = assess_risk("Viagem", forecast(rain=100, wind=100))
        self.assertEqual(result.level, RiskLevel.BAIXO)
        self.assertFalse(result.notify)
        self.assertEqual(result.evidence, [])


if __name__ == "__main__":
    unittest.main()
