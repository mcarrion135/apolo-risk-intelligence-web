from __future__ import annotations

import streamlit as st


def _mostrar_lista(
    titulo: str,
    elementos: list[str] | tuple[str, ...],
) -> None:
    """Muestra una lista de elementos si existen."""

    if not elementos:
        return

    st.markdown(f"### {titulo}")

    for elemento in elementos:
        st.write(f"- {elemento}")


def render_explainability() -> None:
    """Muestra la explicación de la última evaluación ejecutada."""

    st.title("🔍 Explicabilidad")

    st.write(
        """
        Esta pantalla presenta las razones, factores de riesgo,
        factores favorables y próximos pasos asociados a la última
        evaluación ejecutada por APOLO.
        """
    )

    st.divider()

    resultado = st.session_state.get("ultima_evaluacion")

    if resultado is None:
        st.info(
            """
            Todavía no existe una evaluación disponible.

            Primero ve a **📁 Evaluación**, ejecuta un análisis y luego
            regresa a esta pantalla.
            """
        )

        st.button(
            "Ir a Evaluación",
            type="primary",
            use_container_width=True,
            on_click=lambda: st.session_state.update(
                {"navegacion": "📁 Evaluación"}
            ),
        )

        return

    if not resultado.success:
        st.error(
            "La última evaluación no terminó correctamente."
        )

        if resultado.errors:
            _mostrar_lista(
                "Errores registrados",
                resultado.errors,
            )

        return

    expert = resultado.expert or {}
    predictive = resultado.predictive
    hybrid = resultado.hybrid or {}
    explanation = resultado.explanation or {}

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)

    with metric_1:
        st.metric(
            "Score APOLO",
            f"{expert.get('score_300_850', 'N/D')}/850",
        )

    with metric_2:
        predictive_value = (
            f"{predictive['probability_pct']:.2f} %"
            if predictive is not None
            else "No disponible"
        )

        st.metric(
            "Riesgo predictivo",
            predictive_value,
        )

    with metric_3:
        hybrid_value = hybrid.get(
            "hybrid_probability_pct"
        )

        st.metric(
            "Riesgo híbrido",
            (
                f"{hybrid_value:.2f} %"
                if hybrid_value is not None
                else "No disponible"
            ),
        )

    with metric_4:
        st.metric(
            "Decisión",
            hybrid.get(
                "decision",
                expert.get("decision", "N/D"),
            ),
        )

    st.divider()

    st.subheader("Resumen de la explicación")

    if explanation.get("summary"):
        st.info(explanation["summary"])

    if explanation.get("analyst_summary"):
        st.markdown("### Lectura para el analista")
        st.write(explanation["analyst_summary"])

    if explanation.get("client_message"):
        st.markdown("### Mensaje para el cliente")
        st.write(explanation["client_message"])

    st.divider()

    left, right = st.columns(2)

    with left:
        _mostrar_lista(
            "Factores de riesgo",
            explanation.get("risk_factors", []),
        )

    with right:
        _mostrar_lista(
            "Factores favorables",
            explanation.get("protective_factors", []),
        )

    st.divider()

    _mostrar_lista(
        "Razones de la decisión",
        explanation.get(
            "decision_reasons",
            hybrid.get("reasons", []),
        ),
    )

    if explanation.get("review_reason"):
        st.warning(
            f"**Motivo de revisión humana:** "
            f"{explanation['review_reason']}"
        )

    _mostrar_lista(
        "Próximos pasos",
        explanation.get("next_steps", []),
    )

    if explanation.get("disclaimer"):
        st.caption(explanation["disclaimer"])

    with st.expander("Ver trazabilidad de la explicación"):
        st.json(
            explanation.get(
                "trace",
                {},
            )
        )