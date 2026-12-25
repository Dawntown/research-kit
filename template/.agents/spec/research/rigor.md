# Rigor: Claim Level, Plan, Verification, Fail-Loud

Core principles for keeping experiments reproducible and claims calibrated.

## Rule 1. Claim level

Label every result with one level: `descriptive`, `in-distribution`, `held-out`, `independent-replication`, or `wet-lab`. A result never claims more than its level.

- Distinguish what a source reports, your own calculations and your inferences. For a derivation, name the source premise and the reasoning step; if the source does not state a requested reason, say so before giving an inference or naming outside evidence.
- Separate reported values from calculated values, and verify units, denominators, relative percentages and percentage-point changes. Accuracy alone does not establish a chance baseline, class count, performance ceiling or causal effect.
- Before reporting metric values, concisely define each metric (computed quantity, aggregation unit, direction $\uparrow/\downarrow$, and null/chance reference) and explain intuitively what property of the data or predictions it evaluates. Pair scalar metrics with intuitive visualizations on raw or minimally processed data (such as raw/`log1p` distributions, observed-vs-predicted views, spatial/trajectory plots, or UMAP / t-SNE / model latent-space projections) to give readers a direct visual impression of data and model behavior.
- Missing information stays unknown; labeling a guess does not supply evidence. Never invent facts, sources, identifiers, results or completed actions, and correct earlier unsupported claims explicitly.

## Rule 2. Plan before run & progressive baselines

`plan.md` fixes the directional prediction, metric definitions (with intuitive meaning), baseline tier, control, held-out target and continuation/stop logic before the first run. Changing the hypothesis, evaluation protocol, or target metrics after seeing results makes that run exploratory: start a new `exp-NN` and say why.

Do not invent arbitrary subjective numeric gate thresholds (such as `m(ours) - m(base) > \delta` or ad-hoc `pass/fail` cutoffs). Instead, evaluate against a progressive baseline ladder:

1. **Null baseline (early validation)**: Compare against a principled null baseline (e.g., permuted/shuffled labels or features, majority/mean baseline, zero-effect / control-mean predictor). Stability or significance over null/baselines may be assessed across multiple random seeds or multiple data splits. As long as the method beats the null/random baseline, do not stop (`continue` or `revise`); stop early only on structural failure (fails known-positive/synthetic check, does not beat null after implementation check, or signal persists under a negative control).
2. **Simple baseline (refinement)**: Add transparent simple models (e.g., linear/ridge, kNN, nearest centroid, mean shift) to diagnose where the mechanism adds value or needs revision.
3. **Published competing models (positioning)**: Compare against published competing methods. Comparisons at this stage may focus specifically on our method's advantage/target metrics declared in `plan.md` (if a new advantage metric emerges post-hoc, label that run `exploratory` and confirm it in a follow-up experiment or independent dataset).

## Rule 3. Verified

An idea is verified when all four hold:

1. The results support the hypothesis, judged by the directional prediction written in `plan.md` before the run (evaluated across multiple seeds or splits where applicable).
2. It beats appropriate null, simple, and published competing baselines on a held-out target (with competing-model comparisons allowed to focus on the method's declared advantage metrics).
3. It survives at least one control that could have made it fail.
4. It holds on one independent dataset.

Only a verified idea gets `paper/`.

## Rule 6. Fail loudly

Missing files, dependencies or metadata raise an error. No silent fallback, no substituting another dataset, no imputing a missing metric as zero. Exit code 0 does not make a run valid: check shapes and value ranges, and run a known-positive, a shuffled-label and a small synthetic sanity case.
