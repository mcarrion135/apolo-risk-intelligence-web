from __future__ import annotations

import streamlit as st


def _navigate(target: str) -> None:
    st.session_state["navegacion"] = target
    st.rerun()


def _latest_result() -> dict:
    result = st.session_state.get("ultima_evaluacion")
    if result is None:
        return {}
    if hasattr(result, "to_dict"):
        return result.to_dict()
    if isinstance(result, dict):
        return result
    return {}


def render_home() -> None:
    """Portada ejecutiva de APOLO Risk Intelligence Platform."""
    st.markdown(
        """
        <style>
        .apolo-home-hero {
            position: relative;
            min-height: 410px;
            display: grid;
            grid-template-columns: 1.38fr .62fr;
            align-items: center;
            gap: 2rem;
            overflow: hidden;
            padding: 3.2rem 3.4rem;
            border-radius: 28px;
            background:
                radial-gradient(circle at 82% 30%, rgba(125,101,190,.42), transparent 25%),
                radial-gradient(circle at 15% 110%, rgba(47,102,213,.28), transparent 36%),
                linear-gradient(135deg, #0e1730 0%, #152548 58%, #493381 140%);
            box-shadow: 0 24px 60px rgba(17,27,54,.22);
            color: white;
            isolation: isolate;
        }
        .apolo-home-hero::before {
            content: "";
            position: absolute;
            inset: 0;
            opacity: .13;
            background-image:
                linear-gradient(rgba(255,255,255,.12) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255,255,255,.12) 1px, transparent 1px);
            background-size: 42px 42px;
            mask-image: linear-gradient(90deg, black, transparent 72%);
            z-index: -1;
        }
        .apolo-home-copy { max-width: 780px; }
        .apolo-home-kicker {
            display: inline-flex;
            align-items: center;
            gap: .55rem;
            padding: .42rem .75rem;
            border: 1px solid rgba(255,255,255,.18);
            border-radius: 999px;
            background: rgba(255,255,255,.08);
            color: #ddd5f5;
            font-size: .73rem;
            font-weight: 800;
            letter-spacing: .11em;
            text-transform: uppercase;
            backdrop-filter: blur(8px);
        }
        .apolo-home-kicker span {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #5ee3aa;
            box-shadow: 0 0 14px #5ee3aa;
        }
        .apolo-home-title {
            margin: 1.25rem 0 .85rem;
            color: white !important;
            font-size: clamp(3.1rem, 6.3vw, 6.2rem) !important;
            line-height: .88 !important;
            letter-spacing: -.065em !important;
            font-weight: 900 !important;
        }
        .apolo-home-title em {
            display: block;
            color: #bba8ef;
            font-size: .34em;
            line-height: 1.25;
            letter-spacing: .18em;
            font-style: normal;
            font-weight: 700;
            margin-top: 1.15rem;
        }
        .apolo-home-lead {
            max-width: 700px;
            margin: 0;
            color: rgba(255,255,255,.74) !important;
            font-size: 1.08rem;
            line-height: 1.65;
        }
        .apolo-orbit-stage {
            position: relative;
            min-height: 320px;
            display: grid;
            place-items: center;
        }
        .apolo-orbit, .apolo-orbit-2 {
            position: absolute;
            width: 270px;
            height: 270px;
            border: 1px solid rgba(255,255,255,.17);
            border-radius: 50%;
            transform: rotate(-16deg);
        }
        .apolo-orbit-2 {
            width: 190px;
            height: 190px;
            border-color: rgba(187,168,239,.27);
            transform: rotate(28deg);
        }
        .apolo-orbit::after {
            content: "";
            position: absolute;
            width: 15px;
            height: 15px;
            top: 30px;
            right: 35px;
            border-radius: 50%;
            background: #7f65c9;
            box-shadow: 0 0 22px #a994ea;
        }
        .apolo-core {
            width: 126px;
            height: 126px;
            display: grid;
            place-items: center;
            border-radius: 32px;
            transform: rotate(45deg);
            background: linear-gradient(145deg, rgba(255,255,255,.2), rgba(255,255,255,.05));
            border: 1px solid rgba(255,255,255,.24);
            box-shadow: 0 22px 42px rgba(4,8,20,.28), inset 0 1px 0 rgba(255,255,255,.22);
            backdrop-filter: blur(12px);
        }
        .apolo-core span {
            transform: rotate(-45deg);
            color: white;
            font-size: 2.35rem;
            font-weight: 900;
            letter-spacing: -.08em;
        }
        .apolo-live-card {
            position: absolute;
            right: -4px;
            bottom: 32px;
            min-width: 155px;
            padding: .8rem 1rem;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,.18);
            background: rgba(10,18,39,.62);
            box-shadow: 0 12px 28px rgba(0,0,0,.18);
            backdrop-filter: blur(12px);
        }
        .apolo-live-card b { display:block; font-size:.74rem; color:#cbbcf1; letter-spacing:.08em; }
        .apolo-live-card strong { display:block; margin-top:.22rem; color:#fff; font-size:1rem; }
        .apolo-section-intro { margin: 2.8rem 0 1.15rem; }
        .apolo-section-intro small {
            color: #5b3fa3;
            font-weight: 850;
            letter-spacing: .12em;
            text-transform: uppercase;
        }
        .apolo-section-intro h2 { margin:.25rem 0 0; font-size:1.75rem; }
        .apolo-module-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0,1fr));
            gap: 1rem;
        }
        .apolo-module {
            min-height: 170px;
            padding: 1.35rem;
            border: 1px solid rgba(148,163,184,.25);
            border-radius: 18px;
            background: rgba(255,255,255,.92);
            box-shadow: 0 10px 28px rgba(15,23,42,.045);
            transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
        }
        .apolo-module:hover {
            transform: translateY(-4px);
            border-color: rgba(91,63,163,.32);
            box-shadow: 0 17px 38px rgba(15,23,42,.09);
        }
        .apolo-module-icon {
            width: 42px;
            height: 42px;
            display:grid;
            place-items:center;
            border-radius:13px;
            background:linear-gradient(135deg,#ece7f8,#e7efff);
            font-size:1.2rem;
        }
        .apolo-module h3 { margin:.85rem 0 .35rem; font-size:1.03rem; }
        .apolo-module p { margin:0; color:#667085; font-size:.88rem; line-height:1.5; }
        .apolo-flow {
            display:grid;
            grid-template-columns: repeat(5,1fr);
            gap:.75rem;
            padding:1rem;
            border-radius:18px;
            background:linear-gradient(135deg,#111b36,#1d315d);
            box-shadow:0 16px 36px rgba(17,27,54,.14);
        }
        .apolo-flow-step {
            position:relative;
            padding:1rem .8rem;
            color:white;
            border:1px solid rgba(255,255,255,.12);
            border-radius:13px;
            background:rgba(255,255,255,.055);
            text-align:center;
        }
        .apolo-flow-step b { display:block; color:#bdaaf0; font-size:.68rem; letter-spacing:.1em; }
        .apolo-flow-step span { display:block; margin-top:.35rem; font-weight:750; font-size:.83rem; }
        @media(max-width:900px){
            .apolo-home-hero{grid-template-columns:1fr;padding:2.1rem;}
            .apolo-orbit-stage{display:none;}
            .apolo-module-grid{grid-template-columns:1fr;}
            .apolo-flow{grid-template-columns:1fr;}
        }
        </style>
        <section class="apolo-home-hero">
            <div class="apolo-home-copy">
                <div class="apolo-home-kicker"><span></span>Sistema operativo · Modelos conectados</div>
                <h1 class="apolo-home-title">APOLO<em>RISK INTELLIGENCE PLATFORM</em></h1>
                <p class="apolo-home-lead">
                    Inteligencia de riesgo crediticio explicable para transformar datos,
                    reglas expertas y aprendizaje supervisado en decisiones trazables.
                </p>
            </div>
            <div class="apolo-orbit-stage">
                <div class="apolo-orbit"></div>
                <div class="apolo-orbit-2"></div>
                <div class="apolo-core"><span>A</span></div>
                <div class="apolo-live-card"><b>MOTOR HÍBRIDO</b><strong>Listo para evaluar</strong></div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    action_1, action_2, action_3 = st.columns([1.05, 1.05, 2.9])
    with action_1:
        if st.button("Evaluar solicitud", type="primary", use_container_width=True):
            _navigate("📁 Evaluación")
    with action_2:
        if st.button("Ver resultados", use_container_width=True):
            _navigate("📄 Reportes")
    with action_3:
        st.caption(
            "Modelo Experto + Modelo Predictivo + Motor Híbrido + Explicabilidad + Auditoría"
        )

    latest = _latest_result()
    if latest.get("success"):
        expert = latest.get("expert") or {}
        predictive = latest.get("predictive") or {}
        hybrid = latest.get("hybrid") or {}
        st.markdown(
            "<div class='apolo-section-intro'><small>Última ejecución</small>"
            "<h2>Inteligencia reciente</h2></div>",
            unsafe_allow_html=True,
        )
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Score APOLO", f"{expert.get('score_300_850','N/D')}/850")
        m2.metric("Riesgo experto", f"{expert.get('risk_0_100',0):.2f} %")
        m3.metric("Riesgo predictivo", f"{predictive.get('probability_pct',0):.2f} %")
        m4.metric("Decisión", hybrid.get("decision", "No disponible"))

    st.markdown(
        """
        <div class="apolo-section-intro">
            <small>Arquitectura de decisión</small>
            <h2>Un ecosistema, seis capacidades</h2>
        </div>
        <div class="apolo-module-grid">
            <article class="apolo-module"><div class="apolo-module-icon">▦</div><h3>Evaluación inteligente</h3><p>Captura, valida y transforma el perfil del solicitante en variables financieras analizables.</p></article>
            <article class="apolo-module"><div class="apolo-module-icon">◈</div><h3>Motor Híbrido</h3><p>Integra criterio experto y probabilidad predictiva conservando ambas salidas visibles.</p></article>
            <article class="apolo-module"><div class="apolo-module-icon">◎</div><h3>Explicabilidad</h3><p>Ordena factores, contribuciones y razones en lenguaje operativo para el analista.</p></article>
            <article class="apolo-module"><div class="apolo-module-icon">▥</div><h3>Monitoreo ejecutivo</h3><p>Presenta indicadores de decisión, confianza, riesgo y comportamiento del sistema.</p></article>
            <article class="apolo-module"><div class="apolo-module-icon">▤</div><h3>Dossier profesional</h3><p>Genera un informe de cinco páginas con score, dictamen, metodología y trazabilidad.</p></article>
            <article class="apolo-module"><div class="apolo-module-icon">⌁</div><h3>Auditoría verificable</h3><p>Encadena eventos con SHA-256 y documenta revisiones humanas sin borrar el historial.</p></article>
        </div>
        <div class="apolo-section-intro">
            <small>Flujo operativo</small>
            <h2>De la información a una decisión responsable</h2>
        </div>
        <div class="apolo-flow">
            <div class="apolo-flow-step"><b>01</b><span>Validar datos</span></div>
            <div class="apolo-flow-step"><b>02</b><span>Construir variables</span></div>
            <div class="apolo-flow-step"><b>03</b><span>Ejecutar modelos</span></div>
            <div class="apolo-flow-step"><b>04</b><span>Explicar decisión</span></div>
            <div class="apolo-flow-step"><b>05</b><span>Auditar y monitorear</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(
        "APOLO es un prototipo académico de apoyo a la decisión construido con datos simulados. "
        "No sustituye la revisión responsable de la entidad."
    )
