#!/usr/bin/env python3
"""Render the DOI-backed bibliography as BibTeX and CSL-JSON.

The input is the committed `corpus/reference_metadata.json` snapshot, never a
live API. Both outputs are generated files: edit the snapshot or the
bibliography, not these exports.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METADATA = ROOT / "corpus" / "reference_metadata.json"

BIBTEX_TYPES = {
    "journal-article": "article",
    "book": "book",
    "monograph": "book",
    "edited-book": "book",
    "reference-book": "book",
    "book-chapter": "incollection",
    "proceedings-article": "inproceedings",
    "proceedings": "proceedings",
    "report": "techreport",
    "dissertation": "phdthesis",
    "posted-content": "misc",
    "dataset": "misc",
    "peer-review": "misc",
    "standard": "misc",
}

CSL_TYPES = {
    "journal-article": "article-journal",
    "book": "book",
    "monograph": "book",
    "edited-book": "book",
    "reference-book": "book",
    "book-chapter": "chapter",
    "proceedings-article": "paper-conference",
    "proceedings": "book",
    "report": "report",
    "dissertation": "thesis",
    "posted-content": "article",
    "dataset": "dataset",
    "peer-review": "review",
    "standard": "standard",
}


def read_reference_metadata(path: Path = METADATA) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"Missing Crossref metadata snapshot: {path}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("_meta"), dict):
        raise SystemExit(f"{path} must contain a _meta object and entries")
    return data


def records(metadata: dict) -> dict[str, dict]:
    return {key: value for key, value in metadata.items() if key != "_meta"}


def bibtex_text(value: object) -> str:
    text = str(value)
    text = text.replace("\\", r"\textbackslash{}")
    text = re.sub(r"(?<!\\)([&%#_])", r"\\\1", text)
    return text


def bibtex_person(person: dict) -> str:
    if person.get("name"):
        return "{" + bibtex_text(person["name"]) + "}"
    family = bibtex_text(person.get("family", ""))
    given = bibtex_text(person.get("given", ""))
    suffix = bibtex_text(person.get("suffix", ""))
    if suffix:
        return f"{family}, {suffix}" + (f", {given}" if given else "")
    return f"{family}, {given}" if given else family


def bibtex_people(people: list[dict]) -> str:
    return " and ".join(bibtex_person(person) for person in people)


def bibtex_year(entry: dict) -> str:
    return str(entry.get("year", ""))


def citation_page_range(citation: str) -> str:
    """The last page range printed in the citation, e.g. 211-407."""
    matches = re.findall(r"(\d{1,5})\s*[\u2013-]\s*(\d{1,5})", citation)
    for start, end in reversed(matches):
        if int(start) >= 10 and int(end) > int(start):
            return f"{start}-{end}"
    return ""


def export_page(entry: dict, citation: str) -> str:
    """Prefer the printed citation range: Crossref pages can be wrong."""
    return (
        citation_page_range(citation)
        or entry.get("page")
        or entry.get("article_number")
        or ""
    )


def pages(entry: dict, citation: str) -> str:
    return str(export_page(entry, citation)).replace("-", "--")


def reference_bibtex(references: dict, metadata: dict) -> str:
    entries = records(metadata)
    missing = sorted(set(entries) - set(references))
    if missing:
        raise SystemExit(f"Metadata keys missing from references.json: {missing}")
    meta = metadata["_meta"]
    lines = [
        "% Bibliography of the works cited in Daniele Allega's CIDE 2025 papers",
        f"% DOI pilot: {len(entries)} Crossref records retrieved {meta.get('retrieved', 'unknown')}.",
        "% Source: Crossref REST API. Citations without a DOI are not in this export yet.",
        "% Generated from corpus/reference_metadata.json. Do not edit by hand.",
        "",
    ]
    for key in sorted(entries):
        entry = entries[key]
        kind = BIBTEX_TYPES.get(entry.get("type", ""), "misc")
        fields: list[tuple[str, str]] = [
            ("author", bibtex_people(entry.get("authors", []))),
            ("title", bibtex_text(entry.get("title", ""))),
        ]
        if entry.get("editors"):
            fields.append(("editor", bibtex_people(entry["editors"])))
        if entry.get("type") == "journal-article":
            fields.append(("journal", bibtex_text(entry.get("container_title", ""))))
        elif entry.get("type") in {"book-chapter", "proceedings-article"}:
            fields.append(("booktitle", bibtex_text(entry.get("container_title", ""))))
        fields += [
            ("year", bibtex_year(entry)),
            ("volume", bibtex_text(entry.get("volume", ""))),
            ("number", bibtex_text(entry.get("issue", ""))),
            ("pages", pages(entry, references[key]["citation"])),
            ("publisher", bibtex_text(entry.get("publisher", ""))),
            ("address", bibtex_text(entry.get("publisher_place", ""))),
            ("doi", entry.get("doi", "")),
            ("url", entry.get("url", "")),
            ("issn", ", ".join(entry.get("issn", []))),
            ("isbn", ", ".join(entry.get("isbn", []))),
            ("language", entry.get("language", "")),
        ]
        lines += [f"@{kind}{{{key},"]
        for name, value in fields:
            if value:
                lines.append(f"  {name:<9} = {{{value}}},")
        if lines[-1].endswith(","):
            lines[-1] = lines[-1][:-1]
        lines += ["}", ""]
    return "\n".join(lines)


def csl_date(value: str) -> list[int]:
    parts = [int(part) for part in re.split(r"-", value) if part.isdigit()]
    return parts


def csl_people(people: list[dict]) -> list[dict]:
    out = []
    for person in people:
        if person.get("name"):
            out.append({"literal": person["name"]})
        else:
            out.append({"family": person.get("family", ""), "given": person.get("given", "")})
    return out


def reference_csl(references: dict, metadata: dict) -> str:
    entries = records(metadata)
    missing = sorted(set(entries) - set(references))
    if missing:
        raise SystemExit(f"Metadata keys missing from references.json: {missing}")
    output = []
    for key in sorted(entries):
        entry = entries[key]
        item: dict[str, object] = {
            "id": key,
            "type": CSL_TYPES.get(entry.get("type", ""), "document"),
            "title": entry.get("title", ""),
            "author": csl_people(entry.get("authors", [])),
        }
        if entry.get("editors"):
            item["editor"] = csl_people(entry["editors"])
        if entry.get("container_title"):
            item["container-title"] = entry["container_title"]
        if entry.get("publisher"):
            item["publisher"] = entry["publisher"]
        if entry.get("publisher_place"):
            item["publisher-place"] = entry["publisher_place"]
        if entry.get("issued"):
            item["issued"] = {"date-parts": [csl_date(entry["issued"])]}
        for field, name in (("volume", "volume"), ("issue", "issue")):
            if entry.get(field):
                item[name] = entry[field]
        page = export_page(entry, references[key]["citation"])
        if page:
            item["page"] = page
        if entry.get("doi"):
            item["DOI"] = entry["doi"]
        if entry.get("url"):
            item["URL"] = entry["url"]
        if entry.get("issn"):
            item["ISSN"] = ", ".join(entry["issn"])
        if entry.get("isbn"):
            item["ISBN"] = ", ".join(entry["isbn"])
        if entry.get("language"):
            item["language"] = entry["language"]
        if entry.get("type") == "posted-content":
            item["genre"] = "preprint"
        output.append(item)
    return json.dumps(output, ensure_ascii=False, indent=2) + "\n"
