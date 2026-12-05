"""Generic experiment runner: config, overrides, sweeps, per-run snapshots.

Copied from templates/runner.py. Keep the science in run.py's run_one(cfg, out).
Launched by run.sh, locally or under sbatch.
"""
import argparse
import copy
import hashlib
import itertools
import json
import pathlib
import time

import yaml


def parse_args():
    """--config path plus KEY=VALUE overrides. -> (path, overrides)."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/default.yaml")
    ap.add_argument("overrides", nargs="*")
    a = ap.parse_args()
    return pathlib.Path(a.config), a.overrides


def set_key(cfg, dotted, value):
    """Set cfg["a"]["b"] from "a.b". Creates missing levels."""
    parts = dotted.split(".")
    node = cfg
    for p in parts[:-1]:
        node = node.setdefault(p, {})
    node[parts[-1]] = value


def apply(cfg, overrides):
    """Apply "a.b=3" strings to cfg. Values are parsed as YAML."""
    for item in overrides:
        key, _, raw = item.partition("=")
        set_key(cfg, key, yaml.safe_load(raw))
    return cfg


def expand(cfg):
    """Turn cfg["sweep"] {key: [values]} into one config per combination."""
    sweep = cfg.pop("sweep", None) or {}
    if not sweep:
        return [cfg]
    keys = list(sweep)
    out = []
    for combo in itertools.product(*(sweep[k] for k in keys)):
        c = copy.deepcopy(cfg)
        for k, v in zip(keys, combo):
            set_key(c, k, v)
        out.append(c)
    return out


def run_dir(logs, cfg, index):
    """logs/<NN>-<hash>/, named after the resolved config. Never overwrites."""
    blob = json.dumps(cfg, sort_keys=True).encode()
    base = f"{index:02d}-{hashlib.sha256(blob).hexdigest()[:8]}"
    d = logs / base
    k = 2
    while d.exists():
        d = logs / f"{base}-r{k}"
        k += 1
    return d


def snapshot(d, cfg, overrides):
    """Write the resolved config and the overrides that produced it."""
    d.mkdir(parents=True, exist_ok=True)
    # sort_keys=False is load-bearing: it keeps your parameter order in the
    # snapshot. PyYAML's default (True) would alphabetize config.yaml.
    (d / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    (d / "overrides.yaml").write_text(yaml.safe_dump(overrides, sort_keys=False))


def main(run_one):
    """Load config, expand the sweep, snapshot each run, then run it."""
    config_path, overrides = parse_args()
    base = yaml.safe_load(config_path.read_text()) or {}
    configs = expand(apply(base, overrides))
    logs = pathlib.Path(__file__).resolve().parent / "logs"
    for i, cfg in enumerate(configs):
        out = run_dir(logs, cfg, i)
        snapshot(out, cfg, overrides)
        t0 = time.time()
        run_one(cfg, out)
        print(f"[done] {out}  {time.time() - t0:.1f}s  of {len(configs)} run(s)")
