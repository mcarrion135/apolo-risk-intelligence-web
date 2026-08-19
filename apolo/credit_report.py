from __future__ import annotations

from datetime import datetime
from io import BytesIO
from math import cos, pi, sin
from typing import Any, Iterable

from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


NAVY = colors.HexColor("#111B36")
PURPLE = colors.HexColor("#5B3FA3")
PURPLE_2 = colors.HexColor("#7D65BE")
LAVENDER = colors.HexColor("#F0ECFA")
LIGHT = colors.HexColor("#F6F8FC")
MUTED = colors.HexColor("#687386")
GREEN = colors.HexColor("#16845B")
GREEN_BG = colors.HexColor("#E9F7F1")
AMBER = colors.HexColor("#B66B00")
AMBER_BG = colors.HexColor("#FFF4DC")
RED = colors.HexColor("#B9344B")
RED_BG = colors.HexColor("#FCECEF")
BLUE = colors.HexColor("#2F66D5")
BLUE_BG = colors.HexColor("#EAF1FF")
BORDER = colors.HexColor("#D6DDE9")
WHITE = colors.white


FACTOR_LABELS = {
    "Atrasos": "Atrasos en pagos",
    "Utilizacion": "Utilización del crédito",
    "Gastos_ingresos": "Relación gastos/ingresos",
    "Deuda_ingreso": "Deuda/ingreso anual",
    "Servicios": "Puntualidad en servicios",
    "Antiguedad": "Antigüedad laboral",
    "Experiencia_crediticia": "Experiencia crediticia",
    "Billetera": "Actividad en billetera digital",
    "Empleo": "Tipo de empleo",
    "Dependientes": "Carga por dependientes",
    "Sin_historial": "Ausencia de historial",
}


def _value(source: dict[str, Any] | None, *keys: str, default: Any = None) -> Any:
    source = source or {}
    for key in keys:
        value = source.get(key)
        if value is not None and value != "":
            return value
    return default


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _pct(value: Any, already_pct: bool = False, decimals: int = 2) -> str:
    if value is None:
        return "No disponible"
    number = _num(value)
    if not already_pct:
        number *= 100
    return f"{number:.{decimals}f} %"


def _money(value: Any) -> str:
    if value is None:
        return "No disponible"
    return f"USD {_num(value):,.2f}"


def _yes_no(value: Any) -> str:
    return "Sí" if bool(value) else "No"


def _clean(text: Any) -> str:
    result = str(text or "")
    replacements = {
        "Ã¡": "á", "Ã©": "é", "Ã­": "í", "Ã³": "ó", "Ãº": "ú",
        "Ã±": "ñ", "Ã": "Á", "Ã‰": "É", "Ã“": "Ó", "Â«": "«",
        "Â»": "»", "El antigüedad": "La antigüedad", "El relación": "La relación",
        "El deuda": "La deuda", "El puntualidad": "La puntualidad",
        "El carga": "La carga", "El ausencia": "La ausencia",
        "El actividad": "La actividad", "El utilización": "La utilización",
    }
    for wrong, right in replacements.items():
        result = result.replace(wrong, right)
    return result.strip()


def _date_text(timestamp: str | None) -> str:
    if not timestamp:
        return datetime.now().strftime("%d/%m/%Y %H:%M")
    try:
        parsed = datetime.fromisoformat(str(timestamp).replace("Z", "+00:00"))
        return parsed.strftime("%d/%m/%Y %H:%M UTC")
    except ValueError:
        return _clean(timestamp)


def _palette(decision: str) -> tuple[colors.Color, colors.Color]:
    text = _clean(decision).lower()
    if "apro" in text:
        return GREEN, GREEN_BG
    if "revisi" in text:
        return AMBER, AMBER_BG
    return RED, RED_BG


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "cover_brand": ParagraphStyle("cover_brand", parent=base["Title"], fontName="Helvetica-Bold", fontSize=30, leading=34, textColor=WHITE),
        "cover_title": ParagraphStyle("cover_title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=NAVY),
        "cover_sub": ParagraphStyle("cover_sub", parent=base["BodyText"], fontSize=10.5, leading=15, textColor=MUTED),
        "section": ParagraphStyle("section", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=NAVY, spaceAfter=8),
        "subsection": ParagraphStyle("subsection", parent=base["Heading3"], fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=NAVY, spaceAfter=4),
        "body": ParagraphStyle("body", parent=base["BodyText"], fontName="Helvetica", fontSize=8.7, leading=12.4, textColor=NAVY),
        "body_center": ParagraphStyle("body_center", parent=base["BodyText"], fontName="Helvetica", fontSize=8.7, leading=12.4, textColor=NAVY, alignment=TA_CENTER),
        "small": ParagraphStyle("small", parent=base["BodyText"], fontName="Helvetica", fontSize=7.3, leading=10.2, textColor=MUTED),
        "small_center": ParagraphStyle("small_center", parent=base["BodyText"], fontName="Helvetica", fontSize=7.3, leading=10.2, textColor=MUTED, alignment=TA_CENTER),
        "label": ParagraphStyle("label", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=6.8, leading=8.5, textColor=MUTED),
        "value": ParagraphStyle("value", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=NAVY),
        "metric": ParagraphStyle("metric", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=17, leading=20, textColor=NAVY, alignment=TA_CENTER),
        "metric_label": ParagraphStyle("metric_label", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=6.7, leading=9, textColor=MUTED, alignment=TA_CENTER),
        "decision": ParagraphStyle("decision", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=17, leading=21, alignment=TA_CENTER),
        "bullet": ParagraphStyle("bullet", parent=base["BodyText"], fontName="Helvetica", fontSize=8.4, leading=12, leftIndent=9, firstLineIndent=-6, textColor=NAVY, spaceAfter=4),
        "table_h": ParagraphStyle("table_h", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=7.2, leading=9.5, textColor=WHITE),
        "table": ParagraphStyle("table", parent=base["Normal"], fontName="Helvetica", fontSize=7.5, leading=10.2, textColor=NAVY),
        "signature": ParagraphStyle("signature", parent=base["Normal"], fontName="Helvetica", fontSize=7.6, leading=10, textColor=MUTED, alignment=TA_CENTER),
    }


class ScoreGauge(Flowable):
    """Medidor semicircular estilo buró de crédito, con identidad APOLO."""

    def __init__(self, score: int, width: float = 166 * mm, height: float = 39 * mm):
        super().__init__()
        self.score = max(300, min(850, int(score)))
        self.width = width
        self.height = height

    def draw(self) -> None:
        c = self.canv
        cx = self.width / 2
        cy = 5 * mm
        radius = 30 * mm

        # Zonas 300-549, 550-649 y 650-850.
        segments = [
            (98.2, 81.8, RED),
            (65.5, 32.7, AMBER),
            (0.0, 65.5, GREEN),
        ]
        for start, extent, color in segments:
            c.setFillColor(color)
            c.wedge(cx - radius, cy - radius, cx + radius, cy + radius,
                    start, extent, fill=1, stroke=0)

        # Centro blanco para formar el arco.
        inner = 20.5 * mm
        c.setFillColor(WHITE)
        c.circle(cx, cy, inner, fill=1, stroke=0)

        ratio = (self.score - 300) / 550
        angle = pi - ratio * pi
        needle_length = 18.5 * mm
        marker_x = cx + cos(angle) * needle_length
        marker_y = cy + sin(angle) * needle_length
        c.setFillColor(NAVY)
        c.setStrokeColor(NAVY)
        c.setLineWidth(1.4)
        c.line(cx, cy, marker_x, marker_y)
        c.circle(cx, cy, 2.2 * mm, fill=1, stroke=0)

        band = "Excelente" if self.score >= 750 else (
            "Bueno" if self.score >= 650 else (
                "Moderado" if self.score >= 550 else "Riesgo alto"
            )
        )
        c.setFont("Helvetica-Bold", 17)
        c.drawCentredString(cx, cy + 10 * mm, str(self.score))
        c.setFont("Helvetica-Bold", 7.5)
        c.setFillColor(PURPLE)
        c.drawCentredString(cx, cy + 6 * mm, band.upper())
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.5)
        c.drawString(cx - radius - 1 * mm, cy - 3 * mm, "300")
        c.drawCentredString(cx, cy + radius + 2 * mm, "550")
        c.drawRightString(cx + radius + 1 * mm, cy - 3 * mm, "850")
        c.setFont("Helvetica", 6.2)
        c.drawCentredString(cx - 21 * mm, cy + 20 * mm, "RIESGO")
        c.drawCentredString(cx + 21 * mm, cy + 20 * mm, "SOLIDEZ")


def _header_footer(canvas, doc) -> None:
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 14 * mm, width, 14 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.drawString(17 * mm, height - 9 * mm, "APOLO · RISK INTELLIGENCE PLATFORM")
    canvas.setFont("Helvetica", 7)
    canvas.drawRightString(width - 17 * mm, height - 9 * mm, "DOSSIER ANALÍTICO DE RIESGO")
    canvas.setStrokeColor(BORDER)
    canvas.line(17 * mm, 13 * mm, width - 17 * mm, 13 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 6.5)
    canvas.drawString(17 * mm, 8.5 * mm, "Documento confidencial · apoyo a la decisión crediticia")
    canvas.drawRightString(width - 17 * mm, 8.5 * mm, f"Página {doc.page}")
    canvas.restoreState()


def _card(content: list[Any], width: float, background=WHITE, border=BORDER, padding=8):
    table = Table([[content]], colWidths=[width])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), background), ("BOX", (0, 0), (-1, -1), 0.7, border),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), padding), ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
    ]))
    return table


def _metric_card(label: str, value: str, styles, accent=PURPLE):
    table = Table([[Paragraph(label.upper(), styles["metric_label"])], [Paragraph(value, styles["metric"])]], colWidths=[40.5 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WHITE), ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
        ("LINEABOVE", (0, 0), (-1, 0), 2.3, accent), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def _section_title(number: str, title: str, styles):
    return Table([[Paragraph(number, styles["metric_label"]), Paragraph(title, styles["section"])]], colWidths=[12 * mm, 160 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), PURPLE), ("TEXTCOLOR", (0, 0), (0, 0), WHITE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (0, 0), 3),
        ("RIGHTPADDING", (0, 0), (0, 0), 3), ("BOTTOMPADDING", (1, 0), (1, 0), 0),
    ]))


def _profile_table(client: dict[str, Any], styles):
    rows = [
        ("Edad", f"{_value(client, 'Edad', default='N/D')} años", "Dependientes", str(_value(client, "Dependientes", default="N/D"))),
        ("Ocupación", _clean(_value(client, "Ocupacion", default="N/D")), "Nivel educativo", _clean(_value(client, "Nivel_educativo", default="N/D"))),
        ("Tipo de empleo", _clean(_value(client, "Tipo_empleo", default="N/D")), "Antigüedad laboral", f"{_num(_value(client, 'Antiguedad_laboral_anios')):.1f} años"),
        ("Tipo de vivienda", _clean(_value(client, "Tipo_vivienda", default="N/D")), "Área", _clean(_value(client, "Area", default="N/D"))),
        ("Créditos anteriores", str(_value(client, "Creditos_anteriores", default="N/D")), "Atrasos registrados", str(_value(client, "Atrasos_en_pagos", default="N/D"))),
        ("Pago de servicios", _clean(_value(client, "Pago_puntual_servicios", default="N/D")), "Billetera digital", _clean(_value(client, "Actividad_billetera_digital", default="N/D"))),
    ]
    data = [[Paragraph("VARIABLE", styles["table_h"]), Paragraph("VALOR", styles["table_h"]), Paragraph("VARIABLE", styles["table_h"]), Paragraph("VALOR", styles["table_h"])]]
    for a, b, c, d in rows:
        data.append([Paragraph(a, styles["table"]), Paragraph(str(b), styles["table"]), Paragraph(c, styles["table"]), Paragraph(str(d), styles["table"])])
    table = Table(data, colWidths=[35 * mm, 51 * mm, 35 * mm, 51 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("BACKGROUND", (0, 1), (-1, -1), WHITE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def _indicator_table(client: dict[str, Any], features: dict[str, Any], styles):
    income = _num(_value(client, "Ingresos_mensuales_USD"))
    expenses = _num(_value(client, "Gastos_mensuales_USD"))
    debt = _num(_value(client, "Deuda_actual_USD"))
    data_rows = [
        ("Ingresos mensuales", _money(income), "Base de capacidad económica"),
        ("Gastos mensuales", _money(expenses), f"{_pct(_value(features, 'Ratio_gastos_ingresos'), decimals=1)} del ingreso"),
        ("Ingreso disponible", _money(_value(features, "Ingreso_disponible_USD", default=income-expenses)), "Margen después de gastos declarados"),
        ("Deuda actual", _money(debt), f"{_pct(_value(features, 'Ratio_deuda_ingreso_anual'), decimals=1)} del ingreso anual"),
        ("Capacidad de ahorro", _pct(_value(features, "Capacidad_ahorro_pct"), decimals=1), "Indicador relativo de holgura financiera"),
        ("Utilización del crédito", _pct(_value(client, "Utilizacion_credito_pct"), already_pct=True, decimals=1), "Exposición de líneas disponibles"),
        ("Presión financiera", _pct(_value(features, "Indice_presion_financiera"), decimals=1), "Síntesis de gastos, deuda y utilización"),
        ("Disciplina de pago", _pct(_value(features, "Indice_disciplina_pago"), decimals=1), "Atrasos y puntualidad en servicios"),
        ("Estabilidad laboral", _pct(_value(features, "Indice_estabilidad"), decimals=1), "Antigüedad y formalidad del empleo"),
    ]
    data = [[Paragraph("INDICADOR", styles["table_h"]), Paragraph("RESULTADO", styles["table_h"]), Paragraph("LECTURA PARA EL ANALISTA", styles["table_h"])]]
    data += [[Paragraph(a, styles["table"]), Paragraph(f"<b>{b}</b>", styles["table"]), Paragraph(c, styles["table"])] for a, b, c in data_rows]
    table = Table(data, colWidths=[43 * mm, 38 * mm, 91 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PURPLE), ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def _risk_comparison(expert: dict[str, Any], predictive: dict[str, Any] | None, decision: dict[str, Any], styles):
    values = [
        ("Modelo Experto", _num(_value(expert, "risk_probability", default=_num(_value(expert, "risk_0_100"))/100)), PURPLE),
        ("Modelo Predictivo", _num(_value(predictive, "probability", default=_num(_value(predictive, "probability_pct"))/100)) if predictive else None, BLUE),
        ("Motor Híbrido", _value(decision, "hybrid_probability"), GREEN),
    ]
    rows = [[Paragraph("COMPONENTE", styles["table_h"]), Paragraph("PROBABILIDAD", styles["table_h"]), Paragraph("POSICIÓN EN UMBRALES", styles["table_h"])]]
    for label, value, color in values:
        if value is None:
            bar = Paragraph("No disponible", styles["small"])
            text = "No disponible"
        else:
            p = max(0.0, min(1.0, _num(value)))
            bar = Table([["", ""]], colWidths=[70 * mm * p, 70 * mm * (1-p)], rowHeights=[4 * mm], style=TableStyle([
                ("BACKGROUND", (0, 0), (0, 0), color), ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#E7EAF0")),
                ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            text = _pct(p)
        rows.append([Paragraph(label, styles["table"]), Paragraph(f"<b>{text}</b>", styles["table"]), bar])
    table = Table(rows, colWidths=[46 * mm, 35 * mm, 91 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def _factor_table(expert: dict[str, Any], styles):
    contributions = _value(expert, "contributions", default={}) or {}
    factors = _value(expert, "factors", default={}) or {}
    ordered = sorted(contributions.items(), key=lambda item: _num(item[1]), reverse=True)
    rows = [[Paragraph("FACTOR", styles["table_h"]), Paragraph("CLASIFICACIÓN", styles["table_h"]), Paragraph("CONTRIBUCIÓN EXPERTA", styles["table_h"]), Paragraph("LECTURA", styles["table_h"])]]
    for name, contribution in ordered:
        normalized = _num(factors.get(name))
        if normalized < 0.20:
            signal = "Favorable"
            reading = "Incidencia mínima; señal favorable"
        elif normalized < 0.40:
            signal = "Impacto moderado"
            reading = "Incidencia contenida en la evaluación"
        elif normalized < 0.65:
            signal = "Atención"
            reading = "Conviene verificar o monitorear"
        else:
            signal = "Riesgo principal"
            reading = "Presiona materialmente la evaluación"
        rows.append([
            Paragraph(FACTOR_LABELS.get(name, str(name)), styles["table"]),
            Paragraph(signal, styles["table"]), Paragraph(f"<b>{_num(contribution)*100:.1f} puntos</b>", styles["table"]),
            Paragraph(reading, styles["table"]),
        ])
    table = Table(rows, colWidths=[54 * mm, 29 * mm, 36 * mm, 53 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]))
    return table


def _factor_groups(expert: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Separa señales de riesgo/atención y favorables sin contradicciones."""
    factors = _value(expert, "factors", default={}) or {}
    contributions = _value(expert, "contributions", default={}) or {}
    ordered = sorted(contributions, key=lambda name: _num(contributions[name]), reverse=True)
    concerns: list[str] = []
    favorable: list[str] = []

    for name in ordered:
        normalized = _num(factors.get(name))
        points = _num(contributions.get(name)) * 100
        label = FACTOR_LABELS.get(name, str(name))
        if normalized >= 0.65:
            concerns.append(f"{label}: riesgo principal; contribución experta de {points:.1f} puntos.")
        elif normalized >= 0.40:
            concerns.append(f"{label}: factor de atención; contribución experta de {points:.1f} puntos.")
        elif normalized < 0.20:
            favorable.append(f"{label}: señal favorable o de incidencia mínima en la evaluación.")

    return concerns[:4], favorable[:4]


def _bullets(items: Iterable[Any], styles, empty="No se registraron elementos.") -> list[Any]:
    cleaned = [_clean(item) for item in items if _clean(item)]
    return [Paragraph(f"• {item}", styles["bullet"]) for item in cleaned] or [Paragraph(empty, styles["small"])]


def create_pdf_report(
    client_reference: str,
    expert: dict[str, Any],
    predictive: dict[str, Any] | None,
    decision: dict[str, Any],
    explanations: dict[str, Any],
    *,
    evaluation_id: str | None = None,
    timestamp_utc: str | None = None,
    client: dict[str, Any] | None = None,
    features: dict[str, Any] | None = None,
    validation: dict[str, Any] | None = None,
    predictive_status: str | None = None,
    warnings: Iterable[str] = (),
) -> bytes:
    """Genera el dossier analítico de riesgo crediticio de APOLO."""
    client = client or {}
    features = features or dict(client)
    validation = validation or {}
    warning_list = list(warnings or validation.get("warnings", []) or [])
    styles = _styles()
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=21 * mm, bottomMargin=19 * mm,
        title=f"Dossier APOLO - {client_reference}", author="APOLO Risk Intelligence Platform",
        subject="Evaluación analítica de riesgo crediticio",
    )
    decision_text = _clean(_value(decision, "decision", default="Sin decisión"))
    accent, decision_bg = _palette(decision_text)
    score = int(_num(_value(expert, "score_300_850", default=300), 300))
    expert_risk = _value(expert, "risk_0_100")
    if expert_risk is None:
        expert_risk = _num(_value(expert, "risk_probability")) * 100
    predictive_pct = _value(predictive, "probability_pct")
    if predictive_pct is None and predictive:
        predictive_pct = _num(_value(predictive, "probability")) * 100
    hybrid_pct = _value(decision, "hybrid_probability_pct")
    concern_factors, favorable_factors = _factor_groups(expert)
    story: list[Any] = []

    # 1. PORTADA Y RESUMEN EJECUTIVO
    brand = Table([
        [Paragraph("APOLO", styles["cover_brand"])],
        [Paragraph("RISK INTELLIGENCE PLATFORM", ParagraphStyle("brand_sub", parent=styles["body"], fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.HexColor("#DCD7F2"), tracking=1.5))],
    ], colWidths=[174 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14), ("TOPPADDING", (0, 0), (-1, 0), 14),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 13),
    ]))
    story += [brand, Spacer(1, 8 * mm), Paragraph("Dossier analítico de riesgo crediticio", styles["cover_title"]),
              Paragraph("Informe ejecutivo, explicable y auditable para la revisión del analista.", styles["cover_sub"]), Spacer(1, 7 * mm)]
    identity = [
        [Paragraph("REFERENCIA", styles["label"]), Paragraph("ID DE EVALUACIÓN", styles["label"]), Paragraph("FECHA UTC", styles["label"])],
        [Paragraph(f"<b>{_clean(client_reference)}</b>", styles["body"]), Paragraph(f"<b>{_clean(evaluation_id or 'No disponible')}</b>", styles["body"]), Paragraph(_date_text(timestamp_utc), styles["body"])],
    ]
    identity_table = Table(identity, colWidths=[58 * mm, 58 * mm, 58 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [identity_table, Spacer(1, 8 * mm), _section_title("01", "Resumen ejecutivo", styles), Spacer(1, 3 * mm)]
    metrics = Table([[ 
        _metric_card("Score APOLO", f"{score}/850", styles, PURPLE),
        _metric_card("Riesgo experto", _pct(expert_risk, already_pct=True), styles, PURPLE_2),
        _metric_card("Riesgo predictivo", _pct(predictive_pct, already_pct=True), styles, BLUE),
        _metric_card("Riesgo híbrido", _pct(hybrid_pct, already_pct=True), styles, accent),
    ]], colWidths=[43.5 * mm] * 4, style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 1.5), ("RIGHTPADDING", (0, 0), (-1, -1), 1.5)]))
    story += [metrics, Spacer(1, 5 * mm), ScoreGauge(score), Spacer(1, 3 * mm)]
    decision_box = Table([
        [Paragraph("RECOMENDACIÓN DEL MOTOR HÍBRIDO", styles["metric_label"])],
        [Paragraph(decision_text.upper(), ParagraphStyle("decision_color", parent=styles["decision"], textColor=accent))],
        [Paragraph(_clean(_value(explanations, "summary", default="Resultado consolidado disponible para revisión.")), styles["body_center"])],
    ], colWidths=[174 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), decision_bg), ("BOX", (0, 0), (-1, -1), 1, accent),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story += [decision_box, Spacer(1, 5 * mm)]
    status_rows = [[
        Paragraph(f"<b>Confianza:</b> {_clean(_value(decision, 'confidence', default='No determinada'))}", styles["body"]),
        Paragraph(f"<b>Revisión humana:</b> {_yes_no(_value(decision, 'requires_human_review', default=False))}", styles["body"]),
        Paragraph(f"<b>Modelo predictivo:</b> {_clean(predictive_status or ('Disponible' if predictive else 'No disponible'))}", styles["body"]),
    ]]
    story.append(Table(status_rows, colWidths=[58 * mm] * 3, style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WHITE), ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER), ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ])))

    # 2. PERFIL FINANCIERO
    story += [PageBreak(), _section_title("02", "Perfil del solicitante e indicadores financieros", styles), Spacer(1, 4 * mm),
              Paragraph("La evaluación integra información económica, laboral, crediticia y de inclusión financiera. Los indicadores derivados transforman los datos declarados en señales operativas para el análisis.", styles["body"]), Spacer(1, 5 * mm),
              Paragraph("Datos del perfil", styles["subsection"]), _profile_table(client, styles), Spacer(1, 6 * mm),
              Paragraph("Lectura financiera consolidada", styles["subsection"]), _indicator_table(client, features, styles), Spacer(1, 6 * mm)]
    warnings_content = [Paragraph("Alertas de validación y calidad de datos", styles["subsection"])] + _bullets(warning_list, styles, "No se detectaron alertas de validación.")
    story.append(_card(warnings_content, 172 * mm, AMBER_BG if warning_list else GREEN_BG, AMBER if warning_list else GREEN))

    # 3. MODELOS Y EXPLICABILIDAD
    story += [PageBreak(), _section_title("03", "Resultado de modelos y fundamentos de la decisión", styles), Spacer(1, 4 * mm),
              Paragraph("APOLO conserva visibles las salidas del Modelo Experto y del Modelo Predictivo. El Motor Híbrido las integra sin ocultar posibles discrepancias, manteniendo trazabilidad para el analista.", styles["body"]), Spacer(1, 5 * mm),
              Paragraph("Comparación de probabilidades", styles["subsection"]), _risk_comparison(expert, predictive, decision, styles), Spacer(1, 5 * mm)]
    disagreement = _value(decision, "disagreement")
    rule_content = [
        Paragraph("Regla de decisión aplicada", styles["subsection"]),
        Paragraph(f"<b>{_clean(_value(decision, 'decision_rule', default='No especificada'))}</b>", styles["body"]),
        Paragraph(f"Discrepancia entre modelos: <b>{_pct(disagreement) if disagreement is not None else 'No disponible'}</b>. Confianza asignada: <b>{_clean(_value(decision, 'confidence', default='No determinada'))}</b>.", styles["body"]),
    ] + _bullets(_value(decision, "reasons", default=[]), styles)
    story += [_card(rule_content, 172 * mm, decision_bg, accent), Spacer(1, 6 * mm), Paragraph("Ranking explicable de factores", styles["subsection"]), _factor_table(expert, styles), Spacer(1, 4 * mm),
              Paragraph("El aporte expresa puntos aproximados dentro del riesgo experto. Describe asociaciones y reglas del sistema; no demuestra causalidad.", styles["small"])]

    # 4. DICTAMEN Y PLAN
    story += [PageBreak(), _section_title("04", "Dictamen analítico y plan de acción", styles), Spacer(1, 4 * mm)]
    analyst = [Paragraph("Lectura para el analista", styles["subsection"]), Paragraph(_clean(_value(explanations, "analyst_summary", default="No disponible")), styles["body"])]
    client_msg = [Paragraph("Comunicación sugerida para el cliente", styles["subsection"]), Paragraph(_clean(_value(explanations, "client_message", default="No disponible")), styles["body"])]
    story += [Table([[_card(analyst, 80 * mm, BLUE_BG, BLUE), _card(client_msg, 80 * mm, LAVENDER, PURPLE)]], colWidths=[86 * mm, 86 * mm], style=TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ])), Spacer(1, 6 * mm)]
    factors_table = Table([[
        _card([Paragraph("Factores de riesgo y atención", styles["subsection"])] + _bullets(concern_factors, styles, "No se identificaron factores principales de riesgo o atención."), 80 * mm, RED_BG if concern_factors else LIGHT, RED if concern_factors else BORDER),
        _card([Paragraph("Factores favorables", styles["subsection"])] + _bullets(favorable_factors, styles, "No se identificaron señales favorables de incidencia mínima."), 80 * mm, GREEN_BG, GREEN),
    ]], colWidths=[86 * mm, 86 * mm], style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 6)]))
    story += [factors_table, Spacer(1, 6 * mm), Paragraph("Plan de acción recomendado", styles["subsection"])]
    next_steps = list(_value(explanations, "next_steps", default=[]))
    action_rows = [[Paragraph("PASO", styles["table_h"]), Paragraph("ACCIÓN", styles["table_h"]), Paragraph("EVIDENCIA O CONTROL", styles["table_h"])]]
    controls = ["Documentación verificada y registrada", "Resultado del seguimiento documentado", "Justificación del analista y fecha de resolución"]
    for index, step in enumerate(next_steps or ["Revisar el expediente y documentar la resolución."], 1):
        action_rows.append([Paragraph(str(index), styles["table"]), Paragraph(_clean(step), styles["table"]), Paragraph(controls[min(index-1, len(controls)-1)], styles["table"])])
    action_table = Table(action_rows, colWidths=[14 * mm, 93 * mm, 65 * mm], repeatRows=1)
    action_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (0, 1), (0, -1), "CENTER"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [action_table, Spacer(1, 7 * mm), _card([
        Paragraph("Dictamen profesional", styles["subsection"]),
        Paragraph("La recomendación automatizada debe contrastarse con la documentación del expediente, las políticas internas y el contexto del solicitante. Cuando exista revisión humana, la resolución final y sus fundamentos deben quedar registrados.", styles["body"]),
    ], 172 * mm, LIGHT, BORDER)]

    # 5. METODOLOGÍA, GOBIERNO Y FIRMA
    story += [PageBreak(), _section_title("05", "Base metodológica, gobierno y trazabilidad", styles), Spacer(1, 4 * mm),
              Paragraph("La arquitectura analítica de APOLO se desarrolló en tres notebooks complementarios. Esta síntesis permite que el analista comprenda el origen del resultado sin trasladar al informe toda la complejidad técnica.", styles["body"]), Spacer(1, 5 * mm)]
    notebook_rows = [
        [Paragraph("COMPONENTE", styles["table_h"]), Paragraph("APORTE METODOLÓGICO", styles["table_h"]), Paragraph("UTILIDAD PARA EL ANALISTA", styles["table_h"])],
        [Paragraph("Notebook 1 · Datos", styles["table"]), Paragraph("Construcción, auditoría y recalibración de una base simulada de 1.000 clientes, con controles de calidad y coherencia.", styles["table"]), Paragraph("Define el universo de variables y evidencia que los datos del prototipo son simulados.", styles["table"])],
        [Paragraph("Notebook 2 · Modelos", styles["table"]), Paragraph("Desarrollo del Modelo Experto y entrenamiento supervisado de una regresión logística para estimar incumplimiento.", styles["table"]), Paragraph("Combina reglas transparentes con patrones aprendidos de los datos.", styles["table"])],
        [Paragraph("Notebook 3 · Validación", styles["table"]), Paragraph("Evaluación mediante métricas, matriz de confusión, umbrales, explicabilidad, pruebas y criterios de monitoreo.", styles["table"]), Paragraph("Permite interpretar el alcance, las limitaciones y las condiciones de revisión humana.", styles["table"])],
    ]
    notebook_table = Table(notebook_rows, colWidths=[35 * mm, 78 * mm, 59 * mm], repeatRows=1)
    notebook_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PURPLE), ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [notebook_table, Spacer(1, 6 * mm), Paragraph("Cómo se integra el Motor Híbrido", styles["subsection"])]
    component_rows = [
        [Paragraph("MODELO", styles["table_h"]), Paragraph("PESO", styles["table_h"]), Paragraph("INTERPRETACIÓN OPERATIVA", styles["table_h"])],
        [Paragraph("Modelo Experto", styles["table"]), Paragraph("30 %", styles["table"]), Paragraph("Score de 300 a 850 y riesgo derivado de reglas ponderadas, visibles y auditables.", styles["table"])],
        [Paragraph("Modelo Predictivo", styles["table"]), Paragraph("70 %", styles["table"]), Paragraph("Probabilidad de incumplimiento estimada por aprendizaje supervisado mediante regresión logística.", styles["table"])],
        [Paragraph("Motor Híbrido", styles["table"]), Paragraph("Resultado", styles["table"]), Paragraph("Integra ambas salidas, controla discrepancias y activa revisión humana cuando la confianza es insuficiente.", styles["table"])],
    ]
    component_table = Table(component_rows, colWidths=[40 * mm, 24 * mm, 108 * mm], repeatRows=1)
    component_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 5.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
    ]))
    story += [component_table, Spacer(1, 6 * mm)]
    governance = [
        Paragraph("Gobierno y limitaciones", styles["subsection"]),
        Paragraph("• Prototipo académico construido con datos simulados; no representa una cartera real.", styles["bullet"]),
        Paragraph("• Los umbrales orientan la operación y deben validarse antes de cualquier uso productivo.", styles["bullet"]),
        Paragraph("• " + _clean(_value(explanations, "disclaimer", default="La explicabilidad informa asociaciones y contribuciones; no acredita causalidad. APOLO es una herramienta de apoyo y no sustituye la revisión responsable.")), styles["bullet"]),
        Paragraph("• La decisión final debe cumplir las políticas internas, la normativa aplicable y los principios de trato justo.", styles["bullet"]),
        Paragraph("• Se recomienda monitorear desempeño, estabilidad, sesgo, calidad de datos y desviaciones del modelo.", styles["bullet"]),
    ]
    story += [_card(governance, 172 * mm, LAVENDER, PURPLE), Spacer(1, 6 * mm)]
    trace_rows = [
        [Paragraph("Referencia", styles["label"]), Paragraph(_clean(client_reference), styles["body"]), Paragraph("Evaluación", styles["label"]), Paragraph(_clean(evaluation_id or "No disponible"), styles["body"])],
        [Paragraph("Fecha", styles["label"]), Paragraph(_date_text(timestamp_utc), styles["body"]), Paragraph("Regla", styles["label"]), Paragraph(_clean(_value(decision, "decision_rule", default="No especificada")), styles["body"])],
        [Paragraph("Confianza", styles["label"]), Paragraph(_clean(_value(decision, "confidence", default="No determinada")), styles["body"]), Paragraph("Revisión humana", styles["label"]), Paragraph(_yes_no(_value(decision, "requires_human_review", default=False)), styles["body"])],
    ]
    trace_table = Table(trace_rows, colWidths=[25 * mm, 61 * mm, 29 * mm, 57 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story += [Paragraph("Trazabilidad de la evaluación", styles["subsection"]), trace_table, Spacer(1, 10 * mm)]
    signature_table = Table([[
        Paragraph("_________________________________<br/><b>Analista responsable</b><br/>Nombre, firma y fecha", styles["signature"]),
        Paragraph("_________________________________<br/><b>Revisión / aprobación</b><br/>Nombre, firma y fecha", styles["signature"]),
    ]], colWidths=[86 * mm, 86 * mm], style=TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("TOPPADDING", (0, 0), (-1, -1), 8)]))
    story.append(signature_table)

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return buffer.getvalue()
