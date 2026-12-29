"""Ministry of Finance, Japan: par yields since 1974."""

from __future__ import annotations

import csv
import io
import re
from datetime import date, datetime

from feeders.catalogue import Series
from feeders.core import FeedError, Row, number
from feeders.web import fetch

FOLDER = "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/"


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if series.code != "jgbcme":
        raise FeedError("the Ministry of Finance has one table, mof.curve")
    points: dict[tuple[date, str], float] = {}
    # The long file ends with the last full month, and the short one holds the current month.
    for name in ("historical/jgbcme_all.csv", "jgbcme.csv"):
        lines = list(csv.reader(io.StringIO(fetch(FOLDER + name).decode("cp932"))))
        header = next(line for line in lines if line and line[0].strip() == "Date")
        for line in lines:
            if not line or not re.fullmatch(r"\d{4}/\d{1,2}/\d{1,2}", line[0]):
                continue  # Titles and notes.
            day = datetime.strptime(line[0], "%Y/%m/%d").date()
            for item, text in zip(header[1:], line[1:]):
                value = number(text)
                if value is not None:
                    points[day, item.strip()] = value
    return [
        Row(series.id, "JPN", item, day, value, series.unit, "mof")
        for (day, item), value in points.items()
    ]


def available() -> list[tuple[str, str]]:
    return [("jgbcme", "Par yields of government bonds, 1 to 40 years")]
