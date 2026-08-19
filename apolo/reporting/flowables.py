from __future__ import annotations

from reportlab.platypus import Flowable
from reportlab.lib.colors import Color
from reportlab.lib.units import mm


class RiskBar(Flowable):
    def __init__(
        self,
        value: float,
        width: float,
        height: float,
        score_mode: bool = False,
        min_value: float = 0,
        max_value: float = 100,
        label: str | None = None,
        theme=None,
    ):
        super().__init__()
        self.value = float(value)
        self.bar_width = width
        self.bar_height = height
        self.score_mode = score_mode
        self.min_value = float(min_value)
        self.max_value = float(max_value)
        self.label = label
        self.theme = theme
        self.width = width
        self.height = height + (6 * mm if label else 0)

    def draw(self):
        canvas = self.canv
        t = self.theme

        y = 4 * mm if self.label else 0

        if self.score_mode:
            segments = [
                (0.00, 0.27, t.red),
                (0.27, 0.64, t.amber),
                (0.64, 1.00, t.green),
            ]
        else:
            segments = [
                (0.00, 0.25, t.green),
                (0.25, 0.45, t.amber),
                (0.45, 1.00, t.red),
            ]

        for start, end, color in segments:
            canvas.setFillColor(color)
            canvas.roundRect(
                self.bar_width * start,
                y,
                self.bar_width * (end - start),
                self.bar_height,
                1.6 * mm,
                stroke=0,
                fill=1,
            )

        normalized = (
            (self.value - self.min_value)
            / (self.max_value - self.min_value)
        )
        normalized = min(max(normalized, 0), 1)

        x = self.bar_width * normalized

        canvas.setFillColor(t.navy)
        canvas.circle(
            x,
            y + self.bar_height / 2,
            2.1 * mm,
            stroke=0,
            fill=1,
        )
        canvas.setFillColor(t.white)
        canvas.circle(
            x,
            y + self.bar_height / 2,
            0.8 * mm,
            stroke=0,
            fill=1,
        )

        if self.label:
            canvas.setFont(t.font_bold, 8)
            canvas.setFillColor(t.navy)
            canvas.drawString(0, 0, self.label)

            value_text = (
                f"{int(round(self.value))}"
                if self.score_mode
                else f"{self.value:.1f}%"
            )
            canvas.drawRightString(
                self.bar_width,
                0,
                value_text,
            )
