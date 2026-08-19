from __future__ import annotations

import streamlit as st

from apolo.application_service import evaluate_client
from apolo.audit import register_evaluation


def _mostrar_lista(titulo: str, elementos: list[str] | tuple[str, ...]) -> None:
    """Muestra una lista de mensajes si existen elementos."""

    if not elementos:
        return

    st.markdown(f"#### {titulo}")

    for elemento in elementos:
        st.write(f"- {elemento}")


def render_evaluation() -> None:
    """Pantalla de evaluación crediticia individual."""

    st.title("📁 Evaluación Crediticia")

    st.write(
        """
        Complete la información del solicitante. APOLO validará los datos,
        construirá las variables derivadas y ejecutará el Modelo Experto,
        el Modelo Predictivo y el Motor Híbrido.
        """
    )

    st.divider()

    with st.form("formulario_evaluacion"):

        st.subheader("Identificación del solicitante")

        id_col_1, id_col_2 = st.columns(2)

        with id_col_1:
            referencia = st.text_input(
                "Referencia del cliente",
                placeholder="Ejemplo: CLI-001",
            )

        with id_col_2:
            nombre = st.text_input(
                "Nombre del cliente",
                placeholder="Dato informativo",
            )

        st.subheader("Información personal y laboral")

        personal_1, personal_2, personal_3 = st.columns(3)

        with personal_1:
            edad = st.number_input(
                "Edad",
                min_value=18,
                max_value=75,
                value=30,
                step=1,
            )

            dependientes = st.number_input(
                "Número de dependientes",
                min_value=0,
                max_value=20,
                value=0,
                step=1,
            )

            area = st.selectbox(
                "Área de residencia",
                options=[
                    "Urbana",
                    "Rural",
                ],
            )

        with personal_2:
            tipo_empleo = st.selectbox(
                "Tipo de empleo",
                options=[
                    "Formal",
                    "Independiente",
                    "Informal",
                ],
            )

            ocupacion = st.text_input(
                "Ocupación",
                value="Empleado",
            )

            antiguedad = st.number_input(
                "Antigüedad laboral (años)",
                min_value=0.0,
                max_value=58.0,
                value=5.0,
                step=0.5,
            )

        with personal_3:
            nivel_educativo = st.selectbox(
                "Nivel educativo",
                options=[
                    "Primaria",
                    "Secundaria",
                    "Técnico",
                    "Universitario",
                    "Posgrado",
                ],
            )

            tipo_vivienda = st.selectbox(
                "Tipo de vivienda",
                options=[
                    "Propia",
                    "Arrendada",
                    "Familiar",
                ],
            )

        st.subheader("Información financiera")

        financial_1, financial_2, financial_3 = st.columns(3)

        with financial_1:
            ingresos = st.number_input(
                "Ingresos mensuales (USD)",
                min_value=0.0,
                value=1500.0,
                step=100.0,
            )

            gastos = st.number_input(
                "Gastos mensuales (USD)",
                min_value=0.0,
                value=800.0,
                step=100.0,
            )

        with financial_2:
            deuda = st.number_input(
                "Deuda actual (USD)",
                min_value=0.0,
                value=3000.0,
                step=100.0,
            )

            utilizacion = st.number_input(
                "Utilización del crédito (%)",
                min_value=0.0,
                max_value=100.0,
                value=30.0,
                step=1.0,
            )

        with financial_3:
            creditos_anteriores = st.number_input(
                "Créditos anteriores",
                min_value=0,
                max_value=100,
                value=2,
                step=1,
            )

            atrasos = st.number_input(
                "Atrasos en pagos",
                min_value=0,
                max_value=20,
                value=0,
                step=1,
            )

        st.subheader("Variables alternativas")

        alternative_1, alternative_2 = st.columns(2)

        with alternative_1:
            pago_servicios = st.selectbox(
                "Pago puntual de servicios",
                options=[
                    "Nunca",
                    "A veces",
                    "Frecuente",
                    "Siempre",
                ],
                index=3,
            )

        with alternative_2:
            actividad_billetera = st.selectbox(
                "Actividad en billetera digital",
                options=[
                    "Nula",
                    "Baja",
                    "Media",
                    "Alta",
                ],
                index=2,
            )

        ejecutar = st.form_submit_button(
            "🧠 Ejecutar evaluación",
            use_container_width=True,
            type="primary",
        )

    if ejecutar:

        client = {
            "Edad": edad,
            "Dependientes": dependientes,
            "Ingresos_mensuales_USD": ingresos,
            "Gastos_mensuales_USD": gastos,
            "Deuda_actual_USD": deuda,
            "Antiguedad_laboral_anios": antiguedad,
            "Creditos_anteriores": creditos_anteriores,
            "Atrasos_en_pagos": atrasos,
            "Utilizacion_credito_pct": utilizacion,
            "Pago_puntual_servicios": pago_servicios,
            "Actividad_billetera_digital": actividad_billetera,
            "Nivel_educativo": nivel_educativo,
            "Ocupacion": ocupacion,
            "Tipo_empleo": tipo_empleo,
            "Tipo_vivienda": tipo_vivienda,
            "Area": area,
        }

        with st.spinner("APOLO está procesando la evaluación..."):

            resultado = evaluate_client(
                client=client,
                client_reference=referencia or nombre or None,
                save_history=True,
                generate_pdf=True,
            )
            st.session_state["ultima_evaluacion"] = resultado
            try:
                register_evaluation(resultado)
            except Exception as exc:
                st.warning(
                    "La evaluación se completó, pero no pudo registrarse "
                    f"en Auditoría: {exc}"
                )

        st.divider()

        if not resultado.success:

            st.error(resultado.status)

            _mostrar_lista(
                "Errores encontrados",
                resultado.errors,
            )

            _mostrar_lista(
                "Advertencias",
                resultado.warnings,
            )

            return

        st.success(resultado.status)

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

        st.subheader("Resultado del Motor Híbrido")

        result_col_1, result_col_2 = st.columns(2)

        with result_col_1:
            st.write(
                f"**Modo:** {hybrid.get('mode', 'No disponible')}"
            )

            st.write(
                f"**Confianza:** "
                f"{hybrid.get('confidence', 'No disponible')}"
            )

            st.write(
                f"**Regla aplicada:** "
                f"{hybrid.get('decision_rule', 'No disponible')}"
            )

        with result_col_2:
            st.write(
                f"**Nivel de riesgo experto:** "
                f"{expert.get('risk_level', 'No disponible')}"
            )

            st.write(
                f"**Riesgo experto:** "
                f"{expert.get('risk_0_100', 'No disponible')} %"
            )

            st.write(
                f"**Estado predictivo:** "
                f"{resultado.predictive_status}"
            )

        _mostrar_lista(
            "Razones de la decisión",
            hybrid.get("reasons", []),
        )

        st.subheader("Explicación de APOLO")

        if explanation.get("summary"):
            st.info(explanation["summary"])

        if explanation.get("analyst_summary"):
            st.write(
                f"**Lectura para el analista:** "
                f"{explanation['analyst_summary']}"
            )

        if explanation.get("client_message"):
            st.write(
                f"**Mensaje para el cliente:** "
                f"{explanation['client_message']}"
            )

        explanation_col_1, explanation_col_2 = st.columns(2)

        with explanation_col_1:
            _mostrar_lista(
                "Factores de riesgo",
                explanation.get("risk_factors", []),
            )

        with explanation_col_2:
            _mostrar_lista(
                "Factores favorables",
                explanation.get("protective_factors", []),
            )

        _mostrar_lista(
            "Próximos pasos",
            explanation.get("next_steps", []),
        )

        if resultado.warnings:
            st.warning(
                "\n".join(
                    f"- {warning}"
                    for warning in resultado.warnings
                )
            )

        if resultado.errors:
            st.warning(
                "La evaluación se completó, pero se registraron observaciones:\n\n"
                + "\n".join(
                    f"- {error}"
                    for error in resultado.errors
                )
            )

        st.subheader("Exportación")

        export_col_1, export_col_2 = st.columns(2)

        with export_col_1:
            if resultado.report_pdf:

                st.download_button(
                    label="📄 Descargar reporte PDF",
                    data=resultado.report_pdf,
                    file_name=(
                        f"APOLO_{resultado.client_reference}_"
                        f"{resultado.evaluation_id}.pdf"
                    ),
                    mime="application/pdf",
                    use_container_width=True,
                )

            else:
                st.info(
                    "El reporte PDF no estuvo disponible para esta evaluación."
                )

        with export_col_2:
            st.download_button(
                label="📊 Descargar resultado JSON",
                data=str(
                    resultado.to_dict(
                        include_pdf=False
                    )
                ),
                file_name=(
                    f"APOLO_{resultado.evaluation_id}.json"
                ),
                mime="application/json",
                use_container_width=True,
            )

        with st.expander("Ver trazabilidad técnica"):

            st.json(
                resultado.to_dict(
                    include_pdf=False
                )
            )