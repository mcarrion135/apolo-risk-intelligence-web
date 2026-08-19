from __future__ import annotations

from pathlib import Path

from reportlab.lib.units import mm
from reportlab.platypus import Image, PageBreak, Table, TableStyle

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


def _chart_block(
    image_path: str,
    interpretation: str,
    theme: ApoloTheme,
) -> list:
    image = Image(image_path, width=158 * mm, height=89 * mm)
    return [
        image,
        spacer(3),
        callout_box(
            "Cómo leer este gráfico",
            interpretation,
            theme,
            kind="info",
        ),
        spacer(7),
    ]


def build_dashboard_demo_report(
    package: DashboardPackage,
    output_path: str | Path,
) -> Path:
    theme = ApoloTheme()
    metrics = package.metrics
    interpretations = package.interpretations

    story = []
    story.extend(
        cover_page(
            title="Dashboard & Charts Engine",
            subtitle=(
                "Demostración comprensible de métricas, gráficos "
                "e interpretaciones automáticas para la cartera."
            ),
            metadata=[
                ("Período", metrics["period_label"]),
                ("Evaluaciones", str(metrics["total_evaluations"])),
                ("Versión", metrics["model_version"]),
                ("Módulo", "9.3.1"),
            ],
            theme=theme,
        )
    )

    story.append(section_title(
        "Resumen de la cartera",
        theme,
        kicker="Lectura rápida",
    ))

    cards = [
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
    story.append(kpi_grid(cards))
    story.append(spacer(7))
    story.append(callout_box(
        "Lectura general",
        interpretations["portfolio_health"],
        theme,
        kind="success",
    ))
    story.append(spacer(5))
    story.append(callout_box(
        "Decisiones",
        interpretations["decision_reading"],
        theme,
        kind="info",
    ))

    story.append(PageBreak())
    story.append(section_title(
        "Decisiones",
        theme,
        kicker="Pregunta: ¿qué ocurrió?",
    ))
    story.extend(_chart_block(
        package.chart_paths["decisions"],
        interpretations["decision_reading"],
        theme,
    ))

    story.append(PageBreak())
    story.append(section_title(
        "Score APOLO",
        theme,
        kicker="Pregunta: ¿cómo se distribuyó la calidad?",
    ))
    story.extend(_chart_block(
        package.chart_paths["scores"],
        interpretations["score_reading"],
        theme,
    ))

    story.append(PageBreak())
    story.append(section_title(
        "Riesgo híbrido",
        theme,
        kicker="Pregunta: ¿dónde se concentra el riesgo?",
    ))
    story.extend(_chart_block(
        package.chart_paths["risk"],
        interpretations["risk_reading"],
        theme,
    ))
    story.append(callout_box(
        "Revisión humana",
        interpretations["review_reading"],
        theme,
        kind="warning",
    ))

    if "top_factors" in package.chart_paths:
        story.append(PageBreak())
        story.append(section_title(
            "Factores principales",
            theme,
            kicker="Pregunta: ¿qué influyó más?",
        ))
        story.extend(_chart_block(
            package.chart_paths["top_factors"],
            interpretations["factor_reading"],
            theme,
        ))

        rows = [
            [
                factor["variable"],
                f'{float(factor["impacto"]):.2f}',
                factor.get("interpretacion", ""),
            ]
            for factor in package.top_factors[:5]
        ]
        story.append(styled_table(
            ["Variable", "Impacto", "Interpretación"],
            rows,
            theme,
            col_widths=[51 * mm, 28 * mm, 87 * mm],
        ))

    document = ApoloDocument(
        output_path=output_path,
        report_title="Dashboard & Charts Engine 9.3.1",
        report_id="DEMO-9.3.1",
        model_version=metrics["model_version"],
        theme=theme,
    )
    return document.build(story)
