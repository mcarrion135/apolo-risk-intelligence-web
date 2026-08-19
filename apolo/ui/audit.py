from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from apolo.audit import (
    AuditRepository,
    audit_summary,
    register_evaluation,
    register_human_review,
)


EVENT_LABELS = {
    "EVALUATION_COMPLETED": "Evaluación completada",
    "HUMAN_REVIEW_COMPLETED": "Revisión humana completada",
}


def _display_table(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=[
            "Fecha UTC", "Evento", "Evaluación", "Referencia",
            "Decisión", "Confianza", "Revisión", "Actor",
        ])
    result = df.copy()
    result["timestamp_utc"] = result["timestamp_utc"].str.replace("T", " ").str.slice(0, 19)
    result["event_type"] = result["event_type"].map(EVENT_LABELS).fillna(result["event_type"])
    result["human_review_required"] = result["human_review_required"].map(
        {"true": "Sí", "false": "No", "": "No informada"}
    )
    result = result.rename(columns={
        "timestamp_utc": "Fecha UTC",
        "event_type": "Evento",
        "evaluation_id": "Evaluación",
        "client_reference": "Referencia",
        "decision": "Decisión",
        "confidence": "Confianza",
        "human_review_required": "Revisión",
        "actor": "Actor",
    })
    return result[[
        "Fecha UTC", "Evento", "Evaluación", "Referencia",
        "Decisión", "Confianza", "Revisión", "Actor",
    ]]


def _sync_last_evaluation(repository: AuditRepository) -> None:
    result = st.session_state.get("ultima_evaluacion")
    if result is None:
        return
    try:
        register_evaluation(result, repository=repository)
    except Exception as exc:
        st.warning(f"No se pudo sincronizar la última evaluación: {exc}")


def _render_human_review(repository: AuditRepository) -> None:
    df = repository.load()
    evaluations = df[
        (df["event_type"] == "EVALUATION_COMPLETED")
        & (df["human_review_required"] == "true")
    ]
    completed_ids = set(
        df[df["event_type"] == "HUMAN_REVIEW_COMPLETED"]["evaluation_id"]
    )
    pending = evaluations[~evaluations["evaluation_id"].isin(completed_ids)]

    st.subheader("Revisión humana pendiente")
    if pending.empty:
        st.success("No existen casos pendientes de resolución humana.")
        return

    options = {
        f"{row['evaluation_id']} · {row['client_reference']} · {row['decision']}": row["evaluation_id"]
        for _, row in pending.iloc[::-1].iterrows()
    }
    with st.form("form_revision_humana", clear_on_submit=True):
        selected_label = st.selectbox("Caso pendiente", list(options))
        col1, col2 = st.columns(2)
        with col1:
            actor = st.text_input("Analista responsable")
        with col2:
            final_decision = st.selectbox(
                "Resolución humana",
                ["Aprobar", "Rechazar", "Solicitar información adicional"],
            )
        reason = st.text_area(
            "Justificación de la resolución",
            placeholder="Describa los documentos revisados, las inconsistencias y el fundamento de la decisión.",
        )
        submitted = st.form_submit_button(
            "Registrar resolución humana",
            type="primary",
            use_container_width=True,
        )
    if submitted:
        try:
            event = register_human_review(
                evaluation_id=options[selected_label],
                actor=actor,
                final_decision=final_decision,
                reason=reason,
                repository=repository,
            )
            st.success(f"Resolución registrada: {event.event_id}")
            st.rerun()
        except Exception as exc:
            st.error(str(exc))


def render_audit() -> None:
    """Centro de auditoría, integridad y revisión humana de APOLO."""
    repository = AuditRepository()
    _sync_last_evaluation(repository)
    summary = audit_summary(repository)
    chain = summary["chain"]

    st.title("📚 Auditoría y trazabilidad")
    st.write(
        "Este módulo conserva la evidencia de cada evaluación, verifica la "
        "integridad de la cadena de eventos y documenta las decisiones humanas."
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Eventos registrados", summary["events"])
    col2.metric("Evaluaciones", summary["evaluations"])
    col3.metric("Revisiones pendientes", summary["reviews_pending"])
    col4.metric("Revisiones completadas", summary["reviews_completed"])

    if chain["valid"]:
        st.success(
            f"🔐 {chain['message']} Eventos verificados: {chain['events_checked']}."
        )
    else:
        st.error(
            f"⚠️ Integridad comprometida en el registro {chain['broken_at']}: "
            f"{chain['message']}"
        )

    st.divider()
    _render_human_review(repository)
    st.divider()

    st.subheader("Explorador de eventos")
    df = repository.load()
    if df.empty:
        st.info("La bitácora se habilitará cuando se registre una evaluación.")
        return

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        decision = st.selectbox(
            "Decisión",
            ["Todas"] + sorted(x for x in df["decision"].unique() if x),
        )
    with f2:
        event_type = st.selectbox(
            "Tipo de evento",
            ["Todos"] + sorted(x for x in df["event_type"].unique() if x),
            format_func=lambda value: EVENT_LABELS.get(value, value),
        )
    with f3:
        actor = st.selectbox(
            "Actor",
            ["Todos"] + sorted(x for x in df["actor"].unique() if x),
        )
    with f4:
        review = st.selectbox("Revisión humana", ["Todas", "Sí", "No"])

    filtered = repository.filter(
        decision=None if decision == "Todas" else decision,
        event_type=None if event_type == "Todos" else event_type,
        actor=None if actor == "Todos" else actor,
        human_review_required=(
            None if review == "Todas" else review == "Sí"
        ),
    )
    st.dataframe(
        _display_table(filtered.iloc[::-1]),
        use_container_width=True,
        hide_index=True,
    )

    col_csv, col_json = st.columns(2)
    with col_csv:
        st.download_button(
            "Descargar bitácora CSV",
            data=filtered.to_csv(index=False).encode("utf-8-sig"),
            file_name="APOLO_auditoria.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_json:
        records = filtered.to_dict(orient="records")
        st.download_button(
            "Descargar bitácora JSON",
            data=json.dumps(records, ensure_ascii=False, indent=2),
            file_name="APOLO_auditoria.json",
            mime="application/json",
            use_container_width=True,
        )

    st.subheader("Detalle verificable")
    event_ids = filtered["event_id"].tolist()[::-1]
    if event_ids:
        selected_id = st.selectbox("Evento", event_ids)
        row = filtered[filtered["event_id"] == selected_id].iloc[0]
        detail = {
            "Evento": row["event_id"],
            "Fecha UTC": row["timestamp_utc"],
            "Tipo": EVENT_LABELS.get(row["event_type"], row["event_type"]),
            "Evaluación": row["evaluation_id"],
            "Referencia": row["client_reference"],
            "Actor": row["actor"],
            "Decisión automatizada": row["decision"],
            "Confianza": row["confidence"],
            "Regla": row["decision_rule"],
            "Resolución humana": row["human_review_decision"],
            "Justificación humana": row["human_review_reason"],
            "Hash anterior": row["previous_event_hash"] or "Inicio de cadena",
            "Hash del evento": row["event_hash"],
        }
        st.json(detail)

    st.caption(
        "Los hashes permiten detectar modificaciones posteriores en la bitácora; "
        "no sustituyen los controles de acceso, respaldo y gobierno institucional."
    )
