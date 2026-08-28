import unittest
from unittest.mock import patch

from agents.specialized_agents import CommunicationAgent
from domain import CommunicationBundle, Customer, RiskAssessment, RiskLevel


class CommunicationAgentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.customer = Customer(
            id=99,
            nome="Cliente Teste",
            cidade="Recife, PE",
            latitude=-8.05,
            longitude=-34.9,
            tipo_seguro="Residencial",
            telefone="+5500000000099",
        )
        self.risk = RiskAssessment(
            notify=True,
            level=RiskLevel.ALTO,
            reason="Chuva intensa.",
            hazards=["chuva de até 40 mm"],
        )

    @patch.dict("os.environ", {"GOOGLE_API_KEY": "teste"})
    def test_gemini_failure_uses_local_contingency(self) -> None:
        agent = CommunicationAgent()
        with patch.object(agent, "_call_gemini", side_effect=RuntimeError("indisponível")):
            bundle, source = agent.run(self.customer, self.risk)
        self.assertEqual(source, "modelo local")
        self.assertIn("simulado", bundle.whatsapp.lower())

    @patch.dict("os.environ", {"GOOGLE_API_KEY": "teste"})
    def test_unsafe_gemini_message_is_rejected(self) -> None:
        unsafe = CommunicationBundle(
            sms="Sua cobertura garantida está confirmada.",
            whatsapp="Seu sinistro será coberto.",
            email_subject="Aviso",
            email_body="Pagamento garantido.",
        )
        agent = CommunicationAgent()
        with patch.object(agent, "_call_gemini", return_value=unsafe):
            bundle, source = agent.run(self.customer, self.risk)
        self.assertEqual(source, "modelo local (contingência de validação)")
        self.assertNotIn("cobertura garantida", bundle.sms.lower())


if __name__ == "__main__":
    unittest.main()
