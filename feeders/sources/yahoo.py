"""Yahoo Finance through the unofficial yfinance library. Optional, and not for work.

Yahoo's terms forbid automated collection and commercial use. docs/yahoo.md has the details.
Series that end in =F join futures contracts at unknown days: a jump there is not a return.
"""

from __future__ import annotations

import csv
import math
import time
from datetime import date, datetime, timedelta, timezone
from typing import Any

from feeders.catalogue import Series
from feeders.core import FOLDER, FeedError, Row

PAUSE = 1.0  # seconds between two symbols
_COLUMNS = {
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Volume": "volume",
    "Dividends": "dividend",
    "Stock Splits": "split",
}


def _library() -> Any:
    try:
        import yfinance
    except ImportError as error:
        raise FeedError("yfinance is missing: python -m pip install yfinance") from error
    return yfinance


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    """Finished sessions. Prices are adjusted for splits, not for dividends."""
    if series.code != "history":
        raise FeedError("use yahoo.prices, with the symbols as areas")
    if not areas:
        raise FeedError("name the symbols, such as areas=['^GSPC', 'EURUSD=X']")
    library = _library()
    rows = []
    for n, symbol in enumerate(areas):
        if n:
            time.sleep(PAUSE)
        when: dict[str, Any] = {"period": "max"} if start.year == 1 else {"start": start}
        if end.year < 9999 and "start" in when:
            when["end"] = end + timedelta(days=1)  # yfinance leaves out the end.
        try:
            ticker = library.Ticker(symbol)
            table = ticker.history(interval="1d", auto_adjust=False, actions=True, **when)
            about = ticker.history_metadata or {}
        except Exception as error:  # yfinance raises many unrelated types.
            raise FeedError(f"{symbol}: yfinance failed: {error}") from error
        if table.empty:
            raise FeedError(f"{symbol}: Yahoo sent no prices")
        # GBp is a penny and USX a US cent, so read the unit before you compare.
        money = str(about.get("currency") or "")
        for moment, line in table.iterrows():
            if moment.date() >= datetime.now(timezone.utc).astimezone(moment.tzinfo).date():
                continue  # Today's bar still changes.
            for column, item in _COLUMNS.items():
                value = float(line.get(column, math.nan))
                if math.isnan(value) or (item in ("dividend", "split") and not value):
                    continue
                unit = {"volume": "units", "split": "ratio"}.get(item, money)
                rows.append(Row(series.id, symbol, item, moment.date(), value, unit, "yahoo"))
    return rows


def available() -> list[tuple[str, str]]:
    """The symbols that we follow. Any other Yahoo symbol works too."""
    with (FOLDER / "yahoo_symbols.csv").open(encoding="utf-8", newline="") as file:
        return [
            (r["symbol"], f"{r['name']} [{r['group']}]" if r["name"] else f"[{r['group']}]")
            for r in csv.DictReader(file)
        ]


def news(words: str, count: int = 20) -> list[dict[str, Any]]:
    """Headlines that Yahoo finds for some words or a symbol, as yfinance returns them."""
    try:
        return list(_library().Search(words, news_count=count).news)
    except FeedError:
        raise
    except Exception as error:
        raise FeedError(f"yfinance failed: {error}") from error
