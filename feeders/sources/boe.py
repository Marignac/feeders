"""Bank of England. Codes: series of its database, such as `IUDSOIA`, or `IUDSOIA=SONIA,...`."""

from __future__ import annotations

import csv
import io
import re
import zipfile
from datetime import date, datetime, timedelta

from feeders.catalogue import Series
from feeders.core import FeedError, Row, number
from feeders.spreadsheet import read_sheet
from feeders.web import fetch

CURVES = "https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/"
DATABASE = "https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp"
_EXCEL = date(1899, 12, 30)


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if series.code.endswith(".zip"):
        return _curve(series)
    names = {}
    for part in series.code.split(","):
        code, _, item = part.partition("=")
        if not re.fullmatch(r"[A-Z0-9]+", code):
            raise FeedError(f"not a code of the Bank of England: {part!r}")
        names[code] = item if "," in series.code or item else ""
    first = max(start, date(1963, 1, 1))
    last = min(end, date.today())
    content = fetch(
        f"{DATABASE}?csv.x=yes&Datefrom={_day(first)}&Dateto={_day(last)}"
        f"&SeriesCodes={','.join(names)}&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N"
    ).decode("utf-8-sig")
    lines = list(csv.reader(io.StringIO(content)))
    if not lines or not lines[0] or lines[0][0] != "DATE":
        raise FeedError(f"{series.id}: the Bank of England sent no table. Is the code right?")
    rows = []
    for line in lines[1:]:
        day = datetime.strptime(line[0], "%d %b %Y").date()
        for code, text in zip(lines[0][1:], line[1:]):
            value = number(text)
            if value is not None:
                item = names[code] or (code if len(names) > 1 else "")
                rows.append(Row(series.id, "GBR", item, day, value, series.unit, "boe"))
    return rows


def _day(day: date) -> str:
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return f"{day.day:02d}/{months[day.month - 1]}/{day.year}"


def _curve(series: Series) -> list[Row]:
    try:
        with zipfile.ZipFile(io.BytesIO(fetch(CURVES + series.code))) as bundle:
            [name] = [n for n in bundle.namelist() if n.startswith("GLC Nominal")]
            lines = read_sheet(bundle.read(name), "4. spot curve")
    except zipfile.BadZipFile as error:
        raise FeedError(f"{series.id}: not a readable file: {error}") from error
    years = next(line for line in lines if line.get("A") == "years:")
    rows = []
    for line in lines:
        if not re.fullmatch(r"\d{5}", line.get("A", "")):
            continue
        day = _EXCEL + timedelta(days=int(line["A"]))
        for column, text in years.items():
            if column != "A" and float(text).is_integer() and column in line:
                item, value = f"{int(float(text))}Y", float(line[column])
                rows.append(Row(series.id, "GBR", item, day, value, series.unit, "boe"))
    return rows


def available() -> list[tuple[str, str]]:
    """The database has no list to download, so this is a selection."""
    return [
        ("IUDSNPY", "Government bonds, par yield, 5 years"),
        ("IUDMNPY", "Government bonds, par yield, 10 years"),
        ("IUDLNPY", "Government bonds, par yield, 20 years"),
        ("IUDBEDR", "Bank Rate"),
        ("IUDSOIA", "SONIA"),
        ("(more)", "Search https://www.bankofengland.co.uk/boeapps/database/ for other codes"),
    ]
