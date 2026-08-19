from __future__ import annotations

from typing import Any

from .application_service import EvaluationResult, evaluate_client


def evaluate_application(
    client: dict[str, Any],
    predictive_model=None,
) -> dict[str, Any]:
    """
    Adaptador de compatibilidad para versiones anteriores.
    """
    result: EvaluationResult = evaluate_client(
        client=client,
        predictive_model=predictive_model,
        save_history=False,
        generate_pdf=False,
    )

    return {
        "success": result.success,
        "validation": type(
            "ValidationProxy",
            (),
            {
                "valid": result.validation["valid"],
                "errors": result.validation["errors"],
                "warnings": result.validation["warnings"],
            },
        )(),
        "features": result.features,
        "expert": result.expert,
        "predictive": result.predictive,
        "decision": result.hybrid,
        "explanations": result.explanation,
        "predictive_error": (
            "; ".join(result.errors)
            if result.predictive_status in {"Incompatible", "Error"}
            else None
        ),
    }
