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

When source filenames conflict with internal sample/stage identifiers, preserve the discrepancy and do not silently choose one label. Resolve it with a documented source mapping or exclude/substitute the source before outcome inspection, recording the prefit reason. Missing internal identifiers are a different case: state the available source basis explicitly rather than claiming independent identity confirmation. New preparation contracts should reject known identifier conflicts and preserve the corresponding failure audit.

### Preparation identity and run provenance

#### Scope / Trigger

Apply when a new preparation audit verifies an existing immutable `processed/<version>` directory. A Git commit alone must not make unchanged input/script bytes a different preparation version.

#### Signatures

Run `conda run --no-capture-output -n <idea-slug> python datasets/<name>/scripts/<version>.py`, or call the activated environment's Python directly. The matching processed version contains output data and an audit manifest.

#### Contracts

- Compare content identity: source SHA-256 values, preparation-script SHA-256, relevant environment/config identity and output manifest. Read only the columns authorized by the preparation's scope.
- Record `repository_head_at_run`, script working-tree status, creation time and actual command as first-run provenance. HEAD may not contain an uncommitted script; its content hash identifies what actually ran. These volatile run fields are not the rerun identity.
- Validate every gate before publishing a complete version. A valid rerun verifies existing bytes and preserves provenance, output bytes and modification times; a conflict fails without overwrite. Hash data outputs in the manifest without a recursive self-hash.

#### Validation & Error Matrix

| Condition | Behavior |
|---|---|
| Same input/script/config and output hashes; later repository HEAD | Verify existing version; change no files |
| Missing source, changed content identity or contradictory keys | Fail before publishing a final version |
| Existing output differs or has an unexpected file | Fail and preserve it; use a new version for a changed preparation |
| Failure during staging | Leave no partially published final directory |

#### Good / Base / Bad Cases

Good: a later commit leaves the same preparation verifiable. Base: the first successful invocation publishes a complete audited version. Bad: a no-op rerun replaces timestamps, or current HEAD is mistaken for the content identity of an untracked script.

#### Tests Required

Check a real valid preparation and a second invocation with identical hashes and modification times. Simulate a later HEAD, source/key failures, a conflicting existing output and a failed staging write. Verify source preservation and absence of partial final output.

#### Wrong vs Correct

Wrong: include current HEAD in immutable identity, causing a later documentation commit to invalidate unchanged data. Correct: separate content identity from first-run provenance:

```python
identity = {"source_files": source_hashes, "pipeline_sha256": script_hash}
provenance = {"repository_head_at_run": head}
```

## Rule 7. Environment

`ideas/<slug>/environment.yml` is the source of truth. The env name is the idea slug, so the pair is unambiguous.

### 1. Scope / Trigger

Use this contract when creating an idea environment or changing a launch script. Conda and micromamba are both supported; record every dependency in `environment.yml` before installation so the same YAML travels to the cluster.

### 2. Commands

- Conda: `conda env create -n <slug> -f ideas/<slug>/environment.yml`, then `conda activate <slug>` or `conda run --no-capture-output -n <slug> python script.py`.
- Micromamba: `micromamba create -n <slug> -f ideas/<slug>/environment.yml`; the env is under `$MAMBA_ROOT_PREFIX/envs/<slug>`.
- Resolve or run Python explicitly: `"$CONDA_PREFIX/bin/python" script.py`, `"$MAMBA_ROOT_PREFIX/envs/<slug>/bin/python" script.py`, `conda run --no-capture-output -n <slug> python -c 'import sys; print(sys.executable)'`, or `PY=<python-path> bash run.sh`.

### 3. Environment Contract

- New or changed `run.sh` resolves Python in strict order:
  1. nonempty explicit `PY` override;
  2. activated `CONDA_PREFIX` whose final directory name equals `<slug>`;
  3. `$MAMBA_ROOT_PREFIX/envs/<slug>/bin/python` when `MAMBA_ROOT_PREFIX` is set;
  4. the named conda environment (`conda run --no-capture-output -n <slug> python -c 'import sys; print(sys.executable)'`).
  Stop with an actionable error if none resolves or the selected executable is unavailable; never fall back to base or system Python.
- `PY`, `CONDA_PREFIX` and `MAMBA_ROOT_PREFIX` are machine-local. Store persistent local settings in a gitignored file, never in tracked code/specs. An unset `MAMBA_ROOT_PREFIX` is not an error when `PY` or conda is available.
- Never hardcode machine paths in tracked files. On the cluster, build from the same `environment.yml` using that machine's env root; only the YAML travels.
- Never use `micromamba run`. Activate the environment or call its Python directly by path.
- Do not install packages or create environments silently; dependencies belong in `environment.yml`. Record the resolved `python -V`, environment manager and relevant package versions in `result.md` for any run that matters.

### 4. Validation & Error Matrix

| Input | Required behavior |
|---|---|
| Nonempty explicit executable `PY` | Use it directly without querying conda or mamba root |
| No `PY`, activated idea `CONDA_PREFIX` | Use that prefix's `bin/python` |
| No `PY` / matching active env, valid `MAMBA_ROOT_PREFIX` | Use `$MAMBA_ROOT_PREFIX/envs/<slug>/bin/python` |
| None of the above | Resolve named conda environment `<slug>`; propagate resolution failure |
| Selected executable missing, or all options fail | Exit nonzero with an actionable error; do not substitute base or system Python |

### 5. Good / Base / Bad Cases

Good: activate `<slug>` with conda or set `PY` explicitly on a cluster, then run `bash run.sh`. Base: local `bash run.sh` resolves the idea's named conda environment when no override is set. Bad: asking for `MAMBA_ROOT_PREFIX` despite a valid conda env, or silently running in base/system Python.

### 6. Checks Required

Run `bash -n run.sh`; check all precedence branches (`PY`, activated `CONDA_PREFIX`, `MAMBA_ROOT_PREFIX`, named conda resolution), argument forwarding from another working directory, and missing-environment failure that prevents `run.py` execution. Before a real run, verify the selected interpreter imports the dependencies declared in `environment.yml` and record its versions.

### 7. Wrong vs Correct

Wrong: assume an unset `MAMBA_ROOT_PREFIX` blocks local work or fall back to base Python. Correct: `PY` override -> activated idea `CONDA_PREFIX` -> `MAMBA_ROOT_PREFIX` -> named conda env, validating the chosen executable before execution.

## Rule 15. Libraries

For standard single-cell, spatial and virtual-cell operations, call the community library that owns the operation. Do not hand-roll it.

- Keep acquired external repositories and files unchanged. Call an external repository through a thin adapter in `exp-NN/lib/` that uses the upstream API or CLI and handles arguments, data formats and outputs without copying, reimplementing or replacing the upstream algorithm.
- AnnData for data: layers, `obsm`/`varm`, `obs`/`var`, and IO via `read_h5ad` / `write_h5ad`. `anndata.concat` for joins.
- scanpy for the standard pipeline: `pp.*` (filter, normalize, `log1p`, `highly_variable_genes`, `pca`, `neighbors`), `tl.*` (leiden, rank_genes_groups, score_genes), `pl.*` for standard plot types.
- scipy for statistics, sparse matrices and linear algebra; pandas for tables; numpy for arrays; scikit-learn for models; matplotlib as the base of any custom panel.
- With Seurat-processed data, `sc.pp.normalize_total` gives CPM, not LogNormalize. Scaling one dataset does not justify scaling another.
- A method that is itself the subject of the experiment, such as scVelo for RNA velocity or CellRank for fate, is called from its own package (scVelo, CellRank), never reimplemented. Reimplementation applies to a formula read in a paper that no package provides.
- The same holds for infrastructure a package already ships, even when the package is not the experiment's subject: a kNN graph, a softmax kernel, a pseudotime blend, a Markov chain's powers, a sparse row-normalisation. Hand-rolling the machinery of a published method means silently diverging from it — the numbers stop being comparable to the field's.
- Before reimplementing anything out of a paper, search for the package that implements it and use an adapter first if one exists. If the adapter is insufficient, report the concrete upstream interface limitation and wait for the user's explicit direction; do not patch the original repository, monkey-patch its implementation, vendor a modified copy or silently substitute your own implementation. Any deliberate reimplementation requires an explicit user decision recorded in `plan.md` with its reason.
- Any package used by more than one experiment goes in `environment.yml` the first time; a one-line scratch import in a notebook does not.
- Keep a specialised call's non-obvious signature, the parameter that decides its behaviour, and its expected shape or dtype at the call site or in an existing experiment record. Wiki access follows rule 13 ([growth.md](growth.md)).
