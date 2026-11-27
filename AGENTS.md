# Agent instructions

## Objective

Keep this publication catalogue source-verified, internally consistent and ready
to grow. The published volumes are the source of truth: every title, author,
affiliation, page range, identifier, abstract and citation on the site must match
the version published by Petroleum-Gas University of Ploiești Publishing House.

## Repository at a glance

The current implementation is a static HTML/CSS site: no build step, no
framework, no package manager and no test suite. This describes the present
state, not a permanent constraint. If the catalogue later needs generated
pages, a build or a small script, document the decision here and keep a single
source of truth for publication metadata.

- `index.html` — the publications catalogue, grouped by year and venue
  (currently the 2026 proceedings and the 2025 Book of Abstracts), with
  masthead, hero, about and footer.
- `alis.html`, `merlt.html`, `rlcf.html`, `kcp.html` — full papers from the
  CIDE 2025 Proceedings.
- `boa-kcp.html`, `boa-rlcf.html`, `boa-alis.html`, `boa-merlt.html` —
  autonomous publications from the CIDE 2025 Book of Abstracts.
- `css/style.css` — the only stylesheet. All pages link it; there are no
  `<style>` blocks.
- `README.md` — catalogue tables, structure tree, notes and licence summary.
- `sources/abstracts.json` — pinned metadata and abstract snapshot for the
  eight pages, with official PDF URLs, page ranges and SHA-256 values.
- `sources/README.md` — provenance, page ranges and verification instructions.
- `scripts/verify_sources.py` — standalone source verifier (stdlib only in
  metadata/abstract mode; `pypdf` only for `--full`).
- `LICENSE` — proprietary All Rights Reserved notice with third-party
  carve-outs.
- `AGENTS.md` — this file.

## Publication model

- Every item is an autonomous publication with its own bibliographic record:
  type, venue, year, pages, identifier. Do not merge records or treat one as an
  alias of another.
- The 2025 Book of Abstracts items underwent a separate peer review. They are
  not preprints or earlier versions of the 2026 proceedings papers. Describe
  them as autonomous publications and cross-link them with "Related full paper"
  and "Abstract publication".
- Authors must be reproduced as published: the proceedings papers list Daniele
  Allega, Guglielmo Puzio and Gabriele Rizzo; the abstracts list Allega alone
  (ALIS) or Allega and Puzio (KCP, RLCF, MERL-T).
- Years: proceedings 2026; Book of Abstracts 2025.
- Identifiers: ISBN 978-973-719-956-0; ISSN 2971-9798 · ISSN-L 2971-9798.
- The catalogue currently covers CIDE 2025 only. Add another venue only when
  its published source and metadata are available.
- Never fabricate a DOI, page, affiliation, quotation, citation or peer-review
  claim. If the source does not state it, do not add it.

## Page structure

Every page has:

- `<!DOCTYPE html>`, `<html lang="en">`, UTF-8, viewport, a unique `<title>`
  and a meta description;
- exactly one `<link rel="stylesheet" href="css/style.css">`, with no `<style>`
  block;
- the personal masthead (name, subtitle, ORCID link) and the footer;
- one `<h1>`.

Inner pages add a `.cide-nav` breadcrumb (`Publications` → current title, with
the venue as an intermediate crumb on abstract pages) and a `main` element. Abstract pages carry a `.pub-kicker`, the
publication header, the abstract text, a `dl.pub-details` block, a
`.citation-box` with "How to cite", and a `.related-pub` link. Full-paper pages
carry the proceedings metadata line and a note linking the peer-reviewed
abstract publication.

Use the existing semantic classes before inventing new ones. While the site is
hand-authored, new CSS belongs in `css/style.css`; keep one source of truth for
styles and avoid a second stylesheet or a CSS framework unless a deliberate
migration is documented. Avoid new inline styles except simple one-off spacing
consistent with existing pages.

## Visual style

- Academic, print-like layout: navy `#1B2B4B`, orange `#E87722`, off-white
  `#F7F6F3`, 860px content width.
- EB Garamond for body text, Source Sans 3 for interface and metadata, Source
  Code Pro for code.
- English is the content language. Preserve published spelling, accents, en
  dashes and `&amp;` escaping.
- There is currently no first-party JavaScript; external assets are limited to
  Google Fonts and, on full-paper pages only, MathJax 3 from jsDelivr. If
  interactivity or a generator is added, every publication must remain readable
  and citable without it.
- Keep the masthead, breadcrumb, header, body, details/citation/related blocks
  and footer in the established order.

## Publication workflow

1. Choose the closest existing page: a full-paper page or a `boa-` abstract
   page. Duplicate its structure; do not build a new template.
2. Replace every metadata field with values read from the published source.
   Keep page ranges and identifiers exact.
3. Write the text: the abstract as published, or the full paper as published.
   Do not rewrite, paraphrase or silently correct it.
4. Add the record to `index.html` in the correct year and venue section, with
   the next sequential number, publication type, authors, venue, pages,
   identifier and links.
5. Add the reciprocal cross-link: abstract → full paper, full paper → abstract
   publication. Never describe one as a mere version of the other in a way that
   erases its autonomy.
6. For abstract pages, add the "How to cite" entry using the published venue,
   editor form, volume title, pages and identifier. For full-paper pages, keep
   the metadata line consistent with the published bibliographic reference.
7. Update the tables and the structure tree in `README.md`.
8. If the new item belongs to a new venue, add a new section label and its own
   identifier line; do not force it into CIDE.
9. Run the checks below, then commit and push.

## Verification

There is no build step. The source check is `scripts/verify_sources.py`;
visual changes still need inspection and, when rendered, a browser check.

- `python3 scripts/verify_sources.py` checks metadata and abstracts against
  `sources/abstracts.json` (no third-party dependencies, no PDFs needed).
- Full-text mode checks the official PDFs and the four proceedings bodies:
  `python3 scripts/verify_sources.py --proceedings … --boa … --full` (requires
  `pypdf`). It exits non-zero while the proceedings bodies remain abridged or
  paraphrased; that failure is the current known gap, not a reason to weaken
  the check.
- Serve the site locally with `python3 -m http.server 3000` (add
  `--bind 0.0.0.0` when testing from a cloud preview).
- Check that tags are balanced, every internal link resolves, each page has
  exactly one shared stylesheet, and there are no inline `<style>` blocks.
- Check that every class used in the HTML is defined in `css/style.css`.
- Render at 1440×900 and 390×844. There must be no horizontal page overflow;
  breadcrumbs must wrap as whole items, not stack words vertically; wide tables
  must scroll inside `.table-wrap`.
- Compare text, authors, affiliations, pages, identifiers and citations against
  the source PDF or Book of Abstracts. The verifier covers metadata and
  abstracts; it does not replace human review of the full paper prose.
- Do not claim a page was visually checked unless it was actually rendered.

## Git and publication

- The sole author for every commit is `Avvohacker <avvohacker@gmail.com>`.
- Do not add tool, assistant or co-author attribution to commits, source,
  documentation, generated files or GitHub metadata.
- A request to edit this repository authorises the commit and the push to
  `main` once the relevant checks pass. Do not leave finished work only on a
  cloud branch.
- Remote: `https://github.com/avvohacker/publications`. No deployment pipeline
  is configured in the repository; do not invent one.
- Do not force-push. If a push is rejected, fetch, rebase onto `origin/main`,
  preserve user changes, resolve conflicts, rerun the affected checks, then
  push.
- Do not commit caches, screenshots, virtual environments, secrets or files
  outside the repository.
- Commit messages: English, imperative, concise; explain why in the body when
  useful.

## Licensing and third-party rights

- The site, design, HTML/CSS and editorial material are proprietary, All Rights
  Reserved. Do not add an open licence or remove the notice.
- The published papers and abstracts remain the property of their respective
  authors and/or the publisher. Never relicense them under the repository
  licence, and never imply that the repository grants rights in them.

## Working style

- Batch independent reads and edits; make known edits together and check them
  in one batch.
- Verify once, narrowly; rerun only the check that failed.
- For long-running previews, start the server in the background with a log and
  a recorded PID, and inspect readiness before using it.
- When the architecture changes (build step, generator, data model), update
  this file and `README.md` in the same change.
- State assumptions and unresolved gaps plainly. Never present an unverified
  claim as verified.
