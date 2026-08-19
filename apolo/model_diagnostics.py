from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib

from .config import MODEL_FEATURES, MODEL_PATH


def inspect_model(path: Path = MODEL_PATH) -> dict[str, Any]:
    """
    Revisa si el archivo existe y si parece compatible con la aplicación.
    No garantiza desempeño estadístico; valida el contrato técnico mínimo.
    """
    result: dict[str, Any] = {
        "path": str(path),
        "exists": path.exists(),
        "loadable": False,
        "has_predict_proba": False,
        "is_pipeline": False,
        "pipeline_steps": [],
        "expected_input_features": MODEL_FEATURES,
        "messages": [],
    }

    if not path.exists():
        result["messages"].append(
            "El archivo del Modelo Predictivo todavía no está instalado."
        )
        return result

    try:
        model = joblib.load(path)
        result["loadable"] = True
    except Exception as exc:
        result["messages"].append(
            f"No se pudo cargar el archivo: {exc}"
        )
        return result

    result["has_predict_proba"] = hasattr(model, "predict_proba")
    if not result["has_predict_proba"]:
        result["messages"].append(
            "El objeto no implementa predict_proba()."
        )

    named_steps = getattr(model, "named_steps", None)
    if named_steps is not None:
        result["is_pipeline"] = True
        result["pipeline_steps"] = list(named_steps.keys())
    else:
        result["messages"].append(
            "El modelo no parece ser un Pipeline de scikit-learn."
        )

    if (
        result["loadable"]
        and result["has_predict_proba"]
    ):
        result["messages"].append(
            "El contrato técnico mínimo del modelo es compatible."
        )

    return result
