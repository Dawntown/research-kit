---
name: weekly-report
description: >-
  Create or revise an advisor-facing weekly research progress Beamer slide deck
  (CUHK Beamer style, restrained typography, no timing budget). Use whenever the
  user wants to prepare a weekly update, group-meeting or supervisor progress
  slides, advisor check-in deck, or synthesize recent experiment results and
  next steps into presentation slides—even if they do not name Beamer or LaTeX.
  Checks the previous weekly report for continuity, follows the strict order
  Recap -> Method (standalone big-picture conceptual/architecture figure + core equations) ->
  Data Source -> Results (on-demand figure, table, or side-by-side comparison;
  defined metrics + intuitive raw/minimally-processed data view) -> Next Steps,
  enforces one message per slide, and flags missing experiments or evidence before drafting.
  Don't use for single-paper lightning talks (use flash-talk-slides instead) or
  prose-only markdown lab logs.
---

# Weekly Report Slides (Advisor Progress Deck)

Build a restrained, evidence-driven Beamer deck for a supervisor or group-meeting
weekly update. It preserves the self-contained CUHK Beamer layout and claims
discipline of `flash-talk-slides` while adapting the narrative to ongoing research:
continuity from the last meeting, method before data and results, defined
metrics and intuitive data visualizations, one message per slide with on-demand
layout (side-by-side only when needed for direct comparison), brief next steps,
and an explicit missing-experiment gate.

## Runtime and paths

Use the host agent's native file, shell, PDF, and image-viewing tools. This skill
has no dependency on provider-specific tool names, MCP servers, or other skills.
See [references/platform-setup.md](references/platform-setup.md) for multi-agent
installation and discovery.

`SKILL_DIR` means the absolute directory containing **this** `SKILL.md`. Resolve
`assets/`, `references/`, and `scripts/` against `SKILL_DIR`, while keeping the
working directory at the target project root for all input/output paths.

- Scaffolding and auditing require only Python 3 standard library.
- Compilation requires `pdflatex` and `biber` (never substitute `bibtex`).
- Inspecting prior PDFs and rendered slides uses Poppler (`pdftotext`, `pdfinfo`,
  `pdftoppm`).
- Big-picture conceptual overviews and model architecture diagrams route through
  `paper-arch-figure` (host agent's built-in image-generation skill saving
  `.png` + tracked `.prompt.md`, with `.prompt.md` + Python `matplotlib`
  `.svg` + `.pdf` fallback when unavailable).
- Small local schematics use reproducible Python `matplotlib` scripts exporting
  `.svg` and `.pdf` (or small local inline TikZ).

If a build or rendering tool is unavailable, complete all independent work and
report the exact unverified step at handoff.

## 1. Intake: check the previous report and run the completeness gate

Before scaffolding or writing slides, gather the project state and verify all
five required links of a weekly advisor update.

### 1.1 Check the previous weekly report (mandatory continuity step)

**One report per ISO week (Monday–Sunday, Sunday date stamp):**

- Canonical filename: `weekly_report_<YYYY-MM-DD>.tex` and matching `\date{<YYYY-MM-DD>}`, where `<YYYY-MM-DD>` is the ending Sunday of the current ISO week (`Mon–Sun`, i.e., `d + timedelta(days=6 - d.weekday())`).
- Before scaffolding, check whether that week's `weekly_report_<YYYY-MM-DD>.tex` already exists; if so, **update it in place** so all updates in the same week stay in one report.
- When looking up the previous weekly report for continuity, locate the latest report from an **earlier ISO week** (never treat a mid-week revision of the same week as a separate prior report).

Locate the most recent prior weekly report from an earlier ISO week in the repository (e.g., `outputs/`,
`reports/`, `slides/`, `ideas/*/slides/`, `ideas/*/report/slides/`, or a path provided by the user).
Read its PDF (`pdftotext`) or `.tex`/notes to extract:

- What direction, hypothesis, or experiment was active last time.
- What decisions, open questions, or advisor requests came out of that meeting.
- Which background definitions or symbols must be **retained or briefly recapped**
  so the advisor does not have to recall context from a prior week.

If no prior report exists in the repo, ask whether this is an initial kickoff
(Week 1) or if the previous report lives outside the repo.

### 1.2 Tiered Missing-Element Gate (do not fabricate missing evidence)

Audit the available material against all five required elements before drafting:

| # | Required element | Check | Gate tier |
|---|---|---|---|
| 1 | Previous report & recap | Prior report inspected (or confirmed Week 1 kickoff) | **Blocking** |
| 2 | Method big-picture & equations | Project/report workflow diagram + core equations | **Non-blocking** (see rule below) |
| 3 | Data source | Dataset/cohort, sample/cell counts, splits, provenance | **Blocking** |
| 4 | Experimental evidence | Real figures and/or tables backing each empirical claim | **Blocking** |
| 5 | Next-steps plan | Concrete next experiments or advisor decision points | **Non-blocking** (provisional draft allowed) |

**How the tiered gate works:**

- **When any Blocking element (1, 3, or 4) is missing**: **pause before drafting
  slides**. Present a concise **Missing Experiments / Evidence Checklist** stating
  which link is absent, what specific experiment, table, data provenance, or prior
  report is needed to fill it, and ask the user whether they want to run/supply
  the missing experiment first or explicitly authorize a placeholder draft.
- **When a Non-blocking element (2 or 5) is missing**: still notify the user
  explicitly in the gap checklist, and:
  - For a missing big-picture diagram: generate a standalone figure via
    `paper-arch-figure` (host agent built-in image-gen `.png` + `.prompt.md`,
    or `.prompt.md` + `matplotlib` `.svg` + `.pdf` fallback; preferred) or
    temporarily insert a labelled conceptual TikZ/placeholder box explicitly
    tagged `[CONCEPTUAL DRAFT — not fitted results]` and ask the user to
    confirm/refine it.
  - For missing next steps: draft concise provisional next steps marked for
    confirmation.
- Never invent numbers, hide unrun fits as results, or present a conceptual
  diagram as empirical output. If an experiment is planned rather than completed,
  label it plainly as **Planned** (not a result) and list the missing experiment.

## 2. Plan the narrative (strict order, one message per slide)

Read [references/deck-conventions.md](references/deck-conventions.md) before
writing frames. Keep the main deck in this exact narrative order:

1. **Title** — project/report title, subtitle, author, affiliation, date.
2. **Recap & Context** (`recap`) — 1–2 frames summarizing last meeting's status,
   key decisions/changes since last week, and any retained background the advisor
   needs for today's update.
3. **Method** (`method-overview`, `method-equations`, ...) — start with a
   **big-picture diagram** showing the whole project/report workflow, then explain
   any specialized module named in the diagram and present the **core equations**
   (split across 2–3 focused slides if needed so **every symbol in every equation
   is explicitly annotated on the same slide**). Put the **complete step-by-step
   derivation with intuitive explanations** in the Appendix.
4. **Data Source** (`data-source`) — **always placed before experimental results**.
   State the dataset(s), source/citation or local data record, sample/cell counts,
   conditions/splits, and key caveats before showing any result plot or table.
5. **Results** (`result-1`, `result-2`, ...; optionally preceded by a compact `eval-metrics` slide defining shared metrics) — keep **one message per slide** and choose the layout **on demand** around that message: a single focused plot, a single compact table, or a two-column side-by-side layout **only** when direct visual comparison requires placing panels/tables together.
   - **Define & explain metrics before numbers**: before reporting metric values, concisely state what each metric computes (granularity, direction $\uparrow/\downarrow$, null baseline reference) and give an intuitive plain-language explanation of what property it evaluates (on an `eval-metrics` frame when shared across slides, or right above the numbers).
   - **Intuitive data visualization**: include at least one intuitive visualization on raw or minimally processed data (e.g., raw/`log1p` distributions, pred-vs-obs scatters, spatial maps, trajectories, or UMAP / t-SNE / model latent-space projections) alongside scalar summaries, and avoid arbitrary `pass/fail` thresholds—frame early progress against a principled null baseline (across multiple seeds or splits) and later comparisons against simple/competing baselines (focused on declared advantage metrics).
   - **Every figure slide must explicitly explain the meaning of its x-axis and y-axis** (including categorical tick labels, abbreviations, and units) via concise prose, legend/key, or `\slidenote{...}`. If crowded, paginate onto sequential slides (`result-Xa`, `result-Xb`) rather than shrinking fonts, keeping the same core message grouped together.
6. **Next Steps** (`next-steps`) — 1 concise frame with prioritized next actions,
   verification criteria, and open questions/decisions for the advisor.
7. **References** (if cited) + optional **Appendix** (`\appendix`, backup
   derivations, ablations, extra tables). **Whenever the report introduces any
   newly added external model** (foundation backbone, external baseline, or
   adapted literature method), add a dedicated Appendix background slide pairing
   a **model architecture diagram** (search local Zotero, `refs/<repo>/`, and
   the original paper / official repo first—caching downloaded originals in
   `refs/tmp/`—or generate via `paper-arch-figure` as `.png` + `.prompt.md`,
   with `.svg` + `.pdf` fallback, when none exists)
   side-by-side with a compact 5-row spec table covering its (1) target problem,
   (2) network architecture, (3) training data, (4) objective/loss, and
   (5) exact role/adaptation in this repo plus citation.

**One message per slide:** every content frame makes exactly one claim. Its title
states the conclusion (not a vague topic label like "Results"), and the bottom
`goldvertblock` states the crisp takeaway without repeating the title verbatim.
Whenever a slide starts feeling crowded (more than ~4 short bullets, competing
panels, or cramped text), split it into two focused slides.

## 3. Visual restraint, diagrams, and notation

Read [references/diagrams-and-figures.md](references/diagrams-and-figures.md) and
[references/notation-and-prose.md](references/notation-and-prose.md) before
drafting. Follow these visual rules strictly:

- **Restrained typography**: use standard body font size consistently. Emphasize
  only with `\textbf{}` and `\emph{}`. **Do not use flashy/colored body fonts**
  (`\textcolor{...}`, `\color{...}` in prose or colored eyebrow banners) and
  **do not enlarge font sizes** (`\Large`, `\LARGE`, `\huge`, `\Huge`) for
  callouts or numbers inside content frames.
- **Footnotes for secondary notes**: move minor caveats, sample-matching details,
  abbreviations, and provenance notes into frame footnotes (`\slidenote{...}`,
  which wraps `\footnote[frame]{...}`) so the slide body stays uncluttered.
- **Standalone big-picture conceptual & model architecture figures**:
  use `paper-arch-figure` (defaulting to the host agent's built-in
  image-generation skill saving `.png` + tracked `.prompt.md` inside `figs/`,
  with `.prompt.md` + a reproducible Python `matplotlib` `.svg` + `.pdf` fallback
  when built-in image generation is unavailable) and include via `\figph` or
  `\includegraphics`. Keep diagram labels short and plain-English, placing
  full equations in adjacent Beamer LaTeX. Use lightweight Python `matplotlib`
  (`.svg` + `.pdf`) or small local inline TikZ for small local or
  equation-dense anchors (recaps, roadmaps, 2–4 node loss flows). Leave
  `drawio`, `drawio-academic-skills`, and `diagram-design` strictly for
  explicit user invocation.
- **Rendered math inside diagrams**: never emit bare ASCII `A_b`, `C^d`, `um`,
  or `->` in diagram labels; follow [references/notation-and-prose.md](references/notation-and-prose.md)
  and `paper-arch-figure` `references/math-in-diagrams.md`.
- **No timing markers**: advisor meetings are interactive, so omit clock slots
  and total duration budgets. Keep only semantic `% Frame: <slug>` comments for
  structural auditing.
- **Scripted numbers and provenance**: generate tables/numbers from saved CSV or
  JSON outputs (via a generated `values.tex` or scripted `.tex` table) rather
  than hand-typing values. Keep `% Source:` / `% Evidence:` comments above claims
  pointing to repo artifacts or literature citations (`\supcf{key}`).
- **No walls of text / visual anchor**: avoid dense prose paragraphs on any
  slide by keeping bullets to one short line or using compact tables. Whenever
  multi-point prose cannot be avoided (recaps, roadmaps, derivations, external
  model cards), include a clear visual anchor (retrieved source figure,
  `paper-arch-figure` standalone figure, or small `matplotlib` / box-and-arrow
  schematic) so the reader grasps the slide's core idea at a glance.
- **Figure axes & external-model Appendix cards**: explicitly define every plot's
  x-axis and y-axis (including tick symbols and units) on the same slide (or
  paginate to `result-Xa`/`result-Xb` while preserving one message per slide),
  and give every newly introduced external model a dedicated Appendix card with
  a source-first (or drawn) architecture diagram and compact 5-row spec table.

## 4. Scaffold and fill the deck

Resolve the output `.tex` path, figure folder, bibliography file, and optional
`values.tex` from the target project's conventions (ask only if ambiguous). Then
scaffold from the bundled template:

```bash
SKILL_DIR="/abs/path/to/weekly-report"
python3 "$SKILL_DIR/scripts/scaffold.py" "<slug>" "<deck.tex>" \
  --figdir "<figdir>" \
  --bib "<references.bib>" \
  --author "<Author Name>" \
  --prev-report "<path-to-previous-report>"
# Optional: --institute '<LaTeX institute>', --short-institute '<Short>',
#           --date '<Date>', --values '<values.tex>', --force
```

`scaffold.py` stores figure/bibliography paths relative to the deck directory,
enforces ISO-week ending Sunday date stamps for `weekly_report_<YYYY-MM-DD>.tex`,
refuses to create a second report in the same ISO week, defaults `--date` to the
ISO week's ending Sunday, copies `CUHK.sty` and `CUHK_SF_STAT.png` beside the
`.tex` (preserving existing copies), and never overwrites an existing deck unless
`--force` is passed. If this week's deck already exists, edit it directly in
place instead of scaffolding a new file. Replace every `@@...@@` token before
handoff.

Read [assets/template.tex](assets/template.tex) for the available macros:

| Macro / Environment | Role |
|---|---|
| `\figdir` | Figure directory (relative to the `.tex` file) |
| `\figph[opts]{file}{desc}` | Includes `file` from `\figdir` if present; otherwise draws a clean labelled placeholder box |
| `\slidenote{text}` | Frame-bottom footnote (`\footnote[frame]{...}`) for secondary caveats/provenance |
| `goldvertblock` | Single-sentence frame takeaway (restrained left accent bar) |
| `bluevertblock` | Assumption, scope limit, or caveat block |
| `\paramp{}` / `\paramy{}` | Learned parameters (purple) / estimated quantity (gold) in equations |
| `\supcf{key}` | Compact superscript author-year citation via `biber` |

## 5. Compile, audit, and visually inspect

From the deck's directory, compile with `pdflatex` and `biber`:

```bash
pdflatex -synctex=1 -interaction=nonstopmode -halt-on-error "<deck>.tex"
biber "<deck>"
pdflatex -synctex=1 -interaction=nonstopmode -halt-on-error "<deck>.tex"
pdflatex -synctex=1 -interaction=nonstopmode -halt-on-error "<deck>.tex"
rm -f "<deck>".{aux,bbl,bcf,blg,log,nav,out,run.xml,snm,toc,vrb,fls,fdb_latexmk,lof,lot}
```

After successful compilation, deleting the LaTeX auxiliary files above is mandatory while preserving `<deck>.synctex.gz` for TeX↔PDF SyncTeX bidirectional navigation, so only `.tex`, compiled `.pdf`, `.synctex.gz`, figures, and required theme/script inputs remain.

Run the read-only weekly audit after creating or revising any deck:

```bash
python3 "$SKILL_DIR/scripts/deck_audit.py" "<deck.tex>"
# Add --no-build for static checks only.
```

`deck_audit.py` checks naming/cadence (ISO-week ending Sunday, no duplicate
same-week reports, matching `\date{...}`), leftover auxiliary files, section
order (`recap` -> `method` -> `data` -> `results` -> `next-steps`), restrained
style violations (colored body text or enlarged fonts), standalone big-picture
and external-model architecture diagram compliance, crowding and text-heavy slide
heuristics, missing figures, unfilled `@@...@@` tokens, unused preamble macros,
and `pdflatex` + `biber` compile errors/Overfull boxes (running `biber` in its
isolated temporary directory when `.bbl` has been cleaned).

Render pages to PNG into a temporary directory (e.g., `/tmp`) with
`pdftoppm -png -r 150 "<deck>.pdf" "/tmp/wr_page"`, inspect representative pages
(especially the big-picture diagram, key result slides, and footnoted frames)
with the image viewer to verify zero overlap, clean margins, and legible
figures/tables, and delete the temporary PNGs after inspection.

## 6. Hand off

Report concisely with clickable links to generated artifacts:

- Deck `.tex`, compiled `.pdf`, standalone overview/architecture figure (`.png` +
  `.prompt.md` or `.svg` + `.pdf` fallback), and previous report checked for
  continuity.
- Frame outline confirming the order (Recap -> Method -> Data -> Results -> Next Steps).
- Any **Missing Experiments / Evidence** items or provisional placeholders that
  still require new runs, data, or advisor input.
- Compile, visual inspection, and `deck_audit.py` status (including any remaining
  advisory warnings).
