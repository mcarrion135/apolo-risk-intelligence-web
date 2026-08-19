from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

import pandas as pd

from .config import HISTORY_PATH, PROJECT_ROOT
from .runtime import PUBLIC_DEMO_MODE


PORTFOLIO_RUNS_DIR = PROJECT_ROOT / "data" / "carteras"

DASHBOARD_COLUMNS = [
    "fecha_utc", "origen", "lote_id", "referencia_cliente",
    "score_apolo", "riesgo_predictivo_pct", "riesgo_hibrido_pct",
    "decision", "confianza", "revision_humana",
]


def save_portfolio_run(result: Any, source_filename: str) -> Path | None:
    if PUBLIC_DEMO_MODE:
        return None
    if result.results.empty:
        return None
    PORTFOLIO_RUNS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc)
    batch_id = f"LOTE-{timestamp.strftime('%Y%m%d%H%M%S')}-{uuid4().hex[:6].upper()}"
    data = result.results.copy()
    data.insert(0, "fecha_utc", timestamp.isoformat())
    data.insert(1, "origen", str(source_filename))
    data.insert(2, "lote_id", batch_id)
    path = PORTFOLIO_RUNS_DIR / f"{batch_id}.csv"
    data.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def _individual_history() -> pd.DataFrame:
    if not HISTORY_PATH.exists():
        return pd.DataFrame(columns=DASHBOARD_COLUMNS)
    data = pd.read_csv(HISTORY_PATH)
    if data.empty:
        return pd.DataFrame(columns=DASHBOARD_COLUMNS)
    return pd.DataFrame({
        "fecha_utc": data.get("fecha_utc"),
        "origen": "Evaluación individual",
        "lote_id": "INDIVIDUAL",
        "referencia_cliente": data.get("referencia_cliente"),
        "score_apolo": data.get("score_experto"),
        "riesgo_predictivo_pct": data.get("probabilidad_predictiva_pct"),
        "riesgo_hibrido_pct": data.get("riesgo_hibrido_pct"),
        "decision": data.get("decision"),
        "confianza": "No registrada",
        "revision_humana": data.get("revision_humana"),
    })


def _portfolio_runs() -> pd.DataFrame:
    if not PORTFOLIO_RUNS_DIR.exists():
        return pd.DataFrame(columns=DASHBOARD_COLUMNS)
    frames: list[pd.DataFrame] = []
    for path in sorted(PORTFOLIO_RUNS_DIR.glob("LOTE-*.csv")):
        try:
            data = pd.read_csv(path)
            frames.append(pd.DataFrame({
                "fecha_utc": data.get("fecha_utc"),
                "origen": data.get("origen"),
                "lote_id": data.get("lote_id"),
                "referencia_cliente": data.get("Referencia_cliente"),
                "score_apolo": data.get("Score_APOLO"),
                "riesgo_predictivo_pct": data.get("Riesgo_predictivo_pct"),
                "riesgo_hibrido_pct": data.get("Riesgo_hibrido_pct"),
                "decision": data.get("Decision_APOLO"),
                "confianza": data.get("Confianza"),
                "revision_humana": data.get("Revision_humana"),
            }))
        except (OSError, pd.errors.ParserError):
            continue
    if not frames:
        return pd.DataFrame(columns=DASHBOARD_COLUMNS)
    return pd.concat(frames, ignore_index=True)


def load_dashboard_data() -> pd.DataFrame:
    data = pd.concat([_individual_history(), _portfolio_runs()], ignore_index=True)
    if data.empty:
        return data
    data["fecha_utc"] = pd.to_datetime(data["fecha_utc"], errors="coerce", utc=True)
    for column in ("score_apolo", "riesgo_predictivo_pct", "riesgo_hibrido_pct"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
    return data.sort_values("fecha_utc", ascending=False, na_position="last").reset_index(drop=True)
