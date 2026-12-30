#!/usr/bin/env python3
"""Verify the ALIS publication catalogue against its single canonical source.

`corpus/publications.jsonl` is the source of truth for metadata and abstracts;
`corpus/text/*.md` holds the four full-paper bodies; `corpus/references.json`
is the consolidated bibliography. The HTML pages, catalogue, bibliography,
BibTeX, CSL-JSON and sitemap are generated from that corpus.

Default mode (no external CIDE PDFs needed):

    python3 scripts/verify_sources.py

It checks that every committed generated file is byte-for-byte what the
generator produces from the corpus, that the corpus is internally consistent,
that every formula label and inline LaTeX source matches `corpus/formulas.json`,
that every MathML block has a TeX annotation and that indexed speech fallbacks
have both an `alttext` and a valid hidden description reference, that every
published numbered reference is indexed once in `corpus/references.json` with
the right citation, that every generated href ends without sentence punctuation
or an unmatched delimiter, that every DOI record in
`corpus/reference_metadata.json` still matches its citation, and that the
reviewed canonical manuscript inputs match the recorded content lock.

Full mode also checks the corpus against the official publisher PDFs:

    python3 scripts/verify_sources.py \
        --proceedings /path/to/proceedings.pdf \
        --boa /path/to/abstracts.pdf --full

Full mode needs `pypdf` (`python3 -m pip install pypdf`). It verifies the pinned
publisher files, current headers, keywords, classification, complete conference
abstract text, and original-source snapshot using that snapshot's verifier.
The current reviewed manuscript files are separately protected by the content
lock. Any intentional manuscript change requires reviewing the exact diff and
updating the affected lock digest; do not regenerate it indiscriminately.
"""

from __future__ import annotations

import argparse
import io
import subprocess
import tarfile
import tempfile
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime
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
        if record.get("canonical") != f"{build_site.BASE_URL}{rid}.html":
            errors.append(f"{rid}: canonical URL does not match the site base and publication id")
        if record.get("kind") not in {"full", "abstract", "journal"}:
            errors.append(f"{rid}: kind must be full, abstract or journal")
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
        if record.get("kind") != "journal" and record.get("related") not in seen and record.get("related") not in {r.get("id") for r in records}:
            errors.append(f"{rid}: related id does not exist: {record.get('related')}")
        if [a.get("name") for a in record.get("authors_meta", [])] != record.get("authors"):
            errors.append(f"{rid}: authors_meta does not match authors")
        source = record.get("source", {})
        if source.get("pdf") not in {"proceedings", "boa", "jfme"}:
            errors.append(f"{rid}: invalid source.pdf")
        if not re.fullmatch(r"[0-9a-f]{64}", source.get("sha256", "")):
            errors.append(f"{rid}: invalid source.sha256")
        if record.get("kind") == "journal":
            venue = record.get("venue", {})
            ident = record.get("identifier", {})
            if not all(venue.get(k) for k in ("journal", "publisher", "volume", "issue", "issn")) or ident.get("type") != "DOI" or not ident.get("value"):
                errors.append(f"{rid}: missing journal citation metadata")
            if source.get("pdf") != "jfme" or source.get("license") != "CC BY-NC-ND 4.0":
                errors.append(f"{rid}: journal source or published license mismatch")
            journal_authors = record.get("authors_meta", [])
            corresponding = [a for a in journal_authors if a.get("name") == record.get("corresponding_author")]
            if len(corresponding) != 1 or record.get("corresponding_email") not in corresponding[0].get("emails", []):
                errors.append(f"{rid}: corresponding contact does not belong to the designated author")
            markers = [a.get("footnote") for a in journal_authors]
            if not all(isinstance(marker, str) and marker.isdigit() for marker in markers) or len(set(markers)) != len(markers):
                errors.append(f"{rid}: invalid publication affiliation markers")
            path = ROOT / source.get("path", "")
            if not path.is_file() or ROOT / "sources" not in path.resolve().parents:
                errors.append(f"{rid}: original journal PDF missing or invalid path")
            elif hashlib.sha256(path.read_bytes()).hexdigest() != source.get("sha256"):
                errors.append(f"{rid}: original journal PDF SHA-256 mismatch")
            if record.get("related") is not None or record.get("body"):
                errors.append(f"{rid}: journal PDF must not be represented as a conference or adapted body")
            transcription = record.get("transcription", {})
            transcription_path = ROOT / "corpus" / transcription.get("path", "")
            if not transcription_path.is_file() or ROOT / "corpus" / "text" not in transcription_path.resolve().parents:
                errors.append(f"{rid}: missing pinned journal transcription")
            else:
                fragment = transcription_path.read_text(encoding="utf-8")
                if hashlib.sha256(transcription_path.read_bytes()).hexdigest() != transcription.get("sha256"):
                    errors.append(f"{rid}: journal transcription SHA-256 mismatch")
                if len(re.findall(r'<li id="jfme-ref-\d+" value="\d+">', fragment)) != transcription.get("references"):
                    errors.append(f"{rid}: journal reference count mismatch")
                if fragment.count('<table id="jfme-table-') != transcription.get("tables"):
                    errors.append(f"{rid}: journal table count mismatch")
                if fragment.count('<div class="formula">') != transcription.get("equations"):
                    errors.append(f"{rid}: journal equation count mismatch")
                if fragment.count('<img class="paper-figure-image"') != len(transcription.get("figures", [])):
                    errors.append(f"{rid}: journal figure count mismatch")
                for figure in transcription.get("figures", []):
                    fp = ROOT / figure["path"]
                    if not fp.is_file() or ROOT / "figures" not in fp.resolve().parents or hashlib.sha256(fp.read_bytes()).hexdigest() != figure["sha256"]:
                        errors.append(f"{rid}: original journal figure missing or changed: {figure['path']}")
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



class VisibleProseCollector(HTMLParser):
    """Collect rendered text without flattening inline tags into fake spaces."""

    BLOCKS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "figcaption",
              "caption", "div", "dd", "dt", "br", "section", "article"}
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
            "param", "source", "track", "wbr"}
    SKIP = {"math", "script", "style", "pre", "code", "svg"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.paragraphs: list[str] = []
        self.skip_depth = 0

    def flush(self) -> None:
        value = " ".join("".join(self.parts).split())
        if value:
            self.paragraphs.append(value)
        self.parts.clear()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.skip_depth:
            if tag not in self.VOID:
                self.skip_depth += 1
            return
        classes = set((dict(attrs).get("class") or "").split())
        if tag in self.BLOCKS:
            self.flush()
        if tag in self.SKIP or "formula" in classes or any(c.startswith("math-speech") for c in classes):
            if tag in {"math", "code"}:
                self.parts.append("\ufffc")  # visible inline expression, not a deleted word
            if tag not in self.VOID:
                self.skip_depth = 1

    def handle_endtag(self, tag: str) -> None:
        if self.skip_depth:
            self.skip_depth -= 1
        elif tag in self.BLOCKS:
            self.flush()

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.parts.append(data)


PROSE_SPACING_PATTERNS = (
    ("space before punctuation", re.compile(r"(?<=\S)\s+[,.;:!?](?=\s|$|[)\]”’\"])") ),
    ("space after opening bracket", re.compile(r"[\(\[]\s+(?=\w)")),
    ("space before closing bracket", re.compile(r"(?<=\w)\s+[\)\]]")),
    ("space in numerical range", re.compile(r"(?<=\d)(?:\s+–\s*|–\s+)(?=\d)")),
)


def check_rendered_typography(output: dict[str, str], records: list[dict]) -> list[str]:
    """Catch extraction/markup spacing errors and missing numbered captions.

    Formulas, code and quoted bibliography titles are not rewritten; the
    checker reports exact visible snippets so a human can review them.
    """
    errors = []
    for record in records:
        name = record["id"] + ".html"
        page = output[name]
        collector = VisibleProseCollector()
        collector.feed(page)
        collector.flush()
        for paragraph in collector.paragraphs:
            for label, pattern in PROSE_SPACING_PATTERNS:
                for match in pattern.finditer(paragraph):
                    snippet = paragraph[max(0, match.start() - 25):match.end() + 25]
                    errors.append(f"{name}: {label}: {snippet!r}")
        if record["kind"] in {"full", "journal"}:
            count = len(re.findall(r"<table(?:\s|>)", page, flags=re.I))
            captions = []
            for body in re.findall(r'<p class="table-caption">(.*?)</p>', page, flags=re.S):
                visible = " ".join(unescape(re.sub(r"<[^>]+>", "", body)).split())
                found = re.match(r"^Table (\d+)[.:]\s", visible)
                if found:
                    captions.append(int(found.group(1)))
            if captions != list(range(1, count + 1)):
                errors.append(f"{name}: numbered table captions {captions} do not match {count} tables")
    return errors


GITHUB_REVISION_LINK = re.compile(
    r"https?://(?:www\.)?github\.com/[^/\s<>\"]+/[^/\s<>\"]+/"
    r"(?:blob|tree|commit)/[0-9a-f]{7,40}(?=[/\s<>\"?#]|$)", re.I,
)
ACCESS_DATE = re.compile(
    r"\b(?:accessed|retrieved|consulted|access date|date of access|consultato|consultazione)"
    r"\s*(?:on|il|:)?\s*(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/.]\d{1,2}[/.]\d{2,4}|"
    r"(?:\d{1,2}\s+)?(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+(?:\d{1,2},?\s+)?\d{4})", re.I,
)


def check_bibliography_links(output: dict[str, str], records: list[dict]) -> list[str]:
    """Keep bibliography links stable; evidence in the paper body may stay pinned."""
    errors = []
    bibliographies = {name: output[name] for name in (
        "bibliography.html", "references.bib", "references.csl.json",
        "publications.bib", "publications.csl.json",
    )}
    for record in records:
        if record["kind"] not in {"full", "journal"}:
            continue
        name = record["id"] + ".html"
        heading = re.search(r"<h2[^>]*>References</h2>", output[name], flags=re.I)
        if heading is None:
            errors.append(f"{name}: bibliography section missing")
        else:
            bibliographies[name] = output[name][heading.end():]
    for name, value in bibliographies.items():
        value = unescape(value)
        if GITHUB_REVISION_LINK.search(value):
            errors.append(f"{name}: bibliography contains a commit-specific GitHub link")
        if (ACCESS_DATE.search(value) or re.search(r"^\s*urldate\s*=", value, flags=re.M | re.I)
                or re.search(r'"accessed"\s*:', value)):
            errors.append(f"{name}: bibliography contains an access/retrieval date")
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
    errors.extend(check_rendered_typography(output, records))
    errors.extend(check_bibliography_links(output, records))
    for kind, expected in (("full", 4), ("abstract", 4), ("journal", 1)):
        actual = sum(record["kind"] == kind for record in records)
        if actual != expected:
            errors.append(f"expected {expected} {kind} publications, found {actual}")
    if len({record["number"] for record in records}) != len(records):
        errors.append("duplicate publication numbers")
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
            elif not any(
                reference_core(items[number]).startswith(reference_core(candidate))
                or reference_core(candidate).startswith(reference_core(items[number]))
                for candidate in (source_citation, entry["citation"])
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
    if norm(record.get("published_title", record["title"])) not in norm(page_text):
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


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ORCID_RE = re.compile(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", re.I)


CONTENT_LOCK_PATHS = (
    "corpus/publications.jsonl",
    "corpus/formulas.json",
    "corpus/references.json",
    "corpus/text/alis.md",
    "corpus/text/merlt.md",
    "corpus/text/rlcf.md",
    "corpus/text/kcp.md",
    "corpus/text/open-finance.html",
)


def check_content_lock() -> list[str]:
    """Detect accidental changes to the reviewed manuscript and citation inputs.

    Update the lock only after inspecting the exact manuscript changes. This
    is an integrity check, independent of the checks against publisher PDFs.
    """
    path = ROOT / "corpus" / "content-lock.json"
    try:
        lock = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ["Reviewed manuscript content lock missing or invalid"]
    if set(lock) != set(CONTENT_LOCK_PATHS):
        return ["Reviewed manuscript content lock does not cover the expected files"]
    errors = []
    for rel in CONTENT_LOCK_PATHS:
        file = ROOT / rel
        if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != lock[rel]:
            errors.append(f"Reviewed manuscript content changed: {rel}")
    return errors


def source_words(value: str) -> list[str]:
    """Unicode word sequence; ignore only layout, case, and punctuation."""
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", unescape(value)).lower())


def check_pdf_keywords(record: dict, raw: str) -> list[str]:
    rid = record["id"]
    keywords = re.search(r"Keywords\s*:\s*(.*?)JEL\s+classification\s*:", raw, flags=re.I | re.S)
    jel = re.search(r"JEL\s+classification\s*:\s*([^\n]+)", raw, flags=re.I)
    errors = []
    if not keywords or " ".join(keywords.group(1).split()) != record["keywords"]:
        errors.append(f"{rid}: keywords differ from the pinned PDF")
    if not jel or " ".join(jel.group(1).split()) != record["jel"]:
        errors.append(f"{rid}: JEL classification differs from the pinned PDF")
    return errors


def check_header_sources(records: list[dict], proceedings: Path, boa: Path) -> list[str]:
    """Check current catalogue header provenance against pinned publisher PDFs.

    Title comparisons use the recorded publication title where available.
    Journal contacts are checked against the author affiliation footnotes;
    corresponding-author metadata must point to a complete author record.
    """
    from pypdf import PdfReader

    errors = []
    paths = {"proceedings": proceedings, "boa": boa}
    readers = {}
    for record in records:
        rid, src = record["id"], record["source"]
        kind = src["pdf"]
        path = ROOT / src["path"] if kind == "jfme" else paths[kind]
        if kind not in readers:
            if hashlib.sha256(path.read_bytes()).hexdigest() != src["sha256"]:
                errors.append(f"{rid}: header PDF differs from pinned source")
                continue
            readers[kind] = PdfReader(path)
        pdf = readers[kind]
        raw = pdf.pages[src["pages"][0] - 1].extract_text() or ""
        expected_title = record.get("published_title", record["title"])
        if norm(expected_title) not in norm(raw):
            errors.append(f"{rid}: published title not found on pinned first page")

        if kind in {"proceedings", "jfme"}:
            errors.extend(check_pdf_keywords(record, raw))

        if kind == "proceedings":
            source_note = re.search(r"(?im)^Note:\s*[^\n]*?\(([^()]+)\)\.?\s*$", raw)
            if not source_note:
                errors.append(f"{rid}: source reference note not found")
            else:
                expected_note = "Note: A prior version of this abstract is available in the references (" + source_note.group(1) + ")."
                if source_words(text(record["html"]["note"])) != source_words(expected_note):
                    errors.append(f"{rid}: source reference note or citation is missing")
                if f'href="{record["related"]}.html"' not in record["html"]["note"]:
                    errors.append(f"{rid}: source reference note points to the wrong abstract")
            header = re.split(r"\bAbstract\s*:", raw, maxsplit=1, flags=re.I)[0]
            markers_html = record["html"]["authors"]
            for index, name in enumerate(record["authors"], 1):
                marker = str(index) + ("*" if index == 1 else "")
                if not re.search(re.escape(name) + r"\s*" + re.escape(marker), header):
                    errors.append(f"{rid}: publisher author marker differs for {name}")
                if name + f"<sup>{marker}</sup>" not in markers_html:
                    errors.append(f"{rid}: site author marker differs for {name}")
            affiliations = record["html"]["affiliations"]
            published_emails = set(EMAIL_RE.findall(header))
            site_emails = set(re.findall(r'mailto:([^"]+)', affiliations))
            if published_emails != site_emails:
                errors.append(f"{rid}: site contact addresses differ from pinned first page")
            if set(ORCID_RE.findall(header)) != set(ORCID_RE.findall(affiliations)):
                errors.append(f"{rid}: site ORCID identifiers differ from pinned first page")
            # Each affiliation starts at its numbered marker and ends at its
            # ORCID. Whitespace, punctuation and HTML line breaks are visual.
            for affiliation in re.findall(r"<sup>\d+</sup>\s*([^<]+)<br", affiliations):
                if norm(unescape(affiliation)) not in norm(header):
                    errors.append(f"{rid}: site affiliation differs from pinned first page")
            if "* Corresponding author" not in affiliations:
                errors.append(f"{rid}: missing corresponding-author note")
            # Proceedings page numbers are printed; BoA v4 has no printed
            # folio on these pages, so its physical PDF locators are separate.
            for physical, expected in zip(src["pages"], (record["pages"]["first"], record["pages"]["last"])):
                source_text = pdf.pages[physical - 1].extract_text() or ""
                if not re.match(r"\s*" + str(expected) + r"\s*(?:\n|$)", source_text):
                    errors.append(f"{rid}: proceedings folio {expected} not verified")

        elif kind == "boa":
            line = next((line for line in raw.splitlines() if line.startswith("by ")), "")
            fields = [part.strip() for part in line.removeprefix("by ").split("|")]
            if list(map(norm, fields[:len(record["authors"])])) != list(map(norm, record["authors"])):
                errors.append(f"{rid}: abstract author order differs from source byline")
            affiliation_html = re.sub(r"<sup>.*?</sup>", "", record["html"]["affiliations"])
            if norm(text(affiliation_html)) != norm(" ".join(fields[len(record["authors"]):])):
                errors.append(f"{rid}: abstract affiliations differ from source byline")
            pages = [pdf.pages[i - 1].extract_text() or "" for i in range(src["pages"][0], src["pages"][1] + 1)]
            whole = clean_pages(pages)
            byline = re.search(r"(?m)^by [^\n]+\n", whole)
            if not byline or source_words(whole[byline.end():]) != source_words(record["abstract"]):
                errors.append(f"{rid}: complete abstract text differs from pinned PDF")

        else:
            doi = record["identifier"]["value"]
            if doi not in raw:
                errors.append(f"{rid}: journal DOI differs from pinned PDF")
            for label, saved_date in record["history"].items():
                match = re.search(rf"(?i)\b{re.escape(label)}\s*:\s*(\d{{1,2}}\s+[A-Za-z]{{3}}\.?\s+\d{{4}})", raw)
                if not match or datetime.strptime(" ".join(match.group(1).replace(".", "").split()), "%d %b %Y").date().isoformat() != saved_date:
                    errors.append(f"{rid}: journal {label} date differs from pinned PDF")
            for a in record["authors_meta"]:
                marker = a.get("footnote", "")
                if not re.search(re.escape(a["name"]) + r"\s*" + re.escape(marker), raw, flags=re.I):
                    errors.append(f"{rid}: journal author marker differs for {a['name']}")
                # The affiliation footnote supplies each author's contact addresses.
                footnote = re.search(
                    r"(?m)^\s*" + re.escape(marker) + r"\s+([^\n]*(?:\n(?!\s*\d+\s+)[^\n]*)*)",
                    raw,
                )
                if footnote is None or norm(a["affiliation"]) not in norm(footnote.group(1)):
                    errors.append(f"{rid}: journal affiliation differs for {a['name']}")
                    continue
                if set(a.get("emails", [])) != set(EMAIL_RE.findall(footnote.group(1))):
                    errors.append(f"{rid}: journal contact addresses differ for {a['name']}")
                joined = re.sub(r"(?<=\d)-\s+(?=\d{4})", "-", footnote.group(1))
                if not any(orcid in a["orcid"] for orcid in ORCID_RE.findall(joined)):
                    errors.append(f"{rid}: journal ORCID differs for {a['name']}")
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
        + check_content_lock()
        + check_references(records, references)
        + check_reference_metadata(references, metadata)
        + check_local_reference_metadata(references, local_metadata)
        + check_reference_exports(references, metadata, local_metadata)
        + check_formulas(records, formulas)
        + check_math_accessibility(records, formulas)
        + check_generated(records)
    )

    if args.full:
        errors += check_header_sources(records, args.proceedings, args.boa)
        # The published corpus is reproducibly checked against the exact
        # publisher PDFs using the original verifier at this immutable commit.
        # The current catalogue is independently checked above.
        snapshot = "bb3650b6e0d631854c66c3d49dc2e9eb6b8d4fe3"
        archive = subprocess.run(
            ["git", "-C", str(ROOT), "archive", snapshot],
            capture_output=True,
        )
        if archive.returncode:
            errors.append(f"Published source snapshot unavailable: {snapshot}; fetch repository history before --full")
        else:
            with tempfile.TemporaryDirectory(prefix="alis-published-") as directory:
                with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
                    tar.extractall(directory, filter="data")
                check = subprocess.run(
                    [sys.executable, str(Path(directory) / "scripts" / "verify_sources.py"),
                     "--proceedings", str(args.proceedings.resolve()),
                     "--boa", str(args.boa.resolve()), "--full"],
                    capture_output=True, text=True,
                )
                if check.returncode:
                    errors.append("Published-source snapshot failed verification: " + check.stdout + check.stderr)
                else:
                    print(check.stdout.strip())

    if errors:
        print("Source verification FAILED\n")
        for error in errors:
            print(error)
        print(f"\n{len(errors)} issue(s).")
        return 1

    mode = "corpus and generated files"
    if args.full:
        mode += ", published-source snapshot checked against PDF"
    print(
        f"Source verification passed: {len(records)} publications, {len(formulas)} formulas, "
        f"{len(references)} cited works, {len(build_site.build())} generated files ({mode})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
