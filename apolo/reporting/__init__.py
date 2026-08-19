from .theme import ApoloTheme
from .components import (
    cover_page,
    section_title,
    kpi_card,
    kpi_grid,
    risk_bar,
    status_chip,
    styled_table,
    callout_box,
    paragraph_block,
    spacer,
)
from .document import ApoloDocument

__all__ = [
    "ApoloTheme",
    "ApoloDocument",
    "cover_page",
    "section_title",
    "kpi_card",
    "kpi_grid",
    "risk_bar",
    "status_chip",
    "styled_table",
    "callout_box",
    "paragraph_block",
    "spacer",
]

from .executive_report import build_executive_credit_report

from .dashboard_demo_report import build_dashboard_demo_report

from .portfolio_report import build_executive_portfolio_report
