from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable


FACTOR_LABELS = {
    "Atrasos": "historial reciente de atrasos",
    "Utilizacion": "nivel de utilización del crédito",
    "Gastos_ingresos": "relación entre gastos e ingresos",
    "Deuda_ingreso": "deuda en relación con el ingreso anual",
    "Servicios": "puntualidad en el pago de servicios básicos",
    "Antiguedad": "antigüedad laboral",
    "Experiencia_crediticia": "experiencia crediticia",
    "Billetera": "actividad en billetera digital",
    "Empleo": "estabilidad asociada al tipo de empleo",
    "Dependientes": "carga económica por dependientes",
    "Sin_historial": "ausencia de historial crediticio",
}

DIMENSION_LABELS = {
    "capacidad_pago": "Capacidad de pago",
    "endeudamiento": "Endeudamiento",
    "comportamiento_pago": "Comportamiento de pago",
    "estabilidad": "Estabilidad financiera",
    "inclusion_financiera": "Inclusión financiera",
}


@dataclass(frozen=True)
class ExplanationBundle:
    summary: str
    analyst_summary: str
    client_message: str
    risk_factors: tuple[str, ...]
    protective_factors: tuple[str, ...]
    decision_reasons: tuple[str, ...]
    review_reason: str | None
    next_steps: tuple[str, ...]
    disclaimer: str
    trace: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _safe_percentage(value: float | None) -> str:
    if value is None:
        return "no disponible"
    return f"{float(value) * 100:.1f} %"


def _score_band(score: int) -> str:
    if score >= 750:
        return "Excelente"
    if score >= 650:
        return "Bueno"
    if score >= 550:
        return "Moderado"
    if score >= 450:
        return "Alto"
    return "Muy alto"


def _decision_phrase(decision: str) -> str:
    return {
        "Aprobar": "aprobación recomendada",
        "Rechazar": "rechazo sugerido",
        "Revisión humana": "revisión humana requerida",
    }.get(decision, "evaluación pendiente")


def _top_risk_factors(
    expert_result: dict[str, Any],
    limit: int,
) -> tuple[str, ...]:
    contributions = expert_result.get("contributions", {}) or {}
    ordered = sorted(
        contributions.items(),
        key=lambda item: float(item[1]),
        reverse=True,
    )

    messages: list[str] = []
    for name, value in ordered:
        numeric = float(value)
        if numeric <= 0:
            continue
        label = FACTOR_LABELS.get(name, str(name))
        messages.append(
            f"El {label} incrementó la evaluación de riesgo "
            f"en aproximadamente {numeric * 100:.1f} puntos."
        )
        if len(messages) >= limit:
            break

    return tuple(messages)


def _top_protective_factors(
    expert_result: dict[str, Any],
    limit: int,
) -> tuple[str, ...]:
    factors = expert_result.get("factors", {}) or {}
    ordered = sorted(
        factors.items(),
        key=lambda item: float(item[1]),
    )

    messages: list[str] = []
    for name, value in ordered:
        numeric = float(value)
        if numeric > 0.35:
            continue
        label = FACTOR_LABELS.get(name, str(name))
        messages.append(
            f"El {label} presenta una señal favorable dentro del Modelo Experto."
        )
        if len(messages) >= limit:
            break

    return tuple(messages)


def _dimension_messages(
    dimensions: dict[str, Any] | None,
) -> tuple[str, ...]:
    if not dimensions:
        return ()

    ordered = sorted(
        dimensions.items(),
        key=lambda item: float(item[1]),
    )

    messages: list[str] = []
    for name, value in ordered[:2]:
        label = DIMENSION_LABELS.get(name, str(name))
        messages.append(
            f"{label}: {float(value):.1f}/100, una de las dimensiones "
            "que requiere mayor atención."
        )
    return tuple(messages)


def _next_steps(
    decision: str,
    risk_factors: Iterable[str],
) -> tuple[str, ...]:
    if decision == "Aprobar":
        return (
            "Confirmar documentación y condiciones finales del crédito.",
            "Mantener monitoreo normal del comportamiento de pago.",
        )

    if decision == "Rechazar":
        return (
            "Comunicar los factores principales de manera comprensible.",
            "Ofrecer un canal para corregir datos o solicitar revisión.",
            "Evitar presentar la recomendación como una decisión irreversible.",
        )

    return (
        "Asignar el caso a un analista de crédito.",
        "Verificar documentos, contexto y posibles inconsistencias.",
        "Registrar la justificación de la decisión humana.",
    )


def generate_explanation(
    expert_result: dict[str, Any],
    predictive_result: dict[str, Any] | None,
    hybrid_result: dict[str, Any],
    dimensions: dict[str, Any] | None = None,
    warnings: Iterable[str] = (),
    max_factors: int = 4,
) -> ExplanationBundle:
    """
    Genera explicaciones separadas para analista y cliente.

    La explicación:
    - informa asociaciones y contribuciones;
    - no afirma causalidad;
    - conserva las salidas de cada modelo por separado;
    - explica por qué se requiere revisión humana;
    - evita revelar detalles técnicos innecesarios al cliente.
    """
    decision = str(hybrid_result["decision"])
    expert_score = int(expert_result["score_300_850"])
    expert_risk = float(expert_result["risk_probability"])
    predictive_probability = (
        float(predictive_result["probability"])
        if predictive_result is not None
        else None
    )
    hybrid_probability = hybrid_result.get("hybrid_probability")
    confidence = str(hybrid_result.get("confidence", "No determinada"))
    rule = str(hybrid_result.get("decision_rule", "Regla no especificada"))
    reasons = tuple(
        str(item)
        for item in hybrid_result.get("reasons", [])
        if str(item).strip()
    )
    warning_list = tuple(
        str(item)
        for item in warnings
        if str(item).strip()
    )

    risk_factors = _top_risk_factors(
        expert_result,
        max_factors,
    )
    protective_factors = _top_protective_factors(
        expert_result,
        max_factors,
    )
    dimension_notes = _dimension_messages(dimensions)

    summary = (
        f"Score APOLO {expert_score}/850 "
        f"({_score_band(expert_score)}); "
        f"riesgo experto {_safe_percentage(expert_risk)}; "
        f"probabilidad predictiva {_safe_percentage(predictive_probability)}; "
        f"resultado: {_decision_phrase(decision)}."
    )

    analyst_summary = (
        f"La recomendación fue «{decision}». "
        f"Se aplicó la regla «{rule}», con confianza {confidence}. "
        f"El riesgo híbrido fue "
        f"{_safe_percentage(float(hybrid_probability) if hybrid_probability is not None else None)}."
    )

    if decision == "Aprobar":
        client_message = (
            "La solicitud presenta condiciones financieras compatibles con una "
            "aprobación recomendada, sujeta a la verificación documental y a las "
            "políticas internas de la entidad."
        )
    elif decision == "Rechazar":
        client_message = (
            "La evaluación identificó factores de riesgo relevantes. La recomendación "
            "es no aprobar automáticamente la solicitud. El solicitante puede pedir "
            "revisión o corrección de información."
        )
    else:
        client_message = (
            "La evaluación no permite una decisión automática suficientemente segura. "
            "El caso debe ser revisado por una persona antes de resolver la solicitud."
        )

    review_reason = None
    if decision == "Revisión humana":
        review_reason = (
            reasons[0]
            if reasons
            else "La evaluación se encuentra en la zona gris o presenta señales contradictorias."
        )

    combined_reasons = tuple(
        dict.fromkeys(
            list(reasons)
            + list(warning_list)
            + list(dimension_notes)
        )
    )

    trace = {
        "score_apolo": expert_score,
        "score_band": _score_band(expert_score),
        "expert_risk": expert_risk,
        "predictive_probability": predictive_probability,
        "hybrid_probability": hybrid_probability,
        "decision": decision,
        "confidence": confidence,
        "decision_rule": rule,
        "warnings": list(warning_list),
    }

    return ExplanationBundle(
        summary=summary,
        analyst_summary=analyst_summary,
        client_message=client_message,
        risk_factors=risk_factors,
        protective_factors=protective_factors,
        decision_reasons=combined_reasons,
        review_reason=review_reason,
        next_steps=_next_steps(decision, risk_factors),
        disclaimer=(
            "La explicación describe asociaciones y reglas del sistema; no demuestra "
            "causalidad. APOLO Risk Engine es una herramienta de apoyo y no sustituye "
            "la revisión responsable de la entidad."
        ),
        trace=trace,
    )
