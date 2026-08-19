from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import pandas as pd


REQUIRED_COLUMNS = [
    "score_apolo",
    "riesgo_predictivo_pct",
    "riesgo_hibrido_pct",
    "decision",
]


@dataclass(frozen=True)
class PortfolioMetrics:
    total_evaluations: int
    average_score: float
    median_score: float
    average_predictive_risk_pct: float
    average_hybrid_risk_pct: float
    approval_count: int
    review_count: int
    rejection_count: int
    approval_pct: float
    review_pct: float
    rejection_pct: float
    low_risk_count: int
    moderate_risk_count: int
    high_risk_count: int
    human_review_rate_pct: float
    model_version: str
    period_label: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_portfolio_frame(frame: pd.DataFrame) -> None:
    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in frame.columns
    ]
    if missing:
        raise ValueError(
            "Faltan columnas obligatorias: " + ", ".join(missing)
        )
    if frame.empty:
        raise ValueError("La cartera no contiene evaluaciones.")


def calculate_portfolio_metrics(
    frame: pd.DataFrame,
    *,
    model_version: str = "APOLO-1.0",
    period_label: str = "Período analizado",
) -> PortfolioMetrics:
    validate_portfolio_frame(frame)

    data = frame.copy()

    for column in [
        "score_apolo",
        "riesgo_predictivo_pct",
        "riesgo_hibrido_pct",
    ]:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce",
        )

    total = int(len(data))
    decisions = data["decision"].astype(str)

    approval_count = int((decisions == "Aprobar").sum())
    review_count = int((decisions == "Revisión humana").sum())
    rejection_count = int((decisions == "Rechazar").sum())

    hybrid = data["riesgo_hibrido_pct"]
    low_risk_count = int((hybrid < 25).sum())
    moderate_risk_count = int(
        ((hybrid >= 25) & (hybrid <= 45)).sum()
    )
    high_risk_count = int((hybrid > 45).sum())

    return PortfolioMetrics(
        total_evaluations=total,
        average_score=round(float(data["score_apolo"].mean()), 2),
        median_score=round(float(data["score_apolo"].median()), 2),
        average_predictive_risk_pct=round(
            float(data["riesgo_predictivo_pct"].mean()),
            2,
        ),
        average_hybrid_risk_pct=round(
            float(data["riesgo_hibrido_pct"].mean()),
            2,
        ),
        approval_count=approval_count,
        review_count=review_count,
        rejection_count=rejection_count,
        approval_pct=round(approval_count / total * 100, 2),
        review_pct=round(review_count / total * 100, 2),
        rejection_pct=round(rejection_count / total * 100, 2),
        low_risk_count=low_risk_count,
        moderate_risk_count=moderate_risk_count,
        high_risk_count=high_risk_count,
        human_review_rate_pct=round(review_count / total * 100, 2),
        model_version=model_version,
        period_label=period_label,
    )
