# Notation, provenance, and prose restraint

Read this before writing equations or slide copy.

## 1. Mathematical notation

Keep notation consistent across the whole deck and across consecutive weekly
reports (carry over symbols from last week unless explicitly revising them):

| Object | Notation | Example |
|---|---|---|
| Matrix / n-D tensor | uppercase Latin in `\mathbf{}` | `\mathbf{A}`, `\mathbf{W}`, `\mathbf{X}` |
| Matrix entry | plain uppercase with indices | `A_{i,j}` |
| Vector extracted from a matrix | uppercase Latin in `\bm{}` with index | `\bm{A}_{\cdot,j}` |
| Vector | lowercase Latin in `\bm{}` | `\bm{x}`, `\bm{z}`, `\bm{h}_t` |
| Scalar | plain lowercase | `n`, `d`, `\lambda` |
| Parameters | Greek (use `\paramp{}` for learned, `\paramy{}` for estimated) | `\paramp{\theta}`, `\paramp{\bm{\theta}}`, `\paramy{\hat{\bm{y}}}` |
| Sets | `\mathcal{}` | `\mathcal{C}`, `\mathcal{N}_i`, `\mathcal{G}` |
| Random variable | uppercase regardless of dimension | `X`, `\bm{Z}_i`, `\mathbb{E}[X]` |

Rules:

- **Parameter colouring in equations**: wrap learned/free parameters in `\paramp{}` (purple) and estimated target quantities in `\paramy{}` (gold) so readers can distinguish what is fitted from what is predicted; keep surrounding body prose monochrome (`\textbf{}` / `\emph{}` only) and avoid decorative colors outside equations. Use `\underbrace{...}_{\text{role}}` or concise symbol definitions below the equation.
- **Fewest sufficient equations**: show only the equations that define the
  mechanism or estimator under discussion. Name standard machinery (e.g.,
  "Dirichlet-multinomial likelihood", "variational ELBO") rather than expanding
  textbook formulas. Put derivations longer than ~3 lines in the Appendix.
- **Zero undefined symbols on any slide**: every symbol that appears in a
  display equation on a frame must be explicitly annotated on that same frame
  (via a compact two-column symbol glossary or concise bullets). If defining
  every symbol would crowd the slide, split the equations across two Method
  slides rather than leaving any symbol unannotated.
- **Complete intuitive derivations in Appendix**: main slides show the concise
  core formulation; the Appendix carries the complete equations and step-by-step
  derivations paired with brief intuitive explanations of *why* each term,
  weighting factor, or modeling constraint is structured that way.

## 2. Provenance comments (own experiments and external papers)

Keep audit trails directly above frames as LaTeX `%` comments so every claim is
traceable without cluttering the slide:

- **Own experiments / analyses**:
  ```latex
  % Evidence: ideas/<slug>/exp-02/figs/panel.csv, result.md (run 2026-12-03).
  ```
- **External papers** (when citing prior methods or biological facts):
  ```latex
  % Source: <bibkey or DOI>; PDF p. <page>; <section/figure>.
  % Original: "<brief exact supporting excerpt>"
  ```
  Always cite visibly with `\supcf{bibkey}` and verify the key exists in the
  referenced `.bib` file.

## 3. Restrained prose

Write for a busy research advisor: direct, concrete, and unadorned.

- Prefer concrete subjects, metrics, and baselines over filler adjectives
  ("outperforms", "substantially", "novel", "robust").
- Keep bullets to one short line (~8–15 words) wherever possible.
- Use `\textbf{}` sparingly to anchor a key term or lead-in label, and `\emph{}`
  for narrow contrast. Avoid stacked bold+italic, all-caps banners, exclamation
  marks, and promotional framing.
- Move secondary methodological caveats, seed counts, normalization details, and
  artifact paths to `\slidenote{...}` rather than appending small-print
  paragraphs to the slide body.
- When polishing prose (optionally with `humanizer` / `humanizer-zh`), edit only
  plain prose—never modify equations, LaTeX macros, `\supcf{}`, or provenance
  comments.
