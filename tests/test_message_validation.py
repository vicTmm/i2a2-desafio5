import unittest

from domain import CommunicationBundle
from message_validation import review_communications


class MessageValidationTest(unittest.TestCase):
    def test_approves_safe_preventive_bundle(self) -> None:
        bundle = CommunicationBundle(
            sms="Alerta simulado: proteja o veículo e acompanhe a previsão.",
            whatsapp="Comunicação simulada. Evite áreas alagadas.",
            email_subject="Alerta preventivo simulado",
            email_body="Revise as áreas externas. Esta é uma simulação.",
        )
        self.assertTrue(review_communications(bundle).approved)

    def test_rejects_coverage_promise_and_missing_simulation_notice(self) -> None:
        bundle = CommunicationBundle(
            sms="Sua cobertura garantida está confirmada.",
            whatsapp="Seu sinistro será coberto.",
            email_subject="Aviso",
            email_body="Pagamento garantido.",
        )
        review = review_communications(bundle)
        self.assertFalse(review.approved)
        self.assertFalse(review.checks["Sem promessa indevida de cobertura"])
        self.assertFalse(review.checks["Comunicação identificada como simulação"])


if __name__ == "__main__":
    unittest.main()
