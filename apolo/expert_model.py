from __future__ import annotations

from typing import Any

from .config import (
    EXPERT_RISK_HIGH,
    EXPERT_RISK_LOW,
    EXPERT_WEIGHTS,
)


def _normalize(
    value: float,
    minimum: float,
    maximum: float,
) -> float:
    """Normaliza un valor entre 0 y 1."""

    if maximum <= minimum:
        raise ValueError(
            "El valor máximo debe ser mayor que el mínimo."
        )

    clipped = min(
        max(float(value), minimum),
        maximum,
    )

    return (clipped - minimum) / (maximum - minimum)


def evaluate_expert(
    features: dict[str, Any],
) -> dict[str, Any]:
    """
    Ejecuta el Modelo Experto de APOLO.

    Recibe las variables preparadas del cliente y devuelve:

    - riesgo experto;
    - Score APOLO;
    - nivel de riesgo;
    - decisión;
    - factores normalizados;
    - contribuciones por variable.
    """

    required_features = [
        "Creditos_anteriores",
        "Tipo_empleo",
        "Atrasos_en_pagos",
        "Utilizacion_credito_pct",
        "Ratio_gastos_ingresos",
        "Ratio_deuda_ingreso_anual",
        "Puntaje_servicios",
        "Antiguedad_laboral_anios",
        "Puntaje_billetera",
        "Dependientes",
        "Sin_historial_crediticio",
    ]

    missing_features = [
        feature
        for feature in required_features
        if feature not in features
    ]

    if missing_features:
        raise ValueError(
            "Faltan variables requeridas para el Modelo Experto: "
            + ", ".join(missing_features)
        )

    # ---------------------------------------------------------
    # Experiencia crediticia
    # ---------------------------------------------------------

    credits = int(features["Creditos_anteriores"])

    if credits == 0:
        experience_risk = 0.55
    elif credits <= 2:
        experience_risk = 0.35
    elif credits <= 6:
        experience_risk = 0.15
    else:
        experience_risk = 0.30

    # ---------------------------------------------------------
    # Tipo de empleo
    # ---------------------------------------------------------

    employment_risk = {
        "Formal": 0.15,
        "Independiente": 0.45,
        "Informal": 0.60,
    }.get(
        str(features["Tipo_empleo"]),
        0.40,
    )

    # ---------------------------------------------------------
    # Factores normalizados de riesgo
    # ---------------------------------------------------------

    factors = {
        "Atrasos": _normalize(
            features["Atrasos_en_pagos"],
            0,
            5,
        ),
        "Utilizacion": _normalize(
            features["Utilizacion_credito_pct"],
            0,
            100,
        ),
        "Gastos_ingresos": _normalize(
            features["Ratio_gastos_ingresos"],
            0.30,
            1.30,
        ),
        "Deuda_ingreso": _normalize(
            features["Ratio_deuda_ingreso_anual"],
            0,
            0.80,
        ),
        "Servicios": (
            1
            - float(features["Puntaje_servicios"]) / 3
        ),
        "Antiguedad": (
            1
            - _normalize(
                features["Antiguedad_laboral_anios"],
                0,
                15,
            )
        ),
        "Experiencia_crediticia": experience_risk,
        "Billetera": (
            1
            - float(features["Puntaje_billetera"]) / 3
        ),
        "Empleo": employment_risk,
        "Dependientes": _normalize(
            features["Dependientes"],
            0,
            6,
        ),
        "Sin_historial": (
            float(features["Sin_historial_crediticio"])
            * 0.50
        ),
    }

    # ---------------------------------------------------------
    # Contribución ponderada de cada factor
    # ---------------------------------------------------------

    contributions = {
        factor: factors[factor] * weight
        for factor, weight in EXPERT_WEIGHTS.items()
    }

    risk_probability = sum(contributions.values())
    risk_0_100 = round(risk_probability * 100, 2)

    score_300_850 = int(
        round(850 - risk_probability * 550)
    )

    score_300_850 = min(
        max(score_300_850, 300),
        850,
    )

    # ---------------------------------------------------------
    # Nivel y decisión
    # ---------------------------------------------------------

    if risk_0_100 < EXPERT_RISK_LOW:
        decision = "Aprobar"
        risk_level = "Bajo"

    elif risk_0_100 <= EXPERT_RISK_HIGH:
        decision = "Revisión humana"
        risk_level = "Medio"

    else:
        decision = "Rechazar"
        risk_level = "Alto"

    return {
        "risk_probability": risk_probability,
        "risk_0_100": risk_0_100,
        "score_300_850": score_300_850,
        "risk_level": risk_level,
        "decision": decision,
        "factors": factors,
        "contributions": contributions,
    }