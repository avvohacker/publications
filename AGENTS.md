# Agent instructions

## Objective

Keep this publication catalogue source-verified, internally consistent and ready
to grow. The published volumes are the ultimate source of truth; the canonical
corpus is their checked representation. Every title, author, affiliation, page
range, identifier, abstract and citation on the site must match the version
published by Petroleum-Gas University of Ploiești Publishing House.

## Repository at a glance

The site is generated from a canonical corpus. The HTML, catalogue, consolidated
bibliography, BibTeX, CSL-JSON and sitemap are build output; edit the corpus and
templates, never the generated files. There is no framework and no client-side
JavaScript.

- `corpus/publications.jsonl` — the single source of truth: one record per
  publication with metadata, authors, abstract, source PDF/hash/page range,
  card text and confined HTML display fragments.
- `corpus/text/<id>.md` — Markdown bodies for the four proceedings papers,
  with formulas as LaTeX.
- `corpus/formulas.json` — the formula index: display/inline kind, publication,
  PDF page, LaTeX source, speech fallback and normalized PDF tokens.
- `corpus/references.json` — the consolidated bibliography: one entry per work
  cited by the four proceedings papers, with links and the reference number in
  each paper.
- `corpus/reference_metadata.json` — the committed Crossref snapshot for the
  bibliography entries that carry a DOI, with source and retrieval date.
- `corpus/reference_local_metadata.json` — structured local records for the
  bibliography entries without a DOI, derived from their citations.
- `templates/page.html`, `templates/index.html`, `templates/bibliography.html`
  — shared page shells.
- `scripts/build_site.py` — corpus → HTML/BibTeX/CSL/sitemap generator.
- `scripts/fetch_reference_metadata.py` — deliberate Crossref snapshot refresh;
  never run during the build.
- `scripts/reference_formats.py` — reference BibTeX and CSL-JSON generation from
  the Crossref and local metadata snapshots.
- `scripts/verify_sources.py` — generated-output and corpus verifier, with an
  optional PDF mode (default also checks both metadata snapshots).
- `index.html`, `bibliography.html`, `alis.html`, `merlt.html`, `rlcf.html`,
  `kcp.html`, `boa-kcp.html`, `boa-rlcf.html`, `boa-alis.html`, `boa-merlt.html`
  — generated pages; do not edit by hand.
- `publications.bib`, `publications.csl.json`, `references.bib`,
  `references.csl.json`, `sitemap.xml`, `robots.txt` — generated exports; do not edit by hand.
- `css/style.css` — the only stylesheet. All pages link it; there are no
  `<style>` blocks.
- `requirements.txt` — the Python build dependencies: Markdown and
  latex2mathml.
- `README.md`, `corpus/README.md` — catalogue, corpus layout, build and
  verification instructions.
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
- The catalogue covers CIDE 2025 and JFME journal articles. Add another venue only when
  its published source and metadata are available. Journal articles under CC BY-NC-ND must link the original PDF, unmodified, with licence and authorship preserved. Do not silently change the article or the CIDE bibliography.
- Never fabricate a DOI, page, affiliation, quotation, citation or peer-review
  claim. If the source does not state it, do not add it.
- The bibliography is a consolidated editorial layer, not a replacement for the
  published reference lists. `corpus/references.json` deduplicates works across
  papers; each paper still prints its own numbered list verbatim. A reference
  number in `cited_in` must match that list exactly.
- Never silently correct a published reference-list error. Keep the printed
  list as published, and report the discrepancy to the author before deciding
  whether to add a note or an erratum. If a correction is explicitly approved,
  keep the printed wording in `published_citation` and use the corrected text
  in `citation`; the verifier matches the paper against `published_citation`.
- `references.bib` and `references.csl.json` cover all 80 works. DOI records
  come from the Crossref snapshot; the other records come from the local
  metadata file. Neither export may contain a work without a structured record.

## Page structure

Every page has:

- `<!DOCTYPE html>`, `<html lang="en">`, UTF-8, viewport, a unique `<title>`
  and a meta description;
- exactly one `<link rel="stylesheet" href="css/style.css">`, with no `<style>`
  block;
- the ALIS institutional masthead (organisation name and catalogue links) and the footer; individual author names, ORCIDs and affiliations remain on the publication records;
- one `<h1>`.

Inner pages add a `.breadcrumb` (`Publications` → current title, with the venue
as an intermediate crumb on abstract pages) and a `main` element. Abstract pages
carry a `.pub-kicker`, the publication header, the abstract text, a
`dl.pub-details` block, a `.citation-box` with "How to cite", and a
`.related-pub` link. Full-paper pages carry a `.paper-kicker` with the venue and
printed pages, and a note linking the peer-reviewed abstract publication.

The catalogue homepage is an institutional `main.home`: a `.home-hero` with organisation name, research line, collection scope, counts and machine-readable links, then a short research programme overview, the publication collections and a bibliography teaser. The bibliography page
carries `.page-intro`, an `.alpha-nav`, and one `.bib-section` per initial with
`.bib-entry` items and "Cited in" links to each paper's `#ref-N` anchors.

Use the existing semantic classes before inventing new ones. The HTML is
generated, but new CSS belongs in `css/style.css`; keep one source of truth for
styles and avoid a second stylesheet or a CSS framework unless a deliberate
migration is documented. Avoid new inline styles except simple one-off spacing
consistent with existing pages.

## Visual style

- Institutional academic identity, not a proceedings stylesheet: warm paper
  `#FAF7F0`, ink `#1B1E1A`, rust accent `#8A3B2A`, soft rule `#DDD5C6`.
- A 760px reading column for papers and a 1040px catalogue/bibliography width.
- Newsreader for display and body text, Inter for interface and metadata, IBM
  Plex Mono for code. Retain the ALIS masthead without implying that ALIS is an individual paper author or the original publisher. No university masthead, journal badges or journal colours.
- English is the content language. Preserve published spelling, accents, en
  dashes and `&amp;` escaping.
- Formulas are authored as LaTeX and rendered to native MathML at build time.
  Every MathML block carries a parallel TeX annotation; display and complex
  inline formulas carry a short `alttext` speech fallback and a hidden
  `aria-describedby` description. Do not replace them with Unicode glyphs or
  add MathJax/KaTeX client-side.
- There is currently no first-party JavaScript; external assets are limited to
  Google Fonts. The generator is server-side; every publication must remain
  readable and citable without JavaScript.
- Keep the site header, breadcrumb, paper header, body, details/citation/related
  blocks and footer in the established order.

## Publication workflow

1. Add or edit a record in `corpus/publications.jsonl` with values read from the
   published source. Keep page ranges and identifiers exact. Give it the next
   sequential `number` and a `card.number` of the same value, zero-padded.
2. Write the abstract as Markdown in `abstract`. For a full paper, write the
   body in `corpus/text/<id>.md` and point `body` at it. Do not rewrite,
   paraphrase or silently correct published text.
3. Add the reciprocal `related` link: abstract → full paper, full paper →
   abstract publication. Never describe one as a mere version of the other in a
   way that erases its autonomy.
4. For a formula, write LaTeX in the Markdown body: `<!-- formula:id -->`
   followed by a `$$...$$` display block, or `$...$` inline. Add a matching
   `corpus/formulas.json` entry with the PDF page, normalized PDF tokens and a
   short `speech` fallback for display or complex inline formulas. The build
   emits it as MathML `alttext` plus a hidden `aria-describedby` description,
   and preserves the LaTeX in a
   `<semantics>`/`<annotation encoding="application/x-tex">` block.
5. When a body adds, removes or renumbers a citation, update
   `corpus/references.json`: one entry per work with a stable key, the citation
   text without URLs, its `links`, and `cited_in` numbers for every paper. The
   number must match the published list exactly. When a DOI is added or removed,
   refresh the Crossref snapshot deliberately and commit the snapshot together
   with the regenerated `references.bib` and `references.csl.json`; never fetch
   Crossref during the build. Exports use the page range printed in the
   citation; Crossref page disagreements are recorded in
   `_meta.page_discrepancies` and checked by the verifier. For a work without a
   DOI, add or update its structured entry in
   `corpus/reference_local_metadata.json` in the same change.
6. For abstract records, put the published citation markup in
   `html.citation` and the related-publication citation in
   `html.related_citation`. For full papers, keep the metadata line and
   peer-review note in `html.meta`/`html.note` consistent with the source.
7. If the item belongs to a new venue, add its venue label, book title and
   identifier handling rather than forcing it into CIDE.
8. Update the tables and structure tree in `README.md` and, if fields changed,
   `corpus/README.md`.
9. Run `python3 scripts/build_site.py`, then the checks below. Keep the corpus,
   templates, formula index, bibliography and regenerated output consistent.
   Commit or push only when separately authorized; verification alone does not
   authorize either action.

## Verification

The generator is part of the source check: committed HTML must be exactly what
the corpus produces. Visual changes still need inspection and, when rendered, a
browser check.

- Install the build dependency once in a virtual environment:
  `python3 -m venv .venv && . .venv/bin/activate && python3 -m pip install -r requirements.txt`.
- `python3 scripts/build_site.py --check` reports generated-file drift without
  writing.
- `python3 scripts/verify_sources.py` checks that all generated files match the
  corpus and that records are internally consistent (no PDFs needed).
- The default verifier also checks the formula index: unique display labels,
  one generated block per display formula, exact inline LaTeX, a TeX annotation
  on every MathML block and the indexed `alttext`/`aria-describedby` speech
  fallbacks.
- The default verifier also checks `corpus/references.json`: every numbered
  reference is assigned exactly once, its citation core matches the published
  list, citations and links are not duplicated, and every link is well formed
  and appears in at least one paper that cites the work.
- The default verifier rejects any generated `href` ending in sentence
  punctuation or an unmatched closing/opening delimiter.
- The default verifier also checks `corpus/reference_metadata.json`: every DOI
  entry has a Crossref record, the DOI and first author still match the
  citation, the year and title are compatible, and the snapshot declares its
  source and ISO retrieval date. It checks
  `corpus/reference_local_metadata.json` covers every non-DOI entry, with title,
  first author, year and pages agreeing with the citation and no invented DOI.
  A citation that truncates its authors with "et al." or an ellipsis must have
  a full author list with an `author_source` in the local record; record the
  same provenance when a list is completed from a primary source without such a
  marker. If the export title or page range comes from the cited version rather
  than the printed citation, record `citation_title`/`pages_source` and leave
  the citation unchanged. The generated exports `references.bib` and
  `references.csl.json` must match the build byte-for-byte and contain all 78
  works.
- Full-text mode checks the official PDFs and the four proceedings bodies:
  `python3 scripts/verify_sources.py --proceedings … --boa … --full` (requires
  `pypdf`). It must pass; it exits non-zero on any published body sentence that
  is absent or paraphrased, a missing formula token on its PDF page, or a
  reference list whose numbering or wording differs from the PDF. Do not weaken
  the check to make it pass.
- Serve the site locally with `python3 -m http.server 3000` (add
  `--bind 0.0.0.0` when testing from a cloud preview).
- Check that tags are balanced, every internal link resolves, each page has
  exactly one shared stylesheet, and there are no inline `<style>` blocks.
- Check that every class used in the HTML is defined in `css/style.css`.
- Render at 1440×900 and 390×844. There must be no horizontal page overflow;
  breadcrumbs must wrap as whole items, not stack words vertically; wide tables
  must scroll inside `.table-wrap` and keep readable column widths; figures and
  formulas must not be clipped by the page. Long reference URLs must wrap.
- Compare text, authors, affiliations, pages, identifiers and citations against
  the source PDF or Book of Abstracts. The verifier covers corpus consistency
  and, in `--full` mode, the published prose; it does not replace human review
  of the full paper text.
- Do not claim a page was visually checked unless it was actually rendered.

## Git and publication

- The sole author for every commit is `Avvohacker <avvohacker@gmail.com>`.

- Remote: `https://github.com/ALI-Society/publications`. No deployment pipeline
  is configured in the repository; do not invent one.
- Do not force-push. If a push is rejected, stop and report the rejection;
  do not retry automatically.
- Do not commit caches, screenshots, virtual environments, secrets or files
  outside the repository.

## Licensing and third-party rights

- The site, design, HTML/CSS and editorial material are proprietary, All Rights
  Reserved. Do not add an open licence or remove the notice.
- The published papers and abstracts remain the property of their respective
  authors and/or the publisher. Never relicense them under the repository
  licence, and never imply that the repository grants rights in them.

## Working style

- Verify once, narrowly; rerun only the check that failed.
- For long-running previews, start the server in the background with a log and
  a recorded PID, and inspect readiness before using it.
- When the architecture changes (build step, generator, data model), update
  this file and `README.md` in the same change.

## Catalogue maintenance

Maintain the scientific catalogue and independently preserve the publisher's source snapshot. The official title and citation metadata identify the publisher's publication; optional display titles add acronym clarification. The full verifier checks the immutable published source snapshot against the official PDFs. Maintain scientific accuracy and source-backed citations in the current catalogue; keep editorial correspondence out of this public repository.
