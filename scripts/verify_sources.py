#!/usr/bin/env python3
"""Verify the eight CIDE 2025 publication pages against their sources.

The source of truth is the official published PDFs:

  Proceedings:
    https://cide25.upg-elearning.ro/wp-content/uploads/2026/03/
    2025-CIDE-BOOKv8-final-10.03.2026-corect-ed_FINAL-1.pdf
  Book of Abstracts:
    https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/
    Abstracts-Book_CIDE2025v4.pdf

`sources/abstracts.json` is a snapshot of the published abstracts and page
ranges, with the SHA-256 of both PDFs. It is checked here, and the HTML pages
are checked against it.

Default mode (no PDFs needed):

    python3 scripts/verify_sources.py

Full mode (also checks the abstracts against the PDFs and measures how much of
the published full text is actually present in the four proceedings pages):

    python3 scripts/verify_sources.py \
        --proceedings /path/to/proceedings.pdf \
        --boa /path/to/abstracts.pdf --full

Full mode needs `pypdf` (`python3 -m pip install pypdf`). It exits non-zero if
any source sentence is absent or paraphrased. This is intentional: the four
proceedings pages are currently abridged, and the verifier must not hide it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "sources" / "abstracts.json"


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
    fragment = re.sub(r"<br\s*/?>", " ", fragment, flags=re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return " ".join(unescape(fragment).split())


def first(pattern: str, html: str, flags: int = re.S | re.I) -> str:
    match = re.search(pattern, html, flags)
    return match.group(1) if match else ""


def page_abstract(html: str, kind: str) -> str:
    """The abstract exactly as rendered on the page."""
    if kind == "full-paper":
        paragraph = first(r'<div class="abstract-box">.*?<p[^>]*>(.*?)</p>', html)
        paragraphs = [paragraph] if paragraph else []
    else:
        main = first(r"<main[^>]*>(.*?)</main>", html)
        section = first(r"<section[^>]*>(.*?)</section>", main)
        paragraphs = re.findall(r"<p[^>]*>(.*?)</p>", section, flags=re.S | re.I)
    return " ".join(text(p) for p in paragraphs)


def meta(html: str, name: str) -> list[str]:
    return [
        unescape(m.group(1)).strip()
        for m in re.finditer(
            rf'<meta\s+name="{re.escape(name)}"\s+content="([^"]*)"',
            html,
            flags=re.I,
        )
    ]


def printed_pages(value: str) -> tuple[str, str]:
    match = re.fullmatch(r"\s*(\d+)\s*[-\u2013]\s*(\d+)\s*", value)
    if not match:
        raise ValueError(f"invalid printed page range: {value!r}")
    return match.group(1), match.group(2)


def check_metadata(record: dict, html: str) -> list[str]:
    errors: list[str] = []
    title = text(first(r"<h1[^>]*>(.*?)</h1>", html))
    if norm(title) != norm(record["title"]):
        errors.append(f'h1 title: expected "{record["title"]}", got "{title}"')

    citation_title = meta(html, "citation_title")
    if not citation_title or norm(citation_title[0]) != norm(record["title"]):
        errors.append("citation_title does not match the published title")

    authors = meta(html, "citation_author")
    for author in record["authors"]:
        if not any(norm(author) == norm(a) for a in authors):
            errors.append(f"citation_author missing: {author}")

    year = meta(html, "citation_publication_date")
    if not year or year[0] != str(record["year"]):
        errors.append(f"citation_publication_date: expected {record['year']}")

    first_page, last_page = printed_pages(record["printed_pages"])
    if meta(html, "citation_firstpage") != [first_page]:
        errors.append(f"citation_firstpage: expected {first_page}")
    if meta(html, "citation_lastpage") != [last_page]:
        errors.append(f"citation_lastpage: expected {last_page}")

    identifier = record["identifier"]
    key = "citation_isbn" if identifier.startswith("978") else "citation_issn"
    if identifier not in meta(html, key):
        errors.append(f"{key}: expected {identifier}")

    canonical = first(r'<link\s+rel="canonical"\s+href="([^"]+)"', html)
    if canonical != record["canonical"]:
        errors.append(f"canonical: expected {record['canonical']}, got {canonical}")

    page_meta = text(first(r'<div class="paper-meta"[^>]*>(.*?)</div>', html))
    if f"pp. {record['printed_pages']}" not in page_meta:
        errors.append(f'visible page range missing: "pp. {record["printed_pages"]}"')
    if identifier not in page_meta:
        errors.append(f"visible identifier missing: {identifier}")

    if record["type"] == "full-paper":
        if not meta(html, "citation_fulltext_html_url"):
            errors.append("citation_fulltext_html_url missing")
    return errors


def check_abstract(record: dict, html: str) -> list[str]:
    expected = record["abstract"]
    actual = page_abstract(html, record["type"])
    if norm(actual) != norm(expected):
        ratio = SequenceMatcher(None, norm(expected).split(), norm(actual).split()).ratio()
        return [f"abstract differs from source snapshot (similarity {ratio:.4f})"]
    return []


def check_index() -> list[str]:
    errors: list[str] = []
    path = ROOT / "index.html"
    if not path.exists():
        return ["index.html missing"]
    html = path.read_text(encoding="utf-8")
    alternates = re.findall(r'<link\s+rel="alternate"[^>]+href="([^"]+)"', html, flags=re.I)
    for expected in ("publications.bib", "publications.csl.json", "sources/abstracts.json"):
        if not any(url.endswith(expected) for url in alternates):
            errors.append(f'index alternate link missing: {expected}')
    for expected in ("publications.bib", "publications.csl.json", "sources/abstracts.json"):
        if not re.search(rf'<a\s+href="{re.escape(expected)}"', html):
            errors.append(f"index visible link missing: {expected}")
    if '<link rel="canonical" href="https://avvohacker.github.io/publications/">' not in html:
        errors.append("index canonical missing or wrong")
    return errors


def load_record_pages(pdf_path: Path, record: dict) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - depends on local env
        raise SystemExit(
            "full mode needs pypdf: python3 -m pip install pypdf"
        ) from exc
    reader = PdfReader(str(pdf_path))
    start, end = record["pdf_pages"]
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
        # Drop section and subsection headings that would otherwise be glued
        # to the following sentence by PDF extraction.
        if re.match(r"^\d+(?:\.\d+)*\.?\s+[A-Z]", line) and len(line.split()) <= 14:
            continue
        if re.match(r"^(table|figure)\s+\d+\b", line, flags=re.I):
            continue
        kept.append(line)
    raw = " ".join(kept).replace("\u00ad", "")
    raw = re.sub(r"-\s*\n\s*", "", raw)  # join words hyphenated across lines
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
        # PDF extraction glues figure/table fragments and page-break words to
        # prose. These are layout artefacts, not prose the page must contain.
        if re.search(
            r"(?i)(\[technical challenges\]|^layer openness mechanisms|"
            r"\bexample:|\b1350 c\.c\.|\bJanuary We\b)",
            sentence,
        ):
            continue
        digits = sum(bool(re.search(r"\d", word)) for word in words)
        if digits / len(words) > 0.08:
            continue
        if sum(bool(re.search(r"[A-Za-z\u00c0-\u00ff]", word)) for word in words) / len(words) < 0.8:
            continue
        kept.append(sentence)
    return kept


def check_full_text(record: dict, html: str, pages: list[str]) -> list[str]:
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
            "abstract snapshot is not supported by the source pages "
            f"({found}/{len(abstract_sentences)} sentences found)"
        )

    if record["type"] != "full-paper":
        return errors

    body = source_body(pages)
    html_body = text(first(r"<main[^>]*>(.*?)</main>", html))
    missing = [s for s in source_sentences(body) if norm(s) not in norm(html_body)]
    if missing:
        errors.append(
            f"{len(missing)} published body sentences are absent or paraphrased "
            f"in {record['html']}"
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
        help="also check abstracts and full-paper bodies against the PDFs",
    )
    args = parser.parse_args()

    if args.full and (not args.proceedings or not args.boa):
        parser.error("--full requires both --proceedings and --boa")

    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    records = snapshot["publications"]
    errors: list[str] = []

    if args.full:
        for key, path in (("proceedings_sha256", args.proceedings), ("boa_sha256", args.boa)):
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != snapshot[key]:
                errors.append(f"{path.name}: SHA-256 does not match the pinned source ({actual})")

    for record in records:
        path = ROOT / record["html"]
        if not path.exists():
            errors.append(f'{record["html"]}: file missing')
            continue
        html = path.read_text(encoding="utf-8")
        record_errors = check_metadata(record, html) + check_abstract(record, html)
        if args.full:
            pdf = args.proceedings if record["source_pdf"] == "proceedings" else args.boa
            record_errors += check_full_text(record, html, load_record_pages(pdf, record))
        if record_errors:
            errors.append(f'{record["html"]}:')
            errors.extend(f"  {error}" for error in record_errors)

    errors.extend(check_index())

    if errors:
        print("Source verification FAILED\n")
        for error in errors:
            print(error)
        print(f"\n{len(errors)} issue(s).")
        return 1

    mode = "metadata, abstracts and full text" if args.full else "metadata and abstracts"
    print(f"Source verification passed: {len(records)} pages checked ({mode}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
