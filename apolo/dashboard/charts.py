from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd


def _prepare_output(output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _save_figure(fig, output_path: str | Path) -> Path:
    path = _prepare_output(output_path)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_decision_distribution(
    frame: pd.DataFrame,
    output_path: str | Path,
) -> Path:
    """
    Responde: ¿Cómo se distribuyeron las decisiones?
    """
    order = ["Aprobar", "Revisión humana", "Rechazar"]
    counts = (
        frame["decision"]
        .astype(str)
        .value_counts()
        .reindex(order, fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    bars = ax.bar(counts.index, counts.values)

    ax.set_title("Distribución de decisiones")
    ax.set_ylabel("Número de evaluaciones")
    ax.set_xlabel("Resultado recomendado")
    ax.grid(axis="y", alpha=0.25)

    total = max(int(counts.sum()), 1)
    for bar, value in zip(bars, counts.values):
        percentage = value / total * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{int(value)}\n({percentage:.1f}%)",
            ha="center",
            va="bottom",
        )

    return _save_figure(fig, output_path)


def chart_score_distribution(
    frame: pd.DataFrame,
    output_path: str | Path,
) -> Path:
    """
    Responde: ¿En qué rangos se concentran los Scores APOLO?
    """
    scores = pd.to_numeric(
        frame["score_apolo"],
        errors="coerce",
    ).dropna()

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.hist(scores, bins=10)

    average = float(scores.mean())
    median = float(scores.median())

    ax.axvline(average, linestyle="--", label=f"Promedio: {average:.0f}")
    ax.axvline(median, linestyle=":", label=f"Mediana: {median:.0f}")

    ax.set_title("Distribución del Score APOLO")
    ax.set_xlabel("Score APOLO")
    ax.set_ylabel("Número de evaluaciones")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    return _save_figure(fig, output_path)


def chart_risk_distribution(
    frame: pd.DataFrame,
    output_path: str | Path,
) -> Path:
    """
    Responde: ¿Cuántos clientes están en riesgo bajo, medio o alto?
    """
    risk = pd.to_numeric(
        frame["riesgo_hibrido_pct"],
        errors="coerce",
    )

    bands = pd.cut(
        risk,
        bins=[-float("inf"), 25, 45, float("inf")],
        labels=["Bajo", "Moderado", "Alto"],
        include_lowest=True,
    )
    counts = bands.value_counts().reindex(
        ["Bajo", "Moderado", "Alto"],
        fill_value=0,
    )

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    bars = ax.bar(counts.index, counts.values)

    ax.set_title("Distribución del riesgo híbrido")
    ax.set_ylabel("Número de evaluaciones")
    ax.set_xlabel("Nivel de riesgo")
    ax.grid(axis="y", alpha=0.25)

    for bar, value in zip(bars, counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            str(int(value)),
            ha="center",
            va="bottom",
        )

    return _save_figure(fig, output_path)


def chart_top_factors(
    top_factors: list[dict[str, Any]],
    output_path: str | Path,
) -> Path:
    """
    Responde: ¿Cuáles fueron los factores con mayor impacto agregado?
    """
    if not top_factors:
        raise ValueError("No existen factores para graficar.")

    data = pd.DataFrame(top_factors).copy()
    if "variable" not in data or "impacto" not in data:
        raise ValueError(
            "Cada factor debe contener variable e impacto."
        )

    data["impacto"] = pd.to_numeric(
        data["impacto"],
        errors="coerce",
    )
    data = (
        data.dropna(subset=["impacto"])
        .sort_values("impacto", ascending=True)
        .tail(5)
    )

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    bars = ax.barh(data["variable"], data["impacto"])

    ax.set_title("Cinco factores de mayor impacto")
    ax.set_xlabel("Impacto agregado")
    ax.set_ylabel("")
    ax.grid(axis="x", alpha=0.25)

    for bar, value in zip(bars, data["impacto"]):
        ax.text(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2,
            f" {value:.2f}",
            va="center",
        )

    return _save_figure(fig, output_path)
