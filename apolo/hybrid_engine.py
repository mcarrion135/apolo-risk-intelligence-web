from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable


@dataclass(frozen=True)
class HybridPolicy:
    """Política central del Motor Híbrido APOLO."""

    expert_weight: float = 0.30
    predictive_weight: float = 0.70

    approval_threshold: float = 0.25
    rejection_threshold: float = 0.45

    disagreement_threshold: float = 0.25
    critical_disagreement_threshold: float = 0.40

    excellent_score: int = 750
    acceptable_score: int = 650
    high_risk_score: int = 550

    low_predictive_risk: float = 0.25
    high_predictive_risk: float = 0.45

    def validate(self) -> None:
        if abs(self.expert_weight + self.predictive_weight - 1.0) > 1e-9:
            raise ValueError("Los pesos del motor híbrido deben sumar 1.")
        if not 0 <= self.approval_threshold < self.rejection_threshold <= 1:
            raise ValueError("Los umbrales de decisión no son válidos.")
        if not 0 <= self.disagreement_threshold <= 1:
            raise ValueError("El umbral de discrepancia no es válido.")
        if self.critical_disagreement_threshold < self.disagreement_threshold:
            raise ValueError(
                "La discrepancia crítica debe ser mayor o igual que la discrepancia normal."
            )


DEFAULT_POLICY = HybridPolicy()


@dataclass(frozen=True)
class HybridDecision:
    decision: str
    risk_probability: float | None
    risk_percentage: float | None
    confidence: str
    requires_human_review: bool
    disagreement: float | None
    decision_rule: str
    reasons: tuple[str, ...]
    expert_score: int
    expert_risk: float
    predictive_probability: float | None
    policy: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _validate_probability(value: float, name: str) -> float:
    probability = float(value)
    if not 0 <= probability <= 1:
        raise ValueError(f"{name} debe estar entre 0 y 1.")
    return probability


def _base_decision(probability: float, policy: HybridPolicy) -> str:
    if probability < policy.approval_threshold:
        return "Aprobar"
    if probability <= policy.rejection_threshold:
        return "Revisión humana"
    return "Rechazar"


def _confidence_level(
    hybrid_probability: float,
    disagreement: float,
    review_flags: Iterable[str],
    policy: HybridPolicy,
) -> str:
    flags = tuple(review_flags)

    if disagreement >= policy.critical_disagreement_threshold:
        return "Muy baja"

    if flags:
        return "Baja"

    distance_to_boundary = min(
        abs(hybrid_probability - policy.approval_threshold),
        abs(hybrid_probability - policy.rejection_threshold),
    )

    if disagreement < 0.10 and distance_to_boundary >= 0.12:
        return "Alta"

    if disagreement < policy.disagreement_threshold and distance_to_boundary >= 0.06:
        return "Media"

    return "Baja"


def evaluate_hybrid(
    expert_result: dict[str, Any],
    predictive_result: dict[str, Any] | None,
    warnings: Iterable[str] = (),
    policy: HybridPolicy = DEFAULT_POLICY,
) -> HybridDecision:
    """
    Integra el Modelo Experto y el Modelo Predictivo.

    Reglas principales:
    1. Si no existe Modelo Predictivo, se conserva la salida experta y se
       marca el modo como limitado.
    2. La probabilidad híbrida combina 30 % riesgo experto y 70 % predictivo.
    3. Una discrepancia importante obliga a revisión humana.
    4. Señales críticas de datos o contradicciones extremas también obligan
       a revisión humana.
    5. Ambos modelos deben conservarse visibles y auditables.
    """
    policy.validate()

    expert_score = int(expert_result["score_300_850"])
    expert_risk = _validate_probability(
        expert_result["risk_probability"],
        "Riesgo experto",
    )

    warning_list = [str(item) for item in warnings if str(item).strip()]
    reasons: list[str] = []
    review_flags: list[str] = []

    if predictive_result is None:
        expert_decision = str(expert_result.get("decision", "Revisión humana"))

        if expert_decision not in {"Aprobar", "Revisión humana", "Rechazar"}:
            expert_decision = "Revisión humana"

        if warning_list:
            expert_decision = "Revisión humana"
            review_flags.append("Advertencias de validación")
            reasons.append(
                "Existen advertencias en los datos y se requiere revisión humana."
            )

        reasons.append(
            "El Modelo Predictivo no está disponible; la decisión se apoya únicamente "
            "en el Modelo Experto."
        )

        return HybridDecision(
            decision=expert_decision,
            risk_probability=None,
            risk_percentage=None,
            confidence="Limitada",
            requires_human_review=expert_decision == "Revisión humana",
            disagreement=None,
            decision_rule="Modo limitado: solo Modelo Experto",
            reasons=tuple(reasons),
            expert_score=expert_score,
            expert_risk=expert_risk,
            predictive_probability=None,
            policy=asdict(policy),
        )

    predictive_probability = _validate_probability(
        predictive_result["probability"],
        "Probabilidad predictiva",
    )

    hybrid_probability = (
        policy.expert_weight * expert_risk
        + policy.predictive_weight * predictive_probability
    )
    disagreement = abs(expert_risk - predictive_probability)
    decision = _base_decision(hybrid_probability, policy)
    rule = "Umbrales de probabilidad híbrida"

    # Regla 1: discrepancia entre modelos.
    if disagreement >= policy.disagreement_threshold:
        decision = "Revisión humana"
        review_flags.append("Discrepancia entre modelos")
        reasons.append(
            f"Los modelos difieren en {disagreement * 100:.1f} puntos porcentuales."
        )
        rule = "Revisión por discrepancia"

    # Regla 2: contradicción fuerte: score excelente pero probabilidad predictiva alta.
    if (
        expert_score >= policy.excellent_score
        and predictive_probability >= policy.high_predictive_risk
    ):
        decision = "Revisión humana"
        review_flags.append("Contradicción score-probabilidad")
        reasons.append(
            "El Score APOLO es excelente, pero el Modelo Predictivo estima riesgo alto."
        )
        rule = "Revisión por contradicción crítica"

    # Regla 3: score débil pero probabilidad predictiva muy baja.
    if (
        expert_score < policy.high_risk_score
        and predictive_probability < policy.low_predictive_risk
    ):
        decision = "Revisión humana"
        review_flags.append("Contradicción score-probabilidad")
        reasons.append(
            "El Score APOLO es bajo, pero el Modelo Predictivo estima riesgo reducido."
        )
        rule = "Revisión por contradicción crítica"

    # Regla 4: advertencias provenientes de validación o calidad de datos.
    if warning_list:
        decision = "Revisión humana"
        review_flags.append("Advertencias de datos")
        reasons.extend(warning_list)
        rule = "Revisión por advertencias de datos"

    # Explicación de coincidencia.
    if not review_flags:
        if decision == "Aprobar":
            reasons.append(
                "Ambos modelos presentan una evaluación compatible con riesgo bajo."
            )
        elif decision == "Rechazar":
            reasons.append(
                "Ambos modelos presentan una evaluación compatible con riesgo elevado."
            )
        else:
            reasons.append(
                "La probabilidad híbrida se encuentra dentro de la zona gris."
            )

    confidence = _confidence_level(
        hybrid_probability,
        disagreement,
        review_flags,
        policy,
    )

    return HybridDecision(
        decision=decision,
        risk_probability=hybrid_probability,
        risk_percentage=round(hybrid_probability * 100, 2),
        confidence=confidence,
        requires_human_review=decision == "Revisión humana",
        disagreement=round(disagreement, 4),
        decision_rule=rule,
        reasons=tuple(reasons),
        expert_score=expert_score,
        expert_risk=expert_risk,
        predictive_probability=predictive_probability,
        policy=asdict(policy),
    )
