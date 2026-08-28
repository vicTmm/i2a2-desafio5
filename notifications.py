from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from domain import Customer, NotificationAttempt, mask_email, mask_phone


CHANNELS = ("SMS", "WhatsApp", "E-mail")


def simulate_notification_delivery(
    customer: Customer,
    channels: list[str],
    *,
    created_at: datetime | None = None,
    operation_id: str | None = None,
    fail_channels: set[str] | None = None,
) -> list[NotificationAttempt]:
    """Create an auditable delivery simulation without contacting providers."""
    invalid = set(channels) - set(CHANNELS)
    if invalid:
        raise ValueError(f"Canais inválidos: {', '.join(sorted(invalid))}")

    timestamp = created_at or datetime.now().astimezone()
    identifier = operation_id or f"SIM-{uuid4().hex[:8].upper()}"
    controlled_failures = fail_channels or set()
    invalid_failures = controlled_failures - set(CHANNELS)
    if invalid_failures:
        raise ValueError(f"Canais de falha inválidos: {', '.join(sorted(invalid_failures))}")
    attempts = []
    for channel in channels:
        # getattr keeps simulations compatible with Customer instances that
        # were retained by Streamlit before the optional email field existed.
        recipient = (
            mask_email(getattr(customer, "email", None))
            if channel == "E-mail"
            else mask_phone(customer.telefone)
        )
        attempts.append(
            NotificationAttempt(
                operation_id=identifier,
                customer_id=customer.id,
                customer_name=customer.nome,
                channel=channel,
                recipient=recipient,
                status="Falha (simulada)" if channel in controlled_failures else "Entregue (simulado)",
                failure_reason="Indisponibilidade simulada do canal" if channel in controlled_failures else None,
                created_at=timestamp,
            )
        )
    return attempts
