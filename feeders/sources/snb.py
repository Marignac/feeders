"""Swiss National Bank: the ten-year yield. Its terms allow non-commercial use only."""

from __future__ import annotations

import re
from datetime import date, timedelta

from feeders.catalogue import Series
from feeders.core import FeedError, Row, number
from feeders.spreadsheet import read_sheet
from feeders.web import fetch

URL = "https://www.snb.ch/public/rates/"


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if series.code != "interestRates.xlsx":
        raise FeedError("only snb.yield-10y is read from the SNB")
    lines = read_sheet(fetch(URL + series.code), "Interest_Rates")
    # Another line explains the names, and has R10 in column A.
    names = next(n for n in lines if "R10" in n.values() and n.get("A", "") == "")
    column = next(c for c, name in names.items() if name == "R10")
    rows = []
    for line in lines:
        if re.fullmatch(r"\d{5}(\.0)?", line.get("A", "")):
            value = number(line.get(column, ""))
            if value is not None and not -5 < value < 30:
                raise FeedError(f"{series.id}: {value} is not a yield, the file has changed")
            if value is not None:
                day = date(1899, 12, 30) + timedelta(days=int(float(line["A"])))
                rows.append(Row(series.id, "CHE", "10Y", day, value, series.unit, "snb"))
    return rows


def available() -> list[tuple[str, str]]:
    return [
        ("interestRates.xlsx", "Ten-year yield, about one year"),
        ("(more)", "https://data.snb.ch has many tables. Not read: the terms bar work use"),
    ]
