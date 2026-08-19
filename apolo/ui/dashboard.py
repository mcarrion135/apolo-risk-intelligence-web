from __future__ import annotations

import pandas as pd
import streamlit as st

from apolo.portfolio_store import load_dashboard_data
from apolo.predictive_model import model_available


def _risk_label(value: float) -> str:
    if value < 25:
        return "Bajo"
    if value <= 45:
        return "Medio"
    return "Alto"


def render_dashboard() -> None:
    """Dashboard ejecutivo alimentado exclusivamente con resultados reales."""
    st.markdown(
        """
        <div class="apolo-hero" style="padding:2rem 2.2rem;margin-bottom:1.5rem">
          <div class="apolo-eyebrow">APOLO · MONITOREO EJECUTIVO</div>
          <h1 style="margin:.35rem 0 .55rem">Dashboard de riesgo crediticio</h1>
          <p style="max-width:850px;margin:0;color:#dbeafe">
            Indicadores reales de las evaluaciones individuales y carteras procesadas por APOLO.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    data = load_dashboard_data()
    session_portfolio = st.session_state.get("dashboard_session_portfolio")
    if session_portfolio is not None and not session_portfolio.empty:
        session_data = pd.DataFrame({
            "fecha_utc": pd.Timestamp.now(tz="UTC"),
            "origen": "Cartera de la sesión",
            "lote_id": "SESION",
            "referencia_cliente": session_portfolio["Referencia_cliente"],
            "score_apolo": session_portfolio["Score_APOLO"],
            "riesgo_predictivo_pct": session_portfolio["Riesgo_predictivo_pct"],
            "riesgo_hibrido_pct": session_portfolio["Riesgo_hibrido_pct"],
            "decision": session_portfolio["Decision_APOLO"],
            "confianza": session_portfolio["Confianza"],
            "revision_humana": session_portfolio["Revision_humana"],
        })
        data = pd.concat([data, session_data], ignore_index=True)

    last_evaluation = st.session_state.get("ultima_evaluacion")
    if last_evaluation is not None and getattr(last_evaluation, "success", False):
        expert = last_evaluation.expert or {}
        predictive = last_evaluation.predictive or {}
        hybrid = last_evaluation.hybrid or {}
        individual = pd.DataFrame([{
            "fecha_utc": pd.to_datetime(last_evaluation.timestamp_utc, utc=True),
            "origen": "Evaluación individual de la sesión",
            "lote_id": "SESION",
            "referencia_cliente": last_evaluation.client_reference,
            "score_apolo": expert.get("score_300_850"),
            "riesgo_predictivo_pct": predictive.get("probability_pct"),
            "riesgo_hibrido_pct": hybrid.get("hybrid_probability_pct"),
            "decision": hybrid.get("decision"),
            "confianza": hybrid.get("confidence"),
            "revision_humana": hybrid.get("requires_human_review"),
        }])
        data = pd.concat([data, individual], ignore_index=True)
    if data.empty:
        st.info(
            "Aún no existen evaluaciones para mostrar. Realice una evaluación individual "
            "o procese una cartera y el Dashboard se actualizará automáticamente."
        )
        return

    filter_left, filter_right = st.columns([2, 1])
    sources = sorted(str(value) for value in data["origen"].dropna().unique())
    selected_sources = filter_left.multiselect("Origen de los datos", sources, default=sources)
    if selected_sources:
        data = data[data["origen"].astype(str).isin(selected_sources)].copy()
    filter_right.caption(
        f"Última actualización: {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%M UTC')}"
    )

    if data.empty:
        st.warning("No existen registros para el filtro seleccionado.")
        return

    total = len(data)
    approved = int((data["decision"] == "Aprobar").sum())
    review = int((data["decision"] == "Revisión humana").sum())
    rejected = int((data["decision"] == "Rechazar").sum())
    score = float(data["score_apolo"].mean())
    risk = float(data["riesgo_hibrido_pct"].mean())

    metrics = st.columns(5)
    metrics[0].metric("Clientes evaluados", f"{total:,}")
    metrics[1].metric("Score promedio", f"{score:.0f}/850")
    metrics[2].metric("Riesgo híbrido promedio", f"{risk:.1f} %", _risk_label(risk))
    metrics[3].metric("Aprobación", f"{approved / total * 100:.1f} %", f"{approved} casos")
    metrics[4].metric("Revisión humana", f"{review / total * 100:.1f} %", f"{review} casos")

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Distribución de decisiones")
        decisions = data["decision"].value_counts().reindex(
            ["Aprobar", "Revisión humana", "Rechazar"], fill_value=0,
        )
        st.bar_chart(decisions, color="#5B3FA3")
    with right:
        st.subheader("Distribución del Score APOLO")
        score_bands = pd.cut(
            data["score_apolo"],
            bins=[299, 549, 649, 749, 850],
            labels=["300–549", "550–649", "650–749", "750–850"],
        ).value_counts().sort_index()
        st.bar_chart(score_bands, color="#2563EB")

    left, right = st.columns(2)
    with left:
        st.subheader("Niveles de confianza")
        confidence = data.loc[data["confianza"] != "No registrada", "confianza"].value_counts()
        if confidence.empty:
            st.info("La confianza estará disponible al procesar una cartera.")
        else:
            st.bar_chart(confidence, color="#7C3AED")
    with right:
        st.subheader("Composición de riesgo")
        risk_bands = pd.cut(
            data["riesgo_hibrido_pct"],
            bins=[-0.01, 24.999, 45, 100],
            labels=["Bajo", "Medio", "Alto"],
        ).value_counts().reindex(["Bajo", "Medio", "Alto"], fill_value=0)
        st.bar_chart(risk_bands, color="#0EA5A4")

    st.divider()
    st.subheader("Lectura ejecutiva")
    if review / total >= 0.50:
        st.warning(
            f"El {review / total * 100:.1f} % de los casos requiere revisión humana. "
            "La cartera presenta advertencias, casos cercanos a los umbrales o discrepancias entre modelos."
        )
    elif rejected / total >= 0.25:
        st.warning(
            f"El {rejected / total * 100:.1f} % de la cartera registra rechazo sugerido. "
            "Conviene revisar la concentración de factores de riesgo y las políticas de originación."
        )
    else:
        st.success(
            "La distribución general es compatible con una cartera controlada, sin perjuicio "
            "de revisar individualmente los casos señalados por el motor."
        )

    system1, system2, system3 = st.columns(3)
    system1.success("✅ Modelo Experto operativo")
    if model_available():
        system2.success("✅ Modelo Predictivo operativo")
    else:
        system2.error("Modelo Predictivo no disponible")
    system3.success("✅ Motor Híbrido operativo")

    with st.expander("Últimas evaluaciones", expanded=False):
        display = data.head(25).copy()
        display["fecha_utc"] = display["fecha_utc"].dt.strftime("%Y-%m-%d %H:%M:%S")
        st.dataframe(
            display[[
                "fecha_utc", "origen", "referencia_cliente", "score_apolo",
                "riesgo_hibrido_pct", "decision", "confianza",
            ]],
            use_container_width=True,
            hide_index=True,
        )
