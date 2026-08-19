from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from .config import HISTORY_PATH


def append_history(
    client_reference: str,
    expert: dict[str, Any],
    predictive: dict[str, Any] | None,
    decision: dict[str, Any],
    path: Path = HISTORY_PATH,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "referencia_cliente": client_reference,
        "score_experto": expert["score_300_850"],
        "riesgo_experto_pct": expert["risk_0_100"],
        "probabilidad_predictiva_pct": (
            predictive["probability_pct"] if predictive else None
        ),
        "riesgo_hibrido_pct": decision["hybrid_probability_pct"],
        "decision": decision["decision"],
        "modo": decision["mode"],
        "revision_humana": decision["requires_human_review"],
    }

    new_row = pd.DataFrame([record])
    if path.exists():
        existing = pd.read_csv(path)
        output = pd.concat([existing, new_row], ignore_index=True)
    else:
        output = new_row

    output.to_csv(path, index=False, encoding="utf-8-sig")


def load_history(path: Path = HISTORY_PATH) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)
