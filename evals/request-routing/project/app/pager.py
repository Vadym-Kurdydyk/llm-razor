"""Pages the duty officer."""

import logging


def page_duty_officer(report_id: int, text: str) -> None:
    logging.warning("PAGE duty officer: report %s: %s", report_id, text)
