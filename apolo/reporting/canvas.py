from __future__ import annotations

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm

from .theme import ApoloTheme


def draw_header_footer(
    canvas: Canvas,
    doc,
    theme: ApoloTheme,
    report_title: str,
    report_id: str,
    model_version: str,
) -> None:
    canvas.saveState()

    page_width, page_height = doc.pagesize

    # Header line and brand
    canvas.setFillColor(theme.navy)
    canvas.rect(
        0,
        page_height - 10 * mm,
        page_width,
        10 * mm,
        stroke=0,
        fill=1,
    )

    canvas.setFont(theme.font_bold, 8.5)
    canvas.setFillColor(theme.white)
    canvas.drawString(
        theme.margin_left,
        page_height - 6.3 * mm,
        "APOLO RISK ENGINE",
    )

    canvas.setFont(theme.font_regular, 7.3)
    canvas.drawRightString(
        page_width - theme.margin_right,
        page_height - 6.3 * mm,
        report_title,
    )

    # Footer
    canvas.setStrokeColor(theme.light_slate)
    canvas.setLineWidth(0.5)
    canvas.line(
        theme.margin_left,
        14 * mm,
        page_width - theme.margin_right,
        14 * mm,
    )

    canvas.setFont(theme.font_regular, 6.8)
    canvas.setFillColor(theme.muted)
    canvas.drawString(
        theme.margin_left,
        9.7 * mm,
        f"ID: {report_id}  |  Versión: {model_version}",
    )
    canvas.drawRightString(
        page_width - theme.margin_right,
        9.7 * mm,
        f"Página {doc.page}",
    )

    canvas.restoreState()
