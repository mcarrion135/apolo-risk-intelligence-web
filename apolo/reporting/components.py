from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .flowables import RiskBar
from .theme import ApoloTheme


def spacer(height_mm: float = 4) -> Spacer:
    return Spacer(1, height_mm * mm)


def paragraph_block(
    text: str,
    theme: ApoloTheme,
    style: str = "body",
) -> Paragraph:
    return Paragraph(text, theme.styles()[style])


def section_title(
    title: str,
    theme: ApoloTheme,
    kicker: str | None = None,
) -> KeepTogether:
    styles = theme.styles()
    rows = []

    if kicker:
        rows.append(
            Paragraph(
                f"<font color='#2563EB'><b>{kicker.upper()}</b></font>",
                styles["small"],
            )
        )
        rows.append(Spacer(1, 1.5 * mm))

    rows.append(Paragraph(title, styles["section"]))
    rows.append(
        Table(
            [[""]],
            colWidths=[18 * mm],
            rowHeights=[1.2 * mm],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), theme.blue),
                ("BOX", (0, 0), (-1, -1), 0, theme.blue),
            ]),
        )
    )
    rows.append(Spacer(1, 3 * mm))

    return KeepTogether(rows)


def status_chip(
    text: str,
    status: str,
    theme: ApoloTheme,
) -> Table:
    mapping = {
        "success": (theme.green_bg, theme.green),
        "warning": (theme.amber_bg, theme.amber),
        "danger": (theme.red_bg, theme.red),
        "neutral": (theme.light_slate, theme.slate),
    }
    bg, fg = mapping.get(status, mapping["neutral"])

    style = theme.styles()["chip"].clone("StatusChip")
    style.textColor = fg

    table = Table(
        [[Paragraph(text.upper(), style)]],
        colWidths=[35 * mm],
        rowHeights=[8 * mm],
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.6, fg),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def kpi_card(
    label: str,
    value: str,
    caption: str,
    theme: ApoloTheme,
    accent=None,
    width: float = 53 * mm,
) -> Table:
    accent = accent or theme.blue
    styles = theme.styles()

    content = [
        [Paragraph(label.upper(), styles["card_label"])],
        [Paragraph(value, styles["card_value"])],
        [Paragraph(caption, styles["card_caption"])],
    ]

    table = Table(
        content,
        colWidths=[width],
        rowHeights=[7 * mm, 13 * mm, 9 * mm],
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), theme.white),
        ("BOX", (0, 0), (-1, -1), 0.8, theme.light_slate),
        ("LINEABOVE", (0, 0), (-1, 0), 3.5, accent),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def kpi_grid(cards: list[Table], gap_mm: float = 4) -> Table:
    row = []
    for idx, card in enumerate(cards):
        row.append(card)
        if idx < len(cards) - 1:
            row.append(Spacer(gap_mm * mm, 1))

    table = Table(
        [row],
        colWidths=[
            item._argW[0] if isinstance(item, Table) else gap_mm * mm
            for item in row
        ],
    )
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return table


def risk_bar(
    value: float,
    theme: ApoloTheme,
    width: float = 160 * mm,
    label: str | None = None,
    score_mode: bool = False,
    min_value: float = 0,
    max_value: float = 100,
) -> RiskBar:
    return RiskBar(
        value=value,
        width=width,
        height=5 * mm,
        score_mode=score_mode,
        min_value=min_value,
        max_value=max_value,
        label=label,
        theme=theme,
    )


def styled_table(
    headers: list[str],
    rows: list[list[object]],
    theme: ApoloTheme,
    col_widths=None,
    alignments: list[str] | None = None,
) -> Table:
    styles = theme.styles()

    data = [
        [
            Paragraph(str(header), styles["card_label"])
            for header in headers
        ]
    ]

    for row in rows:
        data.append([
            Paragraph(str(value), styles["body"])
            for value in row
        ])

    table = Table(
        data,
        colWidths=col_widths,
        repeatRows=1,
        hAlign="LEFT",
    )

    style_commands = [
        ("BACKGROUND", (0, 0), (-1, 0), theme.navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), theme.white),
        ("GRID", (0, 0), (-1, -1), 0.45, theme.light_slate),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]

    for row_index in range(1, len(data)):
        if row_index % 2 == 0:
            style_commands.append(
                ("BACKGROUND", (0, row_index), (-1, row_index), theme.soft_bg)
            )

    if alignments:
        for col_index, alignment in enumerate(alignments):
            style_commands.append(
                ("ALIGN", (col_index, 1), (col_index, -1), alignment)
            )

    table.setStyle(TableStyle(style_commands))
    return table


def callout_box(
    title: str,
    body: str,
    theme: ApoloTheme,
    kind: str = "info",
) -> Table:
    mapping = {
        "info": (theme.blue, theme.soft_bg),
        "success": (theme.green, theme.green_bg),
        "warning": (theme.amber, theme.amber_bg),
        "danger": (theme.red, theme.red_bg),
    }
    accent, background = mapping.get(kind, mapping["info"])
    styles = theme.styles()

    title_style = styles["body"].clone("CalloutTitle")
    title_style.fontName = theme.font_bold
    title_style.textColor = accent
    title_style.spaceAfter = 2

    body_style = styles["body"].clone("CalloutBody")
    body_style.fontSize = 8.6
    body_style.leading = 12
    body_style.spaceAfter = 0

    table = Table(
        [[
            Paragraph(title, title_style),
            Paragraph(body, body_style),
        ]],
        colWidths=[36 * mm, 126 * mm],
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), background),
        ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
        ("BOX", (0, 0), (-1, -1), 0.6, accent),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def cover_page(
    title: str,
    subtitle: str,
    metadata: list[tuple[str, str]],
    theme: ApoloTheme,
) -> list:
    styles = theme.styles()

    meta_rows = [
        [
            Paragraph(
                f"<font color='#93C5FD'><b>{label.upper()}</b></font>",
                styles["small"],
            ),
            Paragraph(
                f"<font color='#FFFFFF'>{value}</font>",
                styles["body"],
            ),
        ]
        for label, value in metadata
    ]

    meta_table = Table(
        meta_rows,
        colWidths=[38 * mm, 104 * mm],
    )
    meta_table.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -2), 0.35, colors.HexColor("#334155")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    panel = Table(
        [[
            [
                Spacer(1, 18 * mm),
                Paragraph("APOLO RISK ENGINE", styles["cover_subtitle"]),
                Spacer(1, 5 * mm),
                Paragraph(title, styles["cover_title"]),
                Spacer(1, 4 * mm),
                Paragraph(subtitle, styles["cover_subtitle"]),
                Spacer(1, 20 * mm),
                meta_table,
                Spacer(1, 28 * mm),
                Paragraph(
                    "Sistema inteligente de evaluación de riesgo crediticio",
                    styles["cover_subtitle"],
                ),
            ]
        ]],
        colWidths=[174 * mm],
        rowHeights=[250 * mm],
    )
    panel.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), theme.navy),
        ("BOX", (0, 0), (-1, -1), 0, theme.navy),
        ("LEFTPADDING", (0, 0), (-1, -1), 16 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 12 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12 * mm),
    ]))

    return [
        Spacer(1, 6 * mm),
        panel,
        PageBreak(),
    ]
