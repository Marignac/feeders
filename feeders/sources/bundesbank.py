"""Deutsche Bundesbank. Codes: `DATASET/KEY`, such as `BBSSY/D.REN.EUR.A630.000000WT1010.A`."""

from __future__ import annotations

import re
from datetime import date

from feeders.catalogue import Series
from feeders.core import FeedError, Row
from feeders.sources import _sdmx
from feeders.web import fetch

API = "https://api.statistiken.bundesbank.de/rest/"


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if not re.fullmatch(r"[A-Z0-9]+/[\w.+-]+", series.code):
        raise FeedError(f"not a Bundesbank code: {series.code!r}")
    dates = [f"startPeriod={start}"] if start.year > 1 else []
    dates += [f"endPeriod={end}"] if end.year < 9999 else []
    content = fetch(
        f"{API}data/{series.code}?{'&'.join(dates)}",
        "application/vnd.sdmx.data+csv;version=1.0.0",
    )
    return [
        row._replace(area="DEU")
        for row in _sdmx.rows(
            content, series.id, series.unit, "bundesbank", series.item, delimiter=";"
        )
    ]


def available() -> list[tuple[str, str]]:
    flows = _sdmx.dataflows(fetch(f"{API}metadata/dataflow/BBK"))
    return [(code.split(",")[1], name) for code, name in flows]


def dimensions(dataset: str) -> dict[str, dict[str, str]]:
    return _sdmx.dimensions(fetch(f"{API}metadata/dataflow/BBK/{dataset}?references=descendants"))
