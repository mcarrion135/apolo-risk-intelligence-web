import streamlit as st

from apolo.ui.dashboard import render_dashboard
from apolo.ui.evaluation import render_evaluation
from apolo.ui.home import render_home
from apolo.ui.hybrid import render_hybrid
from apolo.ui.explainability import render_explainability
from apolo.ui.reports import render_reports
from apolo.ui.portfolio import render_portfolio
from apolo.ui.theme import apply_apolo_theme


# ---------------------------------------------------
# Configuración de la aplicación
# ---------------------------------------------------

st.set_page_config(
    page_title="APOLO Risk Intelligence Platform",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_apolo_theme()

# ---------------------------------------------------
# Estado inicial de navegación
# ---------------------------------------------------

if "navegacion" not in st.session_state:
    st.session_state["navegacion"] = "🏠 Inicio"


# ---------------------------------------------------
# Barra lateral
# ---------------------------------------------------

with st.sidebar:
    st.title("🛰️ APOLO")
    st.caption("Risk Intelligence Platform")

    st.divider()

    menu = [
        "🏠 Inicio",
        "📊 Dashboard",
        "📁 Evaluación",
        "🗂️ Análisis de cartera",
        "🧠 Motor Híbrido",
        "🔍 Explicabilidad",
        "📄 Reportes",
    ]

    opcion = st.radio(
        "Navegación",
        menu,
        key="navegacion",
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("Versión web 1.0 · Sesión privada")


# ---------------------------------------------------
# Navegación
# ---------------------------------------------------

if opcion == "🏠 Inicio":
    render_home()

elif opcion == "📊 Dashboard":
    render_dashboard()

elif opcion == "📁 Evaluación":
    render_evaluation()

elif opcion == "🗂️ Análisis de cartera":
    render_portfolio()

elif opcion == "🧠 Motor Híbrido":
    render_hybrid()

elif opcion == "🔍 Explicabilidad":
    render_explainability()

elif opcion == "📄 Reportes":

    render_reports()
