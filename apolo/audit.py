from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import pandas as pd

from .runtime import PUBLIC_DEMO_MODE


AUDIT_COLUMNS = [
    "event_id", "timestamp_utc", "event_type", "evaluation_id",
    "client_reference", "actor", "model_version", "expert_score",
    "expert_risk_pct", "predictive_probability_pct", "hybrid_risk_pct",
    "decision", "confidence", "decision_rule", "human_review_required",
    "human_review_status", "human_review_decision", "human_review_reason",
    "previous_event_hash", "event_hash", "metadata_json",
]

DEFAULT_AUDIT_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "auditoria_eventos.csv"
)


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    timestamp_utc: str
    event_type: str
    evaluation_id: str
    client_reference: str
    actor: str
    model_version: str
    expert_score: str
    expert_risk_pct: str
    predictive_probability_pct: str
    hybrid_risk_pct: str
    decision: str
    confidence: str
    decision_rule: str
    human_review_required: str
    human_review_status: str
    human_review_decision: str
    human_review_reason: str
    previous_event_hash: str
    event_hash: str
    metadata_json: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        return format(value, ".12g")
    return str(value)


def _canonical_row(row: dict[str, Any]) -> str:
    payload = {
        key: _text(value)
        for key, value in row.items()
        if key != "event_hash"
    }
    return json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def _hash_row(row: dict[str, Any]) -> str:
    return sha256(_canonical_row(row).encode("utf-8")).hexdigest()


class AuditRepository:
    def __init__(self, path: Path = DEFAULT_AUDIT_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> pd.DataFrame:
        if not self.path.exists():
            return pd.DataFrame(columns=AUDIT_COLUMNS)
        df = pd.read_csv(self.path, dtype=str, keep_default_na=False)
        for column in AUDIT_COLUMNS:
            if column not in df.columns:
                df[column] = ""
        return df[AUDIT_COLUMNS]

    def append(
        self,
        *,
        event_type: str,
        evaluation_id: str,
        client_reference: str,
        actor: str,
        model_version: str = "APOLO-1.0",
        expert_score: int | None = None,
        expert_risk_pct: float | None = None,
        predictive_probability_pct: float | None = None,
        hybrid_risk_pct: float | None = None,
        decision: str | None = None,
        confidence: str | None = None,
        decision_rule: str | None = None,
        human_review_required: bool | None = None,
        human_review_status: str | None = None,
        human_review_decision: str | None = None,
        human_review_reason: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> AuditEvent:
        required = {
            "event_type": event_type,
            "evaluation_id": evaluation_id,
            "client_reference": client_reference,
            "actor": actor,
        }
        for name, value in required.items():
            if not str(value or "").strip():
                raise ValueError(f"{name} es obligatorio.")

        current = self.load()
        previous_hash = current.iloc[-1]["event_hash"] if not current.empty else ""
        row = {
            "event_id": f"EVT-{uuid4().hex[:14].upper()}",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "event_type": _text(event_type),
            "evaluation_id": _text(evaluation_id),
            "client_reference": _text(client_reference),
            "actor": _text(actor),
            "model_version": _text(model_version),
            "expert_score": _text(expert_score),
            "expert_risk_pct": _text(expert_risk_pct),
            "predictive_probability_pct": _text(predictive_probability_pct),
            "hybrid_risk_pct": _text(hybrid_risk_pct),
            "decision": _text(decision),
            "confidence": _text(confidence),
            "decision_rule": _text(decision_rule),
            "human_review_required": _text(human_review_required),
            "human_review_status": _text(human_review_status),
            "human_review_decision": _text(human_review_decision),
            "human_review_reason": _text(human_review_reason),
            "previous_event_hash": _text(previous_hash),
            "metadata_json": json.dumps(
                metadata or {}, ensure_ascii=False, sort_keys=True,
                separators=(",", ":"), default=str,
            ),
        }
        row["event_hash"] = _hash_row(row)
        event = AuditEvent(**row)
        updated = pd.concat([current, pd.DataFrame([row])], ignore_index=True)
        updated.to_csv(self.path, index=False, encoding="utf-8-sig")
        return event

    def verify_chain(self) -> dict[str, Any]:
        df = self.load()
        previous_hash = ""
        for index, row in df.iterrows():
            record = row.to_dict()
            if record["previous_event_hash"] != previous_hash:
                return {
                    "valid": False, "events_checked": int(index),
                    "broken_at": int(index),
                    "message": "La cadena de hashes no coincide.",
                }
            if _hash_row(record) != record["event_hash"]:
                return {
                    "valid": False, "events_checked": int(index),
                    "broken_at": int(index),
                    "message": "El contenido de un evento fue modificado.",
                }
            previous_hash = record["event_hash"]
        return {
            "valid": True,
            "events_checked": int(len(df)),
            "broken_at": None,
            "message": (
                "Cadena de auditoría íntegra."
                if not df.empty
                else "No existen eventos para verificar."
            ),
        }

    def contains(self, evaluation_id: str, event_type: str) -> bool:
        df = self.load()
        if df.empty:
            return False
        match = (
            (df["evaluation_id"] == str(evaluation_id))
            & (df["event_type"] == str(event_type))
        )
        return bool(match.any())

    def filter(
        self,
        *,
        decision: str | None = None,
        actor: str | None = None,
        event_type: str | None = None,
        human_review_required: bool | None = None,
    ) -> pd.DataFrame:
        df = self.load()
        if decision:
            df = df[df["decision"] == str(decision)]
        if actor:
            df = df[df["actor"] == str(actor)]
        if event_type:
            df = df[df["event_type"] == str(event_type)]
        if human_review_required is not None:
            target = "true" if human_review_required else "false"
            df = df[df["human_review_required"] == target]
        return df.reset_index(drop=True)


def evaluation_to_audit_fields(result: Any) -> dict[str, Any]:
    if hasattr(result, "to_dict"):
        data = result.to_dict()
    elif isinstance(result, dict):
        data = dict(result)
    else:
        raise TypeError("Resultado incompatible con auditoría.")

    expert = data.get("expert") or {}
    predictive = data.get("predictive") or {}
    hybrid = data.get("hybrid") or {}
    return {
        "evaluation_id": data.get("evaluation_id"),
        "client_reference": data.get("client_reference"),
        "expert_score": expert.get("score_300_850"),
        "expert_risk_pct": expert.get("risk_0_100"),
        "predictive_probability_pct": predictive.get("probability_pct"),
        "hybrid_risk_pct": hybrid.get("hybrid_probability_pct"),
        "decision": hybrid.get("decision"),
        "confidence": hybrid.get("confidence"),
        "decision_rule": hybrid.get("decision_rule"),
        "human_review_required": hybrid.get("requires_human_review"),
    }


def register_evaluation(
    result: Any,
    *,
    actor: str = "APOLO System",
    model_version: str = "APOLO-1.0",
    repository: AuditRepository | None = None,
) -> AuditEvent | None:
    """Registra una evaluación exitosa una sola vez."""
    if PUBLIC_DEMO_MODE:
        return None
    repository = repository or AuditRepository()
    data = result.to_dict() if hasattr(result, "to_dict") else dict(result)
    if not data.get("success"):
        return None
    fields = evaluation_to_audit_fields(data)
    evaluation_id = str(fields["evaluation_id"] or "")
    if repository.contains(evaluation_id, "EVALUATION_COMPLETED"):
        return None
    warnings = data.get("warnings") or []
    errors = data.get("errors") or []
    return repository.append(
        event_type="EVALUATION_COMPLETED",
        actor=actor,
        model_version=model_version,
        human_review_status=(
            "Pendiente" if fields.get("human_review_required") else "No requerida"
        ),
        metadata={
            "predictive_status": data.get("predictive_status"),
            "warnings": list(warnings),
            "errors": list(errors),
            "status": data.get("status"),
        },
        **fields,
    )


def register_human_review(
    *,
    evaluation_id: str,
    actor: str,
    final_decision: str,
    reason: str,
    repository: AuditRepository | None = None,
) -> AuditEvent:
    """Registra la resolución humana como un nuevo evento inmutable."""
    repository = repository or AuditRepository()
    if not str(actor).strip():
        raise ValueError("El nombre o identificador del analista es obligatorio.")
    if len(str(reason).strip()) < 10:
        raise ValueError("La justificación debe contener al menos 10 caracteres.")
    df = repository.load()
    base = df[
        (df["evaluation_id"] == str(evaluation_id))
        & (df["event_type"] == "EVALUATION_COMPLETED")
    ]
    if base.empty:
        raise ValueError("No se encontró la evaluación en la auditoría.")
    if repository.contains(evaluation_id, "HUMAN_REVIEW_COMPLETED"):
        raise ValueError("La revisión humana ya fue registrada.")
    row = base.iloc[-1]
    return repository.append(
        event_type="HUMAN_REVIEW_COMPLETED",
        evaluation_id=evaluation_id,
        client_reference=row["client_reference"],
        actor=actor.strip(),
        model_version=row["model_version"] or "APOLO-1.0",
        expert_score=int(float(row["expert_score"])) if row["expert_score"] else None,
        expert_risk_pct=float(row["expert_risk_pct"]) if row["expert_risk_pct"] else None,
        predictive_probability_pct=(
            float(row["predictive_probability_pct"])
            if row["predictive_probability_pct"] else None
        ),
        hybrid_risk_pct=float(row["hybrid_risk_pct"]) if row["hybrid_risk_pct"] else None,
        decision=row["decision"],
        confidence=row["confidence"],
        decision_rule=row["decision_rule"],
        human_review_required=True,
        human_review_status="Completada",
        human_review_decision=final_decision,
        human_review_reason=reason.strip(),
        metadata={"source_event_id": row["event_id"]},
    )


def audit_summary(repository: AuditRepository | None = None) -> dict[str, Any]:
    repository = repository or AuditRepository()
    df = repository.load()
    evaluations = df[df["event_type"] == "EVALUATION_COMPLETED"]
    reviews = df[df["event_type"] == "HUMAN_REVIEW_COMPLETED"]
    required_ids = set(
        evaluations[evaluations["human_review_required"] == "true"]["evaluation_id"]
    )
    completed_ids = set(reviews["evaluation_id"])
    return {
        "events": int(len(df)),
        "evaluations": int(len(evaluations)),
        "reviews_completed": int(len(reviews)),
        "reviews_pending": int(len(required_ids - completed_ids)),
        "chain": repository.verify_chain(),
    }
