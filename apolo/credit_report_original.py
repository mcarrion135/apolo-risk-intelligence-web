from __future__ import annotations

from io import BytesIO
from typing import Any

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def create_pdf_report(
    client_reference: str,
    expert: dict[str, Any],
    predictive: dict[str, Any] | None,
    decision: dict[str, Any],
    explanations: dict[str, list[str]],
) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 60
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "APOLO Risk Engine")
    y -= 25
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, y, f"Referencia: {client_reference}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Resultado")
    y -= 20
    pdf.setFont("Helvetica", 11)
    pdf.drawString(60, y, f"Score APOLO: {expert['score_300_850']}/850")
    y -= 18
    pdf.drawString(60, y, f"Riesgo experto: {expert['risk_0_100']:.2f}%")
    y -= 18

    if predictive:
        pdf.drawString(
            60, y,
            f"Probabilidad predictiva: {predictive['probability_pct']:.2f}%"
        )
        y -= 18

    if decision["hybrid_probability_pct"] is not None:
        pdf.drawString(
            60, y,
            f"Riesgo híbrido: {decision['hybrid_probability_pct']:.2f}%"
        )
        y -= 18

    pdf.drawString(60, y, f"Decisión: {decision['decision']}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Factores de riesgo principales")
    y -= 20
    pdf.setFont("Helvetica", 10)
    for item in explanations.get("risk_factors", []):
        pdf.drawString(60, y, f"- {item[:95]}")
        y -= 16

    y -= 10
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Factores favorables")
    y -= 20
    pdf.setFont("Helvetica", 10)
    for item in explanations.get("protective_factors", []):
        pdf.drawString(60, y, f"- {item[:95]}")
        y -= 16

    y -= 15
    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawString(
        50, y,
        "Resultado de apoyo a la decisión. Los casos dudosos requieren revisión humana."
    )

    pdf.save()
    return buffer.getvalue()
