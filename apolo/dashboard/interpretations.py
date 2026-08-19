from __future__ import annotations

from typing import Any

from .metrics import PortfolioMetrics


def _portfolio_health(metrics: PortfolioMetrics) -> str:
    if (
        metrics.approval_pct >= 65
        and metrics.average_hybrid_risk_pct < 25
    ):
        return (
            "La cartera presenta un perfil predominantemente saludable: "
            "la mayoría de las evaluaciones terminó en aprobación y el "
            "riesgo integrado promedio permanece en un nivel bajo."
        )

    if (
        metrics.rejection_pct >= 25
        or metrics.average_hybrid_risk_pct > 45
    ):
        return (
            "La cartera presenta señales de riesgo elevado. La proporción "
            "de rechazos o el riesgo promedio justifican una revisión de "
            "segmentos, políticas y calidad de los datos."
        )

    return (
        "La cartera presenta un comportamiento mixto. Existe una base "
        "relevante de clientes aceptables, pero la zona gris requiere "
        "seguimiento y revisión humana consistente."
    )


def _decision_reading(metrics: PortfolioMetrics) -> str:
    return (
        f"De {metrics.total_evaluations} evaluaciones, "
        f"{metrics.approval_pct:.1f}% fueron aprobadas, "
        f"{metrics.review_pct:.1f}% pasaron a revisión humana y "
        f"{metrics.rejection_pct:.1f}% recibieron rechazo sugerido."
    )


def _score_reading(metrics: PortfolioMetrics) -> str:
    if metrics.average_score >= 700:
        band = "bueno"
    elif metrics.average_score >= 600:
        band = "moderado"
    else:
        band = "débil"

    return (
        f"El Score APOLO promedio fue {metrics.average_score:.0f}/850, "
        f"lo que ubica a la cartera en un nivel {band}. "
        f"La mediana fue {metrics.median_score:.0f}, por lo que el valor "
        "promedio no está dominado únicamente por unos pocos casos extremos."
    )


def _risk_reading(metrics: PortfolioMetrics) -> str:
    return (
        f"El riesgo híbrido promedio fue "
        f"{metrics.average_hybrid_risk_pct:.1f}%. "
        f"Se identificaron {metrics.low_risk_count} casos de riesgo bajo, "
        f"{metrics.moderate_risk_count} en zona intermedia y "
        f"{metrics.high_risk_count} de riesgo alto."
    )


def _review_reading(metrics: PortfolioMetrics) -> str:
    if metrics.human_review_rate_pct <= 15:
        return (
            "La tasa de revisión humana es reducida. El sistema está "
            "resolviendo automáticamente la mayoría de los casos."
        )
    if metrics.human_review_rate_pct <= 30:
        return (
            "La tasa de revisión humana es razonable para un esquema con "
            "zona gris y control responsable."
        )
    return (
        "La tasa de revisión humana es elevada. Conviene revisar umbrales, "
        "calidad de datos y causas de discrepancia entre modelos."
    )


def build_portfolio_interpretations(
    metrics: PortfolioMetrics,
    top_factors: list[dict[str, Any]] | None = None,
) -> dict[str, str]:
    factors = top_factors or []

    if factors:
        first = factors[0]
        factor_reading = (
            f"El factor con mayor impacto agregado fue "
            f"«{first.get('variable', 'No disponible')}». "
            f"{first.get('interpretacion', '')}"
        ).strip()
    else:
        factor_reading = (
            "No se proporcionó información agregada de factores. "
            "El reporte puede generarse sin esta sección."
        )

    return {
        "portfolio_health": _portfolio_health(metrics),
        "decision_reading": _decision_reading(metrics),
        "score_reading": _score_reading(metrics),
        "risk_reading": _risk_reading(metrics),
        "review_reading": _review_reading(metrics),
        "factor_reading": factor_reading,
    }
