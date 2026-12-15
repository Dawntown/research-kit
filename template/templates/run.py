"""exp-01: true labels must beat principled null baselines on synthetic blobs.

Copied from templates/run.py. Edit this file to change the experiment and
config/<slug>.yaml to change parameters; run.sh and runner.py stay generic.
Rerun with `bash run.sh` (config/default.yaml), select a variant with
`bash run.sh --config config/<slug>.yaml`, override with `bash run.sh seed=99`,
or sweep across seeds/splits with a `sweep:` block in the selected config.
"""
import csv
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
    return float((((X[:, None] - mu[None]) ** 2).sum(-1).argmin(1) == y).mean())


def predict(X, mu):
    """Nearest-centroid class predictions for centroids mu [2, d]."""
    return ((X[:, None] - mu[None]) ** 2).sum(-1).argmin(1)


def run_one(cfg, out):
    """One run: compare against null baselines, save preview_points.csv and metrics.json."""
    rng = np.random.default_rng(cfg["seed"])
    Xtr, ytr = make(rng, cfg)
    Xte, yte = make(rng, cfg)

    mu = centroids(Xtr, ytr)
    yhat = predict(Xte, mu)
    n_perms = int(cfg.get("n_perms", 100))
    perms = [accuracy(Xte, yte, centroids(Xtr, rng.permutation(ytr))) for _ in range(n_perms)]

    m = {
        "ours": accuracy(Xte, yte, mu),
        "null_majority": float(np.bincount(yte).max() / len(yte)),
        "null_perm_mean": float(np.mean(perms)),
        "null_perm_q95": float(np.quantile(perms, 0.95)),
    }
    print(" ".join(f"{k}={v:.3f}" for k, v in m.items()))
    (out / "metrics.json").write_text(json.dumps(m, indent=2))

    # Deterministic data-space slice (first 2 features) for intuitive visual inspection.
    with (out / "preview_points.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["x0", "x1", "y_true", "y_pred"])
        for x0, x1, yt, yp in zip(Xte[:100, 0], Xte[:100, 1], yte[:100], yhat[:100]):
            w.writerow([f"{x0:.5f}", f"{x1:.5f}", int(yt), int(yp)])


if __name__ == "__main__":
    runner.main(run_one)
