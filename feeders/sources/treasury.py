"""US Treasury. Codes are the names of its daily tables. One request for each year."""

from __future__ import annotations

import csv
import io
import re
from datetime import date, datetime

from feeders.catalogue import Series
from feeders.core import FeedError, Row, number
from feeders.web import fetch

URL = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{year}/all?type={table}&field_tdr_date_value={year}"
    "&page&_format=csv"
)
# Table to its first year and its name.
TABLES = {
    "daily_treasury_yield_curve": (1990, "Par yields"),
    "daily_treasury_real_yield_curve": (2003, "Par yields after inflation"),
    "daily_treasury_bill_rates": (2002, "Bills"),
    "daily_treasury_long_term_rate": (2000, "Long-term rates"),
    "daily_treasury_real_long_term": (2000, "Real long-term rate"),
}


def _item(name: str) -> str:
    """`1.5 Month`, `10 YR` and `4 WEEKS COUPON EQUIVALENT` as 1.5M, 10Y and 4W."""
    match = re.fullmatch(r"([\d.]+) (Mo|Month|Yr|WEEKS COUPON EQUIVALENT)", name, re.I)
    if match:
        return match[1] + match[2][0].upper()
    return "" if "BANK DISCOUNT" in name else name


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if series.code not in TABLES:
        raise FeedError(f"no such table. There are {', '.join(TABLES)}")
    rows = []
    for year in range(max(start.year, TABLES[series.code][0]), min(end, date.today()).year + 1):
        content = fetch(URL.format(year=year, table=series.code)).decode("utf-8-sig")
        lines = list(csv.reader(io.StringIO(content)))
        if len(lines) < 2:
            continue  # A new year starts empty.
        if lines[0][0] != "Date":
            raise FeedError(f"{series.id}: the Treasury sent something else for {year}")
        for line in lines[1:]:
            day = datetime.strptime(line[0], "%m/%d/%Y").date()
            for name, text in zip(lines[0][1:], line[1:]):
                value, item = number(text), _item(name)
                if value is not None and item:
                    rows.append(Row(series.id, "USA", item, day, value, "% a year", "treasury"))
    return rows


def available() -> list[tuple[str, str]]:
    return [(table, name) for table, (_, name) in TABLES.items()]
