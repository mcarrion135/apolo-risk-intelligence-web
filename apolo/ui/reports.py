from __future__ import annotations

import json
from typing import Any

import streamlit as st


def _format_percentage(value: Any) -> str:
    """Convierte un valor numérico en un porcentaje legible."""

    if value is None:
        return "No disponible"

    try:
        return f"{float(value):.2f} %"
    except (TypeError, ValueError):
        return "No disponible"


def _show_list(
    title: str,
    items: list[str] | tuple[str, ...],
    empty_message: str = "No existen elementos destacados.",
) -> None:
    """Muestra una lista de elementos o un mensaje alternativo."""

    st.markdown(f"#### {title}")

    if not items:
        st.caption(empty_message)
        return

    for item in items:
        st.markdown(f"- {item}")


def _change_page(page: str) -> None:
    """Cambia la opción activa del menú lateral."""

    st.session_state["navegacion"] = page


def _show_decision(decision: str) -> None:
    """Muestra la decisión final con el estado visual correspondiente."""

    normalized = decision.strip().lower()

    if "aprobar" in normalized:
        st.success(
            f"### ✅ Recomendación final: {decision}",
            icon="✅",
        )
        return

    if "rechazar" in normalized:
        st.error(
            f"### ❌ Recomendación final: {decision}",
            icon="❌",
        )
        return

    st.warning(
        f"### ⚠️ Recomendación final: {decision}",
        icon="⚠️",
    )


def render_reports() -> None:
    """Centro ejecutivo de reportes y resultados de APOLO."""

    # ---------------------------------------------------------
    # Estilos visuales
    # ---------------------------------------------------------

    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 3rem;
        }

        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid rgba(148, 163, 184, 0.30);
            border-radius: 18px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.05);
        }

        div[data-testid="stMetricLabel"] {
            color: #526177;
            font-weight: 700;
        }

        div[data-testid="stMetricValue"] {
            color: #0f172a;
            font-weight: 800;
        }

        div[data-testid="stDownloadButton"] button {
            min-height: 3rem;
            border-radius: 12px;
            font-weight: 700;
        }

        div[data-testid="stButton"] button {
            min-height: 3rem;
            border-radius: 12px;
            font-weight: 700;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # Encabezado
    # ---------------------------------------------------------

    with st.container(border=True):
        st.caption("APOLO · CENTRO EJECUTIVO DE DOCUMENTOS")

        st.title("📄 Reportes y resultados")

        st.write(
            """
            Consulta el resultado consolidado de la última evaluación,
            revisa la recomendación ejecutiva y descarga los documentos
            de respaldo y trazabilidad.
            """
        )

    result = st.session_state.get("ultima_evaluacion")

    # ---------------------------------------------------------
    # Sin evaluación disponible
    # ---------------------------------------------------------

    if result is None:
        st.info(
            """
            Todavía no existe una evaluación disponible.

            Ejecuta primero una evaluación crediticia para generar
            el reporte ejecutivo.
            """,
            icon="ℹ️",
        )

        st.button(
            "📁 Ir a Evaluación",
            type="primary",
            use_container_width=True,
            on_click=_change_page,
            args=("📁 Evaluación",),
        )

        return

    # ---------------------------------------------------------
    # Evaluación con errores
    # ---------------------------------------------------------

    if not result.success:
        st.error(
            "La última evaluación no terminó correctamente.",
            icon="❌",
        )

        if result.errors:
            _show_list(
                "Errores registrados",
                result.errors,
            )

        if result.warnings:
            _show_list(
                "Advertencias registradas",
                result.warnings,
            )

        return

    expert = result.expert or {}
    predictive = result.predictive or {}
    hybrid = result.hybrid or {}
    explanation = result.explanation or {}

    score = expert.get("score_300_850", "N/D")
    expert_risk = expert.get("risk_0_100")
    predictive_risk = predictive.get("probability_pct")
    hybrid_risk = hybrid.get("hybrid_probability_pct")

    decision = str(
        hybrid.get(
            "decision",
            expert.get("decision", "No disponible"),
        )
    )

    # ---------------------------------------------------------
    # Identificación del reporte
    # ---------------------------------------------------------

    st.subheader("Identificación del reporte")

    identification_1, identification_2, identification_3 = st.columns(3)

    with identification_1:
        with st.container(border=True):
            st.caption("REFERENCIA DEL CLIENTE")
            st.markdown(f"### {result.client_reference}")

    with identification_2:
        with st.container(border=True):
            st.caption("ID DE EVALUACIÓN")
            st.markdown(f"### {result.evaluation_id}")

    with identification_3:
        with st.container(border=True):
            st.caption("ESTADO")
            st.markdown(f"### {result.status}")

    st.divider()

    # ---------------------------------------------------------
    # Resumen ejecutivo
    # ---------------------------------------------------------

    st.subheader("Resumen ejecutivo")

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)

    with metric_1:
        st.metric(
            label="Score APOLO",
            value=f"{score}/850",
            help=(
                "Calificación interna generada por el Modelo Experto."
            ),
        )

        st.caption(
            "Nivel experto: "
            f"{expert.get('risk_level', 'No disponible')}"
        )

    with metric_2:
        st.metric(
            label="Riesgo experto",
            value=_format_percentage(expert_risk),
            help=(
                "Resultado del modelo basado en reglas y ponderaciones."
            ),
        )

        st.caption("Modelo Experto")

    with metric_3:
        st.metric(
            label="Riesgo predictivo",
            value=_format_percentage(predictive_risk),
            help=(
                "Probabilidad estimada por la regresión logística."
            ),
        )

        st.caption(
            f"Estado: {result.predictive_status}"
        )

    with metric_4:
        st.metric(
            label="Riesgo híbrido",
            value=_format_percentage(hybrid_risk),
            help=(
                "Resultado combinado del Modelo Experto y Predictivo."
            ),
        )

        st.caption(
            "Confianza: "
            f"{hybrid.get('confidence', 'No disponible')}"
        )

    st.markdown("")
    _show_decision(decision)

    st.divider()

    # ---------------------------------------------------------
    # Motor híbrido
    # ---------------------------------------------------------

    st.subheader("Resultado del Motor Híbrido")

    hybrid_1, hybrid_2, hybrid_3 = st.columns(3)

    with hybrid_1:
        with st.container(border=True):
            st.caption("MODO DE OPERACIÓN")
            st.markdown(
                f"### {hybrid.get('mode', 'No disponible')}"
            )

    with hybrid_2:
        with st.container(border=True):
            st.caption("CONFIANZA")
            st.markdown(
                f"### {hybrid.get('confidence', 'No disponible')}"
            )

    with hybrid_3:
        with st.container(border=True):
            st.caption("REVISIÓN HUMANA")
            requires_review = hybrid.get(
                "requires_human_review",
                False,
            )
            st.markdown(
                "### Sí" if requires_review else "### No"
            )

    with st.container(border=True):
        st.markdown("#### Regla aplicada")

        st.write(
            hybrid.get(
                "decision_rule",
                "No existe una regla disponible.",
            )
        )

        disagreement = hybrid.get("disagreement")

        if disagreement is not None:
            st.write(
                "**Discrepancia entre modelos:** "
                f"{float(disagreement) * 100:.2f} puntos porcentuales"
            )

    st.divider()

    # ---------------------------------------------------------
    # Interpretación ejecutiva
    # ---------------------------------------------------------

    st.subheader("Interpretación ejecutiva")

    summary = explanation.get(
        "summary",
        "No existe un resumen disponible.",
    )

    analyst_summary = explanation.get(
        "analyst_summary",
        "No existe una lectura disponible para el analista.",
    )

    client_message = explanation.get(
        "client_message",
        "No existe un mensaje disponible para el cliente.",
    )

    st.info(
        summary,
        icon="📌",
    )

    interpretation_1, interpretation_2 = st.columns(2)

    with interpretation_1:
        with st.container(border=True):
            st.markdown("### 👨‍💼 Lectura para el analista")
            st.write(analyst_summary)

    with interpretation_2:
        with st.container(border=True):
            st.markdown("### 👤 Comunicación para el cliente")
            st.write(client_message)

    st.divider()

    # ---------------------------------------------------------
    # Fundamentos de la decisión
    # ---------------------------------------------------------

    st.subheader("Fundamentos de la decisión")

    factors_1, factors_2 = st.columns(2)

    with factors_1:
        with st.container(border=True):
            _show_list(
                "⚠️ Factores de riesgo",
                explanation.get("risk_factors", []),
                "No se registraron factores de riesgo destacados.",
            )

    with factors_2:
        with st.container(border=True):
            _show_list(
                "✅ Factores favorables",
                explanation.get("protective_factors", []),
                "No se registraron factores favorables destacados.",
            )

    with st.container(border=True):
        reasons = explanation.get(
            "decision_reasons",
            hybrid.get("reasons", []),
        )

        _show_list(
            "📋 Razones de la recomendación",
            reasons,
            "No existen razones adicionales registradas.",
        )

    review_reason = explanation.get("review_reason")

    if review_reason:
        st.warning(
            f"**Motivo de revisión humana:** {review_reason}",
            icon="⚠️",
        )

    st.divider()

    # ---------------------------------------------------------
    # Plan de acción
    # ---------------------------------------------------------

    st.subheader("Plan de acción recomendado")

    next_steps = explanation.get("next_steps", [])

    if next_steps:
        step_columns = st.columns(
            min(len(next_steps), 3)
        )

        for index, step in enumerate(next_steps):
            column = step_columns[
                index % len(step_columns)
            ]

            with column:
                with st.container(border=True):
                    st.caption(
                        f"PASO {index + 1}"
                    )
                    st.write(step)
    else:
        st.info(
            "No existen próximos pasos registrados.",
            icon="ℹ️",
        )

    st.divider()

    # ---------------------------------------------------------
    # Documentos
    # ---------------------------------------------------------

    st.subheader("Documentos disponibles")

    download_1, download_2 = st.columns(2)

    with download_1:
        with st.container(border=True):
            st.markdown("### 📄 Informe ejecutivo PDF")

            st.write(
                """
                Documento formal con el resultado, la recomendación,
                la explicación y los principales indicadores de la
                evaluación.
                """
            )

            if result.report_pdf:
                st.download_button(
                    label="Descargar informe PDF",
                    data=result.report_pdf,
                    file_name=(
                        f"APOLO_"
                        f"{result.client_reference}_"
                        f"{result.evaluation_id}.pdf"
                    ),
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True,
                )
            else:
                st.warning(
                    "El PDF no está disponible para esta evaluación.",
                    icon="⚠️",
                )

    with download_2:
        with st.container(border=True):
            st.markdown("### 🧾 Resultado técnico JSON")

            st.write(
                """
                Archivo estructurado para integración, respaldo,
                auditoría y trazabilidad técnica.
                """
            )

            json_data = json.dumps(
                result.to_dict(include_pdf=False),
                ensure_ascii=False,
                indent=2,
                default=str,
            )

            st.download_button(
                label="Descargar resultado JSON",
                data=json_data,
                file_name=(
                    f"APOLO_"
                    f"{result.evaluation_id}.json"
                ),
                mime="application/json",
                use_container_width=True,
            )

    st.divider()

    # ---------------------------------------------------------
    # Observaciones
    # ---------------------------------------------------------

    if result.warnings:
        st.warning(
            "\n".join(
                f"- {warning}"
                for warning in result.warnings
            ),
            icon="⚠️",
        )

    if result.errors:
        st.warning(
            """
            La evaluación se completó, pero se registraron
            observaciones técnicas:
            """
        )

        for error in result.errors:
            st.write(f"- {error}")

    # ---------------------------------------------------------
    # Trazabilidad
    # ---------------------------------------------------------

    with st.expander(
        "🔎 Ver trazabilidad completa del reporte"
    ):
        st.json(
            result.to_dict(
                include_pdf=False,
            )
        )

    disclaimer = explanation.get("disclaimer")

    if disclaimer:
        st.caption(disclaimer)