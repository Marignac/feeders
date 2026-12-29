"""Press releases of central banks, from their RSS feeds."""

from __future__ import annotations

import html
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import NamedTuple

from feeders.core import FeedError
from feeders.sources._sdmx import parse
from feeders.web import fetch

FEEDS = {
    "Federal Reserve": "https://www.federalreserve.gov/feeds/press_all.xml",
    "ECB": "https://www.ecb.europa.eu/rss/press.html",
    "Bank of England": "https://www.bankofengland.co.uk/rss/news",
    "SNB": "https://www.snb.ch/public/rss/en/pressrel",
}


class Headline(NamedTuple):
    source: str
    time: datetime
    title: str
    link: str


def read(days: int) -> list[Headline]:
    found, failed = [], []
    oldest = datetime.now(timezone.utc) - timedelta(days=days)
    for source, url in FEEDS.items():
        try:
            found += [h for h in _feed(source, fetch(url)) if h.time >= oldest]
        except FeedError as error:
            failed.append(str(error))
    if len(failed) == len(FEEDS):
        raise FeedError(f"no feed delivered: {'; '.join(failed)}")
    return sorted(found, key=lambda h: h.time, reverse=True)


def _feed(source: str, content: bytes) -> list[Headline]:
    found = []
    for node in parse(content).iter():
        if node.tag.rpartition("}")[2] != "item":
            continue
        fields = {c.tag.rpartition("}")[2]: (c.text or "").strip() for c in node}
        try:
            if "pubDate" in fields:
                when = parsedate_to_datetime(fields["pubDate"])
            else:
                when = datetime.fromisoformat(fields["date"].replace("Z", "+00:00"))
        except (KeyError, ValueError, TypeError):
            continue  # Without a date it cannot be placed.
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        title = " ".join(html.unescape(fields.get("title", "")).split())
        found.append(Headline(source, when, title, fields.get("link", "")))
    return found
