"""Reads the cells of one sheet of an .xlsx file with the standard library."""

import io
import re
import zipfile
from xml.etree import ElementTree

from feeders.core import FeedError

_LIMIT = 50_000_000  # unpacked bytes per part, against a file that expands without end
_ENCODING = re.compile(rb"\s*<\?xml[^>]*encoding\s*=\s*[\"']([^\"']*)")
_OFFICE = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def _part(archive: zipfile.ZipFile, name: str) -> ElementTree.Element:
    if archive.getinfo(name).file_size > _LIMIT:
        raise FeedError(f"spreadsheet part {name} is too large")
    content = archive.read(name)
    declared = _ENCODING.match(content)
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise FeedError(f"spreadsheet part {name} is not UTF-8") from error
    if "\0" in text or (declared and declared[1].lower() != b"utf-8"):
        raise FeedError(f"spreadsheet part {name} is not UTF-8")
    # Real spreadsheets declare no document type or entities, which can expand without end.
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise FeedError(f"spreadsheet part {name} declares a document type")
    return ElementTree.fromstring(text)


def _text(item: ElementTree.Element) -> str:
    return "".join(t.text or "" for t in item.iter() if t.tag.endswith("}t"))


def read_sheet(content: bytes, title: str) -> list[dict[str, str]]:
    """The rows of a sheet, each from column letter to text. Empty cells are left out."""
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            sheets = {
                node.get("name"): node.get(f"{_OFFICE}id")
                for node in _part(archive, "xl/workbook.xml").iter()
                if node.tag.endswith("}sheet")
            }
            if title not in sheets:
                raise FeedError(f"the spreadsheet has no sheet {title!r}")
            targets = {
                node.get("Id"): node.get("Target", "")
                for node in _part(archive, "xl/_rels/workbook.xml.rels")
            }
            shared = "xl/sharedStrings.xml"  # A valid file may keep every text in its cell.
            present = shared in archive.namelist()
            strings = [_text(i) for i in _part(archive, shared)] if present else []
            sheet = _part(archive, f"xl/{targets[sheets[title]]}")
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError) as error:
        raise FeedError(f"not a readable spreadsheet: {error}") from error
    rows = []
    for row in sheet.iter():
        if not row.tag.endswith("}row"):
            continue
        cells = {}
        for cell in row:
            value = next((v.text for v in cell if v.tag.endswith("}v")), None)
            if cell.get("t") == "inlineStr":
                value = _text(cell)
            if value is not None:
                column = re.sub(r"\d", "", cell.get("r", ""))
                cells[column] = strings[int(value)] if cell.get("t") == "s" else value
        rows.append(cells)
    return rows
