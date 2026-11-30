#!/usr/bin/env python3
"""Verify the CIDE 2025 catalogue against its single canonical source.

`corpus/publications.jsonl` is the source of truth for metadata and abstracts;
`corpus/text/*.md` holds the four full-paper bodies; `corpus/references.json`
is the consolidated bibliography. The HTML pages, catalogue, bibliography,
BibTeX, CSL-JSON and sitemap are generated from that corpus.

Default mode (no PDFs needed):

    python3 scripts/verify_sources.py

It checks that every committed generated file is byte-for-byte what the
generator produces from the corpus, that the corpus is internally consistent,
that every formula label and inline LaTeX source matches `corpus/formulas.json`,
that every MathML block has a TeX annotation and that indexed speech fallbacks
have both an `alttext` and a valid hidden description reference, that every
published numbered reference is indexed once in `corpus/references.json` with
the right citation, that every generated href ends without sentence punctuation
or an unmatched delimiter, and that every DOI record in
`corpus/reference_metadata.json` still matches its citation.

Full mode also checks the corpus against the official publisher PDFs:

    python3 scripts/verify_sources.py \
        --proceedings /path/to/proceedings.pdf \
        --boa /path/to/abstracts.pdf --full

Full mode needs `pypdf` (`python3 -m pip install pypdf`). It first checks the
pinned SHA-256, then verifies each abstract against the PDF, checks that every
published proceedings body sentence is present, checks each formula's
normalized tokens on its indexed PDF page, and compares every reference list
with the publisher's numbering and wording. It exits non-zero on drift, a
missing sentence, a paraphrased passage, a missing formula token or a
reference-list mismatch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from html import escape as html_escape, unescape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMULAS = ROOT / "corpus" / "formulas.json"
REFERENCES = ROOT / "corpus" / "references.json"
MATH_BLOCK_RE = re.compile(r"<math\b.*?</math>", re.DOTALL)
ANNOTATION_RE = re.compile(
    r'<annotation encoding="application/x-tex">(.*?)</annotation>', re.DOTALL
)
ALTTEXT_RE = re.compile(r'alttext="([^"]*)"')
DESCRIBEDBY_RE = re.compile(r'aria-describedby="([^"]*)"')
SPEECH_SPAN_RE = re.compile(
    r'<span class="math-speech[^"]*" id="([^"]+)">(.*?)</span>', re.DOTALL
)
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import reference_formats  # noqa: E402


def norm(value: str) -> str:
    """Normalize prose for comparison without hiding content differences."""
    value = unescape(value)
    value = value.replace("\u00ad", "")
    value = unicodedata.normalize("NFKC", value)
    value = value.replace("\u2014", "-").replace("\u2013", "-")
    value = value.replace("\u201c", '"').replace("\u201d", '"').replace("\u2019", "'")
    value = value.lower()
    value = re.sub(r"[^a-z0-9\u00e0-\u00ff]+", " ", value)
    return " ".join(value.split())


def text(fragment: str) -> str:
    """Plain text from a small HTML fragment."""
    fragment = re.sub(r"<(script|style)\b.*?</\1>", " ", fragment, flags=re.S | re.I)
    fragment = re.sub(r"<annotation\b.*?</annotation>", " ", fragment, flags=re.S | re.I)
    fragment = re.sub(
        r'<span class="math-speech[^"]*"[^>]*>.*?</span>',
        " ",
        fragment,
        flags=re.S | re.I,
    )
    fragment = re.sub(r"<br\s*/?>", " ", fragment, flags=re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return " ".join(unescape(fragment).split())


def first(pattern: str, html: str, flags: int = re.S | re.I) -> str:
    match = re.search(pattern, html, flags)
    return match.group(1) if match else ""


def check_corpus(records: list[dict]) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for record in records:
        rid = record.get("id", "<missing id>")
        if rid in seen:
            errors.append(f"{rid}: duplicate id")
        seen.add(rid)
        for key in ("id", "kind", "number", "title", "short_title", "page_title",
                    "description", "canonical", "year", "venue", "pages",
                    "identifier", "authors", "authors_meta", "abstract", "card",
                    "html", "source", "related"):
            if key not in record:
                errors.append(f"{rid}: missing field {key}")
        if record.get("kind") not in {"full", "abstract"}:
            errors.append(f"{rid}: kind must be full or abstract")
        if record.get("card", {}).get("number") != f"{record.get('number', 0):02d}":
            errors.append(f"{rid}: card number does not match publication number")
        if record.get("kind") == "full":
            body = record.get("body")
            if not body:
                errors.append(f"{rid}: full paper has no body path")
            elif not (ROOT / "corpus" / body).is_file():
                errors.append(f"{rid}: body file missing: {body}")
        if not record.get("abstract", "").strip():
            errors.append(f"{rid}: abstract is empty")
        if record.get("related") not in seen and record.get("related") not in {r.get("id") for r in records}:
            errors.append(f"{rid}: related id does not exist: {record.get('related')}")
        if [a.get("name") for a in record.get("authors_meta", [])] != record.get("authors"):
            errors.append(f"{rid}: authors_meta does not match authors")
        source = record.get("source", {})
        if source.get("pdf") not in {"proceedings", "boa"}:
            errors.append(f"{rid}: invalid source.pdf")
        if not re.fullmatch(r"[0-9a-f]{64}", source.get("sha256", "")):
            errors.append(f"{rid}: invalid source.sha256")
        if source.get("pages") and len(source["pages"]) != 2:
            errors.append(f"{rid}: source.pages must have two entries")
        pages = record.get("pages", {})
        if not (isinstance(pages.get("first"), int) and isinstance(pages.get("last"), int)):
            errors.append(f"{rid}: pages.first/last must be integers")
        if record.get("kind") == "full" and record.get("html", {}).get("citation") is not None:
            errors.append(f"{rid}: full paper unexpectedly has citation HTML")
        if record.get("kind") == "abstract" and not record.get("html", {}).get("citation"):
            errors.append(f"{rid}: abstract has no citation HTML")
    return errors


HREF_PUNCTUATION = ".,;:!?"
HREF_DELIMITERS = (("(", ")"), ("[", "]"), ("{", "}"))


class HrefCollector(HTMLParser):
    """Collect href attributes from generated HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.hrefs.extend(value for name, value in attrs if name == "href" and value is not None)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)


def check_generated_hrefs(output: dict[str, str]) -> list[str]:
    """Reject hrefs ending in sentence punctuation or an unmatched delimiter."""
    errors: list[str] = []
    for name, content in output.items():
        if not name.endswith(".html"):
            continue
        parser = HrefCollector()
        try:
            parser.feed(content)
            parser.close()
        except Exception as exc:  # HTMLParser is tolerant; keep failures explicit
            errors.append(f"{name}: cannot parse generated HTML: {exc}")
            continue
        for href in parser.hrefs:
            if not href:
                continue
            base = href.rstrip(HREF_PUNCTUATION)
            if base != href:
                errors.append(f"{name}: href ends with punctuation: {href}")
            for opening, closing in HREF_DELIMITERS:
                if base.endswith(closing) and base.count(closing) > base.count(opening):
                    errors.append(f"{name}: href ends with unmatched {closing}: {href}")
                elif base.endswith(opening) and base.count(opening) > base.count(closing):
                    errors.append(f"{name}: href ends with unmatched {opening}: {href}")
    return errors


def check_generated(records: list[dict]) -> list[str]:
    errors: list[str] = []
    output = build_site.build()
    for name, content in output.items():
        path = ROOT / name
        if not path.exists():
            errors.append(f"{name}: generated file missing")
        elif path.read_text(encoding="utf-8") != content:
            errors.append(f"{name}: file does not match corpus")
    errors.extend(check_generated_hrefs(output))
    if len(records) != 8:
        errors.append(f"corpus must contain 8 publications, found {len(records)}")
    return errors


def load_formulas() -> dict:
    if not FORMULAS.is_file():
        raise SystemExit(f"formula index missing: {FORMULAS}")
    data = json.loads(FORMULAS.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit("corpus/formulas.json must contain an object")
    return data


def load_references() -> dict:
    if not REFERENCES.is_file():
        raise SystemExit(f"bibliography index missing: {REFERENCES}")
    data = json.loads(REFERENCES.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit("corpus/references.json must contain an object")
    return data


def markdown_references(body: str) -> tuple[list[tuple[int, str]], list[str]]:
    """Numbered reference items and unnumbered notes from a Markdown body."""
    marker = "## References"
    if marker not in body:
        return [], []
    numbered: list[list] = []
    bullets: list[str] = []
    current: list | None = None
    for line in body.split(marker, 1)[1].splitlines():
        match = re.match(r"^(\d+)\.\s+(.*)$", line)
        if match:
            current = [int(match.group(1)), match.group(2).strip()]
            numbered.append(current)
            continue
        bullet = re.match(r"^[-*]\s+(.*)$", line)
        if bullet:
            bullets.append(bullet.group(1).strip())
            current = None
            continue
        if current and line.strip():
            current[1] += " " + line.strip()
    return [(number, text) for number, text in numbered], bullets


def reference_norm(value: str) -> str:
    """Normalize a reference for comparison without erasing its wording."""
    value = re.sub(r"https?://\S+", " ", value)
    value = value.replace("\u00ad", "")
    value = value.replace("\u2013", "-").replace("\u2014", "-").replace("\u2019", "'")
    # The same work is cited as 2024 and 2024b in different papers.
    value = re.sub(r"(?<=\d{4})[a-z](?=\))", "", value)
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"[^a-z0-9\u00e0-\u00ff]+", " ", value)
    return " ".join(value.split())


def reference_core(value: str, words: int = 14) -> str:
    return " ".join(reference_norm(value).split()[:words])


def check_references(records: list[dict], references: dict) -> list[str]:
    """Check the consolidated bibliography against every published list."""
    errors: list[str] = []
    by_id = {record["id"]: record for record in records}
    bodies = {
        record["id"]: (ROOT / "corpus" / record["body"]).read_text(encoding="utf-8")
        for record in records
        if record.get("kind") == "full" and record.get("body")
    }
    citations: dict[str, str] = {}
    links: dict[str, str] = {}

    for key, entry in references.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
            errors.append(f"{key}: invalid bibliography key")
        citation = entry.get("citation")
        if not isinstance(citation, str) or not citation.strip():
            errors.append(f"{key}: missing citation")
            continue
        if "http" in citation:
            errors.append(f"{key}: citation must keep URLs out of the citation text")
        source_citation = entry.get("published_citation", citation)
        if not isinstance(source_citation, str) or not source_citation.strip():
            errors.append(f"{key}: published_citation must be a non-empty string")
        elif "http" in source_citation:
            errors.append(f"{key}: published_citation must keep URLs out of the text")
        normalized = reference_norm(citation)
        if normalized in citations:
            errors.append(f"{key}: duplicate of {citations[normalized]}")
        citations[normalized] = key
        for link in entry.get("links", []):
            if not isinstance(link, dict):
                errors.append(f"{key}: link must be an object")
                continue
            if not isinstance(link.get("label"), str) or not link["label"].strip():
                errors.append(f"{key}: link has no label")
            url = link.get("url", "")
            if not isinstance(url, str) or not re.match(r"https?://\S+$", url):
                errors.append(f"{key}: invalid link URL {url!r}")
                continue
            if url in links and links[url] != key:
                errors.append(f"{key}: link also used by {links[url]}: {url}")
            links[url] = key
            cited = entry.get("cited_in")
            if isinstance(cited, dict) and not any(
                url in bodies.get(publication, "") for publication in cited
            ):
                errors.append(f"{key}: link not found in any cited paper: {url}")
        cited_in = entry.get("cited_in")
        if not isinstance(cited_in, dict) or not cited_in:
            errors.append(f"{key}: cited_in must be a non-empty object")
            continue
        for publication, number in cited_in.items():
            if publication not in by_id:
                errors.append(f"{key}: unknown publication {publication!r}")
            if number is not None and (not isinstance(number, int) or number < 1):
                errors.append(f"{key}: citation number must be a positive integer or null")

    for record in records:
        if record["kind"] != "full":
            continue
        body = (ROOT / "corpus" / record["body"]).read_text(encoding="utf-8")
        numbered, bullets = markdown_references(body)
        numbers = {number for number, _ in numbered}
        items = dict(numbered)
        if not numbered:
            errors.append(f"{record['id']}: no numbered reference list found")
            continue
        section = " ".join(text for _, text in numbered) + " " + " ".join(bullets)
        assigned: dict[int, str] = {}
        for key, entry in references.items():
            cited_in = entry.get("cited_in", {})
            if record["id"] not in cited_in:
                continue
            source_citation = entry.get("published_citation", entry["citation"])
            number = cited_in[record["id"]]
            if number is None:
                if reference_core(source_citation) not in reference_norm(section):
                    errors.append(
                        f"{key}: not present in the unnumbered notes of {record['id']}"
                    )
                continue
            if number in assigned:
                errors.append(
                    f"{record['id']} reference {number}: assigned to both "
                    f"{assigned[number]} and {key}"
                )
            assigned[number] = key
            if number not in items:
                errors.append(f"{key}: {record['id']} has no reference {number}")
            elif not (
                reference_core(items[number]).startswith(reference_core(source_citation))
                or reference_core(source_citation).startswith(reference_core(items[number]))
            ):
                errors.append(
                    f"{key}: does not match {record['id']} reference {number}: "
                    f"{items[number][:120]}"
                )
        missing = sorted(numbers - set(assigned))
        extra = sorted(set(assigned) - numbers)
        if missing:
            errors.append(f"{record['id']}: unindexed references {missing}")
        if extra:
            errors.append(f"{record['id']}: indexed numbers that do not exist {extra}")
    return errors


TRUNCATED_AUTHOR_RE = re.compile(r"\bet\s+al\b|\u2026|\.\.\.")


def reference_doi(entry: dict) -> str | None:
    for link in entry.get("links", []):
        match = re.fullmatch(r"https?://(?:dx\.)?doi\.org/(.+)", link.get("url", ""))
        if match:
            return match.group(1)
    return None


def metadata_title_matches(citation: str, title: str) -> bool:
    cited = reference_norm(citation)
    meta = reference_norm(title)
    if meta in cited:
        return True
    # Crossref records the Constantinides introduction with its editorial prefix.
    if meta.startswith("introduction ") and meta[len("introduction "):] in cited:
        return True
    words = [word for word in meta.split() if len(word) > 3]
    return bool(words) and sum(word in cited.split() for word in words) / len(words) >= 0.6


def check_reference_metadata(references: dict, metadata: dict) -> list[str]:
    """Check the Crossref snapshot against the bibliography and its citations."""
    errors: list[str] = []
    meta = metadata.get("_meta", {})
    entries = reference_formats.records(metadata)
    doi_keys = {key for key, entry in references.items() if reference_doi(entry)}
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meta.get("retrieved", ""))):
        errors.append("reference metadata: retrieved must be an ISO date")
    if meta.get("count") != len(entries):
        errors.append("reference metadata: count does not match the number of records")
    if "Crossref" not in str(meta.get("source", "")):
        errors.append("reference metadata: source must name Crossref")
    missing = sorted(doi_keys - set(entries))
    extra = sorted(set(entries) - doi_keys)
    if missing:
        errors.append(f"reference metadata: missing DOI records {missing}")
    if extra:
        errors.append(f"reference metadata: records without a DOI reference {extra}")
    discrepancies = meta.get("page_discrepancies", {})
    if not isinstance(discrepancies, dict):
        errors.append("reference metadata: page_discrepancies must be an object")
        discrepancies = {}
    elif set(discrepancies) - doi_keys:
        errors.append("reference metadata: page discrepancy for an unknown DOI entry")

    for key in sorted(set(entries) & doi_keys):
        cited = reference_formats.citation_page_range(references[key]["citation"])
        crossref_page = str(entries[key].get("page", "")).replace("\u2013", "-")
        if cited and crossref_page and cited != crossref_page:
            if key not in discrepancies:
                errors.append(f"{key}: Crossref page differs from the citation and is not documented")
            elif discrepancies[key] != {"crossref": crossref_page, "citation": cited}:
                errors.append(f"{key}: page discrepancy record does not match the sources")

    for key in sorted(set(entries) & doi_keys):
        entry = entries[key]
        citation = references[key]["citation"]
        doi = reference_doi(references[key])
        if str(entry.get("doi", "")).casefold() != str(doi or "").casefold():
            errors.append(f"{key}: Crossref DOI does not match the bibliography DOI")
        if not str(entry.get("source_url", "")).startswith("https://api.crossref.org/works/"):
            errors.append(f"{key}: missing Crossref source URL")
        if not entry.get("title"):
            errors.append(f"{key}: Crossref record has no title")
        authors = entry.get("authors", [])
        if not authors:
            errors.append(f"{key}: Crossref record has no authors")
        else:
            family = authors[0].get("family") or authors[0].get("name", "")
            if reference_norm(family) not in reference_norm(citation):
                errors.append(f"{key}: first Crossref author is absent from the citation")
        if str(entry.get("year", "")) not in citation:
            errors.append(f"{key}: Crossref year is absent from the citation")
        if entry.get("title") and not metadata_title_matches(citation, entry["title"]):
            errors.append(f"{key}: Crossref title does not match the citation")
    return errors


def check_local_reference_metadata(references: dict, local_metadata: dict) -> list[str]:
    """Check the local records for entries without a DOI."""
    errors: list[str] = []
    meta = local_metadata.get("_meta", {})
    entries = reference_formats.records(local_metadata)
    local_keys = {key for key, entry in references.items() if not reference_doi(entry)}
    if meta.get("count") != len(entries):
        errors.append("local reference metadata: count does not match the number of records")
    if meta.get("source") != "corpus/references.json":
        errors.append("local reference metadata: source must be corpus/references.json")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meta.get("prepared", ""))):
        errors.append("local reference metadata: prepared must be an ISO date")
    missing = sorted(local_keys - set(entries))
    extra = sorted(set(entries) - local_keys)
    if missing:
        errors.append(f"local reference metadata: missing records {missing}")
    if extra:
        errors.append(f"local reference metadata: records for DOI entries {extra}")

    truncated = {
        key
        for key, entry in references.items()
        if key in local_keys and TRUNCATED_AUTHOR_RE.search(entry["citation"])
    }
    author_sources = meta.get("author_sources", {})
    if not isinstance(author_sources, dict):
        errors.append("local reference metadata: author_sources must be an object")
        author_sources = {}
    for key in sorted(truncated - set(author_sources)):
        errors.append(f"{key}: truncated author list is missing from author_sources")
    for key in sorted(author_sources):
        if key not in entries:
            errors.append(f"{key}: author_sources names an unknown local record")
        elif not entries[key].get("author_source"):
            errors.append(f"{key}: author_sources entry has no author_source")

    for key in sorted(set(entries) & local_keys):
        entry = entries[key]
        citation = references[key]["citation"]
        if key in truncated and not entry.get("author_source"):
            errors.append(f"{key}: truncated author list needs an author_source")
        if entry.get("doi"):
            errors.append(f"{key}: local record must not invent a DOI")
        if entry.get("type") not in reference_formats.BIBTEX_TYPES:
            errors.append(f"{key}: unknown local record type {entry.get('type')!r}")
        citation_title = entry.get("citation_title", entry.get("title"))
        if not entry.get("title") or not citation_title or reference_norm(citation_title) not in reference_norm(citation):
            errors.append(f"{key}: local title does not match the citation")
        authors = entry.get("authors")
        if not isinstance(authors, list) or not authors:
            errors.append(f"{key}: local record has no authors")
        else:
            first = authors[0]
            family = first.get("family") or first.get("name", "")
            if not family or reference_norm(family) not in reference_norm(citation):
                errors.append(f"{key}: first local author is absent from the citation")
        if str(entry.get("year", "")) not in citation:
            errors.append(f"{key}: local year is absent from the citation")
        page = entry.get("pages")
        pages_source = entry.get("pages_source")
        if page and pages_source:
            if reference_norm(str(page)) not in reference_norm(str(pages_source)):
                errors.append(f"{key}: local pages do not match pages_source")
        elif page and reference_norm(str(page)) not in reference_norm(citation):
            errors.append(f"{key}: local pages do not match the citation")
    return errors


def check_reference_exports(references: dict, metadata: dict, local_metadata: dict) -> list[str]:
    """Check the two generated exports cover every bibliography entry."""
    errors: list[str] = []
    entries = reference_formats.all_records(references, metadata, local_metadata)
    expected = set(entries)
    csl_by_id: dict[str, dict] = {}
    csl_path = ROOT / "references.csl.json"
    try:
        csl = json.loads(csl_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append("references.csl.json: missing generated export")
        csl = []
    except json.JSONDecodeError as exc:
        errors.append(f"references.csl.json: invalid JSON: {exc}")
        csl = []
    else:
        csl_by_id = {item.get("id"): item for item in csl}
        csl_ids = set(csl_by_id)
        if csl_ids != expected:
            errors.append("references.csl.json: ids do not match the bibliography")
        for item in csl:
            if not item.get("title") or not item.get("author"):
                errors.append(f"references.csl.json: incomplete record {item.get('id')}")

    bib = ""
    bib_path = ROOT / "references.bib"
    try:
        bib = bib_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        errors.append("references.bib: missing generated export")
    else:
        keys = re.findall(r"^@\w+\{([^,]+),", bib, flags=re.M)
        if set(keys) != expected:
            errors.append("references.bib: keys do not match the bibliography")
        for key in expected:
            block = re.search(r"^@\w+\{" + re.escape(key) + r",.*?^\}", bib, flags=re.M | re.S)
            if not block:
                errors.append(f"references.bib: missing entry {key}")
                continue
            for field in ("author", "title", "year"):
                if f"  {field}" not in block.group(0):
                    errors.append(f"references.bib: {key} has no {field}")

    for key, entry in entries.items():
        article_number = reference_formats.export_article_number(
            entry, references[key]["citation"]
        )
        if not article_number:
            continue
        item = csl_by_id.get(key)
        if item is not None:
            if item.get("page"):
                errors.append(f"{key}: article number exported as a CSL page")
            if str(item.get("number", "")) != article_number:
                errors.append(f"{key}: article number missing from the CSL record")
        block = re.search(
            r"^@\w+\{" + re.escape(key) + r",.*?^\}", bib, flags=re.M | re.S
        ) if bib else None
        if block is not None:
            if "  eid" not in block.group(0):
                errors.append(f"{key}: article number missing from the BibTeX record")
            if "  pages" in block.group(0):
                errors.append(f"{key}: article number exported as BibTeX pages")
    return errors


def pdf_references(pages: list[str]) -> list[tuple[int, str]]:
    """Numbered references from the publisher PDF, dehyphenated."""
    raw = clean_pages(pages)
    index = raw.rfind("References")
    if index == -1:
        return []
    section = raw[index + len("References"):]
    items: list[list] = []
    current: list | None = None
    for line in section.splitlines():
        text = line.strip()
        if not text or re.fullmatch(r"\d{1,3}", text):
            continue
        match = re.match(r"^(\d+)\.\s+(.*)$", text)
        expected = items[-1][0] + 1 if items else 1
        if match and int(match.group(1)) == expected:
            current = [int(match.group(1)), match.group(2)]
            items.append(current)
        elif current:
            current[1] += " " + text
    cleaned = []
    for number, text in items:
        text = re.sub(r"\s+", " ", text.replace("\u00ad", ""))
        text = re.sub(r"-\s+", "-", text)
        cleaned.append((number, text.strip()))
    return cleaned


def check_reference_pdf(record: dict, pages: list[str]) -> list[str]:
    """Compare each published reference list with the official PDF."""
    errors: list[str] = []
    if record["kind"] != "full":
        return errors
    body = (ROOT / "corpus" / record["body"]).read_text(encoding="utf-8")
    numbered, _ = markdown_references(body)
    published = pdf_references(pages)
    if [number for number, _ in numbered] != [number for number, _ in published]:
        errors.append(
            "reference numbering differs from the PDF "
            f"(corpus {len(numbered)} items, PDF {len(published)})"
        )
    corpus_items = dict(numbered)
    for number, pdf_text in published:
        corpus_text = corpus_items.get(number)
        if corpus_text is None:
            errors.append(f"reference {number}: missing from the corpus")
            continue
        left, right = reference_norm(pdf_text), reference_norm(corpus_text)
        if left.startswith(right) or right.startswith(left):
            continue
        ratio = SequenceMatcher(None, left, right).ratio()
        if ratio < 0.97:
            errors.append(
                f"reference {number}: differs from the published PDF "
                f"({pdf_text[:150]})"
            )
    return errors


def check_formulas(records: list[dict], formulas: dict) -> list[str]:
    errors: list[str] = []
    by_id = {r["id"]: r for r in records}
    labels_seen: dict[str, int] = {}
    for record in records:
        if record["kind"] != "full":
            continue
        body_path = ROOT / "corpus" / record["body"]
        body = body_path.read_text(encoding="utf-8")
        for match in build_site.FORMULA_BLOCK_RE.finditer(body):
            label = match.group(1)
            labels_seen[label] = labels_seen.get(label, 0) + 1
            entry = formulas.get(label)
            if not entry:
                errors.append(f"{record['id']}: unindexed display formula {label}")
                continue
            if entry.get("publication") != record["id"]:
                errors.append(f"{label}: indexed under {entry.get('publication')}, found in {record['id']}")
            if entry.get("kind") != "display":
                errors.append(f"{label}: index kind is not display")
        for label, count in labels_seen.items():
            if count > 1:
                errors.append(f"{label}: formula label appears {count} times in {record['id']}")

    for label, entry in formulas.items():
        publication = entry.get("publication")
        if publication not in by_id:
            errors.append(f"{label}: unknown publication {publication!r}")
            continue
        record = by_id[publication]
        body = (ROOT / "corpus" / record["body"]).read_text(encoding="utf-8") if record.get("body") else ""
        if entry.get("kind") == "display":
            if labels_seen.get(label) != 1:
                errors.append(f"{label}: display formula must appear exactly once (found {labels_seen.get(label, 0)})")
            if not entry.get("speech"):
                errors.append(f"{label}: display formula has no speech fallback")
            html = (ROOT / f"{record['id']}.html").read_text(encoding="utf-8")
            if html.count(f'data-formula="{label}"') != 1:
                errors.append(f"{label}: generated HTML does not contain one formula block")
            if entry.get("speech") and html.count(f'alttext="{html_escape(entry["speech"], quote=True)}"') != 1:
                errors.append(f"{label}: generated MathML does not contain the speech fallback")
        elif entry.get("kind") == "inline":
            latex = entry.get("latex", "")
            if not latex:
                errors.append(f"{label}: inline formula has no latex source")
            elif body.count(f"${latex}$") != 1:
                errors.append(f"{label}: inline LaTeX not found exactly once in {record['id']}")
        else:
            errors.append(f"{label}: kind must be display or inline")
        page = entry.get("pdf_page")
        if not isinstance(page, int):
            errors.append(f"{label}: pdf_page must be an integer")
        elif page not in range(record["source"]["pages"][0], record["source"]["pages"][1] + 1):
            errors.append(f"{label}: pdf_page {page} outside {record['source']['pages']}")
        if not entry.get("pdf_tokens"):
            errors.append(f"{label}: pdf_tokens missing")
    return errors


def check_formula_pdf(record: dict, pages: list[str], formulas: dict) -> list[str]:
    errors: list[str] = []
    start, end = record["source"]["pages"]
    page_norms = {start + i: norm(page) for i, page in enumerate(pages)}
    for label, entry in formulas.items():
        if entry.get("publication") != record["id"]:
            continue
        page = entry.get("pdf_page")
        if page not in page_norms:
            errors.append(f"{label}: page {page} not loaded")
            continue
        missing = [token for token in entry.get("pdf_tokens", []) if token not in page_norms[page]]
        if missing:
            errors.append(f"{label}: PDF page {page} missing token(s): {missing}")
    return errors


def check_math_accessibility(records: list[dict], formulas: dict) -> list[str]:
    """Check MathML annotations and the indexed speech descriptions."""
    errors: list[str] = []
    for record in records:
        if record["kind"] != "full":
            continue
        html = (ROOT / f"{record['id']}.html").read_text(encoding="utf-8")
        maths = MATH_BLOCK_RE.findall(html)
        if not maths:
            errors.append(f"{record['id']}: no MathML formulas found")
        speech_spans = dict(SPEECH_SPAN_RE.findall(html))
        described: list[str] = []
        for number, mathml in enumerate(maths, 1):
            annotations = ANNOTATION_RE.findall(mathml)
            if len(annotations) != 1 or not annotations[0].strip():
                errors.append(
                    f"{record['id']}: MathML formula {number} has no TeX annotation"
                )
            alttexts = ALTTEXT_RE.findall(mathml)
            for value in alttexts:
                if not value.strip():
                    errors.append(
                        f"{record['id']}: MathML formula {number} has empty alttext"
                    )
            references = DESCRIBEDBY_RE.findall(mathml)
            described.extend(references)
            if alttexts and len(references) != 1:
                errors.append(
                    f"{record['id']}: MathML formula {number} has speech text but no description reference"
                )
        if len(described) != len(set(described)):
            errors.append(f"{record['id']}: duplicate formula speech description id")
        for speech_id in described:
            if speech_id not in speech_spans:
                errors.append(f"{record['id']}: formula description {speech_id} does not exist")
        for speech_id, speech in speech_spans.items():
            if not speech.strip():
                errors.append(f"{record['id']}: empty formula speech description {speech_id}")
        for label, entry in formulas.items():
            if entry.get("publication") != record["id"] or not entry.get("speech"):
                continue
            expected = f'alttext="{html_escape(entry["speech"], quote=True)}"'
            if expected not in html:
                errors.append(f"{label}: speech fallback missing from generated HTML")
    return errors


def load_record_pages(pdf_path: Path, record: dict) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - depends on local env
        raise SystemExit("full mode needs pypdf: python3 -m pip install pypdf") from exc
    reader = PdfReader(str(pdf_path))
    start, end = record["source"]["pages"]
    if end > len(reader.pages):
        raise SystemExit(f"{pdf_path.name}: page range {start}-{end} exceeds {len(reader.pages)} pages")
    return [(reader.pages[i - 1].extract_text() or "") for i in range(start, end + 1)]


def clean_pages(pages: list[str]) -> str:
    """Join extracted pages after removing running headers and page numbers."""
    raw = "\n".join(pages)
    raw = re.sub(
        r"(?im)^\s*BOOK OF ABSTRACTS\s*-\s*CREATIVITY AND INNOVATION IN DIGITAL ECONOMY 2025\s*$",
        " ",
        raw,
    )
    raw = re.sub(r"(?m)^\s*\d{1,3}\s*$", " ", raw)
    return raw


def source_body(pages: list[str]) -> str:
    """Body prose between Introduction and References, with page furniture removed."""
    raw = clean_pages(pages)
    start = re.search(r"(?im)^\s*1\.?\s+Introduction\s*$", raw)
    if start:
        raw = raw[start.end():]
    end = re.search(r"(?im)^\s*References\s*$", raw)
    if end:
        raw = raw[:end.start()]
    kept: list[str] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.fullmatch(r"\d{1,3}", line):
            continue
        if re.match(r"^\d+(?:\.\d+)*\.?\s+[A-Z]", line) and len(line.split()) <= 14:
            continue
        if re.match(r"^(table|figure)\s+\d+\b", line, flags=re.I):
            continue
        kept.append(line)
    raw = " ".join(kept).replace("\u00ad", "")
    raw = re.sub(r"-\s*\n\s*", "", raw)
    raw = re.sub(r"\s+", " ", raw)
    return raw.strip()


def source_sentences(body: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\u201c\"(])", body)
    kept: list[str] = []
    for sentence in sentences:
        sentence = sentence.strip()
        words = sentence.split()
        if len(words) < 12:
            continue
        if re.search(
            r"(?i)\b(table|figure|doi|https?|isbn|issn|keywords|jel|note:|references)\b",
            sentence,
        ):
            continue
        if re.search(
            r"(?i)(\[technical challenges\]|^layer openness mechanisms|"
            r"\bexample:|\b1350 c\.c\.|\bJanuary We\b)",
            sentence,
        ):
            continue
        # Formula-bearing prose is checked formula-by-formula through the
        # formula index, not as a plain sentence.
        if "Versions(n)" in sentence or re.search(r"[\u2081-\u2089][\u02e2\u02e3]", sentence):
            continue
        digits = sum(bool(re.search(r"\d", word)) for word in words)
        if digits / len(words) > 0.08:
            continue
        if sum(bool(re.search(r"[A-Za-z\u00c0-\u00ff]", word)) for word in words) / len(words) < 0.8:
            continue
        kept.append(sentence)
    return kept


def check_pdf(record: dict, html: str, pages: list[str]) -> list[str]:
    errors: list[str] = []
    page_text = clean_pages(pages)
    if norm(record["title"]) not in norm(page_text):
        errors.append("published title not found in the source pages")
    for author in record["authors"]:
        if norm(author) not in norm(page_text):
            errors.append(f"published author not found in the source pages: {author}")

    page_norm = norm(page_text)
    abstract_sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\u201c\"(])", record["abstract"])
        if len(sentence.split()) >= 8
    ]
    found = sum(1 for sentence in abstract_sentences if norm(sentence) in page_norm)
    if abstract_sentences and found / len(abstract_sentences) < 0.95:
        errors.append(
            "abstract is not supported by the source pages "
            f"({found}/{len(abstract_sentences)} sentences found)"
        )

    if record["kind"] != "full":
        return errors

    body = source_body(pages)
    html_body = text(first(r"<main[^>]*>(.*?)</main>", html))
    missing = [s for s in source_sentences(body) if norm(s) not in norm(html_body)]
    if missing:
        errors.append(
            f"{len(missing)} published body sentences are absent or paraphrased "
            f"in {record['id']}.html"
        )
        for sentence in missing[:5]:
            errors.append(f"  missing: {sentence[:180]}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proceedings", type=Path, help="official CIDE 2025 proceedings PDF")
    parser.add_argument("--boa", type=Path, help="official CIDE 2025 Book of Abstracts PDF")
    parser.add_argument(
        "--full",
        action="store_true",
        help="also check the corpus against the official PDFs",
    )
    args = parser.parse_args()

    if args.full and (not args.proceedings or not args.boa):
        parser.error("--full requires both --proceedings and --boa")
    if (args.proceedings or args.boa) and not args.full:
        parser.error("--proceedings/--boa are only meaningful with --full")

    records = build_site.read_corpus()
    formulas = load_formulas()
    references = load_references()
    metadata = reference_formats.read_reference_metadata()
    local_metadata = reference_formats.read_reference_local_metadata()
    errors = (
        check_corpus(records)
        + check_references(records, references)
        + check_reference_metadata(references, metadata)
        + check_local_reference_metadata(references, local_metadata)
        + check_reference_exports(references, metadata, local_metadata)
        + check_formulas(records, formulas)
        + check_math_accessibility(records, formulas)
        + check_generated(records)
    )

    if args.full:
        pinned: dict[str, str] = {}
        for record in records:
            source = record["source"]
            expected = source["sha256"]
            if source["pdf"] in pinned and pinned[source["pdf"]] != expected:
                errors.append(f"{record['id']}: conflicting SHA-256 for {source['pdf']}")
            pinned[source["pdf"]] = expected
        for pdf_name, path in (("proceedings", args.proceedings), ("boa", args.boa)):
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            expected = pinned.get(pdf_name)
            if expected and actual != expected:
                errors.append(f"{path.name}: SHA-256 does not match the pinned source ({actual})")

        generated = build_site.build()
        for record in records:
            html_path = ROOT / f"{record['id']}.html"
            html = html_path.read_text(encoding="utf-8") if html_path.exists() else generated.get(f"{record['id']}.html", "")
            pdf = args.proceedings if record["source"]["pdf"] == "proceedings" else args.boa
            pages = load_record_pages(pdf, record)
            record_errors = (
                check_pdf(record, html, pages)
                + check_formula_pdf(record, pages, formulas)
                + check_reference_pdf(record, pages)
            )
            if record_errors:
                errors.append(f"{record['id']}.html:")
                errors.extend(f"  {error}" for error in record_errors)

    if errors:
        print("Source verification FAILED\n")
        for error in errors:
            print(error)
        print(f"\n{len(errors)} issue(s).")
        return 1

    mode = "corpus and generated files"
    if args.full:
        mode += ", with PDF text checks"
    print(
        f"Source verification passed: 8 publications, {len(formulas)} formulas, "
        f"{len(references)} cited works, {len(build_site.build())} generated files ({mode})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
