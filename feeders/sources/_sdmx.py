"""Shared by the sources that follow SDMX, the statistics standard of the ECB, OECD and others."""

from __future__ import annotations

import csv
import io
import itertools
import re
from collections.abc import Iterator
from xml.etree import ElementTree

from feeders.core import FeedError, Row, iso3, number, period_end

_TENOR = re.compile(r"PY_(\d+)Y|R(\d\d)XX")


def parse(content: bytes) -> ElementTree.Element:
    """XML without the declarations that could make it expand without end."""
    text = content.decode("utf-8-sig")
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise FeedError("the file declares its own entities")
    try:
        # As text, a declared encoding would be refused, so the declaration goes.
        return ElementTree.fromstring(re.sub(r"^\s*<\?xml[^>]*\?>", "", text))
    except ElementTree.ParseError as error:
        raise FeedError(f"not readable XML: {error}") from error


def _tag(node: ElementTree.Element) -> str:
    return node.tag.rpartition("}")[2]


def _name(node: ElementTree.Element) -> str:
    names = {
        child.get("{http://www.w3.org/XML/1998/namespace}lang", "en"): child.text or ""
        for child in node
        if _tag(child) == "Name"
    }
    return " ".join((names.get("en") or next(iter(names.values()), "")).split())


def dataflows(content: bytes) -> list[tuple[str, str]]:
    """(code, name) of every dataset, with the agency and version only where they vary."""
    return sorted(
        (
            f"{node.get('agencyID')},{node.get('id')},{node.get('version')}",
            _name(node),
        )
        for node in parse(content).iter()
        if _tag(node) == "Dataflow" and node.get("id")
    )


def dimensions(content: bytes) -> dict[str, dict[str, str]]:
    """Dimensions in the order of the key, each with its codes, from a full structure file."""
    root = parse(content)
    lists: dict[str, dict[str, str]] = {}
    for node in root.iter():
        if _tag(node) == "Codelist":
            lists[node.get("id", "")] = {
                c.get("id", ""): _name(c) for c in node if _tag(c) == "Code"
            }
    concepts: dict[str, str] = {}
    for node in root.iter():
        if _tag(node) == "Concept":
            for ref in node.iter():
                if _tag(ref) == "Ref" and ref.get("class") == "Codelist":
                    concepts[node.get("id", "")] = ref.get("id", "")
    found: dict[str, dict[str, str]] = {}
    for node in root.iter():
        if _tag(node) == "DimensionList":
            for dimension in node:
                if _tag(dimension) != "Dimension":
                    continue
                name = dimension.get("id", "")
                used = next(
                    (
                        ref.get("id", "")
                        for ref in dimension.iter()
                        if _tag(ref) == "Ref" and ref.get("class") == "Codelist"
                    ),
                    concepts.get(name, ""),
                )
                found[name] = lists.get(used, {})
            break
    if not found:
        raise FeedError("the source describes no dimensions for this dataset")
    return found


def rows(
    content: bytes, series: str, unit: str, source: str, item: str, delimiter: str = ","
) -> Iterator[Row]:
    """Rows of an SDMX file in CSV form. Without an `item`, a mixed answer is an error."""
    lines = csv.DictReader(io.StringIO(content.decode("utf-8-sig")), delimiter=delimiter)
    seen: dict[str, tuple[str, ...]] = {}
    for line in lines:
        value = number(line["OBS_VALUE"] or "")
        if value is None:
            continue
        area = iso3(line.get("REF_AREA") or line.get("BBK_STD_REF_AREA") or "")
        name = line[item] if item else ""
        if match := _TENOR.fullmatch(name):
            name = f"{int(match[1] or match[2])}Y"
        if not item:
            # The columns up to the period say which series a value belongs to.
            before = itertools.takewhile("TIME_PERIOD".__ne__, line)
            key = tuple(line[c] or "" for c in before)
            if seen.setdefault(area, key) != key:
                raise FeedError(f"{series}: the code covers more than one series")
        yield Row(series, area, name, period_end(line["TIME_PERIOD"]), value, unit, source)
