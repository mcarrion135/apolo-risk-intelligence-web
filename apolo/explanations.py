from __future__ import annotations

from typing import Any, Iterable

from .explanation_engine import ExplanationBundle, generate_explanation


def explain_expert(
    expert: dict[str, Any],
    limit: int = 4,
) -> dict[str, list[str]]:
    """
    Adaptador para código anterior. Devuelve solo factores expertos.
    """
    contributions = expert.get("contributions", {}) or {}
    factors = expert.get("factors", {}) or {}

    labels = {
        "Atrasos": "Atrasos en pagos",
        "Utilizacion": "Utilización del crédito",
        "Gastos_ingresos": "Relación gastos/ingresos",
        "Deuda_ingreso": "Relación deuda/ingreso anual",
        "Servicios": "Puntualidad en servicios básicos",
        "Antiguedad": "Antigüedad laboral",
        "Experiencia_crediticia": "Experiencia crediticia",
        "Billetera": "Actividad en billetera digital",
        "Empleo": "Tipo de empleo",
        "Dependientes": "Número de dependientes",
        "Sin_historial": "Ausencia de historial crediticio",
    }

    risk = [
        f"{labels.get(name, name)} aporta {float(value) * 100:.1f} puntos de riesgo."
        for name, value in sorted(
            contributions.items(),
            key=lambda item: float(item[1]),
            reverse=True,
        )[:limit]
        if float(value) > 0
    ]

    protective = [
        f"{labels.get(name, name)} presenta una señal favorable."
        for name, value in sorted(
            factors.items(),
            key=lambda item: float(item[1]),
        )[:limit]
        if float(value) <= 0.35
    ]

    return {
        "risk_factors": risk,
        "protective_factors": protective,
    }


def explain_complete(
    expert: dict[str, Any],
    predictive: dict[str, Any] | None,
    hybrid: dict[str, Any],
    dimensions: dict[str, Any] | None = None,
    warnings: Iterable[str] = (),
) -> ExplanationBundle:
    return generate_explanation(
        expert_result=expert,
        predictive_result=predictive,
        hybrid_result=hybrid,
        dimensions=dimensions,
        warnings=warnings,
    )
