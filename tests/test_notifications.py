import unittest
from datetime import datetime, timezone

from domain import Customer
from notifications import simulate_notification_delivery


class NotificationSimulationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.customer = Customer(
            id=1,
            nome="Cliente Teste",
            cidade="São Paulo, SP",
            latitude=-23.5,
            longitude=-46.6,
            tipo_seguro="Automóvel",
            telefone="+5511999991234",
            email="cliente@example.com",
        )

    def test_simulation_creates_one_auditable_attempt_per_channel(self) -> None:
        timestamp = datetime(2026, 8, 21, 12, 0, tzinfo=timezone.utc)
        attempts = simulate_notification_delivery(
            self.customer,
            ["SMS", "WhatsApp", "E-mail"],
            created_at=timestamp,
            operation_id="SIM-TESTE",
        )

        self.assertEqual(len(attempts), 3)
        self.assertTrue(all(item.simulated for item in attempts))
        self.assertTrue(all(item.operation_id == "SIM-TESTE" for item in attempts))
        self.assertEqual(attempts[0].recipient, "••••••1234")
        self.assertEqual(attempts[2].recipient, "cl•••@example.com")

    def test_simulation_rejects_unknown_channel(self) -> None:
        with self.assertRaises(ValueError):
            simulate_notification_delivery(self.customer, ["Telegram"])

    def test_controlled_failure_is_auditable(self) -> None:
        attempts = simulate_notification_delivery(
            self.customer,
            ["SMS", "WhatsApp"],
            operation_id="SIM-FALHA",
            fail_channels={"WhatsApp"},
        )
        self.assertEqual(attempts[0].status, "Entregue (simulado)")
        self.assertEqual(attempts[1].status, "Falha (simulada)")
        self.assertEqual(attempts[1].failure_reason, "Indisponibilidade simulada do canal")

    def test_old_customer_without_email_remains_compatible(self) -> None:
        del self.customer.__dict__["email"]
        attempts = simulate_notification_delivery(
            self.customer,
            ["E-mail"],
            operation_id="SIM-LEGADO",
        )
        self.assertEqual(attempts[0].recipient, "não cadastrado")


if __name__ == "__main__":
    unittest.main()
