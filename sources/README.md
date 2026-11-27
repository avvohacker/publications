# Source snapshot

This directory contains the verification snapshot for the eight CIDE 2025
publication pages. It is not a second edition of the papers and it does not
grant any rights in them.

`sources/abstracts.json` records, for every publication:

- the bibliographic metadata used by the page;
- the exact abstract as rendered by the page;
- the official PDF and the 1-based PDF page range it was taken from;
- the printed page range and identifier;
- the canonical page URL;
- the SHA-256 of both official PDFs.

The snapshot is deliberately small: it pins the abstract and metadata layer
that can be checked without redistributing the publisher PDFs. Full-text
verification reads the official PDFs at run time instead.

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

## Verification

Metadata and abstracts only (no third-party dependencies, no PDFs needed):

```sh
python3 scripts/verify_sources.py
```

Full mode, against the official PDFs:

```sh
python3 -m pip install pypdf
python3 scripts/verify_sources.py \
  --proceedings /path/to/proceedings.pdf \
  --boa /path/to/abstracts.pdf --full
```

Full mode first checks the pinned SHA-256, then verifies each abstract against
the PDF and measures how much of each proceedings body is present. At the time
of writing the four proceedings pages are abridged and partly paraphrased, so
full mode reports the remaining gaps and exits non-zero. That failure is the
truthful state of the pages; do not make it pass by lowering the check.

## Updating the snapshot

If the publisher releases a corrected PDF, update the PDF URLs and SHA-256,
re-extract the affected abstracts and page ranges, and run both verification
modes. Keep the old snapshot in Git history; do not edit it silently to match a
page that has drifted.

## Rights

The abstracts and papers remain the property of their authors and/or
Petroleum-Gas University of Ploiești Publishing House. They are stored here only
for verification of the catalogue; the repository's All Rights Reserved notice
does not relicense them.
