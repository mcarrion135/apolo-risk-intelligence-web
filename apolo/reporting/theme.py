from __future__ import annotations

from dataclasses import dataclass
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm


@dataclass(frozen=True)
class ApoloTheme:
    navy: colors.Color = HexColor("#0B1F3A")
    blue: colors.Color = HexColor("#2563EB")
    cyan: colors.Color = HexColor("#38BDF8")
    slate: colors.Color = HexColor("#475569")
    light_slate: colors.Color = HexColor("#E2E8F0")
    soft_bg: colors.Color = HexColor("#F8FAFC")
    white: colors.Color = colors.white
    black: colors.Color = HexColor("#0F172A")
    green: colors.Color = HexColor("#15803D")
    green_bg: colors.Color = HexColor("#DCFCE7")
    amber: colors.Color = HexColor("#B45309")
    amber_bg: colors.Color = HexColor("#FEF3C7")
    red: colors.Color = HexColor("#B91C1C")
    red_bg: colors.Color = HexColor("#FEE2E2")
    muted: colors.Color = HexColor("#64748B")

    page_width: float = 210 * mm
    page_height: float = 297 * mm
    margin_left: float = 18 * mm
    margin_right: float = 18 * mm
    margin_top: float = 20 * mm
    margin_bottom: float = 18 * mm

    font_regular: str = "Helvetica"
    font_bold: str = "Helvetica-Bold"
    font_italic: str = "Helvetica-Oblique"

    def styles(self) -> dict[str, ParagraphStyle]:
        base = getSampleStyleSheet()

        return {
            "title": ParagraphStyle(
                "ApoloTitle",
                parent=base["Title"],
                fontName=self.font_bold,
                fontSize=26,
                leading=31,
                textColor=self.navy,
                alignment=TA_LEFT,
                spaceAfter=8,
            ),
            "subtitle": ParagraphStyle(
                "ApoloSubtitle",
                parent=base["Normal"],
                fontName=self.font_regular,
                fontSize=11,
                leading=16,
                textColor=self.slate,
                alignment=TA_LEFT,
            ),
            "section": ParagraphStyle(
                "ApoloSection",
                parent=base["Heading2"],
                fontName=self.font_bold,
                fontSize=15,
                leading=19,
                textColor=self.navy,
                spaceBefore=6,
                spaceAfter=8,
            ),
            "body": ParagraphStyle(
                "ApoloBody",
                parent=base["BodyText"],
                fontName=self.font_regular,
                fontSize=9.5,
                leading=14,
                textColor=self.black,
                alignment=TA_LEFT,
                spaceAfter=6,
            ),
            "small": ParagraphStyle(
                "ApoloSmall",
                parent=base["BodyText"],
                fontName=self.font_regular,
                fontSize=7.7,
                leading=10.5,
                textColor=self.muted,
            ),
            "small_right": ParagraphStyle(
                "ApoloSmallRight",
                parent=base["BodyText"],
                fontName=self.font_regular,
                fontSize=7.7,
                leading=10.5,
                textColor=self.muted,
                alignment=TA_RIGHT,
            ),
            "card_value": ParagraphStyle(
                "ApoloCardValue",
                parent=base["Normal"],
                fontName=self.font_bold,
                fontSize=20,
                leading=22,
                textColor=self.navy,
                alignment=TA_CENTER,
            ),
            "card_label": ParagraphStyle(
                "ApoloCardLabel",
                parent=base["Normal"],
                fontName=self.font_bold,
                fontSize=8,
                leading=10,
                textColor=self.slate,
                alignment=TA_CENTER,
            ),
            "card_caption": ParagraphStyle(
                "ApoloCardCaption",
                parent=base["Normal"],
                fontName=self.font_regular,
                fontSize=7,
                leading=9,
                textColor=self.muted,
                alignment=TA_CENTER,
            ),
            "cover_title": ParagraphStyle(
                "ApoloCoverTitle",
                parent=base["Title"],
                fontName=self.font_bold,
                fontSize=28,
                leading=33,
                textColor=self.white,
                alignment=TA_LEFT,
            ),
            "cover_subtitle": ParagraphStyle(
                "ApoloCoverSubtitle",
                parent=base["Normal"],
                fontName=self.font_regular,
                fontSize=12,
                leading=17,
                textColor=HexColor("#DBEAFE"),
                alignment=TA_LEFT,
            ),
            "chip": ParagraphStyle(
                "ApoloChip",
                parent=base["Normal"],
                fontName=self.font_bold,
                fontSize=8,
                leading=10,
                alignment=TA_CENTER,
            ),
        }
