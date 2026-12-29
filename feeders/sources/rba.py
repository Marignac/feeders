"""Reserve Bank of Australia. Codes: `FILE.csv` of a statistical table."""

from __future__ import annotations

import csv
import html
import io
import re
from datetime import date, datetime

from feeders.catalogue import Series
from feeders.core import FeedError, Row
from feeders.web import fetch

TABLES = "https://www.rba.gov.au/statistics/tables/"


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if not re.fullmatch(r"[\w-]+\.csv", series.code):
        raise FeedError(f"not a table of the RBA: {series.code!r}")
    text = fetch(f"{TABLES}csv/{series.code}").decode("utf-8-sig", errors="replace")
    lines = list(csv.reader(io.StringIO(text)))
    about = {line[0].strip(): line for line in lines if line}
    ids, units = about["Series ID"], about["Units"]
    rows = []
    for line in lines:
        day = _date(line[0]) if line else None
        if day is None:
            continue
        for code, unit, cell in zip(ids[1:], units[1:], line[1:]):
            item = code
            if series.item:  # Only the columns that look like FCMYGBAG10D, as 10Y.
                match = re.fullmatch(series.item.replace("{}", r"(\d+)"), code)
                if match is None:
                    continue
                item, unit = f"{match[1]}Y", series.unit
            try:
                value = float(cell)
            except ValueError:
                continue  # Empty cells, and words in the tables of operations.
            rows.append(Row(series.id, "AUS", item, day, value, unit, "rba"))
    return rows


def _date(text: str) -> date | None:
    for form in ("%d-%b-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text.strip(), form).date()
        except ValueError:
            continue
    return None


def available() -> list[tuple[str, str]]:
    page = fetch(TABLES).decode("utf-8", errors="replace")
    found: dict[str, str] = {}
    title = ""
    # The list gives a table's name first, and then its files.
    for link, words in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        name = " ".join(html.unescape(re.sub("<[^>]+>", " ", words)).split())
        if match := re.fullmatch(r"/statistics/tables/csv/([\w-]+\.csv)[^/]*", link):
            found[match[1]] = title if name in ("Data", "CSV") else name
        elif "/statistics/tables/xls" in link and name not in ("Data", "XLS", "XLSX"):
            title = name
    return sorted(found.items())
