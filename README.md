# Daniele Allega — Publications

Web edition of the peer-reviewed publications of **Daniele Allega** (Universitas Mercatorum · LUISS Guido Carli): conference papers and book-of-abstracts contributions on artificial legal intelligence, platform economics and the digital economy.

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

## Repository structure

```
publications/
├── index.html          # Publications catalogue
├── alis.html           # Full paper 1
├── merlt.html          # Full paper 2
├── rlcf.html           # Full paper 3
├── kcp.html            # Full paper 4
├── boa-kcp.html        # Book of Abstracts 5
├── boa-rlcf.html       # Book of Abstracts 6
├── boa-alis.html       # Book of Abstracts 7
├── boa-merlt.html      # Book of Abstracts 8
├── css/
│   └── style.css       # Shared stylesheet for all pages
├── sources/
│   ├── abstracts.json  # Pinned metadata and abstracts + source hashes
│   └── README.md       # Provenance and page ranges
├── scripts/
│   └── verify_sources.py
├── LICENSE
└── README.md
```

Each publication page carries its own metadata (venue, pages, identifiers, peer-review status), the abstract or full text, a “How to cite” entry and a link to the related publication, where one exists.

## Verification

Metadata and abstracts are checked against `sources/abstracts.json`, which pins
the official PDF URLs, page ranges and SHA-256 values:

```sh
python3 scripts/verify_sources.py
```

Full-text mode checks the official PDFs and measures how much of each
proceedings body is present:

```sh
python3 -m pip install pypdf
python3 scripts/verify_sources.py --proceedings /path/to/proceedings.pdf --boa /path/to/abstracts.pdf --full
```

`--full` currently reports the four proceedings bodies as abridged or
paraphrased and exits non-zero; that is the known gap, not a passing check.
See [sources/README.md](sources/README.md) for provenance.

## Notes

- No build step: static HTML/CSS, opened directly or served by any web server.
- Mathematical formulas in the proceedings papers are rendered via [MathJax 3](https://www.mathjax.org/) from a CDN.
- Fonts are served via Google Fonts and require an internet connection.
- Abstract pages reproduce the text published in the Book of Abstracts. The four proceedings pages currently reproduce their abstracts exactly, but their bodies are abridged/paraphrased versions and are being reconciled with the published full papers.

## License

© 2026 Daniele Allega. **All rights reserved.**

The website, its design, HTML/CSS code, editorial notes and metadata are proprietary material. They may not be reproduced, distributed, modified, adapted or reused, in any medium or for any purpose, without prior written permission.

The papers and abstracts reproduced here were first published by Petroleum-Gas University of Ploiești Publishing House (ISBN 978-973-719-956-0 · ISSN 2971-9798). Copyright in those texts remains with their respective authors and/or the publisher; this repository does not relicense them, and nothing here grants rights in third-party or co-authored material.

See [LICENSE](LICENSE) for full terms.
