# Deck conventions: structure, restraint, and one-message discipline

Read this before drafting frames. These conventions govern how an advisor-facing
weekly progress deck is organized and styled.

## 1. Narrative order (strict)

An advisor reads a weekly report to answer four questions in sequence: *Where
were we last time? What is the method? What data did you test it on, and what
happened? What happens next?* Keep the main deck in this order:

1. **Title** (`title`) — title, subtitle, author, affiliation, date, logo.
2. **Recap & Context** (`recap`, optional `recap-*`) — connect directly to the
   previous weekly report. State what was shown or decided last time, retain any
   essential background or definitions needed to follow today's update, and frame
   this week's concrete objective.
3. **Method** (`method-overview`, `method-equations`, optional `method-*`):
   - **First**, show the **big-picture diagram** (standalone `.png` + `.prompt.md`
     via `paper-arch-figure`, or `.svg` + `.pdf` fallback) so the advisor sees
     the whole project / report pipeline and where this week's work sits.
   - **Next**, define any non-obvious pipeline module named in the diagram (e.g.,
     a custom graph or feature construction) on its own focused slide, and
     present the **core equations** split cleanly by role (e.g., generative ODE
     vs. training objective). **Annotate every single symbol** that appears in a
     slide's equations on that exact slide; split into multiple Method slides
     rather than dropping symbol definitions to save space.
   - **Appendix derivations**: place the **complete mathematical specification
     and step-by-step derivation with intuitive explanations** (why each term,
     weight, or assumption is needed) in the Appendix, split across readable
     backup frames.
4. **Data Source** (`data-source`, optional `data-*`) — **must precede all
   experimental results**. Name the dataset(s), origin/citation or local data
   record, sample/cell/gene counts, perturbation/time structure, and train/test
   split so every subsequent plot has clear ground truth and scope.
5. **Results** (`result-1`, `result-2`, ...; optionally preceded by `eval-metrics` when multiple slides share metrics) — one empirical finding per slide, laying out each slide **on demand** around that single message: a single focused plot, a single compact table, or a two-column side-by-side layout **only** when direct visual comparison requires placing elements side by side. Before reporting metric values, concisely define each metric (granularity, $\uparrow/\downarrow$, null baseline reference) and explain intuitively what property it evaluates. Pair scalar summaries with at least one intuitive visualization on raw or minimally processed data (e.g., raw/`log1p` distributions, pred-vs-obs scatters, spatial maps, trajectories, or UMAP / t-SNE / latent-space projections). Every figure slide must explicitly state the meaning of its **x-axis and y-axis** (including categorical tick labels, abbreviations, and units) on that slide (concise prose, table key, or `\slidenote{...}`). Distinguish completed empirical results from planned checks.
6. **Next Steps** (`next-steps`) — brief, concrete next actions (2–4 numbered items) specifying baseline tier (`null` / `simple` / `competing`) and directional predictions without inventing arbitrary numeric pass/fail gates, plus any decision or feedback needed from the advisor.
7. **References** (`references`, if citations are used) and **Appendix**
   (`\appendix`, optional backup derivations, full ablation grids, extra checks).
   Whenever the report introduces any newly added external model (backbone,
   external baseline, or adapted method), include a dedicated Appendix slide
   pairing an **architecture diagram** (searched first in local Zotero,
   `refs/<repo>/`, and the original paper / official repo, caching originals in
   `refs/tmp/`, or generated via `paper-arch-figure` as `.png` + `.prompt.md`,
   or `.svg` + `.pdf` fallback, when none exists) with a compact 5-row table
   summarizing its (1) problem addressed,
   (2) network architecture, (3) training data, (4) training objective/loss, and
   (5) adaptation/role in this project.

## 2. One message per slide (anti-crowding rule)

Every content frame carries **one claim**:

- Write an **argument-carrying title** (e.g., `Day-0 target RNA already drops for SOX2 and POU2F1`),
  not a generic header (`Results`, `Method`, `Update`).
- End claim frames with a one-sentence `goldvertblock` that states the exact
  takeaway without repeating the title word-for-word.
- **Split instead of cramming, keep same message together**: if a slide needs
  more than ~4 concise bullets, two competing plots, a multi-row table plus a
  full derivation, full x/y-axis explanations that crowd the chart, or shrinking
  body text below `\small`, paginate onto the next slide with sequential slugs
  (`result-1a` and `result-1b`), keeping the same single message cleanly grouped
  without mixing unrelated claims.
- **Avoid walls of text**: prefer compact tables or short 1-line bullets over
  prose blocks. If a frame must convey dense concepts without empirical plots
  (e.g., recaps, roadmaps, derivations, or model cards), add a visual anchor
  (retrieved source figure, `paper-arch-figure` visual, or simple `matplotlib`
  / box-and-arrow diagram) so the slide's core takeaway is clear at a glance.

## 3. Restrained visual style

Advisor slides should read like a sharp scientific brief, not a marketing pitch:

- **Typography**: keep body text at the document's base size (`10pt`; `\small`
  allowed for compact tables). **Never enlarge body text** with `\Large`,
  `\LARGE`, `\huge`, or `\Huge` for KPI callouts or headings inside frames.
- **Emphasis**: use **bold** (`\textbf{}`) and *italic* (`\emph{}`) only.
  **Do not use flashy font colors** (`\textcolor{...}`, `\color{...}`) in slide
  prose, bullet labels, or colored uppercase eyebrow banners. Reserve color for
  the CUHK theme frame, subtle `goldvertblock`/`bluevertblock` left rules, and
  meaningful data encodings inside plots.
- **Footnotes for secondary information**: move minor notes, sample-matching
  caveats, abbreviations, seed counts, and file/source provenance into frame
  footnotes using `\slidenote{...}` (which expands to `\footnote[frame]{...}`).
  Using `[frame]` guarantees footnotes render cleanly at the bottom of the slide
  even when invoked inside `columns`.
- **No timing markers**: unlike `flash-talk-slides`, weekly advisor meetings are
  conversational. Omit clock slots (`0:00--0:20`) and `% Declared total:`. Keep
  only semantic `% Frame: <slug>` markers so `deck_audit.py` can verify order.

## 4. Continuity with the previous report

Always inspect the latest prior weekly report before outlining new slides:

- **Closed / pivoted directions**: if a direction from last week stopped or
  changed, state why in one clean recap slide before introducing the new focus.
- **Ongoing directions**: carry forward the 1–2 sentences of problem setup or
  key baseline numbers the advisor needs so the new results make immediate sense.
- **Advisor follow-ups**: explicitly connect new checks to questions or caveats
  raised in the previous report.

## 5. Claims discipline and missing experiments

Keep three categories visibly distinct:

1. **Completed empirical evidence** — backed by saved figures/tables from real runs.
2. **Proposed / planned design** — clearly marked as **Planned** or **Proposed**,
   never styled as fitted output.
3. **Missing experiments / gaps** — if any required link (prior report, data
   source, empirical figure/table) is absent, stop under the tiered gate and tell
   the user exactly which experiment or artifact is needed before generating
   final slides.

## 6. Weekly cadence, Sunday naming, and build hygiene

- **ISO week boundary (Monday–Sunday):** Keep at most one weekly report per ISO
  week. Name it `weekly_report_<YYYY-MM-DD>.tex` with matching
  `\date{<YYYY-MM-DD>}` equal to that week's ending Sunday.
- **In-place mid-week updates:** Fold all new runs, corrections, and revisions
  within the same ISO week into the existing `.tex` in place rather than
  creating a second report file.
- **Post-compile cleanup (preserve `.synctex.gz`):** Compile with
  `pdflatex -synctex=1` and delete LaTeX auxiliary files (`.aux`, `.bbl`,
  `.bcf`, `.blg`, `.log`, `.nav`, `.out`, `.run.xml`, `.snm`, `.toc`, `.vrb`,
  `.fls`, `.fdb_latexmk`, `.lof`, `.lot`) immediately after every successful
  `pdflatex` + `biber` build, keeping `.synctex.gz` for bidirectional TeX↔PDF
  SyncTeX navigation.
