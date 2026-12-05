# Rigor: Claim Level, Plan, Verification, Fail-Loud

Core principles for keeping experiments reproducible and claims calibrated.

## Rule 1. Claim level

Label every result with one level: `descriptive`, `in-distribution`, `held-out`, `independent-replication`, or `wet-lab`. A result never claims more than its level.

- Distinguish what a source reports, your own calculations and your inferences. For a derivation, name the source premise and the reasoning step; if the source does not state a requested reason, say so before giving an inference or naming outside evidence.
- Separate reported values from calculated values, and verify units, denominators, relative percentages and percentage-point changes. Accuracy alone does not establish a chance baseline, class count, performance ceiling or causal effect.
- Missing information stays unknown; labeling a guess does not supply evidence. Never invent facts, sources, identifiers, results or completed actions, and correct earlier unsupported claims explicitly.

## Rule 2. Plan before run

`plan.md` fixes the prediction, baseline, control, held-out target and stop rule before the first run. Changing any of them after seeing results makes the work exploratory: start a new `exp-NN` and say why.

## Rule 3. Verified

An idea is verified when all four hold:

1. The results support the hypothesis, judged by the prediction written in `plan.md` before the run.
2. It beats a strong simple baseline on a held-out target.
3. It survives at least one control that could have made it fail.
4. It holds on one independent dataset.

Only a verified idea gets `paper/`.

## Rule 6. Fail loudly

Missing files, dependencies or metadata raise an error. No silent fallback, no substituting another dataset, no imputing a missing metric as zero. Exit code 0 does not make a run valid: check shapes and value ranges, and run a known-positive, a shuffled-label and a small synthetic sanity case.

### Numerical budgets and completed-stage recovery

- Put solver budgets and tolerances in the named YAML config and record effective options with each run. Select the best finite objective across all prescribed starts; if that optimum did not converge or ended abnormally, fail and retain stopping diagnostics—never silently filter to worse converged starts.
- If a constrained fit improves its enclosing full model beyond declared tolerance, preserve both fits and stop to diagnose the trajectory rather than relaxing the guard.
- Document any numerical-capacity or precision amendment before restart, and apply it uniformly across all affected fits, controls, synthetic checks, and resampling runs.
- Preserve failed run files and checked source hashes; start any retry in a new run directory. Reuse a completed earlier stage only after verifying its raw outputs, identities, configuration, and gates, and record its source run.
