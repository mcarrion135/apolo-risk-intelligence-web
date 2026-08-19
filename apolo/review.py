from __future__ import annotations
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4
import pandas as pd

REVIEW_COLUMNS = [
    "review_id", "timestamp_utc", "evaluation_id", "client_reference",
    "reviewer", "original_decision", "final_decision", "reason",
    "evidence_checked", "status",
]

@dataclass(frozen=True)
class HumanReview:
    review_id: str
    timestamp_utc: str
    evaluation_id: str
    client_reference: str
    reviewer: str
    original_decision: str
    final_decision: str
    reason: str
    evidence_checked: str
    status: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

class HumanReviewRepository:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> pd.DataFrame:
        if not self.path.exists():
            return pd.DataFrame(columns=REVIEW_COLUMNS)
        df = pd.read_csv(self.path, dtype=str, keep_default_na=False)
        for column in REVIEW_COLUMNS:
            if column not in df.columns:
                df[column] = ""
        return df[REVIEW_COLUMNS]

    def create(
        self,
        *,
        evaluation_id: str,
        client_reference: str,
        reviewer: str,
        original_decision: str,
        final_decision: str,
        reason: str,
        evidence_checked: str,
        status: str = "Completada",
    ) -> HumanReview:
        allowed = {"Aprobar", "Rechazar", "Revisión humana"}
        if final_decision not in allowed:
            raise ValueError("Decisión final no válida.")
        if not reviewer.strip():
            raise ValueError("El revisor es obligatorio.")
        if not reason.strip():
            raise ValueError("La justificación es obligatoria.")

        review = HumanReview(
            review_id=f"REV-{uuid4().hex[:14].upper()}",
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            evaluation_id=str(evaluation_id),
            client_reference=str(client_reference),
            reviewer=reviewer.strip(),
            original_decision=str(original_decision),
            final_decision=str(final_decision),
            reason=reason.strip(),
            evidence_checked=evidence_checked.strip(),
            status=str(status),
        )

        current = self.load()
        updated = pd.concat(
            [current, pd.DataFrame([review.to_dict()])],
            ignore_index=True,
        )
        updated.to_csv(self.path, index=False, encoding="utf-8-sig")
        return review
