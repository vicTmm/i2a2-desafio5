from __future__ import annotations

import unicodedata

from domain import CommunicationBundle, CommunicationReview


FORBIDDEN_COVERAGE_PROMISES = (
    "cobertura garantida",
    "indenização garantida",
    "sinistro será coberto",
    "pagamento garantido",
)
ACTION_TERMS = (
    "acompanhe",
    "evite",
    "feche",
    "guarde",
    "oriente",
    "proteja",
    "recolha",
    "revise",
    "desobstrua",
)


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return " ".join(value.split())


def review_communications(bundle: CommunicationBundle) -> CommunicationReview:
    texts = [bundle.sms, bundle.whatsapp, bundle.email_subject, bundle.email_body]
    combined = _normalize(" ".join(texts))
    checks = {
        "SMS dentro do limite de 160 caracteres": len(bundle.sms) <= 160,
        "Todos os canais possuem conteúdo": all(text.strip() for text in texts),
        "Comunicação identificada como simulação": "simulad" in combined,
        "Sem promessa indevida de cobertura": not any(term in combined for term in FORBIDDEN_COVERAGE_PROMISES),
        "Inclui orientação preventiva prática": any(term in combined for term in ACTION_TERMS),
    }
    issues = [label for label, passed in checks.items() if not passed]
    return CommunicationReview(approved=not issues, checks=checks, issues=issues)
