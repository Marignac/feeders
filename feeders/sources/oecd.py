"""OECD. Codes: `AGENCY,DATASET,VERSION/KEY`, with an empty place for "all".

The OECD limits how often you may ask, so ask for all countries at once.
"""

from __future__ import annotations

import re
from datetime import date

from feeders.catalogue import Series
from feeders.core import FeedError, Row
from feeders.sources import _sdmx
from feeders.web import fetch

API = "https://sdmx.oecd.org/public/rest/"
# Brazil's long rate follows a lending rate of its development bank, not its bonds.
_WRONG = {("oecd.yield-10y", "BRA")}


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if not re.fullmatch(r"[\w.]+,[\w@]+,[\d.]*/[\w.+-]*", series.code):
        raise FeedError(f"not an OECD code: {series.code!r}")
    since = f"&startPeriod={start:%Y-%m}" if start.year > 1 else ""
    until = f"&endPeriod={end:%Y-%m}" if end.year < 9999 else ""
    content = fetch(f"{API}data/{series.code}?format=csvfile{since}{until}")
    return [
        row
        for row in _sdmx.rows(content, series.id, series.unit, "oecd", series.item)
        if (series.id, row.area) not in _WRONG
    ]


def available() -> list[tuple[str, str]]:
    return _sdmx.dataflows(fetch(f"{API}dataflow/all?detail=allstubs"))


def dimensions(dataset: str) -> dict[str, dict[str, str]]:
    agency, name, version = dataset.split(",")
    return _sdmx.dimensions(
        fetch(f"{API}dataflow/{agency}/{name}/{version}?references=all&detail=referencepartial")
    )
