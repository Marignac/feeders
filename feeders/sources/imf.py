"""International Monetary Fund, SDMX 3.0 interface.

Codes: `AGENCY/DATASET?DIMENSION=VALUE&...`, with every dimension except the country fixed.
The IMF forbids bulk downloads without permission, so the countries have to be named.
"""

from __future__ import annotations

import csv
import io
import itertools
import json
from datetime import date

from feeders.catalogue import Series
from feeders.core import FeedError, Row, iso3, period_end, split_code
from feeders.web import fetch

API = "https://api.imf.org/external/sdmx/3.0/"


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    dataset, chosen = split_code(series.code)
    agency, slash, name = dataset.partition("/")
    if not slash or not chosen:
        raise FeedError(f"not an IMF code: {series.code!r}")
    # A code that names COUNTRY is trade seen from the other side, or a world price.
    place = "COUNTRY"
    if "COUNTRY" in chosen:
        place = "COUNTERPART_COUNTRY" if areas else "COUNTRY"
    if place not in chosen:
        if not areas:
            raise FeedError(
                f"{series.id}: name the countries, such as areas=['CHE', 'USA']. "
                "The IMF does not allow bulk downloads"
            )
        chosen[place] = ["G163" if a == "EMU" else a for a in areas]
    query = "&".join(f"c%5B{d}%5D={','.join(v)}" for d, v in chosen.items())
    if start.year > 1:
        query += f"&c%5BTIME_PERIOD%5D=ge:{start.year}"
    content = fetch(f"{API}data/dataflow/{agency}/{name}/~/*?{query}", "text/csv")
    varying = [d for d, v in chosen.items() if len(v) > 1 and d != place]
    kinds: dict[tuple[str, str], list[str]] = {}
    rows = []
    for line in csv.DictReader(io.StringIO(content.decode("utf-8-sig"))):
        if not line.get("OBS_VALUE"):
            continue  # An unknown key is answered with one empty row.
        area, item = iso3(line[place]), ".".join(line[d] for d in varying)
        # The columns before the period say which series a value belongs to.
        kind = [line[c] for c in itertools.takewhile("TIME_PERIOD".__ne__, line)]
        if kinds.setdefault((area, item), kind) != kind:
            raise FeedError(f"{series.id}: more than one series for {area}. Fix every dimension")
        # SCALE only says how the IMF displays a value. OBS_VALUE is in full units.
        rows.append(
            Row(
                series.id,
                area,
                item,
                period_end(line["TIME_PERIOD"]),
                float(line["OBS_VALUE"]),
                series.unit,
                "imf",
            )
        )
    return rows


def available() -> list[tuple[str, str]]:
    answer = json.loads(fetch(f"{API}structure/dataflow/*/*/~?detail=allstubs", "application/json"))
    return sorted(
        (f"{d['agencyID']}/{d['id']}", d["name"].strip())
        for d in answer["data"]["dataflows"]
        if "VINTAGE" not in d["id"]  # Old editions, about as many as the datasets.
    )


def dimensions(dataset: str) -> dict[str, dict[str, str]]:
    agency, _, name = dataset.partition("/")
    answer = json.loads(
        fetch(
            f"{API}structure/dataflow/{agency}/{name}/~?references=all&detail=referencepartial",
            "application/json",
        )
    )["data"]
    lists = {
        c["id"]: {code["id"]: code["name"] for code in c.get("codes", [])}
        for c in answer["codelists"]
    }
    parts = answer["dataStructures"][0]["dataStructureComponents"]
    used = {
        concept["id"]: concept.get("coreRepresentation", {}).get("enumeration", "")
        for scheme in answer.get("conceptSchemes", [])
        for concept in scheme.get("concepts", [])
    }
    found = {}
    for dimension in parts["dimensionList"]["dimensions"]:
        own = dimension.get("localRepresentation", {}).get("enumeration", "")
        # The end of an address such as urn:...Codelist=IMF:CL_INDEX_TYPE(1.0) is the list.
        link = own or used.get(dimension["conceptIdentity"].rpartition(".")[2], "")
        found[dimension["id"]] = lists.get(link.rpartition(":")[2].partition("(")[0], {})
    return found
