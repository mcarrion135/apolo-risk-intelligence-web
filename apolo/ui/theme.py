from __future__ import annotations

import streamlit as st


def apply_apolo_theme() -> None:
    """Aplica la identidad visual global de APOLO."""
    st.markdown(
        """
        <style>
        :root {
            --apolo-navy: #111b36;
            --apolo-navy-2: #172445;
            --apolo-purple: #5b3fa3;
            --apolo-purple-2: #7659bd;
            --apolo-blue: #2f66d5;
            --apolo-bg: #f5f7fb;
            --apolo-card: rgba(255,255,255,.94);
            --apolo-border: rgba(148,163,184,.28);
            --apolo-muted: #667085;
            --apolo-green: #16845b;
            --apolo-amber: #b66b00;
            --apolo-red: #b9344b;
        }

        html, body, [class*="css"] {
            font-family: Inter, "Segoe UI", Arial, sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 92% 4%, rgba(91,63,163,.08), transparent 28%),
                linear-gradient(180deg, #f8faff 0%, var(--apolo-bg) 100%);
            color: var(--apolo-navy);
        }

        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 4rem;
            padding-left: 3rem;
            padding-right: 3rem;
        }

        h1, h2, h3 {
            color: var(--apolo-navy) !important;
            letter-spacing: -.025em;
        }

        h1 {
            font-weight: 850 !important;
            font-size: clamp(2rem, 3vw, 3.1rem) !important;
            line-height: 1.08 !important;
        }

        h2 { font-weight: 800 !important; }
        h3 { font-weight: 750 !important; }

        p, label, .stCaption {
            color: #344054;
        }

        section[data-testid="stSidebar"] {
            background:
                linear-gradient(180deg, #eef2f9 0%, #e6ecf6 100%);
            border-right: 1px solid rgba(100,116,139,.18);
            box-shadow: 10px 0 30px rgba(15,23,42,.035);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1.4rem;
        }

        section[data-testid="stSidebar"] h1 {
            font-size: 1.55rem !important;
            letter-spacing: .01em;
        }

        section[data-testid="stSidebar"] hr {
            border-color: rgba(100,116,139,.22);
            margin: 1.35rem 0;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] {
            gap: .32rem;
        }

        section[data-testid="stSidebar"] label[data-baseweb="radio"] {
            background: rgba(255,255,255,.36);
            border: 1px solid transparent;
            border-radius: 12px;
            padding: .58rem .7rem;
            transition: all .18s ease;
        }

        section[data-testid="stSidebar"] label[data-baseweb="radio"]:hover {
            background: rgba(255,255,255,.78);
            border-color: rgba(91,63,163,.18);
            transform: translateX(2px);
        }

        section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
            background: linear-gradient(135deg, var(--apolo-navy), var(--apolo-purple));
            box-shadow: 0 8px 18px rgba(17,27,54,.16);
        }

        section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) p {
            color: white !important;
            font-weight: 750;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] > div {
            background: var(--apolo-card);
            border-color: var(--apolo-border) !important;
            border-radius: 18px !important;
            box-shadow: 0 10px 28px rgba(15,23,42,.05);
        }

        div[data-testid="stMetric"] {
            min-height: 126px;
            background: var(--apolo-card);
            border: 1px solid var(--apolo-border);
            border-radius: 18px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 10px 26px rgba(15,23,42,.055);
            position: relative;
            overflow: hidden;
        }

        div[data-testid="stMetric"]::before {
            content: "";
            position: absolute;
            inset: 0 auto 0 0;
            width: 4px;
            background: linear-gradient(180deg, var(--apolo-purple), var(--apolo-blue));
        }

        div[data-testid="stMetricLabel"] p {
            color: var(--apolo-muted) !important;
            font-size: .78rem !important;
            font-weight: 750 !important;
            text-transform: uppercase;
            letter-spacing: .045em;
        }

        div[data-testid="stMetricValue"] {
            color: var(--apolo-navy) !important;
            font-weight: 850 !important;
        }

        div[data-testid="stMetricDelta"] {
            font-weight: 700;
        }

        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div,
        div[data-baseweb="textarea"] > div,
        input, textarea {
            background: rgba(239,243,249,.88) !important;
            border-color: rgba(148,163,184,.24) !important;
            border-radius: 12px !important;
        }

        div[data-baseweb="input"] > div:focus-within,
        div[data-baseweb="select"] > div:focus-within,
        div[data-baseweb="textarea"] > div:focus-within {
            border-color: rgba(91,63,163,.65) !important;
            box-shadow: 0 0 0 3px rgba(91,63,163,.10) !important;
        }

        div[data-testid="stButton"] button,
        div[data-testid="stDownloadButton"] button,
        button[kind="primary"] {
            min-height: 3rem;
            border-radius: 12px !important;
            font-weight: 750 !important;
            transition: transform .16s ease, box-shadow .16s ease;
        }

        div[data-testid="stButton"] button:hover,
        div[data-testid="stDownloadButton"] button:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 18px rgba(17,27,54,.10);
        }

        button[kind="primary"] {
            background: linear-gradient(135deg, var(--apolo-blue), var(--apolo-purple)) !important;
            border: 0 !important;
            box-shadow: 0 8px 20px rgba(47,102,213,.20);
        }

        div[data-testid="stAlert"] {
            border-radius: 14px;
            border-width: 1px;
            box-shadow: 0 6px 18px rgba(15,23,42,.035);
        }

        div[data-testid="stDataFrame"] {
            background: white;
            border: 1px solid var(--apolo-border);
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 8px 24px rgba(15,23,42,.04);
        }

        details[data-testid="stExpander"] {
            background: rgba(255,255,255,.86);
            border: 1px solid var(--apolo-border) !important;
            border-radius: 14px !important;
            box-shadow: 0 6px 18px rgba(15,23,42,.035);
        }

        div[data-testid="stTabs"] button {
            font-weight: 750;
        }

        hr {
            border: 0;
            border-top: 1px solid rgba(148,163,184,.28);
            margin: 2rem 0;
        }

        code {
            border-radius: 7px;
        }

        .apolo-eyebrow {
            color: var(--apolo-purple);
            font-size: .76rem;
            font-weight: 850;
            letter-spacing: .12em;
            text-transform: uppercase;
            margin-bottom: .35rem;
        }

        .apolo-hero {
            background:
                radial-gradient(circle at 88% 12%, rgba(118,89,189,.55), transparent 28%),
                linear-gradient(135deg, var(--apolo-navy) 0%, #17284d 58%, var(--apolo-purple) 130%);
            color: white;
            border-radius: 22px;
            padding: 1.65rem 1.8rem;
            margin: .2rem 0 1.6rem;
            box-shadow: 0 16px 38px rgba(17,27,54,.16);
            overflow: hidden;
        }

        .apolo-hero h1, .apolo-hero h2, .apolo-hero p {
            color: white !important;
            margin: 0;
        }

        .apolo-hero p {
            color: rgba(255,255,255,.78) !important;
            margin-top: .5rem;
            max-width: 850px;
        }

        @media (max-width: 900px) {
            .block-container {
                padding-left: 1.1rem;
                padding-right: 1.1rem;
            }
            h1 { font-size: 2rem !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apolo_hero(eyebrow: str, title: str, description: str) -> None:
    """Encabezado institucional reutilizable para cada módulo."""
    st.markdown(
        f"""
        <div class="apolo-hero">
            <div class="apolo-eyebrow" style="color:#cbbcf1">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
