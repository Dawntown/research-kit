# exp-NN: <specific test>

<!-- Keep these sections and write concisely and concretely. Write the plan before the run; changing the prediction, controls or decision rule afterwards needs a new exp. -->

## Prediction (falsifiable)

$$<the formula for the core prediction, e.g. m(\text{ours}) - m(\text{base}) > \delta>$$

<Define the symbols and state the result that would falsify the prediction.>

## Claim level

<descriptive | in-distribution | held-out | independent-replication | wet-lab>

## Data

- raw: `raw/<name>/<source>`
- used: `datasets/<name>/processed/<version>`
- held out: <what is held out: cells / donors / perturbations / regions / time>

## Controls

- baseline: <a strong but simple baseline>
- control: <one control that could make the result fail>

## Decision and stopping

- supports the hypothesis: <...>
- stop rule: <...>

## Compute

<local / cluster; expected resources>

## Run

- entry: `bash run.sh` (local) or `sbatch run.sh` (cluster)
- parameters: `config/default.yaml`; select `bash run.sh --config config/<slug>.yaml`, override with `key=value`, grid search with `sweep:` in the selected config
- records: each run writes `logs/<NN>-<hash>/{config.yaml, overrides.yaml, metrics.json}`

## Environment

<Dependencies added or removed in `environment.yml`; the env name is this idea's slug.>

## Checks

- [ ] batch / donor is not perfectly confounded with condition
- [ ] a known-positive, a shuffled-label and a small synthetic check are in place
