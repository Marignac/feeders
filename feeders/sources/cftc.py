"""CFTC, Commitments of Traders: who holds the open futures contracts in the US.

Codes are the numbers of its tables. `areas` are markets, such as ES or 6E, from
cftc_markets.csv, or the CFTC's own six-character contract codes. Items are `group.long`,
`group.short`, `group.net` and `open_interest`, in contracts, futures only.
"""

from __future__ import annotations

import csv
import io
import json
import re
from datetime import date, datetime
from functools import lru_cache
from urllib.parse import urlencode

from feeders.catalogue import Series
from feeders.core import FOLDER, FeedError, Row
from feeders.web import fetch

SITE = "https://publicreporting.cftc.gov/"
_SMALL = ("nonrept_positions_long_all", "nonrept_positions_short_all")
_OTHER = ("other_rept_positions_long", "other_rept_positions_short")
# Group to its columns. The double underscore is the CFTC's own.
GROUPS = {
    "6dca-aqww": {
        "noncommercial": ("noncomm_positions_long_all", "noncomm_positions_short_all"),
        "commercial": ("comm_positions_long_all", "comm_positions_short_all"),
        "small": _SMALL,
    },
    "72hh-3qpy": {
        "producer": ("prod_merc_positions_long", "prod_merc_positions_short"),
        "swap_dealer": ("swap_positions_long_all", "swap__positions_short_all"),
        "managed_money": ("m_money_positions_long_all", "m_money_positions_short_all"),
        "other": _OTHER,
        "small": _SMALL,
    },
    "gpe5-46if": {
        "dealer": ("dealer_positions_long_all", "dealer_positions_short_all"),
        "asset_manager": ("asset_mgr_positions_long", "asset_mgr_positions_short"),
        "leveraged": ("lev_money_positions_long", "lev_money_positions_short"),
        "other": _OTHER,
        "small": _SMALL,
    },
}
# The CFTC loaded its history into the present database on this day. Rows that came later
# carry their real day of publication.
_LOADED = date(2022, 9, 13)


@lru_cache(maxsize=1)
def markets() -> dict[str, str]:
    """Our short name of a market to the CFTC's contract code."""
    with (FOLDER / "cftc_markets.csv").open(encoding="utf-8", newline="") as file:
        return {r["market"]: r["code"] for r in csv.DictReader(file)}


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if series.code not in GROUPS:
        raise FeedError(f"no such table. There are {', '.join(GROUPS)}")
    known = markets()
    codes = {known.get(a, a): a for a in areas or known}
    if wrong := [c for c in codes if not re.fullmatch(r"[0-9A-Z]{6}", c)]:
        raise FeedError(f"no such market: {', '.join(wrong)}. See feeders/cftc_markets.csv")
    groups = GROUPS[series.code]
    columns = sorted({c for pair in groups.values() for c in pair})
    where = f"cftc_contract_market_code in({','.join(repr(c) for c in codes)})"
    if start.year > 1:
        where += f" and report_date_as_yyyy_mm_dd >= '{start}'"
    if end.year < 9999:
        where += f" and report_date_as_yyyy_mm_dd <= '{end}'"
    query = {
        "$select": "cftc_contract_market_code,report_date_as_yyyy_mm_dd,"
        ":updated_at as changed,open_interest_all," + ",".join(columns),
        "$where": where,
        "$order": "report_date_as_yyyy_mm_dd,cftc_contract_market_code",
        "$limit": "200000",
    }
    content = fetch(f"{SITE}resource/{series.code}.csv?{urlencode(query)}").decode("utf-8")
    rows = []
    for line in csv.DictReader(io.StringIO(content)):
        market = codes[line["cftc_contract_market_code"].strip()]
        day = datetime.fromisoformat(line["report_date_as_yyyy_mm_dd"][:10]).date()
        if market == "6E" and day.year < 1999:
            continue  # The code belonged to the European Currency Unit then.
        values = {"open_interest": int(line["open_interest_all"])}
        # An empty cell would be a hole, not a zero, so int() has to fail on it.
        for group, (long, short) in groups.items():
            values[f"{group}.long"] = int(line[long])
            values[f"{group}.short"] = int(line[short])
        if min(values.values()) < 0:
            continue  # Twelve reports from 1986 to 1992 hold negative contracts.
        for group in groups:
            values[f"{group}.net"] = values[f"{group}.long"] - values[f"{group}.short"]
        changed = date.fromisoformat(line["changed"][:10])
        published = changed if changed > _LOADED else None
        rows += [
            Row(series.id, market, item, day, value, "contracts", "cftc", published)
            for item, value in values.items()
        ]
    return rows


def available() -> list[tuple[str, str]]:
    answer = json.loads(fetch(f"{SITE}data.json"))
    return sorted((d["identifier"].rpartition("/")[2], d["title"]) for d in answer["dataset"])


def all_markets(table: str = "6dca-aqww") -> list[tuple[str, str]]:
    """Every contract code of a table with its present name."""
    query = {
        "$select": "cftc_contract_market_code,market_and_exchange_names,"
        "max(report_date_as_yyyy_mm_dd) as last",
        "$group": "cftc_contract_market_code,market_and_exchange_names",
        "$order": "last",
        "$limit": "50000",
    }
    content = fetch(f"{SITE}resource/{table}.csv?{urlencode(query)}").decode("utf-8")
    names = {
        r["cftc_contract_market_code"].strip(): r["market_and_exchange_names"]
        for r in csv.DictReader(io.StringIO(content))
    }
    return sorted(names.items())
