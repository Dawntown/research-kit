# exp-NN: <specific test>

<!-- Keep these sections and write concisely and concretely. Write the plan before the run; changing the hypothesis, metrics, controls or decision logic afterwards needs a new exp. -->

## Stage and claim level

- baseline tier: <null-baseline | simple-baseline | competing-models>
- claim level: <descriptive | in-distribution | held-out | independent-replication | wet-lab>

## Prediction (falsifiable, no arbitrary threshold)

<State the directional prediction, e.g. m(ours) > m(null) across seeds/splits in early validation, or m(ours) > m(competing) on declared advantage metric(s) in later comparisons. Define symbols and what outcome would falsify the mechanism.>

## Metrics and intuitive meaning

- <Metric name (symbol, ↑/↓)>: <what it computes & aggregation unit/null value> — <intuitive explanation of what property it evaluates; mark if primary/advantage metric>

## Data and evaluation protocol

- raw: `raw/<name>/<source>`
- used: `datasets/<name>/processed/<version>`
- held out: <what is held out: cells / donors / perturbations / regions / time; note val split within train if tuning>
- seeds / splits: <multiple seeds or multiple splits used to assess stability/significance>

## Baselines, controls, and visualization

- baseline(s): <Tier 1: principled null (permutation / majority / zero-effect) | Tier 2: simple model | Tier 3: published competing models>
- control: <one negative/ablation control that could make the result fail>
- data visualization: <intuitive view on raw or minimally processed data, e.g. counts/log1p distribution, pred-vs-obs scatter, spatial/trajectory plot, or UMAP / t-SNE / model latent projection>

## Decision and stopping

- continue / revise: <in early validation, continue or revise as long as it beats the null baseline; in later tiers, focus comparisons on advantage metrics or diagnose gaps>
- structural stop rule: <stop only on structural failure: fails synthetic/known-positive check, does not beat null after implementation check, or persists under negative control — do not invent arbitrary numeric thresholds>

## Compute

<local / cluster; expected resources>

## Run

- entry: `bash run.sh` (local) or `sbatch run.sh` (cluster)
- parameters: `config/default.yaml`; select `bash run.sh --config config/<slug>.yaml`, override with `key=value`, grid search with `sweep:` in the selected config
- records: each run writes `logs/<NN>-<hash>/{config.yaml, overrides.yaml, meta.json, metrics.json}`

## Environment

<Uses project root `environment.yml` by default; note any additions there, or explain why an incompatible `ideas/<slug>/environment.yml` override is required.>

## Checks

- [ ] batch / donor is not perfectly confounded with condition
- [ ] a known-positive, a shuffled-label and a small synthetic check are in place
