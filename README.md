# Research Kit (Single Source of Truth)

Copier template and universal agent/research standards repository for initializing new research projects and syncing shared rules without cross-repo drift.

## What lives here (universal layer)

- `.agents/spec/research/` — project-agnostic research workflow specs (rules 1–15).
- `.agents/spec/project/index.md` — starter for project-specific overrides (never overwritten on `copier update`).
- `.agents/skills/` — canonical skills (3 project-maintained: `weekly-report`, `flash-talk-slides`, `paper-arch-figure`; 14 vendored external skills tracked in `.agents/skills/upstream-skills.json`: explicit-trigger `drawio`, `drawio-academic-skills`, and `diagram-design`, plus `deep-research`, `nature-paper-card`, `researchwrite`, `humanizer`, `humanizer-zh`, `brainstorming-research-ideas`, `hypothesis-generation`, `scientific-brainstorming`, `nature-shared`, `nature-writing`, `zotero-cli`) with relative compatibility symlinks in `.claude/skills/`, `.zcode/skills/`, and `.github/skills/`.
- `.cursor/rules/zotero-cli.mdc` — Cursor rule for Zotero CLI.
- `environment.yml` — single main project environment (shared across preprocessing and experiments; never overwritten on `copier update`).
- `templates/` — upstream framing templates (`survey.md`, `proposal.md`) and experiment entrypoints (`run.sh`, `runner.py`, `run.py`, `plan.md`, `result.md`, `idea.md`, `collect.ipynb`, `config/default.yaml`) supporting optional `surveys/` → `proposals/` → `ideas/<slug>/exp-NN/` workflows with lightweight `probes/`.
- `scripts/bootstrap_refs.sh` — idempotent bootstrapper for [myplotoolkits](https://github.com/Dawntown/myplotoolkits) into gitignored `refs/myplotoolkits`, plus interactive external-skill update check (`--skip-skills` to bypass).
- `scripts/sync_skills.py` — checks vendored external skills against upstream subpath commits (`--check`, `--interactive`, `--update <name|all>`) and preserves local patches (e.g., explicit-trigger guards on `drawio`, `drawio-academic-skills`, and `diagram-design`); offline-safe.
- `AGENTS.md` (with `CLAUDE.md -> AGENTS.md` compatibility symlink for Claude Code) — clean project-agnostic agent entrypoint (no project-specific guardrails).

## Initialize a new research project

```bash
uvx copier copy https://github.com/Dawntown/research-kit.git /path/to/<new-project>
cd /path/to/<new-project>
git init && git add -A && git commit -m "Initialize project from research-kit"
conda env create -f environment.yml   # or: micromamba create -f environment.yml
bash scripts/bootstrap_refs.sh        # clone or symlink ../myplotoolkits + check skill updates
```

`bash scripts/bootstrap_refs.sh` links or clones `refs/myplotoolkits`, checks `.agents/skills/upstream-skills.json` against GitHub, reminds you when upstream updates exist, and lets you choose whether to keep the pinned copies or update (skipping gracefully when offline).

## Sync updates into an existing project (single-direction flow)

1. Edit universal rules, skills, or templates **here** in `research-kit`, commit, and tag (e.g. `git tag v1.0.0`).
2. In any downstream research repository (with a clean working tree), run:

```bash
uvx copier update --defaults
```

Copier performs a 3-way Git merge: universal files update cleanly, while `environment.yml`, `.agents/spec/project/`, `README.md`, `inbox.md`, and `references.bib` remain untouched.

> **Upgrading to `v1.0.0+` (from `<= v0.8.0`):** Trellis support has been removed and specs moved to `.agents/spec/`. After `uvx copier update --defaults`, move any custom files from `.trellis/spec/project/` into `.agents/spec/project/` and delete legacy `.trellis/` (`scripts/bootstrap_refs.sh` will also remind you if `.trellis/` remains).

## Adopting `research-kit` in an existing repository

Run `uvx copier copy --skip-answered https://github.com/Dawntown/research-kit.git .` once inside the existing repo, review the diff, and commit `.copier-answers.yml`. Future updates then use `uvx copier update`.
