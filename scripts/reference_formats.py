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
LOCAL_METADATA = ROOT / "corpus" / "reference_local_metadata.json"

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
    "software": "misc",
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
    "software": "software",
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


def read_reference_local_metadata(path: Path = LOCAL_METADATA) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"Missing local reference metadata: {path}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("_meta"), dict):
        raise SystemExit(f"{path} must contain a _meta object and entries")
    return data


def records(metadata: dict) -> dict[str, dict]:
    return {key: value for key, value in metadata.items() if key != "_meta"}


def first_link(reference: dict) -> str:
    for link in reference.get("links", []):
        if isinstance(link, dict) and link.get("url"):
            return link["url"]
    return ""


def all_records(references: dict, doi_metadata: dict, local_metadata: dict) -> dict[str, dict]:
    """Merge Crossref DOI records and local records for every bibliography entry."""
    doi_entries = records(doi_metadata)
    local_entries = records(local_metadata)
    overlap = sorted(set(doi_entries) & set(local_entries))
    if overlap:
        raise SystemExit(f"Reference metadata appears in both snapshots: {overlap}")
    entries = {**doi_entries, **local_entries}
    unknown = sorted(set(entries) - set(references))
    missing = sorted(set(references) - set(entries))
    if unknown:
        raise SystemExit(f"Metadata keys missing from references.json: {unknown}")
    if missing:
        raise SystemExit(f"Bibliography entries without metadata: {missing}")
    for key in local_entries:
        if not entries[key].get("url"):
            url = first_link(references[key])
            if url:
                entries[key] = {**entries[key], "url": url}
    return entries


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
    for match in reversed(list(re.finditer(r"(\d{1,5})\s*[\u2013-]\s*(\d{1,5})", citation))):
        prefix = citation[max(0, match.start() - 24):match.start()].casefold()
        if "issn" in prefix or "isbn" in prefix:
            continue
        start, end = match.groups()
        if int(start) >= 10 and int(end) > int(start):
            return f"{start}-{end}"
    return ""


def export_page(entry: dict, citation: str) -> str:
    """Prefer the printed citation range: Crossref pages can be wrong."""
    return (
        citation_page_range(citation)
        or entry.get("page")
        or entry.get("pages")
        or ""
    )


def export_article_number(entry: dict, citation: str) -> str:
    """Use Crossref's article number only when the work has no page range."""
    if export_page(entry, citation):
        return ""
    return str(entry.get("article_number", "") or "")


def pages(entry: dict, citation: str) -> str:
    return str(export_page(entry, citation)).replace("-", "--")


def reference_bibtex(references: dict, metadata: dict, local_metadata: dict) -> str:
    entries = all_records(references, metadata, local_metadata)
    meta = metadata["_meta"]
    lines = [
        "% Bibliography of the works cited in Daniele Allega's CIDE 2025 papers",
        f"% {len(entries)} works: {len(records(metadata))} Crossref DOI records, "
        f"{len(records(local_metadata))} local editorial records.",
        f"% Crossref records retrieved {meta.get('retrieved', 'unknown')}.",
        "% Local records were structured from corpus/references.json.",
        "% Generated from corpus/reference_metadata.json and "
        "corpus/reference_local_metadata.json. Do not edit by hand.",
    ]
    author_sources = local_metadata.get("_meta", {}).get("author_sources", {})
    if author_sources:
        lines.append(
            "% Author lists completed from primary sources: "
            + ", ".join(sorted(author_sources))
            + "."
        )
    lines.append("")
    for key in sorted(entries):
        entry = entries[key]
        kind = BIBTEX_TYPES.get(entry.get("type", ""), "misc")
        fields: list[tuple[str, str]] = [
            ("author", bibtex_people(entry.get("authors", []))),
            ("title", bibtex_text(entry.get("title", ""))),
        ]
        if entry.get("editors"):
            fields.append(("editor", bibtex_people(entry["editors"])))
        if entry.get("translators"):
            fields.append(("translator", bibtex_people(entry["translators"])))
        if entry.get("type") == "journal-article":
            fields.append(("journal", bibtex_text(entry.get("container_title", ""))))
        elif entry.get("type") in {"book-chapter", "proceedings-article"}:
            fields.append(("booktitle", bibtex_text(entry.get("container_title", ""))))
        fields += [
            ("year", bibtex_year(entry)),
            ("volume", bibtex_text(entry.get("volume", ""))),
            ("number", bibtex_text(entry.get("issue", ""))),
            ("pages", pages(entry, references[key]["citation"])),
            ("eid", export_article_number(entry, references[key]["citation"])),
            ("edition", bibtex_text(entry.get("edition", ""))),
            ("version", bibtex_text(entry.get("version", ""))),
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


def reference_csl(references: dict, metadata: dict, local_metadata: dict) -> str:
    entries = all_records(references, metadata, local_metadata)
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
        if entry.get("translators"):
            item["translator"] = csl_people(entry["translators"])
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
        article_number = export_article_number(entry, references[key]["citation"])
        if article_number:
            item["number"] = article_number
        if entry.get("edition"):
            item["edition"] = entry["edition"]
        if entry.get("version"):
            item["version"] = entry["version"]
        if entry.get("genre"):
            item["genre"] = entry["genre"]
        elif entry.get("type") == "posted-content":
            item["genre"] = "preprint"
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
        output.append(item)
    return json.dumps(output, ensure_ascii=False, indent=2) + "\n"
