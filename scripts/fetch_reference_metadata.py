#!/usr/bin/env python3
"""Fetch Crossref metadata for bibliography entries that carry a DOI.

The site never calls Crossref at build time: this script writes a committed
snapshot, and the generator reads that snapshot. Re-run it only when the
bibliography changes or a deliberate metadata refresh is wanted.

    python3 scripts/fetch_reference_metadata.py

It reads `corpus/references.json`, resolves the DOI in each entry, stores a
normalized bibliographic record in `corpus/reference_metadata.json`, and exits
non-zero on a failed request or an invalid response. The snapshot records the
source endpoint and the retrieval date; no abstracts or full text are stored.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFERENCES = ROOT / "corpus" / "references.json"
METADATA = ROOT / "corpus" / "reference_metadata.json"
CROSSREF = "https://api.crossref.org/works"
CONTACT = "avvohacker@gmail.com"
USER_AGENT = f"publications-bibliography/1.0 (mailto:{CONTACT})"
TAG_RE = re.compile(r"<[^>]+>")


def clean(value: object) -> str:
    """Plain text from a Crossref string, without JATS markup or entities."""
    text = html.unescape(TAG_RE.sub("", str(value)))
    return " ".join(text.split())


def as_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [clean(item) for item in value if clean(item)]


def clean_title(value: object) -> str:
    """Remove Crossref's stray superscript marker and typographic hyphens."""
    title = clean(value)
    title = title.replace("\u2010", "-").replace("\u2011", "-")
    return re.sub(r"(?<=[A-Za-z])1$", "", title).strip()


def doi_from_entry(entry: dict) -> str | None:
    for link in entry.get("links", []):
        match = re.fullmatch(r"https?://(?:dx\.)?doi\.org/(.+)", link.get("url", ""))
        if match:
            return urllib.parse.unquote(match.group(1))
    return None


def citation_page_range(citation: str) -> str:
    matches = re.finditer(r"(\d{1,5})\s*[\u2013-]\s*(\d{1,5})", citation)
    for match in reversed(list(matches)):
        prefix = citation[max(0, match.start() - 24):match.start()].casefold()
        if "issn" in prefix or "isbn" in prefix:
            continue
        start, end = match.groups()
        if int(start) >= 10 and int(end) > int(start):
            return f"{start}-{end}"
    return ""


def date_parts(value: object) -> list[int]:
    if not isinstance(value, dict):
        return []
    parts = value.get("date-parts")
    if not parts or not isinstance(parts[0], list):
        return []
    out: list[int] = []
    for part in parts[0]:
        try:
            out.append(int(part))
        except (TypeError, ValueError):
            break
    return out


def pick_date(message: dict) -> tuple[int, str] | None:
    """Prefer the print date, then online, then the generic issue date."""
    for field in ("published-print", "published-online", "issued", "created"):
        parts = date_parts(message.get(field))
        if not parts:
            continue
        year = parts[0]
        date = f"{year:04d}"
        if len(parts) > 1:
            date += f"-{parts[1]:02d}"
        if len(parts) > 2:
            date += f"-{parts[2]:02d}"
        return year, date
    return None


def people(message: dict, field: str) -> list[dict]:
    out: list[dict] = []
    for person in message.get(field, []) or []:
        if not isinstance(person, dict):
            continue
        family = clean(person.get("family", ""))
        given = clean(person.get("given", ""))
        name = clean(person.get("name", ""))
        if not (family or name):
            continue
        record = {"family": family, "given": given} if family else {"name": name}
        if person.get("suffix"):
            record["suffix"] = clean(person["suffix"])
        if person.get("ORCID"):
            record["orcid"] = clean(person["ORCID"])
        out.append(record)
    return out


def normalize(message: dict, source_url: str) -> dict:
    doi = clean(message.get("DOI", ""))
    title = clean_title(": ".join(as_list(message.get("title"))))
    subtitle = clean_title(": ".join(as_list(message.get("subtitle"))))
    if subtitle and subtitle.casefold() not in title.casefold():
        title = f"{title}: {subtitle}"
    date = pick_date(message)
    if not date:
        raise ValueError(f"{doi}: Crossref response has no usable date")
    year, issued = date
    entry = {
        "doi": doi,
        "source_url": source_url,
        "type": clean(message.get("type", "")),
        "title": title,
        "authors": people(message, "author"),
        "editors": people(message, "editor"),
        "container_title": clean(": ".join(as_list(message.get("container-title")))),
        "publisher": clean(message.get("publisher", "")),
        "publisher_place": clean(message.get("publisher-location", "")),
        "year": year,
        "issued": issued,
        "volume": clean(message.get("volume", "")),
        "issue": clean(message.get("issue", "")),
        "page": clean(message.get("page", "")),
        "article_number": clean(message.get("article-number", "")),
        "issn": as_list(message.get("ISSN")),
        "isbn": as_list(message.get("ISBN")),
        "language": clean(message.get("language", "")),
        "url": f"https://doi.org/{doi}" if doi else "",
    }
    if not entry["title"]:
        raise ValueError(f"{doi}: Crossref response has no title")
    if not entry["authors"]:
        raise ValueError(f"{doi}: Crossref response has no authors")
    return entry


def fetch(doi: str) -> dict:
    source_url = f"{CROSSREF}/{urllib.parse.quote(doi, safe='')}"
    url = f"{source_url}?mailto={urllib.parse.quote(CONTACT)}"
    error: Exception | None = None
    for attempt in range(4):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.load(response)
            return normalize(payload["message"], source_url)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as exc:
            error = exc
            if isinstance(exc, urllib.error.HTTPError) and exc.code not in {
                429,
                500,
                502,
                503,
                504,
            }:
                break
            time.sleep(2**attempt)
    raise SystemExit(f"{doi}: Crossref request failed: {error}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--references", type=Path, default=REFERENCES)
    parser.add_argument("--output", type=Path, default=METADATA)
    args = parser.parse_args()

    try:
        references = json.loads(args.references.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"missing bibliography: {args.references}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{args.references}: invalid JSON: {exc}") from exc
    if not isinstance(references, dict):
        raise SystemExit(f"{args.references} must contain an object")

    dois: list[tuple[str, str]] = []
    for key, entry in references.items():
        doi = doi_from_entry(entry)
        if doi:
            dois.append((key, doi))
    if not dois:
        raise SystemExit("no DOI entries found in the bibliography")

    entries: dict[str, dict] = {}
    for index, (key, doi) in enumerate(sorted(dois), 1):
        print(f"[{index}/{len(dois)}] {key} {doi}", flush=True)
        entries[key] = fetch(doi)
        time.sleep(0.4)

    page_discrepancies = {}
    for key, entry in entries.items():
        cited = citation_page_range(references[key]["citation"])
        crossref_page = entry.get("page", "").replace("\u2013", "-")
        if cited and crossref_page and cited != crossref_page:
            page_discrepancies[key] = {
                "crossref": crossref_page,
                "citation": cited,
            }

    snapshot = {
        "_meta": {
            "schema": 1,
            "source": "Crossref REST API",
            "endpoint": CROSSREF + "/{doi}",
            "retrieved": dt.date.today().isoformat(),
            "scope": "Bibliography entries with a DOI link in corpus/references.json",
            "count": len(entries),
            "rights": "Bibliographic metadata only; no abstracts or full text are stored.",
            "page_policy": "Exports prefer the page range printed in the citation.",
            "page_discrepancies": page_discrepancies,
            "generator": "scripts/fetch_reference_metadata.py",
        },
        **entries,
    }
    args.output.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(entries)} records to {args.output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
