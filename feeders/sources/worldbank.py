"""World Bank: indicators for all economies, and the Pink Sheet of commodity prices.

Codes: `INDICATOR`, or `INDICATOR@22` for another database than the usual one, or two
indicators: `A%B` is A percent of B, and `A/B` is A as a percentage of B.
"""

from __future__ import annotations

import json
import re
from datetime import date
from typing import Any

from feeders.catalogue import Series
from feeders.core import FeedError, Row, period_end
from feeders.spreadsheet import read_sheet
from feeders.web import fetch

API = "https://api.worldbank.org/v2/"
FIRST_YEAR = 1960
_CODE = r"[A-Z0-9]+(?:[._][A-Z0-9]+)*(?:@\d+)?"
# The address changes about once a year. The present one is linked from
# https://www.worldbank.org/en/research/commodity-markets under "Monthly prices".
PINK_SHEET = (
    "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026"
    "/related/CMO-Historical-Data-Monthly.xlsx"
)

# Somalia's figures here reach 1.2 million percent of GDP, which cannot be right.
_WRONG = {("GC.NLD.TOTL.GD.ZS", "SOM"), ("GC.DOD.TOTL.GD.ZS", "SOM")}


def _pages(path: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    page = pages = 1
    mark = "&" if "?" in path else "?"
    while page <= pages:
        answer = json.loads(fetch(f"{API}{path}{mark}format=json&per_page=20000&page={page}"))
        if "message" in answer[0]:
            raise FeedError(f"World Bank: {answer[0]['message'][0]['value']}")
        pages = int(answer[0]["pages"])
        found += answer[1] or []
        page += 1
    return found


def _values(code: str, areas: list[str]) -> dict[tuple[str, date], float]:
    indicator, _, database = code.partition("@")
    where = ";".join(areas) or "all"
    # Without dates, the World Bank sometimes repeats an answer that it kept from somebody
    # else's request for fewer years. So the years are named, and the first one is checked.
    extra = f"?source={database}" if database else f"?date={FIRST_YEAR}:{date.today().year}"
    lines = _pages(f"country/{where}/indicator/{indicator}{extra}")
    if not database and lines and min(row["date"] for row in lines) != str(FIRST_YEAR):
        raise FeedError(f"{code}: the World Bank sent only some of the years. Try again later")
    values = {}
    for row in lines:
        if row["indicator"]["id"] != indicator:
            raise FeedError(f"{code}: the answer is about another series")
        if row["value"] is not None:
            area = row["countryiso3code"] or row["country"]["id"]
            if (indicator, area) not in _WRONG:
                values[area, period_end(row["date"])] = float(row["value"])
    return values


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if series.code == "pink-sheet":
        return _pink_sheet(series)
    match = re.fullmatch(rf"({_CODE})(?:([%/])({_CODE}))?", series.code)
    if match is None:
        raise FeedError(f"not a World Bank code: {series.code!r}")
    first, sign, second = match.groups()
    values = _values(first, areas)
    if sign:
        others = _values(second, areas)
        values = {
            key: value * others[key] / 100 if sign == "%" else value / others[key] * 100
            for key, value in values.items()
            if key in others and (sign == "%" or others[key])
        }
    return [
        Row(series.id, area, "", day, value, series.unit, "worldbank")
        for (area, day), value in values.items()
    ]


def _pink_sheet(series: Series) -> list[Row]:
    lines = read_sheet(fetch(PINK_SHEET), "Monthly Prices")
    month = re.compile(r"\d{4}M\d{2}")
    first = next(n for n, line in enumerate(lines) if month.fullmatch(line.get("A", "")))
    names, units = lines[first - 2], lines[first - 1]
    rows = []
    for line in lines[first:]:
        for column, name in names.items():
            try:
                value = float(line.get(column, ""))
            except ValueError:
                continue  # Dots stand for a missing value, and column A holds the month.
            if not value:
                continue  # No price here is zero, so it stands for a missing value.
            unit = units.get(column, "").strip("()")
            item = " ".join(name.replace("*", " ").split())
            day = period_end(line["A"])
            rows.append(Row(series.id, "WLD", item, day, value, unit, "worldbank"))
    return rows


def available() -> list[tuple[str, str]]:
    """The indicators of the World Development Indicators, and the other databases."""
    found = [(f"{i['id']}", i["name"]) for i in _pages("source/2/indicator")]
    others = [(f"database {d['id']}", d["name"]) for d in _pages("sources") if d["id"] != "2"]
    return found + others


def indicators(database: int) -> list[tuple[str, str]]:
    """The indicators of another database, as codes ready for `worldbank:CODE@database`."""
    return [(f"{i['id']}@{database}", i["name"]) for i in _pages(f"source/{database}/indicator")]
