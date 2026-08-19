from __future__ import annotations

from pathlib import Path
from typing import Iterable

from reportlab.lib.pagesizes import A4
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate

from .canvas import draw_header_footer
from .theme import ApoloTheme


class ApoloDocument:
    def __init__(
        self,
        output_path: str | Path,
        report_title: str,
        report_id: str,
        model_version: str = "APOLO-1.0",
        theme: ApoloTheme | None = None,
    ):
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.report_title = report_title
        self.report_id = report_id
        self.model_version = model_version
        self.theme = theme or ApoloTheme()

    def build(self, story: Iterable) -> Path:
        t = self.theme

        doc = BaseDocTemplate(
            str(self.output_path),
            pagesize=A4,
            leftMargin=t.margin_left,
            rightMargin=t.margin_right,
            topMargin=22 * 3.7795275591,
            bottomMargin=18 * 3.7795275591,
            title=self.report_title,
            author="APOLO Risk Engine",
            subject="Reporte crediticio",
            creator="APOLO Risk Engine",
        )

        frame = Frame(
            t.margin_left,
            t.margin_bottom,
            A4[0] - t.margin_left - t.margin_right,
            A4[1] - t.margin_top - t.margin_bottom,
            id="apolo_main_frame",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )

        template = PageTemplate(
            id="apolo_template",
            frames=[frame],
            onPage=lambda canvas, document: draw_header_footer(
                canvas,
                document,
                t,
                self.report_title,
                self.report_id,
                self.model_version,
            ),
        )

        doc.addPageTemplates([template])
        doc.build(list(story))
        return self.output_path
