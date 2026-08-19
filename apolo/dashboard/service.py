from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from .charts import (
    chart_decision_distribution,
    chart_risk_distribution,
    chart_score_distribution,
    chart_top_factors,
)
from .interpretations import build_portfolio_interpretations
from .metrics import PortfolioMetrics, calculate_portfolio_metrics


@dataclass(frozen=True)
class DashboardPackage:
    metrics: dict[str, Any]
    interpretations: dict[str, str]
    chart_paths: dict[str, str]
    top_factors: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_dashboard_package(
    frame: pd.DataFrame,
    output_dir: str | Path,
    *,
    top_factors: list[dict[str, Any]] | None = None,
    model_version: str = "APOLO-1.0",
    period_label: str = "Período analizado",
) -> DashboardPackage:
    """
    Construye todas las piezas que usarán el PDF y la app.
    """
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    factors = top_factors or []

    metrics: PortfolioMetrics = calculate_portfolio_metrics(
        frame,
        model_version=model_version,
        period_label=period_label,
    )

    chart_paths = {
        "decisions": str(
            chart_decision_distribution(
                frame,
                output / "decisiones.png",
            )
        ),
        "scores": str(
            chart_score_distribution(
                frame,
                output / "scores.png",
            )
        ),
        "risk": str(
            chart_risk_distribution(
                frame,
                output / "riesgo.png",
            )
        ),
    }

    if factors:
        chart_paths["top_factors"] = str(
            chart_top_factors(
                factors,
                output / "factores.png",
            )
        )

    interpretations = build_portfolio_interpretations(
        metrics,
        factors,
    )

    return DashboardPackage(
        metrics=metrics.to_dict(),
        interpretations=interpretations,
        chart_paths=chart_paths,
        top_factors=factors,
    )
