#!/usr/bin/env python3
"""Build the CIDE 2025 publication site from corpus/publications.jsonl.

The corpus is the single source of truth for metadata, abstracts and full-text
paths; corpus/references.json is the consolidated bibliography and
corpus/reference_metadata.json is its Crossref snapshot. HTML pages, the
catalogue, bibliography, publication/reference BibTeX and CSL-JSON and the
sitemap are generated from them. Run with --check to verify committed output is
current without writing.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

from reference_formats import (
    read_reference_metadata,
    read_reference_local_metadata,
    reference_bibtex,
    reference_csl,
)

try:
    import markdown
    from latex2mathml.converter import convert as latex_to_mathml
except ImportError:  # pragma: no cover - exercised only on a bare checkout
    sys.exit("Missing dependency: python3 -m pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus" / "publications.jsonl"
FORMULAS = ROOT / "corpus" / "formulas.json"
REFERENCES = ROOT / "corpus" / "references.json"
TEMPLATES = ROOT / "templates"
BASE_URL = "https://avvohacker.github.io/publications/"
CITE_LABELS = {"alis": "ALIS", "merlt": "MERL-T", "rlcf": "RLCF", "kcp": "KCP"}
CITE_ORDER = list(CITE_LABELS)


def read_corpus() -> list[dict]:
    records = []
    for line_no, line in enumerate(CORPUS.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{CORPUS}:{line_no}: invalid JSON: {exc}") from exc
    records.sort(key=lambda r: r["number"])
    return records


def read_references() -> dict[str, dict]:
    try:
        data = json.loads(REFERENCES.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"Missing bibliography: {REFERENCES}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{REFERENCES}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit("corpus/references.json must contain an object")
    return data


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def cite_html(text: str) -> str:
    """Escape a citation and keep its simple *italic* emphasis."""
    escaped = esc(text)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)


FORMULA_BLOCK_RE = re.compile(
    r"<!--\s*formula:([a-z0-9-]+)\s*-->\s*\$\$(.+?)\$\$", re.DOTALL
)
INLINE_FORMULA_RE = re.compile(r"(?<!\\)\$(?!\$)([^$\n]+?)\$(?!\$)")
MATH_RE = re.compile(r"<math\b([^>]*)>(.*)</math>", re.DOTALL)


@lru_cache(maxsize=1)
def formula_speech() -> tuple[dict[str, str], dict[str, str]]:
    """Speech fallbacks keyed by display label and by exact inline LaTeX."""
    if not FORMULAS.is_file():
        return {}, {}
    data = json.loads(FORMULAS.read_text(encoding="utf-8"))
    by_label = {
        label: entry["speech"]
        for label, entry in data.items()
        if entry.get("speech")
    }
    by_tex = {
        entry["latex"].strip(): entry["speech"]
        for entry in data.values()
        if entry.get("latex") and entry.get("speech")
    }
    return by_label, by_tex


def add_math_accessibility(
    mathml: str, tex: str, speech: str | None, speech_id: str | None
) -> str:
    """Add parallel LaTeX markup and, where useful, a speech description."""
    match = MATH_RE.fullmatch(mathml.strip())
    if not match:
        raise SystemExit(f"Unexpected MathML root for formula: {tex!r}")
    attrs, body = match.groups()
    if speech:
        attrs += f' alttext="{esc(speech)}"'
    if speech_id:
        attrs += f' aria-describedby="{esc(speech_id)}"'
    annotation = esc(tex.strip())
    return (
        f"<math{attrs}><semantics>{body}"
        f'<annotation encoding="application/x-tex">{annotation}</annotation>'
        "</semantics></math>"
    )


def render_formula(
    tex: str,
    *,
    display: bool,
    label: str | None = None,
    speech: str | None = None,
    speech_id: str | None = None,
) -> str:
    try:
        mathml = latex_to_mathml(tex.strip())
    except Exception as exc:  # pragma: no cover - invalid formula authoring
        raise SystemExit(f"Cannot render formula {label or tex!r}: {exc}") from exc
    mathml = mathml.replace(
        'display="inline"', f'display="{"block" if display else "inline"}"', 1
    )
    mathml = add_math_accessibility(mathml, tex, speech, speech_id)
    speech_html = ""
    if speech and speech_id:
        speech_html = f'<span class="math-speech sr-only" id="{speech_id}">{esc(speech)}</span>'
    if not display:
        return f'<span class="math-inline">{mathml}{speech_html}</span>'
    return (
        f'<div class="formula" id="formula-{label}" data-formula="{label}">\n'
        f"{mathml}\n{speech_html}\n"
        "</div>"
    )


def expand_math(text: str) -> str:
    """Turn labelled display blocks and dollar-delimited inline formulas into MathML."""
    seen: set[str] = set()
    speech_by_label, speech_by_tex = formula_speech()
    speech_count = 0

    def render(tex: str, *, display: bool, label: str | None) -> str:
        nonlocal speech_count
        speech = speech_by_label.get(label) if label else speech_by_tex.get(tex.strip())
        speech_id = None
        if speech:
            speech_count += 1
            speech_id = f"formula-speech-{speech_count}"
        return render_formula(
            tex, display=display, label=label, speech=speech, speech_id=speech_id
        )

    def display(match: re.Match[str]) -> str:
        label, tex = match.group(1), match.group(2)
        if label in seen:
            raise SystemExit(f"Duplicate formula label: {label}")
        seen.add(label)
        return render(tex, display=True, label=label)

    text = FORMULA_BLOCK_RE.sub(display, text)
    text = INLINE_FORMULA_RE.sub(
        lambda match: render(match.group(1), display=False, label=None), text
    )
    return text


def md_html(text: str) -> str:
    return markdown.markdown(
        expand_math(text),
        extensions=["tables", "sane_lists", "md_in_html"],
        output_format="html5",
    )


def wrap_tables(text: str) -> str:
    return re.sub(
        r"(<table>.*?</table>)",
        r'<div class="table-wrap">\1</div>',
        text,
        flags=re.DOTALL,
    )


def caption_classes(text: str) -> str:
    return re.sub(
        r"<p>(<strong>(?:Table|Figure)\b)",
        r'<p class="table-caption">\1',
        text,
    )


def reference_class(text: str) -> str:
    marker = "<h2>References</h2>"
    index = text.find(marker)
    if index == -1:
        return text
    before, after = text[:index], text[index:]
    after = re.sub(r"<ol( start=\"\d+\")?>", r'<ol class="ref-list"\1>', after)
    return before + after


URL_RE = re.compile(r"https?://[^\s<]+")
URL_TRAILING = ".,;:!?"


def trim_url(url: str) -> str:
    """Keep sentence punctuation outside the generated link."""
    url = url.rstrip(URL_TRAILING)
    for opening, closing in (("(", ")"), ("[", "]"), ("{", "}")):
        while url.endswith(closing) and url.count(opening) < url.count(closing):
            url = url[:-1]
    return url


def link_urls(text: str) -> str:
    """Link bare URLs while preserving any punctuation that follows them."""
    def replace(match: re.Match[str]) -> str:
        raw = match.group(0)
        url = trim_url(raw)
        if not url:
            return raw
        return f'<a href="{url}">{url}</a>{raw[len(url):]}'

    return URL_RE.sub(replace, text)


def link_list_items(fragment: str) -> str:
    return re.sub(
        r"<li>(.*?)</li>",
        lambda match: "<li>" + link_urls(match.group(1)) + "</li>",
        fragment,
        flags=re.DOTALL,
    )


def anchor_references(text: str) -> str:
    """Give each numbered reference a stable anchor for the bibliography page."""
    marker = "<h2>References</h2>"
    index = text.find(marker)
    if index == -1:
        return text
    before, after = text[:index], text[index:]
    after = after.replace(marker, '<h2 id="references">References</h2>', 1)

    def ordered_list(match: re.Match[str]) -> str:
        attrs, body = match.group(1), match.group(2)
        start = re.search(r'start="(\d+)"', attrs)
        number = int(start.group(1)) if start else 1

        def item(match: re.Match[str]) -> str:
            nonlocal number
            anchor = f'<li id="ref-{number}">'
            number += 1
            content = link_urls(match.group(1))
            return anchor + content + "</li>"

        body = re.sub(r"<li>(.*?)</li>", item, body, flags=re.DOTALL)
        return f"<ol{attrs}>{body}</ol>"

    after = re.sub(r"<ol\b([^>]*)>(.*?)</ol>", ordered_list, after, flags=re.DOTALL)
    after = re.sub(
        r"<ul\b([^>]*)>(.*?)</ul>",
        lambda match: f"<ul{match.group(1)}>{link_list_items(match.group(2))}</ul>",
        after,
        flags=re.DOTALL,
    )
    return before + after


def wrap_sections(text: str) -> str:
    parts = re.split(r"(?=<h2\b)", text)
    out = []
    for part in parts:
        if not part.strip():
            continue
        if part.startswith("<h2"):
            out.append("<section>\n" + part.strip() + "\n</section>")
        else:
            out.append(part.strip())
    return "\n\n".join(out)


def body_html(record: dict) -> str:
    text = (ROOT / "corpus" / record["body"]).read_text(encoding="utf-8")
    rendered = md_html(text)
    rendered = wrap_tables(rendered)
    rendered = caption_classes(rendered)
    rendered = reference_class(rendered)
    rendered = anchor_references(rendered)
    return wrap_sections(rendered)


def abstract_html(record: dict) -> str:
    return caption_classes(wrap_tables(md_html(record["abstract"])))


def json_ld(record: dict) -> dict:
    authors = []
    for author in record.get("authors_meta", []):
        person = {"@type": "Person", "name": author["name"]}
        if author.get("orcid"):
            person["sameAs"] = author["orcid"]
        authors.append(person)

    identifier = {
        "@type": "PropertyValue",
        "propertyID": record["identifier"]["type"],
        "value": record["identifier"]["value"],
    }
    is_part_of = {"@type": "Book", "name": record["venue"]["book_name"]}
    if record["identifier"]["type"] == "ISBN":
        is_part_of["isbn"] = record["identifier"]["value"]
    else:
        is_part_of["identifier"] = identifier

    return {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": record["title"],
        "author": authors,
        "datePublished": str(record["year"]),
        "publisher": {
            "@type": "Organization",
            "name": record["venue"]["publisher"],
        },
        "isPartOf": is_part_of,
        "identifier": identifier,
        "pageStart": str(record["pages"]["first"]),
        "pageEnd": str(record["pages"]["last"]),
        "url": record["canonical"],
        "mainEntityOfPage": {"@type": "WebPage", "@id": record["canonical"]},
        "inLanguage": "en",
    }


def head(record: dict) -> str:
    ident = record["identifier"]
    lines = [
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        f'  <meta name="description" content="{esc(record["description"])}">',
        f"  <title>{esc(record['page_title'])}</title>",
        f'  <link rel="canonical" href="{esc(record["canonical"])}">',
        f'  <meta name="citation_title" content="{esc(record["title"])}">',
    ]
    for author in record["authors"]:
        lines.append(f'  <meta name="citation_author" content="{esc(author)}">')
    lines += [
        f'  <meta name="citation_publication_date" content="{record["year"]}">',
        f'  <meta name="citation_conference_title" content="{esc(record["venue"]["event"])}">',
        f'  <meta name="citation_publisher" content="{esc(record["venue"]["publisher"])}">',
        f'  <meta name="citation_firstpage" content="{record["pages"]["first"]}">',
        f'  <meta name="citation_lastpage" content="{record["pages"]["last"]}">',
        f'  <meta name="citation_{ident["type"].lower()}" content="{esc(ident["value"])}">',
        '  <meta name="citation_language" content="en">',
        f'  <meta name="citation_abstract_html_url" content="{esc(record["canonical"])}">',
    ]
    if record["kind"] == "full":
        lines.append(
            f'  <meta name="citation_fulltext_html_url" content="{esc(record["canonical"])}">'
        )
    payload = json.dumps(json_ld(record), ensure_ascii=False, indent=2)
    payload = "\n".join("  " + line for line in payload.splitlines())
    lines += [
        '  <script type="application/ld+json">',
        payload,
        "  </script>",
        '  <link rel="stylesheet" href="css/style.css">',
    ]
    return "\n".join(lines)


def index_head() -> str:
    lines = [
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '  <meta name="author" content="Daniele Allega">',
        '  <meta name="description" content="Peer-reviewed publications of Daniele Allega: conference papers and book-of-abstracts contributions on artificial legal intelligence, platforms and the digital economy (CIDE 2025).">',
        "  <title>Daniele Allega — Publications</title>",
        f'  <link rel="canonical" href="{BASE_URL}">',
        '  <link rel="alternate" type="application/x-bibtex" href="publications.bib" title="BibTeX">',
        '  <link rel="alternate" type="application/vnd.citationstyles.csl+json" href="publications.csl.json" title="CSL-JSON">',
        '  <link rel="alternate" type="application/x-ndjson" href="corpus/publications.jsonl" title="Canonical corpus (JSONL)">',
        '  <link rel="alternate" type="application/json" href="corpus/references.json" title="Bibliography corpus (JSON)">',
        '  <link rel="stylesheet" href="css/style.css">',
    ]
    return "\n".join(lines)


def bibliography_head() -> str:
    lines = [
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '  <meta name="author" content="Daniele Allega">',
        '  <meta name="description" content="The works cited in the CIDE 2025 publications of Daniele Allega, consolidated and deduplicated.">',
        "  <title>Bibliography — Daniele Allega</title>",
        f'  <link rel="canonical" href="{BASE_URL}bibliography.html">',
        '  <link rel="alternate" type="application/x-bibtex" href="references.bib" title="Bibliography BibTeX (78 works)">',
        '  <link rel="alternate" type="application/vnd.citationstyles.csl+json" href="references.csl.json" title="Bibliography CSL-JSON (78 works)">',
        '  <link rel="alternate" type="application/json" href="corpus/references.json" title="Bibliography corpus (JSON)">',
        '  <link rel="stylesheet" href="css/style.css">',
    ]
    return "\n".join(lines)


def header(active: str) -> str:
    links = [
        ("Publications", "index.html", "publications"),
        ("Bibliography", "bibliography.html", "bibliography"),
    ]
    items = []
    for label, href, key in links:
        current = ' aria-current="page"' if key == active else ""
        items.append(f'      <a href="{href}"{current}>{label}</a>')
    items.append(
        '      <a href="https://orcid.org/0009-0006-5359-6102" rel="me">ORCID</a>'
    )
    return "\n".join(
        [
            '<header class="site-header">',
            '  <div class="site-header-inner">',
            '    <a class="site-brand" href="index.html">',
            '      <span class="site-brand-name">Daniele Allega</span>',
            '      <span class="site-brand-tag">Publications</span>',
            "    </a>",
            '    <nav class="site-nav" aria-label="Site">',
            *items,
            "    </nav>",
            "  </div>",
            "</header>",
        ]
    )


def breadcrumb(record: dict) -> str:
    lines = [
        '<nav class="breadcrumb" aria-label="Breadcrumb">',
        '  <div class="breadcrumb-inner">',
        '    <a href="index.html">Publications</a>',
        '    <span class="sep" aria-hidden="true">/</span>',
    ]
    if record["kind"] == "abstract":
        lines += [
            "    <span>Book of Abstracts 2025</span>",
            '    <span class="sep" aria-hidden="true">/</span>',
        ]
    lines += [
        f'    <span class="current" aria-current="page">{esc(record["short_title"])}</span>',
        "  </div>",
        "</nav>",
    ]
    return "\n".join(lines)


def footer() -> str:
    return "\n".join(
        [
            '<footer class="site-footer">',
            '  <div class="site-footer-inner">',
            '    <p class="footer-name">Daniele Allega</p>',
            "    <p>Universitas Mercatorum · LUISS Guido Carli</p>",
            '    <p class="footer-links">',
            '      <a href="https://orcid.org/0009-0006-5359-6102">ORCID 0009-0006-5359-6102</a>',
            '      <span aria-hidden="true">·</span>',
            '      <a href="index.html">Publications</a>',
            '      <span aria-hidden="true">·</span>',
            '      <a href="bibliography.html">Bibliography</a>',
            "    </p>",
            '    <p class="footer-rights">© 2026 Daniele Allega · All rights reserved</p>',
            "  </div>",
            "</footer>",
        ]
    )


def main_full(record: dict) -> str:
    parts = [
        '  <div class="paper-header">',
        f'    <div class="paper-kicker">{esc(record["venue"]["label"])} · pp. {esc(record["pages"]["printed"])}</div>',
        f'    <h1 class="paper-title">{esc(record["title"])}</h1>',
        "",
        '    <div class="paper-authors">',
        f'      {record["html"]["authors"]}',
        "    </div>",
        "",
        '    <div class="paper-affiliations">',
        f'      {record["html"]["affiliations"]}',
        "    </div>",
        "",
        '    <div class="abstract-box">',
        '      <div class="abstract-label">Abstract</div>',
        abstract_html(record),
        "    </div>",
        "",
        '    <div class="keywords-block">',
        f'      <strong>Keywords:</strong> {esc(record["keywords"])}',
        "    </div>",
        '    <div class="keywords-block">',
        f'      <strong>JEL Classification:</strong> {esc(record["jel"])}',
        "    </div>",
        '    <div class="paper-meta" style="margin-top:0.5rem">',
        f'      {record["html"]["meta"]}',
        "    </div>",
        '    <div class="note-box" style="margin-top:0.75rem">',
        f'      {record["html"]["note"]}',
        "    </div>",
        "  </div>",
        "",
        body_html(record),
    ]
    return "\n".join(parts)


def details(record: dict, related: dict) -> str:
    event = record["venue"]["event"].replace(" (CIDE 2025)", "")
    lines = [
        "  <section>",
        "    <h2>Publication details</h2>",
        '    <dl class="pub-details">',
        "      <dt>Publication type</dt>",
        "      <dd>Conference abstract, peer-reviewed</dd>",
        "      <dt>Venue</dt>",
        f"      <dd>CIDE 2025 — The {esc(event)}</dd>",
        "      <dt>Publisher</dt>",
        f"      <dd>{esc(record['venue']['publisher'])}</dd>",
        "      <dt>Place and date</dt>",
        "      <dd>Ploiești, Romania · October 16–17, 2025</dd>",
        "      <dt>Pages</dt>",
        f"      <dd>{esc(record['pages']['printed'])}</dd>",
        "      <dt>Identifier</dt>",
        f"      <dd>ISSN {esc(record['identifier']['value'])} · ISSN-L {esc(record['identifier']['value'])}</dd>",
        "      <dt>Related full paper</dt>",
        f'      <dd><a href="{related["id"]}.html">{esc(related["title"])}, CIDE 2025 Proceedings, pp. {esc(related["pages"]["printed"])}</a></dd>',
        "    </dl>",
        "  </section>",
    ]
    return "\n".join(lines)


def main_abstract(record: dict, related: dict) -> str:
    parts = [
        '  <div class="paper-header">',
        f'    <div class="pub-kicker">{esc(record["pub_kicker"])}</div>',
        f'    <h1 class="paper-title">{esc(record["title"])}</h1>',
        "",
        '    <div class="paper-authors">',
        f'      {record["html"]["authors"]}',
        "    </div>",
        "",
        '    <div class="paper-affiliations">',
        f'      {record["html"]["affiliations"]}',
        "    </div>",
        "",
        '    <div class="paper-meta">',
        f'      {record["html"]["meta"]}',
        "    </div>",
        "",
        '    <div class="note-box" style="margin-top:0.75rem">',
        f'      {record["html"]["note"]}',
        "    </div>",
        "  </div>",
        "",
        "  <section>",
        "    <h2>Abstract</h2>",
        abstract_html(record),
        "  </section>",
        "",
        details(record, related),
        "",
        "  <section>",
        "    <h2>How to cite</h2>",
        '    <div class="citation-box">',
        f'      {record["html"]["citation"]}',
        "    </div>",
        "  </section>",
        "",
        '  <div class="related-pub">',
        f'    {record["html"]["related_citation"]}',
        "  </div>",
    ]
    return "\n".join(parts)


def page(record: dict, by_id: dict[str, dict]) -> str:
    template = (TEMPLATES / "page.html").read_text(encoding="utf-8")
    if record["kind"] == "full":
        content = main_full(record)
    else:
        content = main_abstract(record, by_id[record["related"]])
    return (
        template.replace("{{head}}", head(record))
        .replace("{{header}}", header("publications"))
        .replace("{{breadcrumb}}", breadcrumb(record))
        .replace("{{main}}", content)
        .replace("{{footer}}", footer())
        .replace("<br/>", "<br>")
    )


def card(record: dict, by_id: dict[str, dict]) -> str:
    related = by_id[record["related"]]
    if record["kind"] == "full":
        card_type = "Full paper · Conference proceedings"
        venue = f"{record['venue']['label']} · pp. {record['pages']['printed']} · {record['identifier']['type']} {record['identifier']['value']}"
        links = [
            f'<a href="{record["id"]}.html">Read full paper →</a>',
            f'<a href="{related["id"]}.html">Abstract publication (pp. {related["pages"]["printed"]}) →</a>',
        ]
    else:
        card_type = "Conference abstract · Book of Abstracts"
        venue = f"{record['venue']['label']} · pp. {record['pages']['printed']} · {record['identifier']['type']} {record['identifier']['value']}"
        links = [
            f'<a href="{record["id"]}.html">Read abstract →</a>',
            f'<a href="{related["id"]}.html">Full paper (pp. {related["pages"]["printed"]}) →</a>',
        ]
    return "\n".join(
        [
            '  <article class="paper-card">',
            f'    <div class="paper-card-num">{record["card"]["number"]}</div>',
            "    <div>",
            f'      <div class="paper-card-type">{card_type}</div>',
            f'      <div class="paper-card-title"><a href="{record["id"]}.html">{esc(record["title"])}</a></div>',
            f'      <div class="paper-card-authors">{esc(" · ".join(record["authors"]))}</div>',
            f'      <div class="paper-card-abstract">{esc(record["card"]["abstract"])}</div>',
            f'      <div class="paper-card-venue">{esc(venue)}</div>',
            '      <div class="paper-card-links">',
            "        " + "\n        ".join(links),
            "      </div>",
            "    </div>",
            "  </article>",
        ]
    )


def index(records: list[dict], references: dict[str, dict]) -> str:
    by_id = {r["id"]: r for r in records}
    full = [r for r in records if r["kind"] == "full"]
    abstracts = [r for r in records if r["kind"] == "abstract"]
    cards = ['  <h2 class="section-label">Proceedings · 2026</h2>', "", '  <div class="papers-grid">', ""]
    cards += [card(r, by_id) + "\n" for r in full]
    cards += ["  </div>", "", '  <h2 class="section-label">Book of Abstracts · 2025</h2>', "", '  <div class="papers-grid">', ""]
    cards += [card(r, by_id) + "\n" for r in abstracts]
    cards += ["  </div>"]
    stats = [
        (str(len(records)), "publications"),
        (str(len(full)), "proceedings papers"),
        (str(len(abstracts)), "book abstracts"),
        (str(len(references)), "cited works"),
    ]
    stats_html = "\n".join(
        f'      <div class="stat"><dt class="stat-label">{label}</dt>'
        f'<dd class="stat-value">{value}</dd></div>'
        for value, label in stats
    )
    template = (TEMPLATES / "index.html").read_text(encoding="utf-8")
    return (
        template.replace("{{head}}", index_head())
        .replace("{{header}}", header("publications"))
        .replace("{{stats}}", stats_html)
        .replace("{{cards}}", "\n".join(cards))
        .replace("{{bib_count}}", str(len(references)))
        .replace("{{footer}}", footer())
    )


def bibliography(records: list[dict], references: dict[str, dict]) -> str:
    def sort_text(citation: str) -> str:
        plain = unicodedata.normalize("NFKD", citation).encode("ascii", "ignore").decode()
        return plain.casefold()

    groups: dict[str, list[str]] = {}
    for key in sorted(references, key=lambda key: sort_text(references[key]["citation"])):
        letter = sort_text(references[key]["citation"])[:1].upper()
        groups.setdefault(letter if letter.isalpha() else "#", []).append(key)

    alpha = "".join(
        f'<a href="#letter-{"other" if letter == "#" else letter.lower()}">{letter}</a>'
        for letter in groups
    )
    alpha = (
        '<nav class="alpha-nav" aria-label="Bibliography sections">'
        f"{alpha}</nav>"
    )

    entries = []
    known = {record["id"] for record in records}
    for letter, keys in groups.items():
        entries += [
            f'<section class="bib-section" id="letter-{"other" if letter == "#" else letter.lower()}">',
            f'  <h2 class="letter-heading">{letter}</h2>',
            '  <ol class="bib-list">',
        ]
        for key in keys:
            entry = references[key]
            links = " ".join(
                f'<a class="bib-link" href="{esc(link["url"])}">{esc(link["label"])}</a>'
                for link in entry.get("links", [])
            )
            citation = cite_html(entry["citation"])
            if links:
                citation += f" {links}"
            cited = []
            for publication in CITE_ORDER:
                if publication not in entry.get("cited_in", {}):
                    continue
                number = entry["cited_in"][publication]
                label = esc(CITE_LABELS[publication])
                if publication not in known:
                    continue
                if number is None:
                    cited.append(f'<a href="{publication}.html#references">{label}</a>')
                else:
                    cited.append(
                        f'<a href="{publication}.html#ref-{number}">{label} <span class="bib-refnum">{number}</span></a>'
                    )
            entries += [
                f'    <li class="bib-entry" id="bib-{key}">',
                f'      <p class="bib-citation">{citation}</p>',
                '      <p class="bib-meta"><span class="bib-cited-label">Cited in</span> '
                + '<span class="bib-sep" aria-hidden="true">·</span>'.join(cited)
                + "</p>",
                "    </li>",
            ]
        entries += ["  </ol>", "</section>"]
    template = (TEMPLATES / "bibliography.html").read_text(encoding="utf-8")
    return (
        template.replace("{{head}}", bibliography_head())
        .replace("{{header}}", header("bibliography"))
        .replace("{{count}}", str(len(references)))
        .replace("{{alpha}}", alpha)
        .replace("{{entries}}", "\n".join(entries))
        .replace("{{footer}}", footer())
    )


def bibtex(records: list[dict]) -> str:
    def authors(names: list[str]) -> str:
        out = []
        for name in names:
            parts = name.split()
            out.append(parts[-1] + ", " + " ".join(parts[:-1]))
        return " and ".join(out)

    def protect(title: str) -> str:
        for token in ("ALIS", "MERL-T", "RLCF", "AI"):
            title = re.sub(
                r"(?<![A-Za-z0-9])" + re.escape(token) + r"(?![A-Za-z0-9])",
                "{" + token + "}",
                title,
            )
        return title

    lines = [
        "% Publications of Daniele Allega — CIDE 2025",
        "% Encoding: UTF-8",
        "% Generated from corpus/publications.jsonl. Do not edit by hand.",
        "",
    ]
    for record in records:
        if record["kind"] == "full":
            key = f"allega{record['year']}{record['id']}"
        else:
            key = f"allega{record['year']}{record['id'][4:]}abs"
        lines += [
            f"@inproceedings{{{key},",
            f"  author    = {{{authors(record['authors'])}}},",
            f"  title     = {{{protect(record['title'])}}},",
            f"  booktitle = {{{record['venue']['book_name']}}},",
            f"  year      = {{{record['year']}}},",
            f"  pages     = {{{record['pages']['first']}--{record['pages']['last']}}},",
            f"  publisher = {{{record['venue']['publisher']}}},",
            f"  address   = {{{record['venue']['place']}}},",
        ]
        if record["identifier"]["type"] == "ISBN":
            lines.append(f"  isbn      = {{{record['identifier']['value']}}},")
        else:
            lines += [
                f"  issn      = {{{record['identifier']['value']}}},",
                "  note      = {Conference abstract},",
            ]
        lines += [
            f"  url       = {{{record['canonical']}}}",
            "}",
            "",
        ]
    return "\n".join(lines)


def csl(records: list[dict]) -> str:
    entries = []
    for record in records:
        authors = []
        for name in record["authors"]:
            parts = name.split()
            authors.append({"family": parts[-1], "given": " ".join(parts[:-1])})
        if record["kind"] == "full":
            key = f"allega{record['year']}{record['id']}"
            genre = "Conference paper"
        else:
            key = f"allega{record['year']}{record['id'][4:]}abs"
            genre = "Conference abstract"
        entry = {
            "id": key,
            "type": "paper-conference",
            "title": record["title"],
            "author": authors,
            "container-title": record["venue"]["book_name"],
            "publisher": record["venue"]["publisher"],
            "publisher-place": record["venue"]["place"],
            "issued": {"date-parts": [[record["year"]]]},
            "page": f"{record['pages']['first']}-{record['pages']['last']}",
            "URL": record["canonical"],
            "language": "en",
            "genre": genre,
            "event-title": record["venue"]["event"],
            "event-place": record["venue"]["place"],
        }
        if record["identifier"]["type"] == "ISBN":
            entry["ISBN"] = record["identifier"]["value"]
        else:
            entry["ISSN"] = record["identifier"]["value"]
        entries.append(entry)
    return json.dumps(entries, ensure_ascii=False, indent=2) + "\n"


def sitemap(records: list[dict]) -> str:
    urls = [BASE_URL, f"{BASE_URL}bibliography.html"] + [r["canonical"] for r in records]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in urls:
        lines += ["  <url>", f"    <loc>{url}</loc>", "  </url>"]
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def build() -> dict[str, str]:
    records = read_corpus()
    references = read_references()
    metadata = read_reference_metadata()
    local_metadata = read_reference_local_metadata()
    by_id = {r["id"]: r for r in records}
    output = {f"{r['id']}.html": page(r, by_id) for r in records}
    output["index.html"] = index(records, references)
    output["bibliography.html"] = bibliography(records, references)
    output["publications.bib"] = bibtex(records)
    output["publications.csl.json"] = csl(records)
    output["references.bib"] = reference_bibtex(references, metadata, local_metadata)
    output["references.csl.json"] = reference_csl(references, metadata, local_metadata)
    output["sitemap.xml"] = sitemap(records)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    args = parser.parse_args()
    output = build()
    if args.check:
        failed = False
        for name, content in output.items():
            path = ROOT / name
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                print(f"DRIFT {name}")
                failed = True
        if failed:
            return 1
        print(f"OK {len(output)} generated files match corpus")
        return 0
    for name, content in output.items():
        (ROOT / name).write_text(content, encoding="utf-8")
    print(f"Wrote {len(output)} files from {CORPUS.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
