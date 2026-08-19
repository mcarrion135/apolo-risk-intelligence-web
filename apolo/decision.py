from __future__ import annotations

from typing import Any, Iterable

from .hybrid_engine import DEFAULT_POLICY, HybridPolicy, evaluate_hybrid


def combine_results(
    expert: dict[str, Any],
    predictive: dict[str, Any] | None,
    warnings: Iterable[str] = (),
    policy: HybridPolicy = DEFAULT_POLICY,
) -> dict[str, Any]:
    result = evaluate_hybrid(
        expert_result=expert,
        predictive_result=predictive,
        warnings=warnings,
        policy=policy,
    )

    return {
        "mode": (
            "Motor híbrido"
            if predictive is not None
            else "Solo Modelo Experto"
        ),
        "hybrid_probability": result.risk_probability,
        "hybrid_probability_pct": result.risk_percentage,
        "decision": result.decision,
        "requires_human_review": result.requires_human_review,
        "disagreement": result.disagreement,
        "confidence": result.confidence,
        "decision_rule": result.decision_rule,
        "reasons": list(result.reasons),
        "expert_score": result.expert_score,
        "expert_risk": result.expert_risk,
        "predictive_probability": result.predictive_probability,
    }
