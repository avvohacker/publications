# Canonical corpus

This directory is the single source of truth for the eight CIDE 2025
publications. The HTML pages, catalogue, BibTeX, CSL-JSON and sitemap are
generated from it.

## Files

- `publications.jsonl` — one JSON object per line, ordered by catalogue number.
- `text/<id>.md` — the full-paper body for the four proceedings papers.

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

The default verifier checks the corpus and every generated file. With the
official PDFs it also checks the pinned hashes and the published text:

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
