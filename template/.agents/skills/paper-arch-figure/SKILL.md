---
name: paper-arch-figure
description: >-
  Retrieve official model/framework architecture figures from papers or repos,
  or create model architecture and overall conceptual diagrams via the host
  agent's built-in image-generation skill (.png + tracked .prompt.md, with
  reproducible matplotlib .svg/.pdf fallback when unavailable). Routes
  small local or equation-dense schematics to matplotlib/TikZ, empirical
  charts to myplotoolkits, and leaves drawio, drawio-academic-skills, and
  diagram-design strictly for explicit user invocation.
---

# Paper, Architecture & Conceptual Figures

Retrieve official paper/repository architecture diagrams or generate clean
model architecture diagrams and overall conceptual figures for slides, reports,
and manuscripts.

## 1. Routing Contract (Zero-Conflict Division of Labor)

Choose the single right pipeline before generating anything:

1. **External model / paper architecture figure** -> Run Section 2 (source-first
   retrieval and panel cropping). Generate from scratch only when no legible
   architecture diagram exists in the paper or official repository (or when the
   adapted topology differs materially).
2. **Model architecture diagram or overall conceptual / big-picture overview** ->
   Run Section 3 using the **host agent's built-in image-generation skill**
   (saving `<figdir>/<stem>.png` + tracked `<figdir>/<stem>.prompt.md`). Keep
   diagram labels short and plain-English, and place full equations in adjacent
   LaTeX. On hosts without built-in image generation (e.g., Claude Code,
   Cursor, ZCode, Copilot), save `<figdir>/<stem>.prompt.md`, generate a clean
   fallback vector diagram (`<figdir>/<stem>.svg` + `<figdir>/<stem>.pdf`) via
   a reproducible Python `matplotlib` script outside `figs/`, and report that
   `<stem>.prompt.md` is ready to render in Antigravity or Codex.
3. **Small local or equation-dense schematics** (Recap timelines, Next-Steps
   roadmaps, compact 2–4 node tensor/loss flows) -> Use a lightweight
   reproducible Python `matplotlib` script exporting `.svg` + `.pdf` (or small
   local Beamer TikZ).
4. **Empirical quantitative plots** -> Follow `writing.md` Rule 9 using
   `refs/myplotoolkits` from tracked CSV/Parquet/JSON tables.
5. **Explicit-trigger-only diagram tools** (`drawio`, `drawio-academic-skills`,
   `diagram-design`) -> Invoke **ONLY when explicitly named by the user**
   (e.g., `drawio`, `/drawio-academic-skills`, `/diagram-design`). Never
   auto-trigger them for model architectures or conceptual overviews.

## 2. Source-First Retrieval Workflow (Rule 10 Compliant)

Follow this strict lookup order before generating any external model or paper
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
5. **Generate fallback** — if the source has no architecture diagram (or only
   depicts an earlier variant whose topology differs materially), run Route 2
   (Section 3) and state in `\slidenote{...}` that the source was inspected.

## 3. Host-Agent Built-in Image Generation Workflow

Read [references/agent-imagegen-prompts.md](references/agent-imagegen-prompts.md)
before generating a model architecture or overall conceptual figure:

1. **Draft the tracked prompt spec first:** write `<figdir>/<stem>.prompt.md`
   specifying target path, role (`model-architecture` or `conceptual-overview`),
   aspect ratio, reading path, one-sentence message, module/arrow inventory, and
   a verbatim allowlist of `<= 12` short plain-English labels (`<= 5` words each).
2. **Separate structure from dense equations:** keep multi-symbol math,
   subscripts/superscripts, and loss definitions in Beamer/manuscript LaTeX;
   never emit literal `\mathbf{...}` or ASCII math in image-gen text labels.
3. **Dispatch to the host agent's built-in image generator:**
   - **Antigravity:** invoke built-in `image-generator` subagent (Nano Banana),
     then save/copy the chosen output to `<figdir>/<stem>.png`.
   - **Codex:** follow built-in `$imagegen` (`image_gen` tool; stay on built-in
     mode unless the user explicitly confirms CLI fallback), then copy the
     selected image from `$CODEX_HOME/generated_images/...` to
     `<figdir>/<stem>.png`.
   - **Other native image-gen hosts:** invoke the host's built-in tool and save
     `<figdir>/<stem>.png`.
   - **No built-in image generator:** keep `<figdir>/<stem>.prompt.md` and run a
     reproducible `matplotlib` script outside `figs/` to export `<figdir>/<stem>.svg`
     + `<figdir>/<stem>.pdf`.
4. **Iterate non-destructively:** if a minor text or arrow defect appears, run
   at most 2 targeted edits preserving layout, colors, and unaffected labels
   (updating `<stem>.prompt.md` to match the final accepted figure).

## 4. Math & Label Typography Gate

Follow [references/math-in-diagrams.md](references/math-in-diagrams.md):

- Never emit bare ASCII math tokens (`A_b`, `C^d`, `um`, `->`) in any diagram.
- In generated `.png` figures, stick to short plain-English labels (plus optional
  single-letter symbols like `X`, `Z`, `Y`), and match adjacent Beamer/LaTeX
  equations (`\paramp{}` `#750F6D` for learned modules, `\paramy{}` `#DDA300`
  for estimated outputs).
- In `matplotlib` local schematics or fallback vector diagrams, render math with
  `r"$\mathbf{...}$"`, `r"$\boldsymbol{...}$"`, and `r"$\mathrm{...}$"`.

## 5. Visual Inspection Gate

Before finishing any diagram:

- Open the final `<figdir>/<stem>.png` (or fallback `.pdf`) with the image
  viewer.
- Verify 100% of verbatim text labels rendered cleanly with zero misspelled
  words, garbled glyphs, literal LaTeX backslashes, or bare `_`/`^`/`->`.
- Verify faithful module/arrow topology, pure white `#FFFFFF` background, zero
  overlapping boxes/arrows, generous whitespace, and clear legibility at the
  target slide or column width.
