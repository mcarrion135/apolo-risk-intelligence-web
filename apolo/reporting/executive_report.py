from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, Spacer, Table, TableStyle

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


def _money(value: Any) -> str:
    if value is None:
        return "No disponible"
    return f"USD {float(value):,.2f}"


def _pct(value: Any, already_percentage: bool = False) -> str:
    if value is None:
        return "No disponible"
    number = float(value)
    if not already_percentage:
        number *= 100
    return f"{number:.1f} %"


def _decision_status(decision: str) -> str:
    return {
        "Aprobar": "success",
        "Revisión humana": "warning",
        "Rechazar": "danger",
    }.get(decision, "neutral")


def _score_band(score: int) -> str:
    if score >= 750:
        return "Excelente"
    if score >= 650:
        return "Bueno"
    if score >= 550:
        return "Moderado"
    if score >= 450:
        return "Alto"
    return "Muy alto"


def _risk_interpretation(probability: float | None) -> str:
    if probability is None:
        return "Modelo Predictivo no disponible"
    if probability < 0.15:
        return "Muy baja"
    if probability < 0.30:
        return "Baja"
    if probability < 0.50:
        return "Moderada"
    if probability < 0.70:
        return "Alta"
    return "Muy alta"


def _safe_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(item) for item in value]
    return [str(value)]


def _bullet_table(
    title: str,
    items: list[str],
    theme: ApoloTheme,
    kind: str,
) -> Table:
    styles = theme.styles()
    mapping = {
        "positive": (theme.green, theme.green_bg),
        "risk": (theme.red, theme.red_bg),
        "neutral": (theme.blue, theme.soft_bg),
    }
    accent, background = mapping[kind]

    if not items:
        items = ["No se identificaron observaciones relevantes."]

    rows = [[Paragraph(title, styles["section"])]]
    for item in items:
        rows.append([
            Paragraph(
                f"<font color='{accent.hexval()}'><b>•</b></font> {item}",
                styles["body"],
            )
        ])

    table = Table(rows, colWidths=[80 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), background),
        ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
        ("BOX", (0, 0), (-1, -1), 0.5, accent),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return table


def _model_flow_table(
    expert_score: int,
    predictive_probability: float | None,
    hybrid_probability: float | None,
    decision: str,
    theme: ApoloTheme,
) -> Table:
    styles = theme.styles()

    cells = [
        [
            Paragraph("<b>MODELO EXPERTO</b>", styles["card_label"]),
            Paragraph("→", styles["card_value"]),
            Paragraph("<b>MODELO PREDICTIVO</b>", styles["card_label"]),
            Paragraph("→", styles["card_value"]),
            Paragraph("<b>MOTOR HÍBRIDO</b>", styles["card_label"]),
        ],
        [
            Paragraph(f"{expert_score}/850", styles["card_value"]),
            "",
            Paragraph(
                _pct(predictive_probability),
                styles["card_value"],
            ),
            "",
            Paragraph(
                _pct(hybrid_probability),
                styles["card_value"],
            ),
        ],
        [
            Paragraph(_score_band(expert_score), styles["card_caption"]),
            "",
            Paragraph(
                _risk_interpretation(predictive_probability),
                styles["card_caption"],
            ),
            "",
            status_chip(decision, _decision_status(decision), theme),
        ],
    ]

    table = Table(
        cells,
        colWidths=[48 * mm, 9 * mm, 48 * mm, 9 * mm, 48 * mm],
        rowHeights=[10 * mm, 15 * mm, 11 * mm],
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), theme.soft_bg),
        ("BACKGROUND", (2, 0), (2, -1), theme.soft_bg),
        ("BACKGROUND", (4, 0), (4, -1), theme.soft_bg),
        ("BOX", (0, 0), (0, -1), 0.7, theme.light_slate),
        ("BOX", (2, 0), (2, -1), 0.7, theme.light_slate),
        ("BOX", (4, 0), (4, -1), 0.7, theme.light_slate),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def build_executive_credit_report(
    result: dict[str, Any],
    output_path: str | Path,
    *,
    model_version: str = "APOLO-1.0",
    analyst_name: str = "Sistema APOLO",
) -> Path:
    """
    Genera el Executive Credit Report individual.

    Espera la salida estructurada del Servicio Central APOLO.
    """
    theme = ApoloTheme()
    styles = theme.styles()

    evaluation_id = str(result.get("evaluation_id", "EVA-SIN-ID"))
    reference = str(result.get("client_reference", "SIN-REFERENCIA"))
    timestamp = str(result.get("timestamp_utc", datetime.now(timezone.utc).isoformat()))
    status = str(result.get("status", "Evaluación completada"))

    features = result.get("features") or {}
    expert = result.get("expert") or {}
    predictive = result.get("predictive") or {}
    hybrid = result.get("hybrid") or {}
    explanation = result.get("explanation") or {}
    warnings = _safe_list(result.get("warnings"))
    errors = _safe_list(result.get("errors"))

    score = int(expert.get("score_300_850", 0))
    expert_risk = expert.get("risk_probability")
    predictive_probability = predictive.get("probability")
    hybrid_probability = hybrid.get("hybrid_probability")
    decision = str(hybrid.get("decision", "Revisión humana"))
    confidence = str(hybrid.get("confidence", "No determinada"))
    decision_rule = str(hybrid.get("decision_rule", "No disponible"))

    report_title = "Executive Credit Assessment"
    story = []

    story.extend(
        cover_page(
            title=report_title,
            subtitle=(
                "Informe ejecutivo individual de evaluación "
                "de riesgo crediticio."
            ),
            metadata=[
                ("Referencia", reference),
                ("Evaluación", evaluation_id),
                ("Fecha", timestamp[:19].replace("T", " ")),
                ("Versión", model_version),
                ("Estado", status),
            ],
            theme=theme,
        )
    )

    # Página 2: resumen ejecutivo
    story.append(section_title(
        "Resumen ejecutivo",
        theme,
        kicker="Evaluación",
    ))

    cards = [
        kpi_card(
            "Score APOLO",
            f"{score} / 850",
            _score_band(score),
            theme,
            accent=theme.blue,
        ),
        kpi_card(
            "Modelo Predictivo",
            _pct(predictive_probability),
            _risk_interpretation(predictive_probability),
            theme,
            accent=(
                theme.green
                if predictive_probability is not None
                and predictive_probability < 0.30
                else theme.amber
            ),
        ),
        kpi_card(
            "Decisión",
            decision.upper(),
            f"Confianza {confidence.lower()}",
            theme,
            accent={
                "Aprobar": theme.green,
                "Revisión humana": theme.amber,
                "Rechazar": theme.red,
            }.get(decision, theme.blue),
        ),
    ]
    story.append(kpi_grid(cards))
    story.append(spacer(7))

    story.append(callout_box(
        "Resultado ejecutivo",
        explanation.get(
            "client_message",
            (
                "La evaluación fue procesada por APOLO Risk Engine. "
                "El resultado debe complementarse con validación documental."
            ),
        ),
        theme,
        kind={
            "Aprobar": "success",
            "Revisión humana": "warning",
            "Rechazar": "danger",
        }.get(decision, "info"),
    ))
    story.append(spacer(7))

    story.append(paragraph_block(
        explanation.get(
            "analyst_summary",
            (
                f"La recomendación fue «{decision}», bajo la regla "
                f"«{decision_rule}» y con confianza {confidence}."
            ),
        ),
        theme,
    ))
    story.append(spacer(4))

    story.append(risk_bar(
        score,
        theme,
        label="Posición del Score APOLO",
        score_mode=True,
        min_value=300,
        max_value=850,
    ))
    story.append(spacer(5))
    story.append(risk_bar(
        (float(predictive_probability) * 100)
        if predictive_probability is not None
        else 0,
        theme,
        label="Probabilidad estimada de incumplimiento",
    ))
    story.append(spacer(5))
    story.append(risk_bar(
        (float(hybrid_probability) * 100)
        if hybrid_probability is not None
        else 0,
        theme,
        label="Riesgo integrado del Motor Híbrido",
    ))

    if warnings:
        story.append(spacer(7))
        story.append(callout_box(
            "Advertencias de validación",
            "<br/>".join(f"• {item}" for item in warnings),
            theme,
            kind="warning",
        ))

    if errors:
        story.append(spacer(5))
        story.append(callout_box(
            "Observaciones técnicas",
            "<br/>".join(f"• {item}" for item in errors),
            theme,
            kind="info",
        ))

    story.append(PageBreak())

    # Página 3: perfil financiero
    story.append(section_title(
        "Perfil financiero del solicitante",
        theme,
        kicker="Indicadores",
    ))

    financial_rows = [
        ["Edad", features.get("Edad", "No disponible"), "Contexto demográfico"],
        ["Ingresos mensuales", _money(features.get("Ingresos_mensuales_USD")), "Capacidad económica"],
        ["Gastos mensuales", _money(features.get("Gastos_mensuales_USD")), "Compromisos recurrentes"],
        ["Ingreso disponible", _money(features.get("Ingreso_disponible_USD")), "Margen después de gastos"],
        ["Deuda actual", _money(features.get("Deuda_actual_USD")), "Obligaciones vigentes"],
        ["Ratio gastos/ingresos", _pct(features.get("Ratio_gastos_ingresos")), "Presión mensual"],
        ["Capacidad de ahorro", _pct(features.get("Capacidad_ahorro_pct")), "Resiliencia financiera"],
        ["Ratio deuda/ingreso anual", _pct(features.get("Ratio_deuda_ingreso_anual")), "Carga estructural"],
        ["Utilización del crédito", _pct(features.get("Utilizacion_credito_pct"), already_percentage=True), "Uso de líneas disponibles"],
        ["Antigüedad laboral", f"{features.get('Antiguedad_laboral_anios', 'N/D')} años", "Estabilidad laboral"],
        ["Créditos anteriores", features.get("Creditos_anteriores", "No disponible"), "Experiencia crediticia"],
        ["Atrasos en pagos", features.get("Atrasos_en_pagos", "No disponible"), "Disciplina de pago"],
    ]

    story.append(styled_table(
        ["Indicador", "Resultado", "Lectura"],
        financial_rows,
        theme,
        col_widths=[55 * mm, 42 * mm, 69 * mm],
    ))
    story.append(spacer(8))

    story.append(section_title(
        "Índices derivados",
        theme,
        kicker="Ingeniería financiera",
    ))
    derived_rows = [
        ["Presión financiera", f"{float(features.get('Indice_presion_financiera', 0)):.3f}", "Mayor valor implica mayor presión"],
        ["Disciplina de pago", f"{float(features.get('Indice_disciplina_pago', 0)):.3f}", "Mayor valor implica mejor disciplina"],
        ["Estabilidad", f"{float(features.get('Indice_estabilidad', 0)):.3f}", "Mayor valor implica mayor estabilidad"],
        ["Sin historial", "Sí" if features.get("Sin_historial_crediticio") else "No", "Ausencia de antecedentes tradicionales"],
        ["Estrés financiero", "Sí" if features.get("Estres_financiero") else "No", "Gastos superiores a ingresos"],
    ]
    story.append(styled_table(
        ["Índice", "Resultado", "Interpretación"],
        derived_rows,
        theme,
        col_widths=[55 * mm, 35 * mm, 76 * mm],
    ))

    story.append(PageBreak())

    # Página 4: Modelo Experto
    story.append(section_title(
        "Modelo Experto - Score APOLO",
        theme,
        kicker="Evaluación interna",
    ))

    story.append(callout_box(
        "Lectura del Score",
        (
            f"El cliente obtuvo {score}/850, ubicado en la categoría "
            f"«{_score_band(score)}». El Modelo Experto estima un riesgo "
            f"de {_pct(expert_risk)}."
        ),
        theme,
        kind=(
            "success"
            if score >= 650
            else "warning"
            if score >= 550
            else "danger"
        ),
    ))
    story.append(spacer(7))
    story.append(risk_bar(
        score,
        theme,
        label="Escala APOLO 300-850",
        score_mode=True,
        min_value=300,
        max_value=850,
    ))
    story.append(spacer(9))

    risk_factors = _safe_list(explanation.get("risk_factors"))
    protective_factors = _safe_list(explanation.get("protective_factors"))

    factors_table = Table(
        [[
            _bullet_table(
                "Factores que aumentan el riesgo",
                risk_factors,
                theme,
                "risk",
            ),
            _bullet_table(
                "Factores favorables",
                protective_factors,
                theme,
                "positive",
            ),
        ]],
        colWidths=[82 * mm, 82 * mm],
    )
    factors_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(factors_table)
    story.append(spacer(8))

    contributions = expert.get("contributions") or {}
    contribution_rows = []
    labels = {
        "Atrasos": "Atrasos",
        "Utilizacion": "Utilización",
        "Gastos_ingresos": "Gastos/ingresos",
        "Deuda_ingreso": "Deuda/ingreso",
        "Servicios": "Servicios básicos",
        "Antiguedad": "Antigüedad",
        "Experiencia_crediticia": "Experiencia crediticia",
        "Billetera": "Billetera digital",
        "Empleo": "Tipo de empleo",
        "Dependientes": "Dependientes",
        "Sin_historial": "Sin historial",
    }
    for key, value in sorted(
        contributions.items(),
        key=lambda item: float(item[1]),
        reverse=True,
    ):
        contribution_rows.append([
            labels.get(key, key),
            f"{float(value) * 100:.2f}",
            "Contribución relativa al riesgo experto",
        ])

    if contribution_rows:
        story.append(section_title(
            "Contribución de factores",
            theme,
            kicker="Trazabilidad",
        ))
        story.append(styled_table(
            ["Factor", "Puntos de riesgo", "Lectura"],
            contribution_rows,
            theme,
            col_widths=[58 * mm, 38 * mm, 70 * mm],
        ))

    story.append(PageBreak())

    # Página 5: Modelo Predictivo
    story.append(section_title(
        "Modelo Predictivo",
        theme,
        kicker="Regresión logística",
    ))

    if predictive_probability is None:
        story.append(callout_box(
            "Modelo no disponible",
            (
                "La evaluación predictiva no estuvo disponible. "
                "El sistema continuó en modo Modelo Experto."
            ),
            theme,
            kind="warning",
        ))
    else:
        story.append(callout_box(
            "Probabilidad estimada",
            (
                f"El Modelo Predictivo estima una probabilidad de "
                f"incumplimiento de {_pct(predictive_probability)}, "
                f"interpretada como {_risk_interpretation(predictive_probability).lower()}."
            ),
            theme,
            kind=(
                "success"
                if predictive_probability < 0.30
                else "warning"
                if predictive_probability < 0.50
                else "danger"
            ),
        ))
        story.append(spacer(8))
        story.append(risk_bar(
            predictive_probability * 100,
            theme,
            label="Probabilidad estimada de incumplimiento",
        ))

    story.append(spacer(10))
    story.append(section_title(
        "Interpretación responsable",
        theme,
        kicker="Alcance",
    ))
    story.append(paragraph_block(
        (
            "La probabilidad representa una estimación estadística basada en "
            "los patrones presentes en la base de entrenamiento. No constituye "
            "una certeza, no demuestra causalidad y no debe interpretarse como "
            "una decisión automática aislada."
        ),
        theme,
    ))
    story.append(callout_box(
        "Uso correcto",
        (
            "El resultado predictivo debe contrastarse con el Score APOLO, "
            "la validación documental y las políticas de revisión humana."
        ),
        theme,
        kind="info",
    ))

    story.append(PageBreak())

    # Página 6: Motor híbrido
    story.append(section_title(
        "Motor Híbrido APOLO",
        theme,
        kicker="Integración de modelos",
    ))

    story.append(_model_flow_table(
        score,
        predictive_probability,
        hybrid_probability,
        decision,
        theme,
    ))
    story.append(spacer(9))

    story.append(callout_box(
        "Decisión recomendada",
        (
            f"El Motor Híbrido recomienda «{decision}». "
            f"La regla aplicada fue «{decision_rule}» y "
            f"el nivel de confianza fue {confidence.lower()}."
        ),
        theme,
        kind={
            "Aprobar": "success",
            "Revisión humana": "warning",
            "Rechazar": "danger",
        }.get(decision, "info"),
    ))
    story.append(spacer(7))

    reasons = _safe_list(explanation.get("decision_reasons"))
    if not reasons:
        reasons = _safe_list(hybrid.get("reasons"))

    story.append(section_title(
        "Razones de la decisión",
        theme,
        kicker="Explicabilidad",
    ))
    reason_rows = [
        [str(index), reason]
        for index, reason in enumerate(reasons, start=1)
    ]
    story.append(styled_table(
        ["#", "Razón"],
        reason_rows or [["1", "No se registraron razones adicionales."]],
        theme,
        col_widths=[15 * mm, 151 * mm],
    ))

    if hybrid.get("requires_human_review"):
        story.append(spacer(8))
        story.append(callout_box(
            "Revisión humana obligatoria",
            explanation.get(
                "review_reason",
                (
                    "El caso presenta zona gris, discrepancia entre modelos "
                    "o advertencias que impiden una decisión automática segura."
                ),
            ),
            theme,
            kind="warning",
        ))

    story.append(PageBreak())

    # Página 7: próximos pasos
    story.append(section_title(
        "Próximos pasos",
        theme,
        kicker="Gestión del caso",
    ))

    next_steps = _safe_list(explanation.get("next_steps"))
    next_step_rows = [
        [str(index), item]
        for index, item in enumerate(next_steps, start=1)
    ]
    story.append(styled_table(
        ["Paso", "Acción recomendada"],
        next_step_rows or [["1", "Aplicar el procedimiento interno correspondiente."]],
        theme,
        col_widths=[20 * mm, 146 * mm],
    ))
    story.append(spacer(9))

    story.append(section_title(
        "Datos operativos",
        theme,
        kicker="Trazabilidad",
    ))
    operational_rows = [
        ["ID de evaluación", evaluation_id],
        ["Referencia del cliente", reference],
        ["Fecha UTC", timestamp],
        ["Versión del sistema", model_version],
        ["Analista / ejecutor", analyst_name],
        ["Estado predictivo", result.get("predictive_status", "No disponible")],
        ["Regla aplicada", decision_rule],
        ["Confianza", confidence],
        ["Revisión humana", "Sí" if hybrid.get("requires_human_review") else "No"],
    ]
    story.append(styled_table(
        ["Campo", "Valor"],
        operational_rows,
        theme,
        col_widths=[60 * mm, 106 * mm],
    ))
    story.append(spacer(9))

    story.append(callout_box(
        "Advertencia de alcance",
        explanation.get(
            "disclaimer",
            (
                "Este reporte es una herramienta de apoyo. "
                "No sustituye la evaluación responsable de la entidad."
            ),
        ),
        theme,
        kind="info",
    ))

    story.append(PageBreak())

    # Página 8: ficha técnica
    story.append(section_title(
        "Ficha técnica del reporte",
        theme,
        kicker="Gobernanza",
    ))

    technical_rows = [
        ["Sistema", "APOLO Risk Engine"],
        ["Tipo de reporte", report_title],
        ["Versión del sistema", model_version],
        ["Modelo experto", "Score APOLO 300-850"],
        ["Modelo predictivo", "Regresión logística"],
        ["Motor de decisión", "Integración híbrida con zona gris"],
        ["Explicabilidad", "Factores, razones y próximos pasos"],
        ["Trazabilidad", "ID, versión, fecha y regla aplicada"],
        ["Uso", "Académico / prototipo"],
    ]
    story.append(styled_table(
        ["Elemento", "Descripción"],
        technical_rows,
        theme,
        col_widths=[55 * mm, 111 * mm],
    ))
    story.append(spacer(9))

    story.append(section_title(
        "Declaración de responsabilidad",
        theme,
        kicker="IA responsable",
    ))
    story.append(paragraph_block(
        (
            "APOLO Risk Engine fue diseñado para apoyar una evaluación crediticia "
            "explicable. Las decisiones deben respetar las políticas internas, "
            "la revisión humana, la protección de datos y el derecho a corregir "
            "información inexacta."
        ),
        theme,
    ))
    story.append(spacer(4))
    story.append(paragraph_block(
        (
            "Las variables sensibles no deben utilizarse para entrenar ni decidir. "
            "Los datos alternativos deben tratarse con transparencia, finalidad "
            "definida y proporcionalidad."
        ),
        theme,
    ))
    story.append(spacer(7))
    story.append(callout_box(
        "Cierre del reporte",
        (
            "Documento generado automáticamente por APOLO Risk Engine. "
            "Conserve este archivo junto con el registro de auditoría correspondiente."
        ),
        theme,
        kind="info",
    ))

    document = ApoloDocument(
        output_path=output_path,
        report_title=report_title,
        report_id=evaluation_id,
        model_version=model_version,
        theme=theme,
    )
    return document.build(story)
