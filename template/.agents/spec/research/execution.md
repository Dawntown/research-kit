# Execution: Run Records, Launch, Cluster

> Scope: Rules 5 and 8 govern formal hypothesis-validation runs in `ideas/<slug>/exp-NN/`. Lightweight diagnostic `probes/` follow the single-file contract in [rigor.md](rigor.md#rule-2-plan-before-run--progressive-baselines) (saving a backing table beside any tracked figure).

## Rule 5. Run record

`exp-NN/result.md` states the command that ran, the `processed/<version>` it used, `envs/<env-name>` (from the root `environment.yml` or an idea-specific override `environment.yml`), the seed(s) or split(s) if stochastic, and the decision (continue, revise or stop) with the reason. Keep failed runs and negative results. Add the commit hash of the code that ran.

## Rule 8. Execution and cluster

Every experiment is launched by `exp-NN/run.sh`, which must work both locally and under Slurm. The user edits parameters and code by hand and reruns, so the files must be readable and self-contained.

### Launch

- `run.sh` starts with `set -euo pipefail`, and the `#SBATCH` lines live at the top, commented. `bash run.sh` runs it locally because bash treats `#SBATCH` as a comment; `sbatch run.sh` submits it. One file, no duplicate launch scripts.
- Resolve paths from the script, never from the caller's cwd: `HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"`, then `cd "$HERE"`.
- `run.sh` stays generic: it only resolves `$HERE`, `$ENV_NAME`, and `$PY`, then runs `run.py "$@"`. Never edit it to change an experiment.
- No hardcoded interpreter. Resolve target environment name from `ideas/<slug>/environment.yml` if present and otherwise from the root `environment.yml`, then resolve `PY` in order: nonempty explicit `PY` override, activated matching `CONDA_PREFIX`, `conda` environment lookup, otherwise `micromamba` environment lookup. Resolution failure stops the launcher; no base/system fallback. See [data.md rule 7](data.md#rule-7-environment). On the cluster, set that machine's own `PY` or activate its environment.
- Run from the experiment directory: `cd ideas/<slug>/exp-NN && sbatch run.sh`. Slurm resolves a relative `--output=logs/...` against the directory you submit from, not against the script, and the script's `cd "$HERE"` happens after Slurm opens the file. `$TEXLIVE_BIN`/`$ARTIFACTS` overrides can be set on the `sbatch --export=ALL,PY=...` line.

### Code layout

- Library code lives in `exp-NN/lib/`; `exp-NN/` itself holds only entry points (`run.py`, `run.sh`, `runner.py`, `collect.ipynb`) and the records, with named parameter sets under `config/`. Because `lib/` sits beside `run.py` in `exp-NN/`, Python resolves `from lib import ...` natively via `exp-NN/` on `sys.path[0]` without injecting `lib/` into `sys.path`.
- `runner.py` is copied from `templates/runner.py` and is generic. Science goes in `run.py` as `run_one(cfg, out)`. Do not add experiment logic to `runner.py`.
- `sort_keys=False` in `runner.py`'s `snapshot` is load-bearing: PyYAML's default would alphabetize the snapshot and lose your parameter order.

### Config and overrides

- No hardcoded parameters in code. Defaults and every tunable value live in `exp-NN/config/<slug>.yaml`, where `<slug>` names a parameter set (e.g. `default` or `baseline`).
- `bash run.sh` loads `config/default.yaml`; select another set with `bash run.sh --config config/<slug>.yaml` (or `sbatch run.sh --config config/<slug>.yaml`). A missing selected file is an error; do not substitute another parameter set.
- Overrides use Hydra-style `key=value`, including dotted keys: `bash run.sh --config config/baseline.yaml seed=99 data.n_hvg=500`. They are parsed as YAML and beat both the selected source config and any `sweep:` list for that key.
- A grid search is `sweep:` in the selected `config/<slug>.yaml`, one list per key. Every combination runs in order, so no framework is needed. When hyperparameter tuning is needed, split a validation subset from the training set rather than tuning directly on the held-out target.
- Do not add Hydra or ruamel.yaml. Hydra duplicates overrides, sweeps and resolved-config snapshots that `runner.py` already provides, and ruamel only matters when code rewrites a config file, which this workflow never does.

### Outputs

- Each run writes `exp-NN/logs/<NN>-<hash>/`, holding `config.yaml` (the resolved config), `overrides.yaml`, `meta.json`, and `metrics.json`; the log root is the experiment directory, independent of the source config's directory. An existing directory is never overwritten: reruns get an `-r2` suffix, and `logs/` is gitignored except its `.gitkeep`.
- Large outputs go to `$ARTIFACTS/<slug>/<exp-NN>/<NN>-<hash>/`, mirroring the run's own directory name, so a log dir locates its checkpoints with no registry. `$ARTIFACTS` is per machine, like `$MAMBA_ROOT_PREFIX`; never hardcode it. Nothing there is tracked. Keep a checkpoint only for a verified idea or an expensive rerun.
- `collect.ipynb` reads `logs/*/{config.yaml, metrics.json}` into one table and writes `summary.{parquet,csv,pickle,h5ad}` (gitignored) in `exp-NN/`. It never writes back into a run directory.
- Keep diagnostic or test fixtures out of `logs/*/metrics.json` so collection reads genuine runs only.
- A figure keeps its own data in `exp-NN/figs/`: `figs/<name>.csv` (or `.parquet`) beside `figs/<name>.pdf`. Same stem for both, and the stem says what the panel shows (`data_projection`, `null_comparison`, `recovery_precision_recall`). The figure is regenerated from its own table, so a panel can be re-plotted without rerunning the experiment.
- `exp-NN/figs/` is tracked, unlike `logs/` and `ideas/<slug>/report/figs/`. It holds tables small enough to read in a diff, not raw outputs; anything large belongs in `$ARTIFACTS`.
- `result.md` records the launch command, the overrides, the seeds/splits and the git commit, so any manual rerun is traceable. The numbers that justify the decision must appear there: `logs/` and `$ARTIFACTS` are untracked, so a number that lives only there is not evidence.

### Cluster

- Run a small subset locally first. Upload code and `plan.md`, not data: rebuild `processed/` on the cluster with its scripts. Bring back only `result.md` and small outputs. Assume no scheduler until a cluster is chosen.
- rsync the whole repo to the cluster. `refs/` travels with it because it is inside the repo but untracked, so a remote agent can read the same papers and code without any extra step.
- With `copier update` in mind: keep machine paths, logs, `refs/` and `$ARTIFACTS` values out of this spec, because it stays portable across machines and repositories.
