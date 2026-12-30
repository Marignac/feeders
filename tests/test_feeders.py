"""Offline tests. Every figure in here is made up."""

from __future__ import annotations

import csv
import io
import json
import re
import subprocess
import sys
import urllib.error
import zipfile
from datetime import date
from pathlib import Path

import pytest

import feeders
from feeders import FeedError, web
from feeders.core import number, period_end, split_code, without_gaps
from feeders.sources import _sdmx, bis, boe, cftc, imf, news, oecd, rba, snb, treasury, worldbank

ROOT = Path(__file__).parents[1]
SOURCES = "bis boe bundesbank cftc ecb imf mof oecd rba snb tesouro treasury worldbank".split()


@pytest.fixture(autouse=True)
def quiet():
    feeders._warned.update(feeders.TERMS)


@pytest.fixture
def web_answers(monkeypatch):
    """Answer each request with the text whose key is in the address. Returns the addresses."""
    import importlib

    asked: list[str] = []

    def use(answers: dict[str, str | bytes]) -> list[str]:
        def fetch(url: str, accept: str = "") -> bytes:
            asked.append(url)
            for part, content in answers.items():
                if part in url:
                    return content.encode() if isinstance(content, str) else content
            raise AssertionError(f"unexpected request: {url}")

        for name in (*SOURCES, "news"):
            monkeypatch.setattr(importlib.import_module(f"feeders.sources.{name}"), "fetch", fetch)
        return asked

    return use


def zipped(name: str, content: bytes | str) -> bytes:
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w") as bundle:
        bundle.writestr(name, content)
    return file.getvalue()


def workbook(sheet: str, lines: list[dict[str, str]]) -> bytes:
    main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    office = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    package = "http://schemas.openxmlformats.org/package/2006/relationships"
    cells = "".join(
        f'<row r="{n}">'
        + "".join(
            f'<c r="{column}{n}" t="inlineStr"><is><t>{text}</t></is></c>'
            for column, text in line.items()
        )
        + "</row>"
        for n, line in enumerate(lines, 1)
    )
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w") as book:
        book.writestr(
            "xl/workbook.xml",
            f'<workbook xmlns="{main}" xmlns:r="{office}"><sheets>'
            f'<sheet name="{sheet}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        book.writestr(
            "xl/_rels/workbook.xml.rels",
            f'<Relationships xmlns="{package}"><Relationship Id="rId1" '
            'Target="worksheets/sheet1.xml"/></Relationships>',
        )
        book.writestr(
            "xl/worksheets/sheet1.xml",
            f'<worksheet xmlns="{main}"><sheetData>{cells}</sheetData></worksheet>',
        )
    return file.getvalue()


# The parts that all sources share


@pytest.mark.parametrize(
    ("text", "day"),
    [
        ("2024", date(2024, 12, 31)),
        ("2024-Q1", date(2024, 3, 31)),
        ("2024Q4", date(2024, 12, 31)),
        ("2024M02", date(2024, 2, 29)),
        ("2023-M02", date(2023, 2, 28)),
        ("2024-11", date(2024, 11, 30)),
        ("2024-11-05", date(2024, 11, 5)),
    ],
)
def test_periods_end_on_their_last_day(text, day):
    assert period_end(text) == day


@pytest.mark.parametrize("text", ["2024-13", "2024-02-30", "24", "2024-Q5", ""])
def test_unknown_periods_are_refused(text):
    with pytest.raises(FeedError):
        period_end(text)


def test_only_known_words_mean_no_value():
    assert [number(t) for t in ("", "..", "NaN", " 1.5 ", "-0.25")] == [
        None,
        None,
        None,
        1.5,
        -0.25,
    ]
    with pytest.raises(FeedError):
        number("12,5")


def test_a_zero_between_large_values_is_a_gap_but_a_fall_to_zero_is_not():
    def days(*values):
        return {date(2024, n, 1): v for n, v in enumerate(values, 1)}

    assert list(without_gaps(days(6.5, 0, 7)).values()) == [6.5, 7]
    assert list(without_gaps(days(1.5, 0.5, 0, 0, 0.25)).values()) == [1.5, 0.5, 0, 0, 0.25]


@pytest.mark.parametrize("code", ["A?FREQ", "A?FREQ=", "A?FREQ=*", "A?freq=M", "A?F=M;N"])
def test_codes_with_wildcards_or_odd_signs_are_refused(code):
    with pytest.raises(FeedError):
        split_code(code)


def test_the_catalogue_is_sound():
    series = list(feeders.catalogue().values())
    assert len(series) == len({s.id for s in series}) > 100
    for s in series:
        assert s.source in feeders.TERMS and s.code and s.unit and s.name
        assert s.freq in "DWMQA" and s.status in ("used", "extra") and s.zero in ("", "missing")
        assert (ROOT / "docs" / f"{s.source}.md").exists()
    assert {t.work for t in feeders.TERMS.values()} == {"yes", "ask", "no"}


@pytest.mark.parametrize(
    ("words", "name"),
    [
        ("inflation", "bis.cpi"),
        ("exchange rate", "bis.fx"),
        ("government bond", "treasury.curve"),
        ("policy rate", "boe.bank-rate"),
        ("positioning", "cftc.financial"),
        ("stock", "imf.equities"),
        ("oil", "worldbank.commodities"),
    ],
)
def test_search_finds_series_by_everyday_words(words, name):
    assert name in {s.id for s in feeders.search(words)}


def test_the_guides_show_the_present_catalogue():
    command = [sys.executable, str(ROOT / "scripts/update_docs.py"), "--check"]
    assert subprocess.run(command, capture_output=True).returncode == 0


def test_the_command_line_starts_without_any_extra_package():
    command = [sys.executable, "-S", "-m", "feeders", "search", "inflation"]
    done = subprocess.run(command, capture_output=True, text=True, cwd=ROOT)
    assert done.returncode == 0 and done.stderr == ""


# get()

CURVE = "Date,10 Yr,1.5 Month\n01/03/2025,4.5,\n01/02/2025,4.4,4.1\n"


def test_get_sorts_cuts_the_range_and_names_maturities(web_answers):
    web_answers({"": CURVE})
    rows = feeders.get("treasury.curve", "US", "2025-01-01", "2025-12-31")
    assert [(r.area, r.item, r.date.day, r.value) for r in rows] == [
        ("USA", "1.5M", 2, 4.1),
        ("USA", "10Y", 2, 4.4),
        ("USA", "10Y", 3, 4.5),
    ]
    assert len(feeders.get("treasury.curve", None, "2025-01-03", "2025-01-03")) == 1


def test_an_empty_answer_is_an_error_and_a_missing_country_a_warning(web_answers):
    web_answers({"": CURVE})
    with pytest.raises(FeedError, match="no values"):
        feeders.get("treasury.curve", ["CHE"], "2025-01-01", "2025-12-31")
    with pytest.warns(UserWarning, match="CHE"):
        feeders.get("treasury.curve", ["USA", "CHE"], "2025-01-01", "2025-12-31")


def test_two_values_for_one_day_are_an_error(web_answers):
    web_answers({"": CURVE + "01/02/2025,4.9,4.9\n"})
    with pytest.raises(FeedError, match="two values"):
        feeders.get("treasury.curve", None, "2025-01-01", "2025-12-31")


def test_a_changed_file_is_reported_as_such(web_answers):
    web_answers({"": "Title\nnothing\nuseful\n"})
    with pytest.raises(FeedError, match="changed its form"):
        feeders.get("rba.curve")


def test_wrong_names_and_ranges():
    with pytest.raises(FeedError, match="Did you mean .*bis.reer"):
        feeders.get("reer")
    with pytest.raises(FeedError, match="before it starts"):
        feeders.get("bis.reer", None, "2025-01-01", "2024-01-01")
    with pytest.raises(FeedError, match="no source"):
        feeders.available("fred")


def test_restricted_sources_warn_once(web_answers):
    web_answers({"": workbook("Interest_Rates", [{"B": "R10"}, {"A": "45000", "B": "0.5"}])})
    feeders._warned.discard("snb")
    with pytest.warns(UserWarning, match="non-commercial"):
        feeders.get("snb.yield-10y")
    assert "snb" in feeders._warned


def test_save_writes_what_was_read(web_answers, tmp_path):
    web_answers({"": CURVE})
    rows = feeders.get("treasury.curve", None, "2025-01-01", "2025-12-31")
    feeders.save(rows, tmp_path / "x.csv")
    with (tmp_path / "x.csv").open(encoding="utf-8-sig", newline="") as file:
        lines = list(csv.DictReader(file))
    assert len(lines) == 3 and lines[0]["value"] == "4.1" and lines[0]["date"] == "2025-01-02"


# Each source


def world_bank(*lines, pages=1):
    rows = [
        {
            "indicator": {"id": i},
            "country": {"id": c[:2]},
            "countryiso3code": c,
            "date": y,
            "value": v,
        }
        for i, c, y, v in lines
    ]
    return json.dumps([{"pages": pages}, rows])


def test_worldbank_combines_two_indicators(web_answers):
    asked = web_answers(
        {
            "DECT": world_bank(
                ("DT.DOD.DECT.CD", "BRA", "1960", None), ("DT.DOD.DECT.CD", "BRA", "2024", 50)
            ),
            "GDP": world_bank(
                ("NY.GDP.MKTP.CD", "BRA", "1960", 1), ("NY.GDP.MKTP.CD", "BRA", "2024", 200)
            ),
        }
    )
    [row] = feeders.get("worldbank.external-debt-gdp", ["BR"])
    assert (row.area, row.date, row.value) == ("BRA", date(2024, 12, 31), 25)
    assert "country/BRA/" in asked[0] and "date=1960:" in asked[0]


def test_worldbank_refuses_an_answer_with_only_the_latest_years(web_answers):
    web_answers(
        {"": world_bank(("SP.POP.TOTL", "CHE", "2021", 9), ("SP.POP.TOTL", "CHE", "2022", 9))}
    )
    with pytest.raises(FeedError, match="only some of the years"):
        feeders.get("worldbank.population")


def test_worldbank_leaves_out_somalia_and_foreign_answers(web_answers):
    code = "GC.DOD.TOTL.GD.ZS"
    web_answers({"": world_bank((code, "SOM", "1960", 9e5), (code, "CHE", "2024", 20))})
    assert {r.area for r in feeders.get("worldbank.debt-central")} == {"CHE"}
    web_answers({"": world_bank(("OTHER", "CHE", "1960", 1))})
    with pytest.raises(FeedError, match="another series"):
        feeders.get("worldbank.debt-central")


def test_pink_sheet_reads_units_and_drops_gaps(web_answers):
    lines = [
        {"A": "Monthly"},
        {"B": "Gold *", "C": "Rice"},
        {"B": "($/oz)", "C": "($/mt)"},
        {"A": "2024M01", "B": "2000", "C": "0"},
        {"A": "2024M02", "B": "2100", "C": "…"},
    ]
    web_answers({"": workbook("Monthly Prices", lines)})
    rows = feeders.get("worldbank.commodities")
    assert [(r.item, r.unit, r.value) for r in rows] == [
        ("Gold", "$/oz", 2000),
        ("Gold", "$/oz", 2100),
    ]


def test_bis_opens_dimensions_as_items_and_scales(web_answers):
    text = (
        "FREQ,Frequency,EER_TYPE,Type,REF_AREA,Area,Series,UNIT_MULT,2024-01,2024-02,2024-01-05\n"
        "M,Monthly,R,Real,CH,Switzerland,M:R:CH,3,1.5,,\n"
        "M,Monthly,N,Nominal,XM,Euro area,M:N:XM,,NaN,2,\n"
        "D,Daily,N,Nominal,CH,Switzerland,D:N:CH,,,,7\n"
    )
    web_answers({"WS_EER_csv_col.zip": zipped("x.csv", text)})
    rows = feeders.get("bis:WS_EER?FREQ=M")
    assert [(r.area, r.item, r.value) for r in rows] == [("CHE", "R", 1500), ("EMU", "N", 2)]
    with pytest.raises(FeedError, match="name the frequency"):
        feeders.get("bis:WS_EER")
    with pytest.raises(FeedError, match="has no COUNTRY"):
        feeders.get("bis:WS_EER?COUNTRY=CH")
    assert bis.dimensions("WS_EER")["EER_TYPE"] == {"R": "Real", "N": "Nominal"}
    web_answers({"": b"<html>"})
    with pytest.raises(FeedError, match="not readable"):
        feeders.get("bis.reer")


IMF = "COUNTRY,INDICATOR,FREQUENCY,TIME_PERIOD,OBS_VALUE\n"


def test_imf_needs_countries_and_one_series_each(web_answers):
    asked = web_answers({"": IMF + "G163,LUR,A,2024,6.5\nCHE,LUR,A,2024,2.5\n"})
    rows = feeders.get("imf.unemployment-outlook", ["EMU", "CH"], "2020-01-01")
    assert [(r.area, r.value) for r in rows] == [("CHE", 2.5), ("EMU", 6.5)]
    assert "c%5BCOUNTRY%5D=G163,CHE" in asked[0] and "ge:2020" in asked[0]
    with pytest.raises(FeedError, match="name the countries"):
        feeders.get("imf.gdp-growth")
    web_answers({"": IMF + "CHE,LUR,A,2024,2\nCHE,LUR,M,2025,3\n"})
    with pytest.raises(FeedError, match="more than one series"):
        feeders.get("imf:IMF.RES/WEO?INDICATOR=LUR", ["CHE"])


def test_sdmx_csv_names_maturities_and_refuses_mixed_series(web_answers):
    web_answers(
        {"": "KEY,REF_AREA,DATA_TYPE_FM,TIME_PERIOD,OBS_VALUE\na,U2,PY_10Y,2024-01-02,3.5\n"}
    )
    [row] = feeders.get("ecb.curve-aaa")
    assert (row.area, row.item, row.value) == ("EMU", "10Y", 3.5)
    mixed = "REF_AREA,MEASURE,TIME_PERIOD,OBS_VALUE\nCHE,A,2024-01,1\nCHE,B,2024-02,2\n"
    web_answers({"": mixed})
    with pytest.raises(FeedError, match="more than one series"):
        feeders.get("oecd.yield-10y")


def test_oecd_leaves_out_brazil(web_answers):
    web_answers({"": "REF_AREA,TIME_PERIOD,OBS_VALUE\nBRA,2024-01,1\nCHE,2024-01,2\n"})
    assert {r.area for r in feeders.get("oecd.yield-10y")} == {"CHE"}


def test_bundesbank_uses_semicolons(web_answers):
    web_answers(
        {
            "": "KEY;BBK_SEIS_MATURITY;TIME_PERIOD;OBS_VALUE\n"
            "a;R10XX;2024-01-02;2.5\nb;R02XX;2024-01-02;\n"
        }
    )
    [row] = feeders.get("bundesbank.curve")
    assert (row.area, row.item, row.value) == ("DEU", "10Y", 2.5)


def test_treasury_asks_for_each_year_and_skips_discount_rates(web_answers):
    asked = web_answers(
        {"": "Date,4 WEEKS BANK DISCOUNT,4 WEEKS COUPON EQUIVALENT\n01/02/2024,5,5.1\n"}
    )
    rows = treasury.read(
        feeders.catalogue()["treasury.bills"], [], date(2024, 1, 1), date(2025, 2, 1)
    )
    assert len(asked) == 2 and {(r.item, r.value) for r in rows} == {("4W", 5.1)}


def test_bank_of_england_database_and_curve(web_answers):
    asked = web_answers({"": "DATE,IUDSNPY,IUDMNPY,IUDLNPY\n02 Jan 2024,3.5,,4.5\n"})
    rows = feeders.get("boe.par-yields", None, "2024-01-01", "2024-01-31")
    assert [(r.item, r.value) for r in rows] == [("20Y", 4.5), ("5Y", 3.5)]
    assert "Datefrom=01/Jan/2024" in asked[0]
    sheet = workbook(
        "4. spot curve", [{"A": "years:", "B": "0.5", "C": "1"}, {"A": "45293", "B": "5", "C": "4"}]
    )
    web_answers({"": zipped("GLC Nominal daily.xlsx", sheet)})
    [row] = boe.read(feeders.catalogue()["boe.curve"], [], date.min, date.max)
    assert (row.date, row.item, row.value) == (date(2024, 1, 2), "1Y", 4)
    web_answers({"": "<html>error</html>"})
    with pytest.raises(FeedError):
        feeders.get("boe:WRONG")


def test_japan_joins_the_history_with_the_present_month(web_answers):
    head = "Interest Rate,,(Unit : %)\nDate,1Y,40Y\n"
    web_answers(
        {
            "historical": head + "2024/11/29,0.5,-\n",
            "jgbcme.csv": head + "2024/12/2,0.6,2.5\n",
        }
    )
    assert [(r.item, r.date.month, r.value) for r in feeders.get("mof.curve")] == [
        ("1Y", 11, 0.5),
        ("1Y", 12, 0.6),
        ("40Y", 12, 2.5),
    ]


def test_australia_picks_the_columns_of_the_curve(web_answers):
    text = "F2\nTitle,a,b\nUnits,Per cent,Index\nSeries ID,FCMYGBAG10D,OTHER\n02-Jan-2024,4.1,100\n"
    web_answers({"": text})
    assert [(r.item, r.value) for r in feeders.get("rba.curve")] == [("10Y", 4.1)]
    assert {r.unit for r in feeders.get("rba:f2-data.csv")} == {"Per cent", "Index"}
    page = (
        '<a href="/statistics/tables/xls/f1.xlsx">Rates – F1</a>'
        '<a href="/statistics/tables/csv/f1.csv?v=1">Data</a>'
    )
    web_answers({"": page})
    assert rba.available() == [("f1.csv", "Rates – F1")]


def test_switzerland_is_not_misled_by_the_line_that_explains_the_names(web_answers):
    lines = [
        {"A": "R10", "B": "Ten years"},
        {"B": "R1", "C": "R10"},
        {"A": "45293", "B": "9", "C": "0.5"},
    ]
    web_answers({"": workbook("Interest_Rates", lines)})
    [row] = snb.read(feeders.catalogue()["snb.yield-10y"], [], date.min, date.max)
    assert (row.date, row.value) == (date(2024, 1, 2), 0.5)
    lines[2]["C"] = "45293"
    web_answers({"": workbook("Interest_Rates", lines)})
    with pytest.raises(FeedError, match="not a yield"):
        feeders.get("snb.yield-10y")


def test_brazil_takes_the_bond_closest_to_ten_years(web_answers):
    bond = "Tesouro Prefixado com Juros Semestrais"
    text = (
        "Tipo Titulo;Data Vencimento;Data Base;Taxa Compra Manha\n"
        f"{bond};01/01/2027;02/01/2024;10,5\n{bond};01/01/2033;02/01/2024;11,5\n"
        f"{bond};01/01/2034;03/01/2024;0,00\nTesouro Selic;01/01/2034;02/01/2024;0,1\n"
    )
    web_answers({"": text.encode("latin-1")})
    [row] = feeders.get("tesouro.yield-10y")
    assert (row.date, row.value) == (date(2024, 1, 2), 11.5)


def test_cftc_nets_the_groups_and_dates_the_publication(web_answers):
    columns = sorted({c for pair in cftc.GROUPS["6dca-aqww"].values() for c in pair})
    head = [
        "cftc_contract_market_code",
        "report_date_as_yyyy_mm_dd",
        "changed",
        "open_interest_all",
        *columns,
    ]

    def line(code, day, changed, *values):
        return ",".join([code, day + "T00:00:00.000", changed, "100", *map(str, values)])

    numbers = [10, 20, 30, 5, 1, 2]  # commercial, noncommercial, small, each long then short
    text = "\n".join(
        [
            ",".join(head),
            line("13874A", "2021-01-05", "2022-09-13T01:00:00", *numbers),
            line("13874A", "2024-01-02", "2024-01-05T20:30:00", *numbers),
            line("13874A", "1990-01-02", "2022-09-13T01:00:00", -1, 2, 3, 4, 5, 6),
            line("099741", "1998-01-06", "2022-09-13T01:00:00", *numbers),
        ]
    )
    asked = web_answers({"": text})
    with pytest.warns(UserWarning, match="6E"):
        rows = feeders.get("cftc.legacy", ["ES", "6E"], "1986-01-01")
    net = {r.date.year: r for r in rows if r.item == "noncommercial.net"}
    long, short = (columns.index(c) for c in cftc.GROUPS["6dca-aqww"]["noncommercial"])
    assert net[2024].value == numbers[long] - numbers[short] and set(net) == {2021, 2024}
    assert net[2024].published == date(2024, 1, 5) and net[2021].published is None
    assert "13874A" in asked[0]
    with pytest.raises(FeedError, match="no such market"):
        feeders.get("cftc.legacy", ["x' or 1=1"])


def test_news_survives_one_broken_feed(monkeypatch):
    from datetime import datetime, timezone
    from email.utils import format_datetime

    now = format_datetime(datetime.now(timezone.utc))
    good = (
        f"<rss><item><title>Rate &amp;amp; path</title><link>https://a</link><pubDate>{now}</pubDate>"
        "</item><item><title>No date</title></item></rss>"
    )

    def fetch(url):
        if "snb" in url:
            raise FeedError("down")
        return good.encode()

    monkeypatch.setattr(news, "fetch", fetch)
    found = feeders.news()
    assert len(found) == 3 and found[0].title == "Rate & path"


def test_yahoo_needs_symbols():
    with pytest.raises(FeedError, match="name the symbols"):
        feeders.get("yahoo.prices")


def test_xml_that_could_expand_without_end_is_refused():
    with pytest.raises(FeedError, match="entities"):
        _sdmx.parse(b'<!DOCTYPE a [<!ENTITY b "c">]><a>&b;</a>')


@pytest.mark.parametrize(
    ("module", "code"),
    [
        (imf, "WEO"),
        (oecd, "a/b/../c"),
        (rba, "../x.csv"),
        (boe, "A&B"),
        (worldbank, "SP.POP?x=1"),
    ],
)
def test_codes_cannot_change_the_address(module, code):
    series = feeders.catalogue()["bis.reer"]._replace(code=code)
    with pytest.raises(FeedError):
        module.read(series, ["CHE"], date.min, date.max)


# Downloads


class Answer(io.BytesIO):
    headers: dict[str, str] = {}


@pytest.fixture
def network(monkeypatch):
    calls: list[str] = []

    def use(*answers):
        steps = iter(answers)

        class Opener:
            def open(self, request, timeout):
                calls.append(request.full_url)
                step = next(steps)
                if isinstance(step, int):
                    raise urllib.error.HTTPError(request.full_url, step, "no", {}, None)
                return Answer(step)

        monkeypatch.setattr(web.urllib.request, "build_opener", lambda *a: Opener())
        monkeypatch.setattr(web.time, "sleep", lambda s: None)
        web._kept.clear()
        return calls

    yield use
    web._kept.clear()


def test_only_listed_hosts_over_https(network):
    calls = network()
    for url in (
        "http://data.bis.org/x",
        "https://example.com/",
        "https://data.bis.org@example.com/",
    ):
        with pytest.raises(FeedError, match="not a listed host"):
            web.fetch(url)
    assert calls == []


def test_a_busy_server_is_asked_again_and_the_answer_is_kept(network):
    calls = network(503, b"data")
    assert web.fetch("https://data.bis.org/x") == web.fetch("https://data.bis.org/x") == b"data"
    assert len(calls) == 2


def test_a_missing_page_is_not_asked_again(network):
    calls = network(404)
    with pytest.raises(FeedError, match="404"):
        web.fetch("https://data.bis.org/x")
    assert len(calls) == 1


def test_a_file_over_the_limit_is_refused(network, monkeypatch):
    network(b"12345")
    monkeypatch.setattr(web, "LIMIT", 4)
    with pytest.raises(FeedError, match="more than"):
        web.fetch("https://data.bis.org/x")


def test_every_address_in_the_code_is_a_listed_host():
    for path in (ROOT / "feeders/sources").glob("*.py"):
        code = re.sub(
            r'^(""".*?""")|#.*?$', "", path.read_text(encoding="utf-8"), flags=re.S | re.M
        )
        hosts = set(re.findall(r"https://([\w.-]+)/", code))
        # This one is only shown to the reader.
        assert hosts <= web.HOSTS | {"data.snb.ch"}, path.name
