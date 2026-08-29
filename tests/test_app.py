import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class AppTestCase(unittest.TestCase):
    def test_app_starts_without_an_exception(self) -> None:
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py")
        app.run(timeout=10)
        self.assertEqual(app.exception, [])
        self.assertEqual(app.title[0].value, "Clima Seguro")

    def test_demo_mode_uses_a_scenario_picker(self) -> None:
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py")
        app.run(timeout=10)
        source_picker = next(item for item in app.button_group if item.key == "source_picker")
        source_picker.set_value("Simulação").run(timeout=10)
        scenario_picker = next(item for item in app.selectbox if item.key == "scenario_picker")
        self.assertEqual(scenario_picker.label, "Cenário de simulação")
        self.assertEqual(scenario_picker.value, "Granizo")
        self.assertEqual(app.exception, [])

    def test_insured_view_has_its_own_journey(self) -> None:
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py")
        app.run(timeout=10)
        experience_picker = next(item for item in app.button_group if item.key == "experience_picker")
        experience_picker.set_value("Visão do segurado").run(timeout=10)
        self.assertTrue(any(item.key == "insured_customer" for item in app.selectbox))
        self.assertTrue(any(item.key == "insured_analyze" for item in app.button))
        self.assertEqual(app.exception, [])


if __name__ == "__main__":
    unittest.main()
