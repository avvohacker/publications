# Canonical corpus

This directory is the single source of truth for the eight CIDE 2025
publications and the works they cite. The HTML pages, catalogue, consolidated
bibliography, BibTeX, CSL-JSON and sitemap are generated from it.

## Files

- `publications.jsonl` — one JSON object per line, ordered by catalogue number.
- `text/<id>.md` — the full-paper body for the four proceedings papers.
- `formulas.json` — the formula index used by the verifier, one entry per display or inline formula.
- `references.json` — the consolidated bibliography, one entry per work cited by the four proceedings papers.
- `reference_metadata.json` — the Crossref snapshot for bibliography entries that carry a DOI.
- `reference_local_metadata.json` — structured local records for bibliography entries without a DOI.

The four Book of Abstracts texts are stored in the `abstract` field of their
records; their pages have no separate body file. Full papers also carry their
`abstract` in the JSONL and a `body` pointer to the Markdown file.

## Record layout

Each record contains:

| Field | Meaning |
|---|---|
| `id` | Page stem, e.g. `alis` or `boa-alis`. |
| `kind` | `full` for a proceedings paper, `abstract` for a Book of Abstracts publication. |
| `number` | Catalogue number, 1–8. |
| `title`, `short_title`, `page_title`, `description` | Published title and page presentation strings. |
| `canonical` | Canonical public URL. |
| `year` | Publication year: 2026 for proceedings, 2025 for abstracts. |
| `venue` | Venue label, book title, event, place and publisher. |
| `pages` | Printed range plus first and last page numbers. |
| `identifier` | `ISBN` or `ISSN` and its value. |
| `authors` | Author names in published order. |
| `authors_meta` | The same authors with ORCID identifiers, used for JSON-LD. |
| `abstract` | Published abstract as Markdown. |
| `body` | Relative Markdown path for a full paper. |
| `keywords`, `jel` | Proceedings keyword and JEL lines. |
| `pub_kicker` | Abstract-page kicker. |
| `card` | Catalogue card number, type, summary and venue line. |
| `html` | Confined display fragments: author/affiliation markup, metadata line, peer-review note, citation and related-publication citation. |
| `source` | Official PDF (`proceedings` or `boa`), URL, SHA-256 and 1-based PDF page range. |
| `related` | The reciprocal publication id. |

`html` contains only the small presentation fragments that are impractical to
reconstruct from structured fields, principally the published author
superscripts, affiliations and citation wording. Prose lives in `abstract` and
the Markdown body, not in HTML.

## Text format

The Markdown files preserve the published section order and wording. Tables are
GFM tables; the ALIS stack diagram and the KCP recursive-complexity figure are
kept as controlled HTML blocks because they are layout diagrams, not prose. Do
not rewrite, paraphrase or silently correct published text when editing them.

Formulas use LaTeX in the Markdown source. A display formula is labelled with
an HTML comment and written as a `$$...$$` block:

```markdown
<!-- formula:rlcf-authority -->
$$
A_u(t) = \alpha \cdot B_u + \beta \cdot T_u(t-1) + \gamma \cdot P_u(t)
$$
```

Inline formulas use `$...$`. The build converts both to native MathML with
`latex2mathml`; do not paste Unicode formula glyphs into the Markdown. Every
display label must be unique and must have an entry in `formulas.json`.

Each generated `<math>` contains a `<semantics>` element whose
`<annotation encoding="application/x-tex">` preserves the source LaTeX.
Display formulas and the complex inline formulas also carry an `alttext`
attribute and an `aria-describedby` reference to a visually hidden speech
fallback. The hidden text is what a screen reader can read when it does not
expose MathML; it does not replace the MathML tree or its braille support.
Simple inline symbols rely on the MathML token structure; they do not need a
redundant speech label.

## Formula index

`formulas.json` is the formula-by-formula verification layer. Each key is the
display label or an inline slug; each value contains:

| Field | Meaning |
|---|---|
| `publication` | Full-paper id, e.g. `rlcf`. |
| `kind` | `display` or `inline`. |
| `pdf_page` | 1-based PDF page where the formula appears. |
| `latex` | Exact inline LaTeX source; required for inline formulas. |
| `pdf_text` | Human-readable rendering in the PDF, for review. |
| `speech` | Short spoken fallback for display and complex inline formulas. |
| `pdf_tokens` | Normalized tokens checked against that PDF page in `--full` mode. |

Display formulas are discovered from their Markdown labels; inline formulas are
found by their exact `$latex$` source. Add an entry whenever a formula is added,
keep the page and tokens aligned with the official PDF, and write `speech` for
display or complex inline formulas. The build emits it as `alttext` and as a
hidden `aria-describedby` description; the verifier rejects a display formula
without speech or a missing annotation.

## Bibliography index

`references.json` is the canonical bibliography behind `bibliography.html`. It
deduplicates works cited by more than one paper without replacing the published
reference lists, which remain verbatim in the Markdown bodies. Each key is a
stable author-year slug; each value contains:

| Field | Meaning |
|---|---|
| `citation` | Citation text without URLs, as printed in the papers (one canonical variant when they differ), with deliberate editorial corrections where documented. |
| `published_citation` | Optional; the exact wording in the published reference list when `citation` has been deliberately corrected. |
| `links` | External links as `{label, url}` objects; DOI, arXiv, source or repository. |
| `cited_in` | Publication id → reference number in that paper's list. `null` marks an unnumbered supplementary note. |

The verifier requires every numbered reference to be assigned exactly once,
checks the citation core against the published list (using `published_citation`
when present), rejects duplicate citations and links, and in `--full` mode
compares every reference list with the official PDF. Do not silently correct a
reference in the Markdown to make a check pass: keep the published text and
report the discrepancy.

The one current correction is Kelsen: the printed list gives the English title
with the 1960 date of the German original, so the editorial citation uses the
1967 English translation and records the printed wording in `published_citation`.
No paper page is changed.

Links are kept out of `citation` so the bibliography page can render them as
links and the verifier can compare prose without URL noise.

## Crossref metadata

`reference_metadata.json` is a committed snapshot of the Crossref records behind
the bibliography entries that carry a DOI. It is not fetched during the build.
The `_meta` object records the schema, the Crossref endpoint, the retrieval date,
the scope and the record count. Each remaining key is a bibliography key and
contains the normalized DOI record: type, title, authors, editors, container,
publisher, date, volume, issue, pages or article number, ISSN/ISBN, language and
DOI URL, plus the exact Crossref source URL.

Only the DOI subset is present in this file (currently 23 works); the exports
combine it with the local records below. Refresh it deliberately with:

```sh
python3 scripts/fetch_reference_metadata.py
```

The script reads the DOI links in `references.json`, writes the snapshot only
after every request succeeds, and stores no abstracts or full text. Crossref
page values are retained as source metadata, but the exports prefer the page
range printed in the citation: two Crossref records are known to disagree with
the printed articles (`dwork-2014`, `hevner-2004`). Those differences are listed
in `_meta.page_discrepancies` and checked by the verifier. Works that have no
printed page range use Crossref's article number instead: BibTeX exports it as
`eid` and CSL-JSON as `number`, never as `pages` or `page`. The default verifier
also checks that every DOI entry has a record, that the DOI and first author
still match the citation, that the year and title are compatible, and that the
snapshot declares its Crossref source and retrieval date.

## Local metadata

`reference_local_metadata.json` holds the 55 works without a DOI. It is not a
second bibliography: the citation still lives in `references.json`. It adds the
structured fields needed by BibTeX and CSL-JSON (type, title, authors, editors,
translators, container, publisher, year, volume, issue, pages, edition, version,
ISSN/ISBN and language), derived from the printed citation and existing links.
An `author_source` is added when an author list was completed from a primary
source. `citation_title` and `pages_source` record cases where the export
title or page range comes from the cited version rather than the printed
citation. The `_meta` object records the local source, preparation date, scope
and count.

The local records are checked against their citations: title, first author,
year and page range must occur in the bibliography text unless a documented
`citation_title` or `pages_source` covers an aligned version; a local record may
not invent a DOI. When a printed citation truncates the author list with "et al."
or an ellipsis, the local record stores the full list and names its source in
`author_source`; the verifier rejects a truncated citation without that
provenance. The three abbreviated records (`bai-2022`, `brown-2020`, `casper-2023`) use
the full arXiv author lists. `lee-2024` is a separate case: the citation lists
the eight authors of arXiv v1, while the cited ICML 2024 version has eleven,
a different title and pages 26874–26901, so its local record uses the PMLR
metadata. All completed lists are summarized in `_meta.author_sources`; the
published citation text is unchanged. `references.bib` and `references.csl.json` combine the 23 Crossref
records and the 55 local records, so both exports cover all 78 works.

## Official sources

- Proceedings:
  <https://cide25.upg-elearning.ro/wp-content/uploads/2026/03/2025-CIDE-BOOKv8-final-10.03.2026-corect-ed_FINAL-1.pdf>
  SHA-256 `c902c0c077224f90cf15433855b3bf1c5735043482474e2d4f2ece696f02eb81`
- Book of Abstracts:
  <https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf>
  SHA-256 `d760422ecbb5e077de266641d841809085f95ed659a77f5d4032f1d7be78c83b`

Page ranges used (PDF pages are 1-based):

| Publication | PDF | PDF pages | Printed pages |
|---|---|---|---|
| ALIS | Proceedings | 67–76 | 66–75 |
| MERL-T | Proceedings | 77–84 | 76–83 |
| RLCF | Proceedings | 85–95 | 84–94 |
| KCP | Proceedings | 96–108 | 95–107 |
| KCP abstract | Book of Abstracts | 66–68 | 66–68 |
| RLCF abstract | Book of Abstracts | 91–93 | 92–94 |
| ALIS abstract | Book of Abstracts | 135–137 | 136–138 |
| MERL-T abstract | Book of Abstracts | 167–168 | 170–171 |

## Build and verify

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/build_site.py
python3 scripts/verify_sources.py
```

The default verifier checks the corpus, every generated file, the formula index
(unique display labels, exact inline LaTeX, one generated block per display
formula, a TeX annotation on every MathML block and the indexed speech
fallbacks), the bibliography index (one assignment per numbered reference,
matching citation cores, no duplicate works or links), the Crossref snapshot
(every DOI entry covered, DOI/author/year/title still agreeing with the
citation, source and date declared) and the local records (all 55 non-DOI
entries covered, title/author/year/pages agreeing with the citation, no DOI).
The generated exports `references.bib` and `references.csl.json` are checked
byte-for-byte with every other build output and must contain all 78 works.
With the official PDFs
it also checks the pinned hashes, the published text, each formula's PDF page
tokens and every reference list:

```sh
python3 scripts/verify_sources.py \
  --proceedings /path/to/proceedings.pdf \
  --boa /path/to/abstracts.pdf --full
```

If the publisher releases a corrected PDF, update the URLs, SHA-256 values, page
ranges and affected text together, rebuild, and run both verification modes.
Keep the old corpus version in Git history; do not edit it silently to match a page
that has drifted.

## Rights

The abstracts and papers remain the property of their authors and/or
Petroleum-Gas University of Ploiești Publishing House. They are stored here only
for the catalogue; the repository's All Rights Reserved notice does not
relicense them.
