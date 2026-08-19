from __future__ import annotations

from pathlib import Path

from .components import (
    callout_box,
    cover_page,
    kpi_card,
    kpi_grid,
    paragraph_block,
    risk_bar,
    section_title,
    spacer,
    status_chip,
    styled_table,
)
from .document import ApoloDocument
from .theme import ApoloTheme


def create_demo_report(output_path: str | Path) -> Path:
    theme = ApoloTheme()
    story = []

    story.extend(
        cover_page(
            title="Corporate Reporting System",
            subtitle=(
                "Demostración del motor de maquetación profesional "
                "para evaluaciones crediticias."
            ),
            metadata=[
                ("Documento", "Prueba de diseño 9.1"),
                ("ID", "DEMO-9.1-001"),
                ("Versión", "APOLO-1.0"),
                ("Clasificación", "Uso académico"),
            ],
            theme=theme,
        )
    )

    story.append(section_title(
        "Resumen visual",
        theme,
        kicker="Sistema de componentes",
    ))

    cards = [
        kpi_card(
            "Score APOLO",
            "742 / 850",
            "Perfil bueno",
            theme,
            accent=theme.blue,
        ),
        kpi_card(
            "Probabilidad",
            "18.0 %",
            "Riesgo predictivo bajo",
            theme,
            accent=theme.green,
        ),
        kpi_card(
            "Decisión",
            "APROBAR",
            "Confianza alta",
            theme,
            accent=theme.green,
        ),
    ]
    story.append(kpi_grid(cards))
    story.append(spacer(6))

    story.append(callout_box(
        "Lectura ejecutiva",
        (
            "Los indicadores muestran un perfil consistente. "
            "El Score APOLO y el Modelo Predictivo presentan señales "
            "compatibles con una aprobación recomendada."
        ),
        theme,
        kind="success",
    ))
    story.append(spacer(7))

    story.append(section_title(
        "Indicadores de riesgo",
        theme,
        kicker="Visualización",
    ))
    story.append(risk_bar(
        18.0,
        theme,
        label="Probabilidad de incumplimiento",
    ))
    story.append(spacer(6))
    story.append(risk_bar(
        742,
        theme,
        label="Score APOLO",
        score_mode=True,
        min_value=300,
        max_value=850,
    ))
    story.append(spacer(8))

    story.append(section_title(
        "Estados y decisiones",
        theme,
        kicker="Componentes",
    ))
    chips = [
        status_chip("Aprobar", "success", theme),
        status_chip("Revisión humana", "warning", theme),
        status_chip("Rechazar", "danger", theme),
    ]
    from reportlab.platypus import Table, TableStyle
    chip_table = Table(
        [chips],
        colWidths=[52 * 3.7795, 52 * 3.7795, 52 * 3.7795],
    )
    chip_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(chip_table)
    story.append(spacer(8))

    story.append(section_title(
        "Tabla corporativa",
        theme,
        kicker="Datos financieros",
    ))
    story.append(styled_table(
        ["Indicador", "Resultado", "Interpretación"],
        [
            ["Ratio gastos/ingresos", "60.0 %", "Nivel controlado"],
            ["Ingreso disponible", "USD 400", "Margen positivo"],
            ["Utilización del crédito", "35.0 %", "Uso moderado"],
            ["Antigüedad laboral", "4 años", "Estabilidad favorable"],
            ["Atrasos en pagos", "0", "Sin atrasos recientes"],
        ],
        theme,
        col_widths=[
            52 * 3.7795,
            38 * 3.7795,
            78 * 3.7795,
        ],
    ))
    story.append(spacer(8))

    story.append(section_title(
        "Bloques de contenido",
        theme,
        kicker="Narrativa",
    ))
    story.append(paragraph_block(
        (
            "Este componente permite construir párrafos con jerarquía, "
            "espaciado y legibilidad consistentes. El diseño evita bloques "
            "densos y facilita la lectura ejecutiva."
        ),
        theme,
    ))
    story.append(callout_box(
        "Revisión humana",
        (
            "Cuando los modelos discrepan o la evaluación cae en zona gris, "
            "el documento debe destacar la necesidad de intervención humana."
        ),
        theme,
        kind="warning",
    ))
    story.append(spacer(5))
    story.append(callout_box(
        "Advertencia de alcance",
        (
            "El reporte apoya la decisión crediticia, pero no sustituye "
            "la validación documental ni el criterio responsable del analista."
        ),
        theme,
        kind="info",
    ))

    document = ApoloDocument(
        output_path=output_path,
        report_title="Demostración de maquetación 9.1",
        report_id="DEMO-9.1-001",
        model_version="APOLO-1.0",
        theme=theme,
    )
    return document.build(story)
