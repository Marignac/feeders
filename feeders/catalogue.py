"""What can be fetched, and under which terms. The series themselves are in catalogue.csv."""

from __future__ import annotations

import csv
from functools import lru_cache
from typing import NamedTuple

from feeders.core import FOLDER, FeedError


class Series(NamedTuple):
    id: str  # source.name
    name: str
    group: str
    unit: str
    freq: str  # D, W, M, Q or A
    since: str  # The first year with a value for any area, on 2026-12-29
    code: str  # What the source calls it. The guide in docs/ explains the form.
    item: str  # The source's column that tells apart values of one area and day.
    zero: str  # "missing" if the source writes 0 for some gaps
    status: str  # "used" in our tools, or "extra": ready to call, not used yet
    note: str

    @property
    def source(self) -> str:
        return self.id.partition(".")[0]


class Terms(NamedTuple):
    publisher: str
    work: str  # "yes", "ask" (permission needed first) or "no"
    summary: str
    credit: str
    link: str


# Read on 2026-12-29. This is a reading by an engineer, not legal advice. See docs/TERMS.md.
TERMS = {
    "bis": Terms(
        "Bank for International Settlements",
        "yes",
        "Allowed with the BIS named. No extra charge to your users for the statistics.",
        "Source: Bank for International Settlements",
        "https://data.bis.org/help/legal",
    ),
    "boe": Terms(
        "Bank of England",
        "yes",
        "Database: Open Government Licence, some exchange rates excluded. The yield curve files "
        "refer to the general terms, which are narrower, so ask before you redistribute those.",
        "Source: Bank of England",
        "https://www.bankofengland.co.uk/legal",
    ),
    "bundesbank": Terms(
        "Deutsche Bundesbank",
        "yes",
        "Free, also commercially, if the source is named and the values are unchanged.",
        "Source: Deutsche Bundesbank",
        "https://www.bundesbank.de/en/homepage/user-information/"
        "terms-of-use-regarding-the-reuse-of-escb-statistics-621188",
    ),
    "cftc": Terms(
        "U.S. Commodity Futures Trading Commission",
        "yes",
        "Public domain. The CFTC asks to be named.",
        "Source: CFTC, Commitments of Traders",
        "https://www.cftc.gov/WebPolicy/index.htm",
    ),
    "ecb": Terms(
        "European Central Bank",
        "yes",
        "Free, also commercially, if the source is named and the values are unchanged.",
        "Source: ECB statistics",
        "https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/"
        "html/usage_policy.en.html",
    ),
    "imf": Terms(
        "International Monetary Fund",
        "ask",
        "Reuse with credit is allowed, but commercial reuse needs a yes from copyright@imf.org "
        "first. Bulk download by a program needs permission too.",
        "Source: International Monetary Fund",
        "https://www.imf.org/en/about/copyright-and-terms",
    ),
    "mof": Terms(
        "Ministry of Finance, Japan",
        "yes",
        "Public Data License 1.0: commercial use is allowed with the source named.",
        "Source: Ministry of Finance, Japan",
        "https://www.mof.go.jp/english/about_mof/notice/index.html",
    ),
    "oecd": Terms(
        "OECD",
        "yes",
        "Any use, also commercial, with credit. Parts may belong to others. Read in a stored "
        "copy of March 2024, because the present page could not be read.",
        "Source: OECD",
        "https://www.oecd.org/en/about/terms-conditions.html",
    ),
    "rba": Terms(
        "Reserve Bank of Australia",
        "yes",
        "Financial data may be used commercially, without implying endorsement. Tell customers "
        "that the data is free at the RBA if you charge for access.",
        "Source: Reserve Bank of Australia",
        "https://www.rba.gov.au/copyright/",
    ),
    "snb": Terms(
        "Swiss National Bank",
        "no",
        "Allowed for non-commercial purposes only. At work, use oecd.yield-10y for Switzerland.",
        "Source: Swiss National Bank",
        "https://www.snb.ch/en/srv/disclaimer_copyright",
    ),
    "tesouro": Terms(
        "Tesouro Nacional, Brazil",
        "yes",
        "Open Database License: name the source, and share a database made from it alike.",
        "Source: Tesouro Nacional, ODbL",
        "https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3",
    ),
    "treasury": Terms(
        "U.S. Department of the Treasury",
        "yes",
        "A work of the US government, so free of copyright in the US. No page with terms for "
        "these files was found.",
        "Source: U.S. Department of the Treasury",
        "https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics",
    ),
    "worldbank": Terms(
        "The World Bank",
        "yes",
        "CC BY 4.0 unless an indicator says otherwise in its description.",
        "Source: The World Bank, CC BY 4.0",
        "https://www.worldbank.org/ext/en/legal/terms-conditions/datasets",
    ),
    "yahoo": Terms(
        "Yahoo Finance",
        "no",
        "The terms forbid automated collection and any commercial purpose without written "
        "permission (sections 2(d), 2(e) and 2(h)).",
        "Prices: Yahoo Finance",
        "https://legal.yahoo.com/xw/en/yahoo/terms/otos/index.html",
    ),
}


@lru_cache(maxsize=1)
def catalogue() -> dict[str, Series]:
    """Every ready-made series by its id."""
    with (FOLDER / "catalogue.csv").open(encoding="utf-8", newline="") as file:
        return {row["id"]: Series(**row) for row in csv.DictReader(file)}


def find(name: str) -> Series:
    """A ready-made series, or a raw one written as `source:code`."""
    known = catalogue()
    if name in known:
        return known[name]
    source, colon, code = name.partition(":")
    if colon and source in TERMS and code:
        return Series(f"{source}.{code}", code, "", "", "", "", code, "", "", "raw", "")
    close = [i for i in known if name.lower() in i][:8]
    hint = f" Did you mean {', '.join(close)}?" if close else " See feeders.search()."
    raise FeedError(f"no series {name!r}.{hint}")


def search(words: str = "", source: str = "") -> list[Series]:
    """Ready-made series whose id, name, group or note holds every word."""
    wanted = words.lower().split()
    return [
        s
        for s in catalogue().values()
        if (not source or s.source == source)
        and all(w in f"{s.id} {s.name} {s.group} {s.note}".lower() for w in wanted)
    ]
