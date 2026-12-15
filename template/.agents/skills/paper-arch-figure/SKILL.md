---
name: paper-arch-figure
description: >-
  Retrieve official model/framework architecture figures from papers or repos,
  or draw clean conceptual/architecture diagrams when none exist, enforcing
  LaTeX/MathJax math typography aligned with weekly-report and flash-talk-slides.
  Use for external model cards, method/pipeline architecture diagrams,
  recap/roadmap/loss-flow schematics, or whenever a slide needs a conceptual
  visual anchor. Routes conceptual diagrams to drawio-academic-skills,
  empirical charts to myplotoolkits, and leaves diagram-design strictly for
  explicit user invocation on editorial result diagrams.
---

# Paper & Architecture Figures

Retrieve official paper/repository architecture diagrams or produce clean,
math-consistent conceptual and architecture diagrams for slides and reports.

## 1. Routing Contract (Zero-Conflict Division of Labor)

Choose the single right pipeline before generating anything:

1. **External model / paper architecture figure** -> Run Section 2 (source-first
   retrieval and panel cropping). Draw from scratch only when no legible
   architecture diagram exists in the paper or official repository.
2. **Conceptual / architecture / workflow / roadmap / loss-flow diagram** ->
   Default to `drawio-academic-skills` (paired with sibling `drawio` and local
   `drawio` CLI exporting `.drawio` + `.pdf`/`.svg`/300dpi `.png` so figures
   remain directly editable). For fast scripted regeneration or tight Beamer
   math alignment, a reproducible Python `matplotlib` script exporting `.svg` +
   `.pdf` is an approved lightweight fallback.
3. **Empirical quantitative plots** -> Follow `writing.md` Rule 9 using
   `refs/myplotoolkits` from tracked CSV/JSON tables.
4. **Editorial / presentation result diagrams** -> Use `diagram-design` **ONLY
   when explicitly triggered by the user** (`diagram-design` or `/diagram-design`).
   Never auto-trigger `diagram-design` for conceptual schematics or paper figures.

## 2. Source-First Retrieval Workflow (Rule 10 Compliant)

Follow this strict lookup order before drawing any external model or paper
architecture:

1. **Local Zotero** (`zotero-cli search --json ...`) — inspect attached original
   PDF/HTML first.
2. **Cloned repositories** (`refs/<repo>/`) — check `README.md` and `assets/`
   for official architecture diagrams.
3. **Original paper / official repo** (arXiv HTML/PDF, publisher article,
   GitHub/HuggingFace) — save downloaded raw PDFs, HTMLs, or full figures
   **unchanged** under gitignored `refs/tmp/`.
4. **Crop and cite** — inspect the raw asset visually, crop the cleanest panel
   into the deck's `figs/` directory (keeping `refs/tmp/` untouched), and add a
   `\slidenote{...}` citing the paper, figure/panel number, and `refs/tmp/`
   locator.
5. **Draw fallback** — if the source has no architecture diagram (or only depicts
   an earlier variant whose topology differs materially), draw a clean
   schematic and state in `\slidenote{...}` that the source was inspected.

## 3. Math Notation Gate (Mandatory Across Draw.io and Matplotlib)

Never emit bare ASCII math tokens such as `A_b`, `C^d`, `um`, or `->` in diagram text.
Match `weekly-report` and `flash-talk-slides` `notation-and-prose.md` (see
[references/math-in-diagrams.md](references/math-in-diagrams.md)): Beamer equations
wrap learned parameters in `\paramp{}` (purple) and estimated quantities in
`\paramy{}` (gold), while standalone Draw.io / Matplotlib diagrams render math via
MathJax / mathtext (optionally matching `#750F6D` / `#DDA300` accents when mirroring
slide equations):

- **Matrices / tensors**: `\mathbf{A}`, `\mathbf{D}_s^m`
- **Vectors**: `\boldsymbol{u}^P`, `\boldsymbol{s}_i^H` (`\bm{}` in LaTeX/MathJax,
  `\boldsymbol{}` in Matplotlib mathtext)
- **Scalars / indices**: plain lowercase `k`, `q_m`, `r_0`
- **Multi-letter roman subscripts / operators**: `\mathrm{cross}`, `\mathrm{sg}`,
  `\mathrm{M}`, `\mu\mathrm{m}`
- **Sets**: `\mathcal{C}`, `\mathcal{N}_i`
- **Operators / units**: `\times`, `\sim`, `\rightarrow`, `\,` spacing before units

## 4. Visual Inspection Gate

Before finishing any diagram:
- Render or export the figure (`.pdf`/`.png`) and inspect it with the image
  viewer.
- Verify every subscript, superscript, Greek letter, and bold symbol rendered
  cleanly (zero literal `_`, `^`, or unrendered LaTeX commands).
- Verify zero arrow/box overlaps, generous padding, and legibility at the target
  slide column width.
