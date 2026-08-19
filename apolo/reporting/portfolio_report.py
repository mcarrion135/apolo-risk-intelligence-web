from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from apolo.dashboard.executive_content import (
    build_executive_summary,
    build_technical_sheet,
)
from apolo.dashboard.recommendations import (
    generate_executive_recommendations,
)
from apolo.dashboard.service import DashboardPackage

from .components import (
    callout_box,
    cover_page,
    kpi_card,
    kpi_grid,
    section_title,
    spacer,
    styled_table,
)
from .document import ApoloDocument
from .theme import ApoloTheme


def _chart_panel(
    image_path: str,
    title: str,
    interpretation: str,
    theme: ApoloTheme,
    width: float = 78 * mm,
    height: float = 46 * mm,
) -> Table:
    styles = theme.styles()
    panel = Table(
        [[
            Paragraph(title, styles["section"])
        ], [
            Image(image_path, width=width, height=height)
        ], [
            Paragraph(interpretation, styles["small"])
        ]],
        colWidths=[82 * mm],
    )
    panel.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), theme.white),
        ("BOX", (0, 0), (-1, -1), 0.7, theme.light_slate),
        ("LINEABOVE", (0, 0), (-1, 0), 3, theme.blue),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return panel


def _impact_label(value: float) -> str:
    if value >= 0.70:
        return "Alto"
    if value >= 0.45:
        return "Medio"
    return "Moderado"


def build_executive_portfolio_report(
    package: DashboardPackage,
    output_path: str | Path,
    *,
    report_id: str = "PORTFOLIO-REPORT",
    generated_at: str | None = None,
) -> Path:
    """
    Genera un Executive Portfolio Report de cinco páginas exactas.
    """
    theme = ApoloTheme()
    metrics = package.metrics
    interpretations = package.interpretations
    factors = package.top_factors[:5]

    generated_at = generated_at or datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%d %H:%M UTC")

    executive_summary = build_executive_summary(
        metrics,
        interpretations,
    )
    recommendations = generate_executive_recommendations(
        metrics,
        factors,
    )

    story = []

    # PAGE 1 - Executive dashboard.
    story.extend(
        cover_page(
            title="Executive Portfolio Report",
            subtitle=(
                "Resumen gerencial de la cartera evaluada por "
                "APOLO Risk Engine."
            ),
            metadata=[
                ("Período", metrics["period_label"]),
                ("Evaluaciones", str(metrics["total_evaluations"])),
                ("Versión", metrics["model_version"]),
                ("Reporte", report_id),
                ("Generado", generated_at),
            ],
            theme=theme,
        )
    )

    # cover_page adds a PageBreak. Remove it to use the cover as page 1
    # and place dashboard content on the same page is not possible with its
    # current fixed panel. Thus the report has cover + 4 content pages = 5.
    # PAGE 2 - Dashboard and executive summary.
    story.append(section_title(
        "¿Cuál es el estado general de la cartera?",
        theme,
        kicker="Executive dashboard",
    ))

    first_row = [
        kpi_card(
            "Evaluaciones",
            str(metrics["total_evaluations"]),
            "Casos procesados",
            theme,
        ),
        kpi_card(
            "Score promedio",
            f'{metrics["average_score"]:.0f}/850',
            "Calidad media",
            theme,
        ),
        kpi_card(
            "Riesgo promedio",
            f'{metrics["average_hybrid_risk_pct"]:.1f}%',
            "Riesgo híbrido",
            theme,
        ),
    ]
    story.append(kpi_grid(first_row))
    story.append(spacer(5))

    second_row = [
        kpi_card(
            "Aprobados",
            f'{metrics["approval_pct"]:.1f}%',
            f'{metrics["approval_count"]} casos',
            theme,
            accent=theme.green,
        ),
        kpi_card(
            "Revisión",
            f'{metrics["review_pct"]:.1f}%',
            f'{metrics["review_count"]} casos',
            theme,
            accent=theme.amber,
        ),
        kpi_card(
            "Rechazados",
            f'{metrics["rejection_pct"]:.1f}%',
            f'{metrics["rejection_count"]} casos',
            theme,
            accent=theme.red,
        ),
    ]
    story.append(kpi_grid(second_row))
    story.append(spacer(7))

    story.append(callout_box(
        "Resumen ejecutivo",
        executive_summary,
        theme,
        kind=(
            "success"
            if metrics["average_hybrid_risk_pct"] < 25
            else "warning"
        ),
    ))
    story.append(spacer(6))
    story.append(callout_box(
        "Lectura de revisión humana",
        interpretations["review_reading"],
        theme,
        kind="info",
    ))

    story.append(PageBreak())

    # PAGE 3 - Three charts.
    story.append(section_title(
        "¿Cómo se distribuyen las evaluaciones?",
        theme,
        kicker="Comportamiento de la cartera",
    ))

    top_charts = Table(
        [[
            _chart_panel(
                package.chart_paths["decisions"],
                "Decisiones",
                interpretations["decision_reading"],
                theme,
            ),
            _chart_panel(
                package.chart_paths["scores"],
                "Score APOLO",
                interpretations["score_reading"],
                theme,
            ),
        ]],
        colWidths=[84 * mm, 84 * mm],
    )
    top_charts.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(top_charts)
    story.append(spacer(6))

    risk_panel = _chart_panel(
        package.chart_paths["risk"],
        "Riesgo híbrido",
        interpretations["risk_reading"],
        theme,
        width=150 * mm,
        height=65 * mm,
    )
    story.append(risk_panel)

    story.append(PageBreak())

    # PAGE 4 - Five factors + recommendations.
    story.append(section_title(
        "¿Qué explica los resultados y qué debe hacerse?",
        theme,
        kicker="Factores y acciones",
    ))

    if factors:
        factor_rows = [
            [
                item.get("variable", "No disponible"),
                _impact_label(float(item.get("impacto", 0))),
                item.get("interpretacion", ""),
            ]
            for item in factors
        ]
        story.append(styled_table(
            ["Variable", "Impacto", "Interpretación"],
            factor_rows,
            theme,
            col_widths=[50 * mm, 27 * mm, 89 * mm],
        ))
        story.append(spacer(5))
        story.append(callout_box(
            "Lectura de factores",
            interpretations["factor_reading"],
            theme,
            kind="info",
        ))
    else:
        story.append(callout_box(
            "Factores no disponibles",
            (
                "No se proporcionó un ranking agregado de variables. "
                "El resto del reporte se mantiene válido."
            ),
            theme,
            kind="warning",
        ))

    story.append(spacer(7))
    story.append(section_title(
        "Recomendaciones ejecutivas",
        theme,
        kicker="Acciones",
    ))

    rec_rows = [
        [str(index), recommendation]
        for index, recommendation in enumerate(
            recommendations,
            start=1,
        )
    ]
    story.append(styled_table(
        ["#", "Recomendación"],
        rec_rows,
        theme,
        col_widths=[14 * mm, 152 * mm],
    ))

    story.append(PageBreak())

    # PAGE 5 - Technical sheet.
    story.append(section_title(
        "¿Cómo fue generado este reporte?",
        theme,
        kicker="Ficha técnica",
    ))

    story.append(styled_table(
        ["Elemento", "Descripción"],
        build_technical_sheet(metrics, generated_at),
        theme,
        col_widths=[53 * mm, 113 * mm],
    ))
    story.append(spacer(8))

    story.append(callout_box(
        "Gobernanza e IA responsable",
        (
            "El reporte resume resultados agregados y no reemplaza la "
            "revisión humana, la validación de datos ni el monitoreo del "
            "desempeño del modelo. Los indicadores deben interpretarse "
            "dentro del contexto y las políticas de la entidad."
        ),
        theme,
        kind="info",
    ))
    story.append(spacer(5))

    story.append(callout_box(
        "Alcance",
        (
            "Documento generado automáticamente por APOLO Risk Engine. "
            "No contiene información personal directa y utiliza métricas "
            "agregadas de la cartera."
        ),
        theme,
        kind="success",
    ))

    document = ApoloDocument(
        output_path=output_path,
        report_title="Executive Portfolio Report",
        report_id=report_id,
        model_version=metrics["model_version"],
        theme=theme,
    )
    return document.build(story)
