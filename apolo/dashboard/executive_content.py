from __future__ import annotations

from typing import Any


def build_executive_summary(
    metrics: dict[str, Any],
    interpretations: dict[str, str],
) -> str:
    return (
        f"Durante {metrics['period_label']} se procesaron "
        f"{metrics['total_evaluations']} evaluaciones mediante APOLO Risk Engine. "
        f"El Score APOLO promedio fue {metrics['average_score']:.0f}/850 y el "
        f"riesgo híbrido promedio alcanzó {metrics['average_hybrid_risk_pct']:.1f}%. "
        f"Las decisiones se distribuyeron en {metrics['approval_pct']:.1f}% de "
        f"aprobaciones, {metrics['review_pct']:.1f}% de revisiones humanas y "
        f"{metrics['rejection_pct']:.1f}% de rechazos sugeridos. "
        f"{interpretations['portfolio_health']}"
    )


def build_technical_sheet(
    metrics: dict[str, Any],
    generated_at: str,
) -> list[list[str]]:
    return [
        ["Sistema", "APOLO Risk Engine"],
        ["Reporte", "Executive Portfolio Report"],
        ["Período", str(metrics["period_label"])],
        ["Evaluaciones", str(metrics["total_evaluations"])],
        ["Versión", str(metrics["model_version"])],
        ["Modelo Experto", "Score APOLO 300-850"],
        ["Modelo Predictivo", "Regresión logística"],
        ["Motor Híbrido", "Integración con zona gris y revisión humana"],
        ["Explicabilidad", "Interpretaciones automáticas en lenguaje ejecutivo"],
        ["Auditoría", "Trazabilidad de decisiones y revisiones"],
        ["Generado", generated_at],
        ["Uso", "Académico / prototipo"],
    ]
