"""Downloads, from the listed hosts only. Standard library, no key.

A company proxy is picked up from Windows or from HTTPS_PROXY. Certificates come from the
operating system, so a proxy that your IT department installed there is trusted too.
"""

from __future__ import annotations

import gzip
import io
import time
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlsplit

from feeders.core import FeedError

# Read a site's terms before you add it, and write them down in feeders/catalogue.py.
HOSTS = frozenset(
    {
        "api.imf.org",
        "api.statistiken.bundesbank.de",
        "api.worldbank.org",
        "data.bis.org",
        "data-api.ecb.europa.eu",
        "home.treasury.gov",
        "publicreporting.cftc.gov",
        "sdmx.oecd.org",
        "thedocs.worldbank.org",
        "www.bankofengland.co.uk",
        "www.ecb.europa.eu",
        "www.federalreserve.gov",
        "www.mof.go.jp",
        "www.rba.gov.au",
        "www.snb.ch",
        "www.tesourotransparente.gov.br",
    }
)
LIMIT = 200_000_000  # bytes
TIMEOUT = 90  # seconds
WAITS = (3, 15)  # seconds before the second and the third attempt
KEEP = 600  # seconds for which an answer is reused within one program
_kept: dict[tuple[str, str], tuple[float, bytes]] = {}


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    """A redirect could leave the listed hosts, so it ends in an error."""

    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


def fetch(url: str, accept: str = "*/*") -> bytes:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc not in HOSTS:
        raise FeedError(f"{parts.scheme}://{parts.netloc} is not a listed host")
    now = time.monotonic()
    for key in [k for k, (when, _) in _kept.items() if now - when > KEEP]:
        del _kept[key]
    if (url, accept) in _kept:
        return _kept[url, accept][1]
    content = _download(url, accept, parts.netloc)
    if len(_kept) >= 8:
        del _kept[min(_kept, key=lambda k: _kept[k][0])]
    _kept[url, accept] = now, content
    return content


def _download(url: str, accept: str, host: str) -> bytes:
    request = urllib.request.Request(
        url, headers={"User-Agent": "feeders", "Accept": accept, "Accept-Encoding": "gzip"}
    )
    opener = urllib.request.build_opener(_NoRedirects)
    for wait in (*WAITS, None):
        try:
            with opener.open(request, timeout=TIMEOUT) as answer:
                content: bytes = answer.read(LIMIT + 1)
                if answer.headers.get("Content-Encoding") == "gzip":
                    with gzip.GzipFile(fileobj=io.BytesIO(content)) as file:
                        content = file.read(LIMIT + 1)
            if len(content) > LIMIT:
                raise FeedError(f"{host} sent more than {LIMIT} bytes")
            return content
        except urllib.error.HTTPError as error:
            problem = f"{host} answered {error.code} {error.reason}"
            if error.code != 429 and error.code < 500:
                break  # Asking again would not help.
        except (OSError, EOFError) as error:
            problem = f"{host} did not deliver: {error}"
        if wait is None:
            break
        time.sleep(wait)
    raise FeedError(problem)
