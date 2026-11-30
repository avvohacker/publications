# Daniele Allega — Publications

Personal publication site of **Daniele Allega** (Universitas Mercatorum · LUISS Guido Carli): conference papers and book-of-abstracts contributions on artificial legal intelligence, platform economics and the digital economy.

All items were published at the **4th International Conference Creativity and Innovation in Digital Economy (CIDE 2025)**, Petroleum-Gas University of Ploiești, Faculty of Economic Sciences, Ploiești, Romania, October 16–17, 2025.

- **Proceedings:** ISBN 978-973-719-956-0 (published 2026)
- **Book of Abstracts:** ISSN 2971-9798 · ISSN-L 2971-9798 (published 2025)

## Publications

### Conference proceedings — CIDE 2025 (2026)

| # | Title | Authors | Pages |
|---|-------|---------|-------|
| 1 | [The Artificial Legal Intelligence Society (ALIS) as an Open, Multi-Sided Platform for Law-as-Computation](alis.html) | Allega, Puzio, Rizzo | 66–75 |
| 2 | [MERL-T: A Multi-Expert Architecture for Trustworthy Artificial Legal Intelligence](merlt.html) | Allega, Puzio, Rizzo | 76–83 |
| 3 | [Reinforcement Learning from Community Feedback: A Novel Framework for Artificial Intelligence in Social Science Domains](rlcf.html) | Allega, Puzio, Rizzo | 84–94 |
| 4 | [The Knowledge Commoditization Paradox: Theoretical and Practical Challenges of AI-Driven Value Extraction in Information-Intensive Organizations](kcp.html) | Allega, Puzio, Rizzo | 95–107 |

### Book of Abstracts — CIDE 2025 (2025)

These contributions were accepted and published in the Book of Abstracts through a separate peer-review process. They are **autonomous publications**, not preprints of the proceedings papers: each has its own bibliographic record, pages and citation, and is cross-linked to the corresponding full paper.

| # | Title | Authors | Pages |
|---|-------|---------|-------|
| 5 | [The Knowledge Commoditization Paradox: Theoretical and Practical Challenges of AI-Driven Value Extraction in Information-Intensive Organizations](boa-kcp.html) | Allega, Puzio | 66–68 |
| 6 | [Reinforcement Learning from Community Feedback (RLCF): A Novel Framework for Artificial Intelligence in Social Science Domains](boa-rlcf.html) | Allega, Puzio | 92–94 |
| 7 | [The Artificial Legal Intelligence Society as an Open, Multi-Sided Platform for Law-as-Computation](boa-alis.html) | Allega | 136–138 |
| 8 | [MERL-T: A Multi-Expert Architecture for Trustworthy Artificial Legal Intelligence](boa-merlt.html) | Allega, Puzio | 170–171 |

## Bibliography

The four proceedings papers cite 78 distinct works. [The bibliography](bibliography.html) consolidates them, deduplicates works cited by more than one paper and links each entry back to every paper's published reference number. The per-paper reference lists remain reproduced as published; the consolidated page is an editorial layer over them.

[`corpus/references.json`](corpus/references.json) is the canonical index. It records the citation text, external links and the reference numbers in each paper. The verifier checks it against every list and, with the official PDFs, against the publisher's numbering and wording.

The 23 entries with a DOI have a committed Crossref snapshot in [`corpus/reference_metadata.json`](corpus/reference_metadata.json), with the source endpoint and retrieval date recorded at the top. The 55 entries without a DOI have structured local records in [`corpus/reference_local_metadata.json`](corpus/reference_local_metadata.json), derived from their citations. All 78 works are exported as [`references.bib`](references.bib) and [`references.csl.json`](references.csl.json); the build combines the two metadata files and never calls the network. The three citations that abbreviate their authors with “et al.” or an ellipsis use full arXiv author lists, recorded in the local metadata. Lee et al. is a separate case: the citation lists the eight authors of arXiv v1, while the cited ICML 2024 version has eleven and a different title and page range, so the export uses the PMLR record; the published citation is unchanged.

## Canonical corpus

The single source of truth is [`corpus/`](corpus/):

- [`corpus/publications.jsonl`](corpus/publications.jsonl) — one JSON record per publication: bibliographic metadata, authors, abstract, source PDF/hash/page range, card text and confined HTML display fragments.
- [`corpus/text/`](corpus/text/) — the four full-paper bodies in Markdown, with tables as GFM tables, formulas as LaTeX and the two figures as controlled HTML blocks.
- [`corpus/formulas.json`](corpus/formulas.json) — the formula verification index: publication, display/inline kind, PDF page, LaTeX source, speech fallback and normalized PDF tokens.
- [`corpus/references.json`](corpus/references.json) — the consolidated bibliography: one entry per cited work, with links and the reference number in each paper.
- [`corpus/reference_metadata.json`](corpus/reference_metadata.json) — the committed Crossref snapshot for entries with a DOI.
- [`corpus/reference_local_metadata.json`](corpus/reference_local_metadata.json) — structured local records for the entries without a DOI.

The HTML pages, catalogue, bibliography, BibTeX, CSL-JSON and sitemap are generated from that corpus. Edit the corpus, not the generated files. See [corpus/README.md](corpus/README.md) for the field layout and conventions.

## Repository structure

```
publications/
├── index.html          # Generated catalogue
├── bibliography.html   # Generated consolidated bibliography
├── alis.html           # Generated full paper 1
├── merlt.html          # Generated full paper 2
├── rlcf.html           # Generated full paper 3
├── kcp.html            # Generated full paper 4
├── boa-kcp.html        # Generated Book of Abstracts 5
├── boa-rlcf.html       # Generated Book of Abstracts 6
├── boa-alis.html       # Generated Book of Abstracts 7
├── boa-merlt.html      # Generated Book of Abstracts 8
├── publications.bib    # Generated BibTeX for the 8 publications
├── publications.csl.json # Generated CSL-JSON for the 8 publications
├── references.bib      # Generated BibTeX for all 78 works
├── references.csl.json # Generated CSL-JSON for all 78 works
├── sitemap.xml         # Generated sitemap
├── corpus/
│   ├── publications.jsonl
│   ├── formulas.json   # Formula index for verification
│   ├── references.json # Consolidated bibliography
│   ├── reference_metadata.json # Crossref snapshot for DOI entries
│   ├── reference_local_metadata.json # Local records for non-DOI entries
│   ├── text/           # Full-paper Markdown with LaTeX formulas
│   └── README.md
├── templates/
│   ├── page.html         # Shared publication shell
│   ├── index.html        # Catalogue shell
│   └── bibliography.html # Bibliography shell
├── css/
│   └── style.css       # Shared stylesheet for all pages
├── scripts/
│   ├── build_site.py   # Corpus → HTML/BibTeX/CSL/sitemap
│   ├── fetch_reference_metadata.py # Crossref snapshot for DOI entries
│   ├── reference_formats.py # Reference BibTeX/CSL generation
│   └── verify_sources.py
├── requirements.txt
├── LICENSE
└── README.md
```

## Build

The generator needs Python 3, [Markdown](https://python-markdown.github.io/) and [latex2mathml](https://pypi.org/project/latex2mathml/).
Use a virtual environment so the system Python stays untouched:

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/build_site.py
```

`python3 scripts/build_site.py --check` reports drift without writing. Generated files are committed so the site remains directly serveable.

The Crossref snapshot is refreshed separately, never during the build:

```sh
python3 scripts/fetch_reference_metadata.py
```

It writes `corpus/reference_metadata.json` with the source endpoint and retrieval date. The build combines it with `corpus/reference_local_metadata.json` and regenerates `references.bib` and `references.csl.json` from both.

## Verification

With no PDFs, the verifier checks that every generated file is exactly what the corpus produces, that corpus records are internally consistent, that every display formula has a unique label and a matching entry in `corpus/formulas.json`, that every MathML block carries its TeX annotation and any indexed speech fallback, that every reference is indexed in `corpus/references.json` with the right number in each paper, that every generated `href` ends without sentence punctuation or an unmatched delimiter, that each DOI record in `corpus/reference_metadata.json` still matches its citation and DOI, and that the 55 local records match their citations:

```sh
python3 scripts/verify_sources.py
```

With the official PDFs, it also checks the pinned SHA-256, verifies each abstract against its published pages, checks that every published proceedings body sentence is present, matches every indexed formula token against its PDF page, and compares every reference list with the publisher's numbering and wording:

```sh
python3 -m pip install pypdf
python3 scripts/verify_sources.py \
  --proceedings /path/to/proceedings.pdf \
  --boa /path/to/abstracts.pdf --full
```

`--full` exits non-zero on any missing or paraphrased passage, a missing formula token or a reference list that differs from the publisher PDF. Do not weaken it to make a page pass. See [corpus/README.md](corpus/README.md) for the source URLs, page ranges and hashes.

## Notes

- The generated HTML/CSS works without JavaScript or a build step at serve time.
- Mathematical formulas are authored as LaTeX in the Markdown corpus and converted to native MathML during the build, with a parallel TeX annotation and a hidden screen-reader speech description where needed; no client-side math renderer is loaded.
- The consolidated bibliography is generated from `corpus/references.json`; each paper page keeps its own published reference list and gains stable `#ref-N` anchors for the bibliography links.
- The DOI records have Crossref provenance in `corpus/reference_metadata.json`; the other works have local records in `corpus/reference_local_metadata.json`. `references.bib` and `references.csl.json` cover all 78 works and are generated from those two files, not fetched at build time.
- Fonts are served via Google Fonts and require an internet connection.
- Abstract pages reproduce the text published in the Book of Abstracts; proceedings pages reproduce the published full papers. The corpus is pinned to the official PDFs.

## License

© 2026 Daniele Allega. **All rights reserved.**

The website, its design, HTML/CSS code, editorial notes and metadata are proprietary material. They may not be reproduced, distributed, modified, adapted or reused, in any medium or for any purpose, without prior written permission.

The papers and abstracts reproduced here were first published by Petroleum-Gas University of Ploiești Publishing House (ISBN 978-973-719-956-0 · ISSN 2971-9798). Copyright in those texts remains with their respective authors and/or the publisher; this repository does not relicense them, and nothing here grants rights in third-party or co-authored material.

See [LICENSE](LICENSE) for full terms.
