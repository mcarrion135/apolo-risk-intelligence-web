from __future__ import annotations

from typing import Any


def generate_executive_recommendations(
    metrics: dict[str, Any],
    top_factors: list[dict[str, Any]] | None = None,
    max_items: int = 5,
) -> list[str]:
    recommendations: list[str] = []
    factors = top_factors or []

    if float(metrics["review_pct"]) > 25:
        recommendations.append(
            "Revisar los umbrales y las causas de la elevada proporción "
            "de casos enviados a revisión humana."
        )
    else:
        recommendations.append(
            "Mantener la revisión humana para los casos ubicados en la zona gris."
        )

    if float(metrics["rejection_pct"]) > 20:
        recommendations.append(
            "Analizar los segmentos con mayor rechazo para distinguir riesgo real "
            "de posibles problemas de calidad o cobertura de datos."
        )
    else:
        recommendations.append(
            "Mantener las políticas actuales de aprobación y rechazo, "
            "sujetas al monitoreo periódico."
        )

    if float(metrics["average_hybrid_risk_pct"]) >= 30:
        recommendations.append(
            "Fortalecer el seguimiento de la cartera porque el riesgo híbrido "
            "promedio se encuentra en un nivel relevante."
        )
    else:
        recommendations.append(
            "Conservar el monitoreo normal de la cartera y verificar que el riesgo "
            "promedio permanezca dentro del rango observado."
        )

    factor_names = {
        str(item.get("variable", "")).lower()
        for item in factors[:5]
    }
    if any("utilización" in name or "utilizacion" in name for name in factor_names):
        recommendations.append(
            "Monitorear especialmente los casos con utilización elevada del crédito."
        )
    elif factors:
        recommendations.append(
            f"Dar seguimiento al factor «{factors[0].get('variable', 'principal')}», "
            "por ser el de mayor impacto agregado."
        )

    recommendations.append(
        "Actualizar y volver a validar el modelo cuando se incorporen nuevos datos "
        "o cambie de forma relevante el comportamiento de la cartera."
    )

    # Preserve order and avoid duplicates.
    output: list[str] = []
    for item in recommendations:
        if item not in output:
            output.append(item)

    return output[:max_items]
