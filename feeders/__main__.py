"""Use from a terminal:

python -m feeders search inflation
python -m feeders get bis.reer CHE USA --start 2020-01-01 --save reer.csv
python -m feeders available imf price
python -m feeders dimensions bis WS_EER
python -m feeders news
python -m feeders check
"""

from __future__ import annotations

import argparse
import sys
import warnings
from datetime import date, timedelta

import feeders


def _check(sources: list[str]) -> int:
    """Ask every ready-made series for recent values. Yahoo only if named."""
    failed = 0
    names = sources or [s for s in feeders.TERMS if s != "yahoo"]
    for series in feeders.catalogue().values():
        if series.source not in names:
            continue
        areas = {
            "imf": ["USA", "CHE", "BRA", "DEU"],
            "yahoo": ["^GSPC"],
        }.get(series.source)
        if series.id == "imf.commodities":
            areas = None
        years = {"A": 8, "Q": 4, "D": 1}.get(series.freq, 2)
        try:
            rows = feeders.get(series.id, areas, date.today() - timedelta(days=366 * years))
            newest = max(r.date for r in rows)
            if series.group == "Government yields" and not all(-3 < r.value < 60 for r in rows):
                raise feeders.FeedError("these are not yields, so the source has changed")
            print(f"ok      {series.id:36} {len(rows):7} values, newest {newest}")
        except feeders.FeedError as error:
            failed += 1
            print(f"FAILED  {series.id:36} {error}")
    print(f"{failed} failed")
    return min(failed, 1)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="feeders", description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("search", help="find ready-made series")
    command.add_argument("words", nargs="*")
    command = commands.add_parser("get", help="download one series")
    command.add_argument("name")
    command.add_argument("areas", nargs="*")
    command.add_argument("--start")
    command.add_argument("--end")
    command.add_argument("--save", help="a CSV file to write")
    command = commands.add_parser("available", help="what else a source has")
    command.add_argument("source")
    command.add_argument("words", nargs="*")
    command = commands.add_parser("dimensions", help="the choices within a dataset")
    command.add_argument("source")
    command.add_argument("dataset")
    commands.add_parser("news", help="press releases of central banks")
    command = commands.add_parser("check", help="try every ready-made series")
    command.add_argument("sources", nargs="*")
    asked = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # Old Windows terminals lack some letters.
    warnings.simplefilter("ignore" if asked.command == "check" else "default")
    try:
        if asked.command == "check":
            return _check(asked.sources)
        if asked.command == "search":
            for s in feeders.search(" ".join(asked.words)):
                mark = " *" if s.status == "extra" else ""
                print(f"{s.id:36} {s.freq} {s.since:4}  {s.name} ({s.unit}){mark}")
            print("* ready to call, not used in our own tools yet")
        elif asked.command == "available":
            for code, name in feeders.available(asked.source, " ".join(asked.words)):
                print(f"{code:36} {name}")
        elif asked.command == "dimensions":
            for name, values in feeders.dimensions(asked.source, asked.dataset).items():
                print(f"\n{name} ({len(values)})")
                for code, text in list(values.items())[:40]:
                    print(f"  {code:24} {text}")
        elif asked.command == "news":
            for line in feeders.news():
                print(f"{line.time:%Y-%m-%d %H:%M}  {line.source:16} {line.title}\n  {line.link}")
        else:
            rows = feeders.get(asked.name, asked.areas, asked.start, asked.end)
            if asked.save:
                feeders.save(rows, asked.save)
                print(f"{len(rows)} values written to {asked.save}")
            else:
                for row in rows[-20:]:
                    print(row.date, row.area, row.item, row.value, row.unit)
                print(f"last {min(20, len(rows))} of {len(rows)} values")
            print(feeders.credit(asked.name))
    except feeders.FeedError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
