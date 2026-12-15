# exp-NN result

<!-- Keep these sections and write concisely and concretely. Record failed runs and negative results too.
     The numbers the decision rests on must appear here: logs/ and $ARTIFACTS are not in git. -->
<!-- For several runs, summarise with collect.ipynb and copy the deciding row in here. -->

## Run

- command: `<the command actually run, including overrides>`
- parameters: `logs/<NN>-<hash>/config.yaml` (the resolved config for that run)
- data: `datasets/<name>/processed/<version>`
- environment: `envs/<env-name>` (`python -V` output)
- seeds / splits: <seeds or splits evaluated if stochastic>
- commit: <git commit of the code that ran>

## Result

Claim level: <descriptive | in-distribution | held-out | independent-replication | wet-lab>
Baseline tier: <null-baseline | simple-baseline | competing-models>

### Metric definitions
- <Metric (symbol, ↑/↓)>: <operational definition & null anchor> — <intuitive meaning of what it evaluates>

### Quantitative and visual findings
<Report the deciding numbers against the null/simple/competing baselines (across seeds or splits), and summarize what the raw / minimally processed data visualization (`figs/<stem>.pdf`) shows.>

## Decision

<continue | revise | stop>: <reason>
