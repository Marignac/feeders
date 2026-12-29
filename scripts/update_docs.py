"""Write the terms and the tables of series into docs/. Run it after a change to the catalogue.

python scripts/update_docs.py          writes
python scripts/update_docs.py --check  only says whether something is out of date
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from feeders import TERMS, catalogue  # noqa: E402

WORK = {
    "yes": "Yes",
    "ask": "Only with permission, ask first",
    "no": "**No**",
}
FREQ = {"D": "daily", "W": "weekly", "M": "monthly", "Q": "quarterly", "A": "yearly"}


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def terms(source: str) -> str:
    t = TERMS[source]
    return (
        f"**Use at work: {WORK[t.work].strip('*')}.** {t.summary}\n\n"
        f"- Publisher: {t.publisher}\n"
        f'- Credit line: "{t.credit}, accessed" and the date. `feeders.credit(name)` writes it.\n'
        f"- [Terms]({t.link}), read on 2026-12-29. This is a reading, not legal advice."
    )


def table(source: str) -> str:
    lines = [
        "| Call it as | What | Unit | How often | Since | Status | Code at the source |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for s in catalogue().values():
        if s.source != source:
            continue
        what = s.name + (f". {s.note}" if s.note else "")
        status = "used" if s.status == "used" else "ready, not used yet"
        cells = [f"`{s.id}`", what, s.unit, FREQ[s.freq], s.since, status, f"`{s.code}`"]
        lines.append("| " + " | ".join(map(_cell, cells)) + " |")
    return "\n".join(lines)


def overview() -> str:
    lines = [
        "| Source | Guide | Ready series | Use at work | In short |",
        "| --- | --- | --- | --- | --- |",
    ]
    for source, t in TERMS.items():
        count = sum(s.source == source for s in catalogue().values())
        lines.append(
            f"| {t.publisher} | [{source}]({{docs}}{source}.md) | {count} | {WORK[t.work]} "
            f"| {_cell(t.summary)} |"
        )
    return "\n".join(lines)


def fill(text: str, source: str) -> str:
    parts = {
        "overview": overview().replace("{docs}", "docs/" if source == "README" else ""),
    }
    if source in TERMS:
        parts |= {"terms": terms(source), "series": table(source)}
    for name, content in parts.items():
        text = re.sub(
            rf"<!-- {name} -->.*?<!-- end -->",
            lambda _, name=name, content=content: f"<!-- {name} -->\n{content}\n<!-- end -->",
            text,
            flags=re.S,
        )
    return text


def main() -> int:
    stale = []
    for path in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        old = path.read_text(encoding="utf-8")
        new = fill(old, path.stem)
        if new != old:
            stale.append(path.name)
            if "--check" not in sys.argv:
                path.write_text(new, encoding="utf-8", newline="\n")
    print("changed:", ", ".join(stale) or "nothing")
    return int(bool(stale) and "--check" in sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
