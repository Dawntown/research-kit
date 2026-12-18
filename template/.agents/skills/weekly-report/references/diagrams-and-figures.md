# Diagrams, figures, and side-by-side tables

Read this before creating workflow diagrams or placing experimental evidence.

## 1. Standalone figures for big-picture workflows & local schematics

Whole-project conceptual overviews, model architecture diagrams, and
current-report method overviews **must be standalone figures** included via
`\figph` or `\includegraphics`, rather than cramped inline Beamer TikZ.

Why: inline Beamer TikZ becomes brittle and hard to reuse across consecutive
weekly reports or papers. Standalone artifacts keep a clean, publication-ready
visual vocabulary.

### How to produce standalone overview & architecture figures

1. **Model architecture & overall conceptual overview (`paper-arch-figure`)**:
   - Write `<figdir>/<stem>.prompt.md` first, keep labels short and
     plain-English (full equations stay in Beamer LaTeX), and generate
     `<figdir>/<stem>.png` via the host agent's built-in image-generation skill.
   - If the active host agent has no built-in image generator (e.g., Claude
     Code, Cursor, ZCode, Copilot), keep `<figdir>/<stem>.prompt.md` and
     generate `<figdir>/<stem>.svg` + `<figdir>/<stem>.pdf` via a reproducible
     Python `matplotlib` script outside `figs/`.
2. **Small local or equation-dense schematics (Python + `matplotlib`)**:
   Write a small reproducible script outside gitignored `ideas/*/report/figs/`
   (e.g., `report/make_figs.py` or `scripts/plot_workflow.py`) using
   `matplotlib.patches.FancyBboxPatch` and `FancyArrowPatch` on a clean axes
   canvas, and export both vector formats into `<figdir>`:
   ```python
   fig.savefig(figdir / "loss_flow.svg", bbox_inches="tight")
   fig.savefig(figdir / "loss_flow.pdf", bbox_inches="tight")
   ```
   (When `dot`, `rsvg-convert`, or `inkscape` is available, Graphviz/SVG -> PDF
   also works.)

Keep workflow diagrams visually restrained to match the deck: clean white
background, subtle neutral/CUHK-purple borders, crisp black text, simple arrows,
and no rainbow gradients or cluttered shadows.

### When inline TikZ is allowed

Inline TikZ is allowed **only** for:

- Small, local, single-concept sketches (e.g., a 2-node relation or small tensor
  indexing schematic) that do not represent the whole-project or report workflow.
- A **temporary conceptual placeholder** when the standalone big-picture diagram
  is missing (non-blocking tier-2 gap). Mark it explicitly with a comment
  `% Temporary conceptual TikZ placeholder` and visible label
  `[Conceptual sketch — standalone SVG/PDF pending]`, and report it at handoff.

## 2. On-demand layout for Result slides (and side-by-side when comparing)

Choose the cleanest layout that serves a single slide message: a single focused
figure (such as an intuitive raw/`log1p` distribution, pred-vs-obs scatter,
spatial map, or UMAP / t-SNE / latent-space projection), a single compact table,
or a two-column side-by-side layout **only** when direct visual comparison
requires placing panels or a panel and table side by side (example below):

```latex
\begin{columns}[c,onlytextwidth]
  \column{0.56\textwidth}
    \centering
    \figph[width=\linewidth,height=5.0cm,keepaspectratio]{exp_panel.pdf}{Panel description}
  \column{0.40\textwidth}
    \small
    \textbf{Key metrics}\par\smallskip
    {\scriptsize Metric A ($\uparrow$): intuitive definition (null = ...).}\par\smallskip
    \renewcommand{\arraystretch}{1.15}
    \begin{tabular}{@{}lrr@{}}\toprule
      Condition & Metric A & Metric B \\\midrule
      Null / Baseline & \BaseA & \BaseB \\
      Method & \OursA & \OursB \\\bottomrule
    \end{tabular}
    \medskip
    \begin{itemize}
      \item Concise finding supported by both plot and table.
    \end{itemize}
\end{columns}
```

Guidelines:

- **One message per slide, no forced pairing**: do not force a side-by-side
  figure + table when a single clear visual or a single compact table communicates
  the finding more cleanly. Use two columns when comparing two views or pairing a
  plot with its exact numeric readout directly helps interpretation.
- **Define metrics before numbers**: before reporting values in a table, state
  each metric's operational definition (direction $\uparrow/\downarrow$,
  granularity, null anchor) and intuitive meaning in a shared `eval-metrics`
  slide or in 1–2 compact lines directly above the table.
- **Intuitive data visualization**: include visualizations on raw or minimally
  processed data (raw/`log1p` views, pred-vs-obs scatters, spatial/trajectory
  plots, or UMAP / t-SNE / latent projections) alongside scalar benchmarks.
- **Compact tables**: typically 3–6 rows, 2–4 columns; move larger tables to the Appendix.
- **No hand-typed numbers from memory**: generate numbers from saved `.csv` or
  `.json` result files into a small `values.tex` macro file (or generated `.tex`
  table fragment) via a Python script, and cite the source table in a `% Evidence:`
  comment above the frame.
- **Explicit x/y-axis definitions**: every slide containing a plot must clearly explain what the x-axis and y-axis measure (including abbreviated tick labels and units) in concise text, a key, or `\slidenote{...}`. Paginate onto a second slide (`result-Xa` / `result-Xb`) when needed to prevent crowding while keeping the same core message together.
- **Legibility**: render the compiled PDF with `pdftoppm` and inspect every
  figure slide. If axis labels or tick numbers are unreadable at column width,
  regenerate the figure with presentation-sized fonts or give the figure its own
  slide and place the paired summary table on the adjacent slide.
- **Placeholder discipline**: if a figure is missing and the user explicitly
  authorized a draft, keep `\figph{filename}{description of required panel}` and
  list it under Missing Experiments / Evidence at handoff.

## 3. External model architecture figures, math typography, and visual anchors

1. **Skill routing (`paper-arch-figure`)**:
   - Use `paper-arch-figure` for external model lookup/cropping and for model architecture or overall conceptual diagrams (host agent's built-in image-generation skill -> `.png` + `.prompt.md`, or `.prompt.md` + Python `matplotlib` `.svg` + `.pdf` fallback when unavailable).
   - Use lightweight Python `matplotlib` (`.svg` + `.pdf`) or small local inline TikZ for local visual anchors (recaps, roadmaps, compact equation/loss flows).
   - Quantitative plots from CSV/JSON tables still use `refs/myplotoolkits`.
   - Leave `drawio`, `drawio-academic-skills`, and `diagram-design` strictly for **explicit user invocation** only.
2. **External model architecture lookup priority**:
   - Search local Zotero attachments and cloned repositories (`refs/<repo>/`) first.
   - Next check the original paper (arXiv/publisher HTML or PDF) or official GitHub/HuggingFace repository for an architecture figure. Save any downloaded raw figure or paper original unchanged under gitignored `refs/tmp/`, and place a clean cropped panel under the deck's `figs/` directory with a `\slidenote` citing the paper/figure and `refs/tmp/` path.
   - If the paper/repo contains no architecture diagram (or the available panel does not match the adapted architecture cleanly), generate a clean schematic via `paper-arch-figure` (`.png` + `.prompt.md`, or `.svg` + `.pdf` fallback) in `figs/`.
   - Pair the diagram side-by-side with a compact 5-row spec table (`Problem`, `Architecture`, `Data`, `Loss`, `In repo`) instead of prose bullets.
3. **Math & label typography in diagrams**:
   - Never leave literal ASCII `A_b`, `C^d`, `um`, or `->` in figure boxes. In agent-generated `.png` architecture/conceptual figures, use short plain-English labels and keep full multi-symbol equations in adjacent Beamer LaTeX; in `matplotlib` local/fallback schematics, render math via `$...$` mathtext matching `notation-and-prose.md` (`\mathbf{}` matrices, `\boldsymbol{}` vectors, `\mathrm{}` roman subscripts/operators, `\,\mu\mathrm{m}`, `\times`, `\rightarrow`).
4. **Visual anchors for unavoidable text-heavy frames**:
   - Avoid multi-sentence walls of text. Whenever a conceptual frame (recap timeline, next-steps roadmap, or derivation/loss rationale) needs several points without an empirical plot, pair it with a simple `matplotlib` box-and-arrow schematic or local TikZ anchor so the core takeaway is immediately scannable.
