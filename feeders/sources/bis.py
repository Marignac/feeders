"""Bank for International Settlements, read from its complete files.

Codes: `DATASET?DIMENSION=VALUE&...`. Dimensions that are left open become the item.
One file holds all countries and years, and takes a few seconds. The BIS also has a query
service, stats.bis.org, which was down on the day this was written.
"""

from __future__ import annotations

import csv
import io
import re
import zipfile
from collections.abc import Iterator
from datetime import date

from feeders.catalogue import Series
from feeders.core import FeedError, Row, iso3, number, period_end, split_code
from feeders.web import fetch

FILES = "https://data.bis.org/static/bulk/"
# From https://data.bis.org/bulkdownload, read on 2026-12-29.
DATASETS = {
    "WS_CBPOL": "Central bank policy rates",
    "WS_CBS_PUB": "Consolidated banking statistics (large)",
    "WS_CBTA": "Central bank total assets",
    "WS_CPMI_CASHLESS": "Payments: cashless payments",
    "WS_CPMI_CT1": "Payments: comparative tables, type 1",
    "WS_CPMI_CT2": "Payments: comparative tables, type 2",
    "WS_CPMI_DEVICES": "Payments: devices",
    "WS_CPMI_INSTITUT": "Payments: institutions",
    "WS_CPMI_MACRO": "Payments: macro figures",
    "WS_CPMI_PARTICIP": "Payments: participants",
    "WS_CPMI_SYSTEMS": "Payments: systems",
    "WS_CPP": "Commercial property prices",
    "WS_CREDIT_GAP": "Credit-to-GDP gaps",
    "WS_DEBT_SEC2_PUB": "International debt securities (large)",
    "WS_DER_OTC_TOV": "Triennial survey of FX and OTC derivatives turnover",
    "WS_DPP": "Detailed residential property prices",
    "WS_DSR": "Debt service ratios",
    "WS_EER": "Effective exchange rates",
    "WS_GLI": "Global liquidity indicators",
    "WS_LBS_D_PUB": "Locational banking statistics (large)",
    "WS_LONG_CPI": "Consumer prices",
    "WS_NA_SEC_DSS": "Debt securities statistics (large)",
    "WS_OTC_DERIV2": "OTC derivatives outstanding",
    "WS_SPP": "Selected residential property prices",
    "WS_TC": "Credit to the non-financial sector",
    "WS_XRU": "US dollar exchange rates",
    "WS_XTD_DERIV": "Exchange-traded derivatives",
}


def _lines(dataset: str) -> tuple[list[str], list[str], Iterator[list[str]]]:
    """The header, the names of the dimensions, and one line for each series."""
    if dataset not in DATASETS:
        raise FeedError(f"no BIS dataset {dataset!r}. There are {', '.join(DATASETS)}")
    content = fetch(f"{FILES}{dataset}_csv_col.zip")
    try:
        archive = zipfile.ZipFile(io.BytesIO(content))
        [name] = archive.namelist()
        lines = csv.reader(io.TextIOWrapper(archive.open(name), "utf-8-sig"))
        header = next(lines)
        first = next(lines)
    except (zipfile.BadZipFile, StopIteration, ValueError) as error:
        raise FeedError(f"{dataset}: the file of the BIS is not readable: {error}") from error
    # Each dimension is followed by its name in words. The column "Series" holds the key.
    count = len(first[header.index("Series")].split(":"))
    names = header[: count * 2 : 2]
    if first[: count * 2 : 2] != first[header.index("Series")].split(":"):
        raise FeedError(f"{dataset}: the columns of the BIS have changed")

    def everything() -> Iterator[list[str]]:
        yield first
        yield from lines

    return header, names, everything()


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    dataset, chosen = split_code(series.code)
    header, names, lines = _lines(dataset)
    if unknown := set(chosen) - set(names):
        raise FeedError(f"{dataset} has no {', '.join(unknown)}, only {', '.join(names)}")
    at = {name: 2 * n for n, name in enumerate(names)}
    place = next((n for n in ("REF_AREA", "BORROWERS_CTY") if n in at), None)
    scale = header.index("UNIT_MULT") if "UNIT_MULT" in header else None
    # The files of all frequencies share one header, so one file has years, months and days.
    periods = [
        (n, period_end(text))
        for n, text in enumerate(header)
        if re.fullmatch(r"\d{4}(-(Q\d|\d\d(-\d\d)?))?", text)
    ]
    periods = [(n, day) for n, day in periods if start <= day <= end]
    kept = []
    for line in lines:
        if any(line[at[name]] not in values for name, values in chosen.items()):
            continue
        area = iso3(line[at[place]]) if place else ""
        if not areas or area in areas:
            kept.append((area, line))
    # The item names what is open. That must not depend on the chosen areas, so the dataset's
    # only frequency is left out, but a dimension that merely looks single here is not.
    free = [n for n in names if n not in (place, "FREQ") and len(chosen.get(n, "??")) > 1]
    if len({line[at["FREQ"]] for _, line in kept}) > 1:
        raise FeedError(f"{series.id}: name the frequency, such as FREQ=M")
    rows = []
    for area, line in kept:
        item = ".".join(line[at[n]] for n in free)
        factor = 10 ** int(line[scale]) if scale is not None and line[scale] else 1
        for n, day in periods:
            value = number(line[n])
            if value is not None:
                rows.append(Row(series.id, area, item, day, value * factor, series.unit, "bis"))
    return rows


def available() -> list[tuple[str, str]]:
    return list(DATASETS.items())


def dimensions(dataset: str) -> dict[str, dict[str, str]]:
    _, names, lines = _lines(dataset)
    found: dict[str, dict[str, str]] = {name: {} for name in names}
    for line in lines:
        for n, name in enumerate(names):
            found[name][line[2 * n]] = line[2 * n + 1]
    return found
