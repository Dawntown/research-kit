# Research Workshop Guidelines

> Rules for idea validation work in this repository. Spec files, records, templates and all user-facing files (README, inbox, survey.md, proposal.md, idea.md, plan.md, result.md, dataset READMEs) are written in English, unless the user asks for another language.

## Layout

```text
raw/                        local directory or storage symlink, gitignored; raw/<name>/<source>/
refs/                       original external sources, gitignored; preserve after acquisition
├── tmp/                    downloaded paper originals (PDF or full-article HTML)
└── <repo>/                 cloned reference code
datasets/<name>/
├── README.md               tracked: source, checks, version table
├── scripts/                tracked: get.sh, <version>.{py,yml,ipynb}
└── processed/<version>/    data used by experiments, gitignored
surveys/<slug>/             optional: domain landscape, taxonomies, gap matrix
├── survey.md               unified notation, method/dataset taxonomy, candidate directions
├── cards/                  single-paper deep-reading cards (anchor papers)
├── probes/                 lightweight diagnostic/intuition scripts or notebooks
├── figs/                   taxonomy mindmaps, concept diagrams, probe figures (+ backing tables)
└── paper/                  only when synthesizing a standalone review/perspective manuscript
proposals/<slug>/           optional: candidate research proposals and framing
├── proposal.md             standalone proposal or summary alongside $researchwrite files
├── probes/                 lightweight feasibility/identifiability checks (pre-exp-01)
└── ...                     optional $researchwrite foundation, QA, and export files
ideas/<slug>/
├── idea.md
├── probes/                 optional: lightweight pre-exp-01 diagnostics
├── environment.yml         optional: only when dependencies conflict with root environment.yml
├── exp-NN/                 plan.md, run.sh, runner.py, run.py, collect.ipynb, result.md
│   ├── config/<slug>.yaml   named parameter sets; default.yaml is the default
│   ├── lib/                library code: modules imported directly via `from lib import ...`
│   ├── figs/               tracked: one table and its figure per panel
│   └── logs/               gitignored except .gitkeep
├── report/                 weekly reports and talks (compiled PDFs, theme copies, and figs/ gitignored)
└── paper/                  only after the idea is verified
tutorials/tut-<slug>/       walkthroughs and module reproductions for external tools, anchor models, or math building blocks
templates/                  survey.md, proposal.md, idea.md, plan.md, result.md, run.sh, runner.py, run.py, collect.ipynb, config/default.yaml
environment.yml             main project environment (named <project-slug>)
inbox.md
```

Create a file or folder only when its stage starts. What exists shows the stage of the work: hypothesis-ready projects can start directly in `ideas/<slug>/`, while broad explorations can flow `inbox.md -> surveys/<slug>/ -> proposals/<slug>/ -> ideas/<slug>/`.

## Pre-Development Checklist

- For formal experiments (`ideas/<slug>/exp-NN/`):
  - Read `idea.md` and the experiment's `plan.md` before changing anything.
  - Confirm `plan.md` was written before the run it describes.
  - Confirm each `datasets/<name>/processed/<version>` the plan names exists; if not, build it with its script.
- For upstream work (`surveys/`, `proposals/`, and `probes/`):
  - Inspect anchor paper full text (and unmodified `refs/<repo>/` when claiming code behavior) before formalizing taxonomy boundaries or proposal equations.
  - Keep `probes/` strictly diagnostic/exploratory; graduate to `ideas/<slug>/exp-NN/` before running validation sweeps or claiming method performance.

## Rules

**Core principles** — [rigor.md](rigor.md)
- Rule 1. Claim level
- Rule 2. Plan before run
- Rule 3. Verified
- Rule 6. Fail loudly

**Data and computation** — [data.md](data.md)
- Rule 4. Data
- Rule 7. Environment
- Rule 15. Libraries

**Execution** — [execution.md](execution.md)
- Rule 5. Run record
- Rule 8. Execution and cluster

**Documents and external material** — [writing.md](writing.md)
- Rule 9. Documents and figures
- Rule 10. References folder
- Rule 11. Code style
- Rule 12. Writing

**Growth and knowledge capture** — [growth.md](growth.md)
- Rule 13. Wiki
- Rule 14. Growth

## Quality Check

- [ ] `plan.md` predates the run, avoids arbitrary numeric threshold gates, uses the appropriate baseline tier (starting from a principled null baseline), and defines metrics plus intuitive meaning before reporting numbers.
- [ ] `result.md` has command, data version, `envs/<env-name>`, seeds/splits, and decision.
- [ ] Empirical results pair scalar metrics (evaluated across multiple seeds or splits where applicable) with intuitive visualizations on raw or minimally processed data (including UMAP / t-SNE / latent projections where informative).
- [ ] No data files outside `raw/` or `processed/`.
- [ ] Changed preprocessing has a new version, not an edit.
- [ ] No result is reported that was not actually run.
- [ ] Functions are short, with one-line descriptions.
- [ ] Every citation is `[@key]` and the key is in `references.bib`.
- [ ] Paper-specific claims have source-text support; reported values, calculations and inferences are distinguished, and missing information remains unknown.
- [ ] Paper originals were sought in local Zotero first; new paper downloads are in `refs/tmp/`, code clones are in `refs/<repo>/`, and source/version identity is checked.
- [ ] Downloaded originals and cloned repositories are unchanged; external repository integration uses project-owned adapters that call the original implementation.
- [ ] Wiki reads were explicitly requested, wiki writes followed an explicit `wiki-*` skill invocation, and Zotero imports were explicitly requested.
- [ ] Documents use concrete wording and include necessary evidence or reasoning without fixed length quotas.
- [ ] No machine path (`/Volumes/...`) in a tracked file.
- [ ] `run.sh` runs both as `bash run.sh` and as `sbatch run.sh`, parameters live in `exp-NN/config/<slug>.yaml`, and science is only in `run.py`.
- [ ] Functions are promoted into shared code only on explicit user request; otherwise reusable candidates are only reported.
- [ ] `result.md` contains the numbers the decision rests on, not just a pointer to `logs/`.
- [ ] Dependencies live in root `environment.yml` (or `ideas/<slug>/environment.yml` only on incompatibility), and a standard operation calls its library rather than a hand-rolled version.
- [ ] Figures use a `plotoolkits` style and a named palette.
- [ ] Surveys, proposals, tutorials, and ideas share the single root `references.bib` (no sub-folder `.bib` silos), and anchor papers driving equations or failure-mode claims were inspected in full text.
- [ ] Lightweight `probes/` carry `descriptive` or `exploratory` claim levels only and are never reported as verified benchmarks in `ideas/<slug>/paper/`.
