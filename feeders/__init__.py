"""Free official macro and market data, one module for each source.

    import feeders
    rows = feeders.get("bis.reer", ["CHE", "USA"], start="2020-01-01")

AGENTS.md in this folder has short instructions, also for AI coding tools. The guides are at
https://github.com/Marignac/feeders
"""

from __future__ import annotations

import csv
import importlib
import warnings
from collections.abc import Iterable, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from feeders.catalogue import TERMS, Series, Terms, catalogue, find, search
from feeders.core import FeedError, Row, countries, iso3, without_gaps

__all__ = [
    "TERMS",
    "FeedError",
    "Row",
    "Series",
    "Terms",
    "available",
    "catalogue",
    "countries",
    "credit",
    "dimensions",
    "frame",
    "get",
    "news",
    "save",
    "search",
]
_warned: set[str] = set()


def _module(source: str) -> Any:
    return importlib.import_module(f"feeders.sources.{source}")


def _day(value: str | date | None, fallback: date) -> date:
    if value is None:
        return fallback
    return date.fromisoformat(value) if isinstance(value, str) else value


def _warn(source: str) -> None:
    if TERMS[source].work != "yes" and source not in _warned:
        _warned.add(source)
        warnings.warn(f"{source}, use at work: {TERMS[source].summary}", stacklevel=3)


def get(
    name: str,
    areas: str | Sequence[str] | None = None,
    start: str | date | None = None,
    end: str | date | None = None,
) -> list[Row]:
    """Every value of a series, sorted by area, item and day.

    `name` is an id from the catalogue, or `source:code` for anything else a source has.
    `areas` are countries (CHE or CH), futures markets for the CFTC, or symbols for Yahoo.
    Raises FeedError if there is nothing, so an empty answer never passes unseen.
    """
    series = find(name)
    source = series.source
    first, last = _day(start, date.min), _day(end, date.max)
    if last < first:
        raise FeedError(f"the range ends on {last}, before it starts on {first}")
    chosen = [areas] if isinstance(areas, str) else list(areas or [])
    if source not in ("cftc", "yahoo"):
        chosen = [iso3(a) for a in chosen]
    _warn(source)
    try:
        rows = _module(source).read(series, chosen, first, last)
    except (KeyError, IndexError, StopIteration, UnicodeDecodeError, ValueError) as error:
        raise FeedError(f"{name}: the source has changed its form: {error!r}") from error
    if series.zero == "missing":
        rows = _drop_gaps(rows)
    wanted = set(chosen)
    rows = [r for r in rows if first <= r.date <= last and (not wanted or r.area in wanted)]
    rows.sort(key=lambda r: (r.area, r.item, r.date))
    for old, new in zip(rows, rows[1:]):
        if old[1:4] == new[1:4]:
            raise FeedError(f"{name}: two values for {new.area} {new.item} on {new.date}")
    if not rows:
        raise FeedError(f"{name}: no values for this choice of areas and dates")
    if missing := wanted - {r.area for r in rows}:
        warnings.warn(f"{name}: no values for {', '.join(sorted(missing))}", stacklevel=2)
    return rows


def _drop_gaps(rows: Iterable[Row]) -> list[Row]:
    lines: dict[tuple[str, str], dict[date, Row]] = {}
    for row in rows:
        lines.setdefault((row.area, row.item), {})[row.date] = row
    return [
        line[day]
        for line in lines.values()
        for day in without_gaps({d: r.value for d, r in line.items()})
    ]


def available(source: str, words: str = "") -> list[tuple[str, str]]:
    """What a source offers in total, as (code, name), read from the source itself."""
    if source not in TERMS:
        raise FeedError(f"no source {source!r}. There are {', '.join(TERMS)}")
    wanted = words.lower().split()
    found = _module(source).available()
    return [(c, n) for c, n in found if all(w in f"{c} {n}".lower() for w in wanted)]


def dimensions(source: str, dataset: str) -> dict[str, dict[str, str]]:
    """The dimensions of one dataset, each with its possible values and their names."""
    module = _module(source) if source in TERMS else None
    if not hasattr(module, "dimensions"):
        raise FeedError("only bis, bundesbank, ecb, imf and oecd have datasets with dimensions")
    return module.dimensions(dataset)


def news(days: int = 7) -> list[Any]:
    """Press releases of the Fed, ECB, Bank of England and SNB, newest first."""
    return _module("news").read(days)


def credit(name: str) -> str:
    """The line to print under a chart or table."""
    return f"{TERMS[find(name).source].credit}, accessed {date.today()}"


def frame(rows: Sequence[Row]) -> Any:
    """A pandas table with days as rows, and areas or items as columns. Needs pandas."""
    import pandas as pd

    table = pd.DataFrame(rows, columns=Row._fields)
    table["date"] = pd.to_datetime(table["date"])
    columns = [c for c in ("series", "area", "item") if table[c].nunique() > 1] or ["area"]
    wide = table.pivot(index="date", columns=columns, values="value")
    if len(columns) == 1:
        wide.columns = wide.columns.get_level_values(0)
    return wide.sort_index()


def save(rows: Sequence[Row], path: str | Path) -> None:
    """Write the rows to a CSV file that Excel opens correctly."""
    with Path(path).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(Row._fields)
        writer.writerows(rows)
