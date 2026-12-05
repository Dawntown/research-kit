"""exp-01: true labels must beat shuffled labels on synthetic blobs.

Copied from templates/run.py. Edit this file to change the experiment and
config/<slug>.yaml to change parameters; run.sh and runner.py stay generic.
Rerun with `bash run.sh` (config/default.yaml), select a variant with
`bash run.sh --config config/<slug>.yaml`, override with `bash run.sh seed=99`,
or grid search with a `sweep:` block in the selected config.
"""
import json

import numpy as np

import runner


def make(rng, cfg):
    """Two Gaussian blobs sharing one offset. -> X [n, d], y [n]."""
    n = cfg["n_cells"]
    y = rng.integers(0, 2, n)
    X = rng.normal(0, cfg["noise_std"], (n, cfg["n_features"]))
    return X + y[:, None] * cfg["signal_offset"], y


def centroids(X, y):
    """Per-class means. -> [2, d]."""
    return np.stack([X[y == c].mean(0) for c in (0, 1)])


def accuracy(X, y, mu):
    """Nearest-centroid accuracy for centroids mu [2, d]."""
    return (((X[:, None] - mu[None]) ** 2).sum(-1).argmin(1) == y).mean()


def run_one(cfg, out):
    """One run: print the metrics and write metrics.json into out."""
    rng = np.random.default_rng(cfg["seed"])
    Xtr, ytr = make(rng, cfg)
    Xte, yte = make(rng, cfg)

    m = {
        "true": accuracy(Xte, yte, centroids(Xtr, ytr)),
        "shuffled": accuracy(Xte, yte, centroids(Xtr, rng.permutation(ytr))),
        "baseline": np.bincount(yte).max() / len(yte),
    }
    m["delta"] = m["true"] - m["shuffled"]
    print(" ".join(f"{k}={v:.3f}" for k, v in m.items()))
    (out / "metrics.json").write_text(json.dumps(m, indent=2))


if __name__ == "__main__":
    runner.main(run_one)
