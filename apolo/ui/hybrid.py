from __future__ import annotations

import streamlit as st

from apolo.predictive_model import model_available


def render_hybrid() -> None:
    """Pantalla informativa y operativa del Motor Híbrido."""

    st.title("🧠 Motor Híbrido")

    st.write(
        """
        El Motor Híbrido integra el resultado del Modelo Experto con la
        probabilidad estimada por el Modelo Predictivo para generar una
        recomendación final de crédito.
        """
    )

    st.divider()

    predictive_ready = model_available()

    status_1, status_2, status_3 = st.columns(3)

    with status_1:
        st.success(
            "Modelo Experto disponible",
            icon="✅",
        )

    with status_2:
        if predictive_ready:
            st.success(
                "Modelo Predictivo disponible",
                icon="✅",
            )
        else:
            st.error(
                "Modelo Predictivo no disponible",
                icon="❌",
            )

    with status_3:
        if predictive_ready:
            st.success(
                "Motor Híbrido operativo",
                icon="✅",
            )
        else:
            st.warning(
                "Motor Híbrido en modo limitado",
                icon="⚠️",
            )

    st.divider()

    st.subheader("Política de integración")

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)

    with metric_1:
        st.metric(
            "Peso Modelo Experto",
            "30 %",
        )

    with metric_2:
        st.metric(
            "Peso Modelo Predictivo",
            "70 %",
        )

    with metric_3:
        st.metric(
            "Umbral de aprobación",
            "25 %",
        )

    with metric_4:
        st.metric(
            "Umbral de rechazo",
            "45 %",
        )

    st.divider()

    st.subheader("Reglas principales")

    with st.container(border=True):
        st.markdown(
            """
            - **Aprobar:** riesgo híbrido menor al 25 %.
            - **Revisión humana:** riesgo híbrido entre 25 % y 45 %.
            - **Rechazar:** riesgo híbrido mayor al 45 %.
            - **Discrepancia entre modelos:** obliga a revisión humana.
            - **Advertencias de datos:** obligan a revisión humana.
            - **Contradicciones críticas:** obligan a revisión humana.
            """
        )

    st.divider()

    st.subheader("Ejecutar una evaluación")

    st.info(
        """
        El Motor Híbrido se ejecuta automáticamente desde la pantalla
        **📁 Evaluación**. Allí se procesan los datos del cliente,
        el Modelo Experto, el Modelo Predictivo y la decisión final.
        """
    )

    if st.button(
        "Ir a Evaluación",
        type="primary",
        use_container_width=True,
    ):
        st.session_state["navegacion"] = "📁 Evaluación"
        st.rerun()

    st.divider()

    if predictive_ready:
        st.success(
            """
            El modelo predictivo fue detectado correctamente.
            El Motor Híbrido está listo para operar.
            """
        )
    else:
        st.warning(
            """
            El Motor Híbrido funciona en modo limitado porque no se
            encontró el modelo predictivo.
            """
        )