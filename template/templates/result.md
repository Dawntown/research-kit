# exp-NN result

<!-- Keep these sections and write concisely and concretely. Record failed runs and negative results too.
     The numbers the decision rests on must appear here: logs/ and $ARTIFACTS are not in git. -->
<!-- For several runs, summarise with collect.ipynb and copy the deciding row in here. -->

## Run

- command: `<the command actually run, including overrides>`
- parameters: `logs/<NN>-<hash>/config.yaml` (the resolved config for that run)
- data: `datasets/<name>/processed/<version>`
- environment: `<slug>` @ `$MAMBA_ROOT_PREFIX/envs/<slug>` (`python -V` output)
- seed: <if the run is stochastic>
- commit: <git commit of the code that ran>

## Result

Claim level: <descriptive | in-distribution | held-out | independent-replication | wet-lab>

<What happened, against the prediction in plan.md.>

## Decision

<continue | revise | stop>: <reason>
