# Data, Environment and Libraries

## Rule 4. Data

- `raw/<name>/<source>` is read-only. `<source>` is the download source (GEO, Figshare, Zenodo). Keep archives as downloaded; extract only what is needed.
- `datasets/<name>/processed/<version>` is immutable. Changed preprocessing makes a new version, built by `scripts/<version>.*` with the same name.
- Name a dataset `<firstauthor>_<year>`, lowercase ASCII (`replogle_2022`). One publication is one dataset. On a name clash, append a keyword (`zhang_2019_lung`).
- Put data only in `raw/` or `processed/`; both are gitignored.
- `datasets/<name>/README.md` records source and accession, release or access date, license, genome build and gene ID type, SHA-256 of raw files, and one row per processed version (raw source, script, date).
- Keep scripts runnable and idempotent: rerunning when the output exists does nothing.
- A download is not ready until the files open, shapes are plausible (for AnnData: `n_obs`, `n_vars`, gene order) and the checksum is recorded.
- For AnnData, state whether `X` is counts or transformed, keep raw counts in `layers["counts"]`, keep coordinates in `obsm["spatial"]`, and re-run HVG selection after `sc.concat`.
- Before modeling, check that batch or donor is not perfectly confounded with condition.
- Run dataset preparation scripts (`datasets/<name>/scripts/<version>.*`) in the project's main environment defined by the root `environment.yml`.
- Upstream `surveys/`, `proposals/`, `tutorials/`, and `probes/` follow the same `raw/` / `processed/` data-location rules and root `environment.yml` requirement.

## Rule 7. Environment

The repository root `environment.yml` (named `<project-slug>`) is the single main project environment shared by dataset preparation and all experiments. Create `ideas/<slug>/environment.yml` only when an idea requires packages incompatible with the main project environment.

### Commands & Precedence

- Prefer `conda`; fall back to `micromamba` when `conda` is unavailable:
  - Conda: `conda env create -f environment.yml`, then `conda activate <env>` or `conda run --no-capture-output -n <env> python script.py`.
  - Micromamba: `micromamba create -f environment.yml`.
- Target environment name: read `name:` from `ideas/<slug>/environment.yml` if that file exists, otherwise from root `environment.yml`.
- `run.sh` resolves Python in strict order:
  1. nonempty explicit `PY` override;
  2. activated `CONDA_PREFIX` whose final directory name equals `<env>`;
  3. `conda` environment `<env>` (via `conda info --base` or `conda run`);
  4. `micromamba` environment `<env>` (via `$MAMBA_ROOT_PREFIX`, `micromamba info --base`, or `micromamba run`).
  Stop with an actionable error if none resolves or the selected executable is unavailable; never fall back to base or system Python.
- Keep machine paths (`PY`, `CONDA_PREFIX`, `MAMBA_ROOT_PREFIX`, `$ARTIFACTS`) out of tracked files. Record all dependencies in `environment.yml` before installation, and record `envs/<env-name>` and `python -V` in `result.md`.

## Rule 15. Libraries

For standard single-cell, spatial and virtual-cell operations, call the community library that owns the operation. Do not hand-roll it.

- Keep acquired external repositories and files unchanged. Never run `pip install -e refs/<repo>` (editable installs write `.egg-info`/build metadata inside `refs/` and dirty the immutable checkout); import via `sys.path` in a thin adapter or install released packages in `environment.yml`. Call an external repository through a thin adapter in `exp-NN/lib/` (or a single-file wrapper inside `tutorials/` or `probes/`) that uses the upstream API or CLI and handles arguments, data formats and outputs without copying, reimplementing or replacing the upstream algorithm.
- AnnData for data: layers, `obsm`/`varm`, `obs`/`var`, and IO via `read_h5ad` / `write_h5ad`. `anndata.concat` for joins.
- scanpy for the standard pipeline: `pp.*` (filter, normalize, `log1p`, `highly_variable_genes`, `pca`, `neighbors`), `tl.*` (leiden, rank_genes_groups, score_genes), `pl.*` for standard plot types.
- scipy for statistics, sparse matrices and linear algebra; pandas for tables; numpy for arrays; scikit-learn for models; matplotlib as the base of any custom panel.
- With Seurat-processed data, `sc.pp.normalize_total` gives CPM, not LogNormalize. Scaling one dataset does not justify scaling another.
- A method that is itself the subject of the experiment, such as scVelo for RNA velocity or CellRank for fate, is called from its own package (scVelo, CellRank), never reimplemented. Reimplementation applies to a formula read in a paper that no package provides.
- The same holds for infrastructure a package already ships, even when the package is not the experiment's subject: a kNN graph, a softmax kernel, a pseudotime blend, a Markov chain's powers, a sparse row-normalisation. Hand-rolling the machinery of a published method means silently diverging from it — the numbers stop being comparable to the field's.
- Before reimplementing anything out of a paper, search for the package that implements it and use an adapter first if one exists. If the adapter is insufficient, report the concrete upstream interface limitation and wait for the user's explicit direction; do not patch the original repository, monkey-patch its implementation, vendor a modified copy or silently substitute your own implementation. Any deliberate reimplementation requires an explicit user decision recorded in `plan.md` with its reason.
- Any package used by more than one experiment goes in the project root `environment.yml` (or `ideas/<slug>/environment.yml` only if isolated due to version incompatibility); a one-line scratch import in a notebook does not.
- Keep a specialised call's non-obvious signature, the parameter that decides its behaviour, and its expected shape or dtype at the call site or in an existing experiment record. Wiki access follows rule 13 ([growth.md](growth.md)).
