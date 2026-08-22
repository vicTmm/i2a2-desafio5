import unittest

from crew_orchestrator import run_insurance_pipeline
from domain import DataSource, RiskLevel
from tools.scenario_tool import SCENARIOS, ScenarioTool


CUSTOMER = {
    "id": 20,
    "nome": "Cliente Cenário",
    "cidade": "São Paulo, SP",
    "latitude": -23.5,
    "longitude": -46.6,
    "tipo_seguro": "Automóvel",
    "telefone": "+5511999999999",
}


class ScenarioTest(unittest.TestCase):
    def test_all_scenarios_create_two_days(self) -> None:
        tool = ScenarioTool()
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario):
                self.assertEqual(len(tool.get_forecast(scenario).days), 2)

    def test_hail_scenario_runs_the_complete_agent_flow(self) -> None:
        result = run_insurance_pipeline(CUSTOMER, source=DataSource.DEMO, scenario="Granizo")
        self.assertEqual(result.source, DataSource.DEMO)
        self.assertEqual(result.scenario, "Granizo")
        self.assertEqual(result.risk.level, RiskLevel.ALTO)
        self.assertEqual(len(result.steps), 4)
        self.assertIsNotNone(result.communications)
        self.assertTrue(any(event.name.startswith("tempestade") for event in result.events))

    def test_safe_scenario_does_not_generate_messages(self) -> None:
        result = run_insurance_pipeline(CUSTOMER, source=DataSource.DEMO, scenario="Tempo seguro")
        self.assertEqual(result.risk.level, RiskLevel.BAIXO)
        self.assertFalse(result.risk.notify)
        self.assertIsNone(result.communications)
        self.assertIn("Não recomenda comunicação preventiva", result.steps[2].summary)
        self.assertNotIn("False", result.steps[2].summary)

    def test_unknown_scenario_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ScenarioTool().get_forecast("Inexistente")


if __name__ == "__main__":
    unittest.main()
