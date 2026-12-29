"""What every feeder returns, and the small helpers they share."""

from __future__ import annotations

import csv
import re
from datetime import date, timedelta
from functools import cache, lru_cache
from pathlib import Path
from typing import NamedTuple

FOLDER = Path(__file__).parent


class FeedError(Exception):
    """A source did not deliver, or a request makes no sense. The text says which."""


class Row(NamedTuple):
    """One value.

    `area` is a three-letter country code, a futures market (CFTC) or a symbol (Yahoo).
    `item` tells apart values that share an area and a day, such as the maturity 10Y.
    `date` is the last day of the period, not the day of publication.
    `published` is the day of publication where the source gives it exactly, else None.
    """

    series: str
    area: str
    item: str
    date: date
    value: float
    unit: str
    source: str
    published: date | None = None


_PERIOD = re.compile(r"(\d{4})(?:-?Q([1-4])|-?M(\d{2})|-(\d{2})(?:-(\d{2}))?)?")


@cache
def period_end(text: str) -> date:
    """The last day of a year, quarter, month or day, as the sources write them."""
    match = _PERIOD.fullmatch(text)
    if match is None:
        raise FeedError(f"unknown period {text!r}")
    year, quarter, month_m, month, day = match.groups()
    try:
        if day:
            return date(int(year), int(month), int(day))
        number = int(quarter) * 3 if quarter else int(month_m or month or 12)
        date(int(year), number, 1)  # refuses months such as 13
    except ValueError as error:
        raise FeedError(f"unknown period {text!r}") from error
    if number == 12:
        return date(int(year), 12, 31)
    return date(int(year), number + 1, 1) - timedelta(days=1)


def number(text: str) -> float | None:
    """The value, or None for the ways in which the sources say that there is none."""
    text = text.strip()
    if text in ("", "-", ".", "..", "…", "N/A", "NaN", "nan"):
        return None
    try:
        return float(text)
    except ValueError as error:
        raise FeedError(f"not a number: {text!r}") from error


# How the sources name the euro area. The World Bank's code is used for all.
EURO = {"XM": "EMU", "U2": "EMU", "EA20": "EMU", "EA21": "EMU", "EA": "EMU", "G163": "EMU"}


@lru_cache(maxsize=1)
def countries() -> dict[str, str]:
    """Three-letter code to name."""
    return {iso3: name for iso3, _, name in _area_file()}


@lru_cache(maxsize=1)
def _two_letters() -> dict[str, str]:
    return {iso2: iso3 for iso3, iso2, _ in _area_file()} | EURO


def _area_file() -> list[tuple[str, str, str]]:
    with (FOLDER / "areas.csv").open(encoding="utf-8", newline="") as file:
        return [(r["iso3"], r["iso2"], r["name"]) for r in csv.DictReader(file)]


def iso3(code: str) -> str:
    """CH, CHE and the sources' own names for the euro area become one code. Groups stay."""
    return _two_letters().get(code, code)


def without_gaps(values: dict[date, float]) -> dict[date, float]:
    """Drop each 0 that stands for a missing value: one whose neighbours are all above 1.

    The IMF and the World Bank write 0 for some gaps. Romania's bond yield is 0.0 in some
    months between 6 and 7, for example. A rate that really falls to zero has small values
    around it, so it stays.
    """
    days = sorted(values)
    real = [d for d in days if values[d]]
    kept: dict[date, float] = {}
    place = 0
    for day in days:
        while place < len(real) and real[place] < day:
            place += 1
        near = [abs(values[d]) for d in real[max(0, place - 1) : place + 1]]
        if values[day] or not near or min(near) <= 1:
            kept[day] = values[day]
    return kept


def split_code(code: str) -> tuple[str, dict[str, list[str]]]:
    """`dataset?DIMENSION=VALUE&OTHER=A,B` as the dataset and its chosen values."""
    dataset, _, rest = code.partition("?")
    chosen: dict[str, list[str]] = {}
    for part in filter(None, rest.split("&")):
        name, sign, values = part.partition("=")
        if not sign or not re.fullmatch(r"[A-Z0-9_]+", name) or not values:
            raise FeedError(f"not DIMENSION=VALUE: {part!r}")
        if not re.fullmatch(r"\w[\w.@$-]*(,\w[\w.@$-]*)*", values):
            raise FeedError(f"wildcards are not allowed: {part!r}")
        chosen[name] = values.split(",")
    return dataset, chosen
