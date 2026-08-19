from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import streamlit as st

from apolo.audit import AuditRepository
from apolo.batch_service import (
    REFERENCE_FIELD,
    compatibility,
    detect_mapping,
    evaluate_portfolio,
    portfolio_excel_bytes,
    read_portfolio,
)
from apolo.validation import REQUIRED_FIELDS
from apolo.portfolio_store import save_portfolio_run
from apolo.dashboard.service import build_dashboard_package
from apolo.reporting.portfolio_report import build_executive_portfolio_report


TEMPLATE_COLUMNS = [REFERENCE_FIELD] + list(REQUIRED_FIELDS)


def _template_csv() -> bytes:
    example = {
        REFERENCE_FIELD: "CLI-001",
        "Edad": 35,
        "Dependientes": 1,
        "Ingresos_mensuales_USD": 1200,
        "Gastos_mensuales_USD": 700,
        "Deuda_actual_USD": 1500,
        "Antiguedad_laboral_anios": 4,
        "Creditos_anteriores": 2,
        "Atrasos_en_pagos": 0,
        "Utilizacion_credito_pct": 30,
        "Pago_puntual_servicios": "Siempre",
        "Actividad_billetera_digital": "Alta",
        "Nivel_educativo": "Universitario",
        "Ocupacion": "Empleado",
        "Tipo_empleo": "Formal",
        "Tipo_vivienda": "Arrendada",
        "Area": "Urbana",
    }
    return pd.DataFrame([example], columns=TEMPLATE_COLUMNS).to_csv(index=False).encode("utf-8-sig")


@st.cache_data(show_spinner="Generando informe ejecutivo de cartera...")
def _portfolio_pdf(results_csv: bytes) -> bytes:
    results = pd.read_csv(BytesIO(results_csv))
    frame = pd.DataFrame({
        "score_apolo": results["Score_APOLO"],
        "riesgo_predictivo_pct": results["Riesgo_predictivo_pct"],
        "riesgo_hibrido_pct": results["Riesgo_hibrido_pct"],
        "decision": results["Decision_APOLO"],
    })
    with TemporaryDirectory() as directory:
        root = Path(directory)
        package = build_dashboard_package(
            frame,
            root / "graficos",
            period_label="Cartera procesada en APOLO",
        )
        output = root / "APOLO_informe_ejecutivo_cartera.pdf"
        build_executive_portfolio_report(package, output)
        return output.read_bytes()


def _register_batch(filename: str, result) -> None:
    AuditRepository().append(
        event_type="Cartera procesada",
        evaluation_id=f"LOTE-{pd.Timestamp.utcnow().strftime('%Y%m%d%H%M%S')}",
        client_reference=filename,
        actor="APOLO System",
        model_version="APOLO-1.0",
        metadata={
            "archivo": filename,
            "registros_recibidos": result.total,
            "registros_evaluados": result.valid,
            "registros_con_error": result.invalid,
            "distribucion_decisiones": (
                result.results["Decision_APOLO"].value_counts().to_dict()
                if not result.results.empty else {}
            ),
        },
    )


def render_portfolio() -> None:
    st.markdown(
        """
        <div class="apolo-hero" style="padding:2rem 2.2rem;margin-bottom:1.5rem">
          <div class="apolo-eyebrow">APOLO · INTELIGENCIA DE CARTERA</div>
          <h1 style="margin:.35rem 0 .55rem">Análisis masivo de clientes</h1>
          <p style="max-width:850px;margin:0;color:#dbeafe">
            Importe una cartera Excel o CSV. APOLO reconocerá sus columnas, validará cada fila
            y aplicará el Modelo Experto, el Modelo Predictivo y el Motor Híbrido.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.download_button(
        "Descargar plantilla de cartera",
        data=_template_csv(),
        file_name="APOLO_plantilla_cartera.csv",
        mime="text/csv",
        use_container_width=False,
        help="Incluye las columnas requeridas y una fila de ejemplo.",
    )

    uploaded = st.file_uploader(
        "Cargar base de clientes",
        type=["xlsx", "csv", "txt"],
        help="Puede contener desde un solo cliente hasta una cartera completa.",
    )
    if uploaded is None:
        st.info("Seleccione un archivo para comenzar. Los 1.000 clientes de la base de prueba no son un límite.")
        return

    try:
        data, selected_sheet, sheets = read_portfolio(uploaded.getvalue(), uploaded.name)
    except Exception as exc:
        st.error(f"No se pudo leer el archivo: {exc}")
        return

    mapping = detect_mapping(list(data.columns))
    found, missing = compatibility(mapping)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registros detectados", f"{len(data):,}")
    c2.metric("Columnas", len(data.columns))
    c3.metric("Campos reconocidos", f"{found}/{len(REQUIRED_FIELDS)}")
    c4.metric("Hoja seleccionada", selected_sheet)

    if len(sheets) > 1:
        st.caption(
            "APOLO revisó todas las hojas y seleccionó automáticamente la más compatible: "
            f"{selected_sheet}."
        )

    with st.expander("Vista previa de la cartera", expanded=True):
        st.dataframe(data.head(10), use_container_width=True, hide_index=True)

    st.subheader("Correspondencia de columnas")
    st.write("Revise el reconocimiento automático. Solo cambie un campo si APOLO eligió una columna incorrecta.")
    options = ["— No encontrada —"] + [str(column) for column in data.columns]
    edited_mapping: dict[str, str | None] = {}
    fields = [REFERENCE_FIELD] + list(REQUIRED_FIELDS)
    columns = st.columns(3)
    for index, field in enumerate(fields):
        detected = mapping.get(field)
        selected_index = options.index(detected) if detected in options else 0
        label = "Referencia del cliente (opcional)" if field == REFERENCE_FIELD else field.replace("_", " ")
        choice = columns[index % 3].selectbox(
            label,
            options,
            index=selected_index,
            key=f"map_{field}_{uploaded.name}",
        )
        edited_mapping[field] = None if choice == options[0] else choice

    _, missing = compatibility(edited_mapping)
    if missing:
        st.error("Para analizar la cartera debe relacionar estos campos: " + ", ".join(missing))
        return

    result_key = f"ultima_cartera::{uploaded.name}::{len(data)}"
    if st.button("🚀 Analizar cartera con APOLO", type="primary", use_container_width=True):
        progress = st.progress(0, text="Preparando análisis...")

        def update_progress(current: int, total: int) -> None:
            progress.progress(current / max(total, 1), text=f"Analizando cliente {current} de {total}")

        result = evaluate_portfolio(data, edited_mapping, progress_callback=update_progress)
        progress.empty()
        st.session_state[result_key] = result
        st.session_state["dashboard_session_portfolio"] = result.results.copy()
        saved_path = save_portfolio_run(result, uploaded.name)
        if saved_path is not None:
            st.session_state[f"cartera_guardada::{result_key}"] = str(saved_path)
        try:
            _register_batch(uploaded.name, result)
        except Exception as exc:
            st.warning(f"El análisis terminó, pero no pudo registrarse en Auditoría: {exc}")

    result = st.session_state.get(result_key)
    if result is None:
        return

    st.divider()
    st.subheader("Resultado consolidado")
    st.success("Análisis concluido. Los resultados están disponibles en el Dashboard de esta sesión.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Recibidos", result.total)
    m2.metric("Analizados", result.valid)
    m3.metric("Con errores", result.invalid)
    average = result.results["Score_APOLO"].mean() if not result.results.empty else 0
    m4.metric("Score promedio", f"{average:.0f}/850" if average else "N/D")

    if not result.results.empty:
        left, right = st.columns([1, 1])
        with left:
            st.markdown("#### Distribución de decisiones")
            st.bar_chart(result.results["Decision_APOLO"].value_counts())
        with right:
            st.markdown("#### Confianza del motor")
            st.bar_chart(result.results["Confianza"].value_counts())

        st.markdown("#### Clientes evaluados")
        st.dataframe(result.results, use_container_width=True, hide_index=True)

        download_left, download_center, download_right = st.columns(3)
        download_left.download_button(
            "Descargar resultados Excel",
            data=portfolio_excel_bytes(result),
            file_name="APOLO_resultados_cartera.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
        download_center.download_button(
            "Descargar resultados CSV",
            data=result.results.to_csv(index=False).encode("utf-8-sig"),
            file_name="APOLO_resultados_cartera.csv",
            mime="text/csv",
            use_container_width=True,
        )
        results_csv = result.results.to_csv(index=False).encode("utf-8-sig")
        download_right.download_button(
            "Descargar informe ejecutivo PDF",
            data=_portfolio_pdf(results_csv),
            file_name="APOLO_informe_ejecutivo_cartera.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    if not result.errors.empty:
        with st.expander(f"Registros que requieren corrección ({result.invalid})", expanded=True):
            st.dataframe(result.errors, use_container_width=True, hide_index=True)
            st.download_button(
                "Descargar detalle de errores",
                data=result.errors.to_csv(index=False).encode("utf-8-sig"),
                file_name="APOLO_errores_cartera.csv",
                mime="text/csv",
            )

    with st.expander("Resumen técnico del lote"):
        st.json(json.loads(json.dumps({
            "registros": result.total,
            "evaluados": result.valid,
            "errores": result.invalid,
        }, ensure_ascii=False)))
