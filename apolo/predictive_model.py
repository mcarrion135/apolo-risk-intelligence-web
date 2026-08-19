from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from .config import MODEL_FEATURES, MODEL_PATH


class PredictiveModelUnavailable(RuntimeError):
    pass


def model_available(path: Path = MODEL_PATH) -> bool:
    return path.exists() and path.is_file()


def load_model(path: Path = MODEL_PATH):
    if not model_available(path):
        raise PredictiveModelUnavailable(
            f"No se encontró el modelo predictivo en: {path}"
        )
    return joblib.load(path)


def evaluate_predictive(
    features: dict[str, Any],
    model=None,
) -> dict[str, Any]:
    if model is None:
        model = load_model()

    missing = [name for name in MODEL_FEATURES if name not in features]
    if missing:
        raise ValueError(
            "Faltan variables para el Modelo Predictivo: " + ", ".join(missing)
        )

    row = pd.DataFrame(
        [{name: features[name] for name in MODEL_FEATURES}]
    )

    if not hasattr(model, "predict_proba"):
        raise TypeError(
            "El archivo cargado no contiene un modelo compatible con predict_proba()."
        )

    raw_probabilities = np.asarray(model.predict_proba(row), dtype=float)

    if raw_probabilities.ndim != 2 or raw_probabilities.shape[0] != 1:
        raise ValueError(
            "predict_proba() debe devolver una matriz de una fila."
        )
    if raw_probabilities.shape[1] < 2:
        raise ValueError(
            "El Modelo Predictivo debe devolver probabilidades para dos clases."
        )

    probability = float(raw_probabilities[0, 1])
    return {
        "probability": probability,
        "probability_pct": round(probability * 100, 2),
    }
