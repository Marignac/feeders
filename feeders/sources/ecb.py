"""European Central Bank. Codes: `DATASET/KEY`, such as `EXR/D.USD.EUR.SP00.A`."""

from __future__ import annotations

import re
from datetime import date

from feeders.catalogue import Series
from feeders.core import FeedError, Row
from feeders.sources import _sdmx
from feeders.web import fetch

API = "https://data-api.ecb.europa.eu/service/"


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if not re.fullmatch(r"[A-Z0-9_]+/[\w.+-]+", series.code):
        raise FeedError(f"not an ECB code: {series.code!r}")
    since = f"&startPeriod={start}" if start.year > 1 else ""
    until = f"&endPeriod={end}" if end.year < 9999 else ""
    content = fetch(f"{API}data/{series.code}?format=csvdata&detail=dataonly{since}{until}")
    return [
        row if row.area else row._replace(area="EMU")
        for row in _sdmx.rows(content, series.id, series.unit, "ecb", series.item)
    ]


def available() -> list[tuple[str, str]]:
    flows = _sdmx.dataflows(fetch(f"{API}dataflow/ECB?detail=allstubs"))
    return [(code.split(",")[1], name) for code, name in flows]


def dimensions(dataset: str) -> dict[str, dict[str, str]]:
    return _sdmx.dimensions(fetch(f"{API}dataflow/ECB/{dataset}?references=all"))
