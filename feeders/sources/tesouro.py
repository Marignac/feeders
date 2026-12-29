"""Tesouro Nacional, Brazil: the fixed-rate bond closest to ten years."""

from __future__ import annotations

import csv
import io
import json
from datetime import date, datetime

from feeders.catalogue import Series
from feeders.core import FeedError, Row, number
from feeders.web import fetch

SITE = "https://www.tesourotransparente.gov.br/ckan/"
FILE = (
    "dataset/df56aa42-484a-4a59-8184-7676580c81e3/resource/"
    "796d2059-14e9-44e3-80c9-2d9e30b405c1/download/"
)


def read(series: Series, areas: list[str], start: date, end: date) -> list[Row]:
    if series.code != "precotaxatesourodireto.csv":
        raise FeedError("only tesouro.yield-10y is read from the Tesouro")
    text = fetch(SITE + FILE + series.code).decode("latin-1")
    nearest: dict[date, tuple[int, float]] = {}
    for line in csv.DictReader(io.StringIO(text), delimiter=";"):
        if line["Tipo Titulo"] != "Tesouro Prefixado com Juros Semestrais":
            continue
        day = datetime.strptime(line["Data Base"], "%d/%m/%Y").date()
        due = datetime.strptime(line["Data Vencimento"], "%d/%m/%Y").date()
        value = number(line["Taxa Compra Manha"].replace(",", "."))
        distance = abs((due - day).days - 3652)
        # A yield of zero stands for a day without an offer.
        if value and (day not in nearest or distance < nearest[day][0]):
            nearest[day] = distance, value
    return [
        Row(series.id, "BRA", "10Y", day, value, series.unit, "tesouro")
        for day, (_, value) in nearest.items()
    ]


def available() -> list[tuple[str, str]]:
    answer = json.loads(fetch(f"{SITE}api/3/action/package_search?rows=500").decode("utf-8"))
    return sorted((p["name"], p["title"]) for p in answer["result"]["results"])
