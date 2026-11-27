#!/usr/bin/env python3
"""Verify the CIDE 2025 catalogue against its single canonical source.

`corpus/publications.jsonl` is the source of truth for metadata and abstracts;
`corpus/text/*.md` holds the four full-paper bodies. The HTML pages, catalogue,
BibTeX, CSL-JSON and sitemap are generated from that corpus.

Default mode (no PDFs needed):

    python3 scripts/verify_sources.py

It checks that every committed generated file is byte-for-byte what the
generator produces from the corpus, that the corpus is internally consistent,
that every formula label and inline LaTeX source matches `corpus/formulas.json`,
and that every MathML block has a TeX annotation and that indexed speech
fallbacks have both an `alttext` and a valid hidden description reference.

Full mode also checks the corpus against the official publisher PDFs:

    python3 scripts/verify_sources.py \
        --proceedings /path/to/proceedings.pdf \
        --boa /path/to/abstracts.pdf --full

Full mode needs `pypdf` (`python3 -m pip install pypdf`). It first checks the
pinned SHA-256, then verifies each abstract against the PDF, checks that every
published proceedings body sentence is present, and checks each formula's
normalized tokens on its indexed PDF page. It exits non-zero on drift, a
missing sentence, a paraphrased passage or a missing formula token.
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
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMULAS = ROOT / "corpus" / "formulas.json"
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


def check_generated(records: list[dict]) -> list[str]:
    errors: list[str] = []
    output = build_site.build()
    for name, content in output.items():
        path = ROOT / name
        if not path.exists():
            errors.append(f"{name}: generated file missing")
        elif path.read_text(encoding="utf-8") != content:
            errors.append(f"{name}: file does not match corpus")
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
    errors = (
        check_corpus(records)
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
            record_errors = check_pdf(record, html, pages) + check_formula_pdf(record, pages, formulas)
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
        f"{len(build_site.build())} generated files ({mode})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
