"""Generic experiment runner: config, overrides, sweeps, per-run snapshots.

Copied from templates/runner.py. Keep the science in run.py's run_one(cfg, out).
Launched by run.sh, locally or under sbatch.
"""
import argparse
import copy
import datetime
import hashlib
import itertools
import json
import pathlib
import re
import subprocess
import sys
import time

import yaml

_SCI_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)[eE][+-]?\d+$")


def parse_args():
    """--config path plus KEY=VALUE overrides. -> (path, overrides)."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/default.yaml")
    ap.add_argument("overrides", nargs="*")
    a = ap.parse_args()
    return pathlib.Path(a.config), a.overrides


def parse_value(raw):
    """Parse CLI override value as YAML, preserving unquoted scientific notation as float."""
    val = yaml.safe_load(raw)
    stripped = raw.strip()
    if isinstance(val, str) and not stripped.startswith(("'", '"')) and _SCI_RE.match(stripped):
        return float(stripped)
    return val


def parse_overrides(overrides):
    """Parse KEY=VALUE strings into ordered (key, value) pairs, failing on malformed args."""
    parsed = []
    for item in overrides:
        if "=" not in item:
            raise SystemExit(f"Invalid override {item!r}: expected KEY=VALUE (did you forget --config?)")
        key, _, raw = item.partition("=")
        if not key.strip():
            raise SystemExit(f"Invalid override {item!r}: empty key")
        parsed.append((key.strip(), parse_value(raw)))
    return parsed


def set_key(cfg, dotted, value):
    """Set cfg['a']['b'] from 'a.b'. Fails loudly if an intermediate parent is not a dict."""
    parts = dotted.split(".")
    node = cfg
    for p in parts[:-1]:
        if p not in node or node[p] is None:
            node[p] = {}
        elif not isinstance(node[p], dict):
            raise SystemExit(f"Cannot set dotted key {dotted!r}: {p!r} is {type(node[p]).__name__}, not a mapping")
        node = node[p]
    node[parts[-1]] = value


def apply_pairs(cfg, pairs):
    """Apply parsed (key, value) pairs to cfg."""
    for key, val in pairs:
        set_key(cfg, key, val)
    return cfg


def expand(cfg, param_pairs):
    """Expand cfg['sweep'] combinations, then apply explicit CLI overrides so CLI wins."""
    sweep = cfg.pop("sweep", None)
    if sweep is None:
        return [apply_pairs(cfg, param_pairs)]
    if not isinstance(sweep, dict):
        raise SystemExit(f"'sweep' must be a mapping, got {type(sweep).__name__}")
    overridden_keys = {k for k, _ in param_pairs}
    keys = [k for k in sweep if k not in overridden_keys]
    for k in keys:
        if not isinstance(sweep[k], list) or not sweep[k]:
            raise SystemExit(f"sweep[{k!r}] must be a non-empty list, got {type(sweep[k]).__name__}")
    if not keys:
        return [apply_pairs(cfg, param_pairs)]
    out = []
    for combo in itertools.product(*(sweep[k] for k in keys)):
        c = copy.deepcopy(cfg)
        for k, v in zip(keys, combo):
            set_key(c, k, v)
        out.append(apply_pairs(c, param_pairs))
    return out


def run_dir(logs, cfg, index):
    """logs/<NN>-<hash>/, named after the resolved config. Never overwrites."""
    blob = json.dumps(cfg, sort_keys=True, default=str).encode()
    base = f"{index:02d}-{hashlib.sha256(blob).hexdigest()[:8]}"
    d = logs / base
    k = 2
    while d.exists():
        d = logs / f"{base}-r{k}"
        k += 1
    return d


def _git_info(cwd):
    """Return (HEAD commit or None, dirty bool or None) without failing outside git."""
    try:
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=cwd, capture_output=True, text=True, timeout=5
        )
        commit = head.stdout.strip() if head.returncode == 0 else None
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=cwd, capture_output=True, text=True, timeout=5
        )
        dirty = bool(status.stdout.strip()) if status.returncode == 0 else None
        return commit, dirty
    except (OSError, subprocess.TimeoutExpired):
        return None, None


def snapshot(d, cfg, overrides, config_path):
    """Write resolved config, overrides, and provenance metadata."""
    d.mkdir(parents=True, exist_ok=True)
    # sort_keys=False is load-bearing: it keeps your parameter order in the
    # snapshot. PyYAML's default (True) would alphabetize config.yaml.
    (d / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    (d / "overrides.yaml").write_text(yaml.safe_dump(overrides, sort_keys=False))
    commit, dirty = _git_info(d.parent)
    meta = {
        "config_path": str(config_path),
        "git_commit": commit,
        "git_dirty": dirty,
        "python": sys.executable,
        "python_version": sys.version.split()[0],
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    (d / "meta.json").write_text(json.dumps(meta, indent=2))


def main(run_one):
    """Load config, expand the sweep, snapshot each run, then run it."""
    config_path, overrides = parse_args()
    if not config_path.is_file():
        raise SystemExit(f"Config file not found: {config_path}")
    base = yaml.safe_load(config_path.read_text()) or {}
    if not isinstance(base, dict):
        raise SystemExit(f"Config must be a YAML mapping: {config_path}")
    pairs = parse_overrides(overrides)
    sweep_pairs = [(k, v) for k, v in pairs if k == "sweep" or k.startswith("sweep.")]
    param_pairs = [(k, v) for k, v in pairs if not (k == "sweep" or k.startswith("sweep."))]
    configs = expand(apply_pairs(base, sweep_pairs), param_pairs)
    logs = pathlib.Path(__file__).resolve().parent / "logs"
    for i, cfg in enumerate(configs):
        out = run_dir(logs, cfg, i)
        snapshot(out, cfg, overrides, config_path)
        t0 = time.time()
        run_one(cfg, out)
        print(f"[done] {out}  {time.time() - t0:.1f}s  of {len(configs)} run(s)")
