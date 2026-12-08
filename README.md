# Research Kit (Single Source of Truth)

Copier template and universal agent/research standards repository for initializing new research projects and syncing shared rules without cross-repo drift.

## What lives here (universal layer)

- `.trellis/spec/research/` — project-agnostic research workflow specs (rules 1–15).
- `.trellis/spec/project/index.md` — starter for project-specific overrides (never overwritten on `copier update`).
- `.agents/skills/` — canonical universal skills (`weekly-report`, `flash-talk-slides`, `paper-arch-figure`, `zotero-cli`, `brainstorming-research-ideas`, `hypothesis-generation`, `scientific-brainstorming`) with relative compatibility symlinks in `.claude/skills/`, `.zcode/skills/`, and `.github/skills/` (optional global companions: `drawio`, `drawio-academic-skills`, and explicit-trigger `diagram-design`).
- `.agents/hooks.json` & `.agents/hooks/trellis-adapter.py` — Antigravity lifecycle hooks for Trellis.
- `.cursor/rules/zotero-cli.mdc` — Cursor rule for Zotero CLI.
- `templates/` — experiment entrypoints (`run.sh`, `runner.py`, `run.py`, `plan.md`, `result.md`, `idea.md`, `collect.ipynb`, `config/default.yaml`).
- `scripts/bootstrap_refs.sh` — idempotent bootstrapper for the standalone [myplotoolkits](https://github.com/Dawntown/myplotoolkits) plotting package into gitignored `refs/myplotoolkits`.
- `AGENTS.md` — clean project-agnostic agent entrypoint (no project-specific guardrails).

## Initialize a new research project

```bash
uvx copier copy https://github.com/Dawntown/research-kit.git /path/to/<new-project>
cd /path/to/<new-project>
git init && git add -A && git commit -m "Initialize project from research-kit"
bash scripts/bootstrap_refs.sh        # clone or symlink ../myplotoolkits into refs/myplotoolkits
# Optional: initialize Trellis runtime files once
# trellis init
```

## Sync updates into an existing project (single-direction flow)

1. Edit universal rules, skills, or templates **here** in `research-kit`, commit, and tag (e.g. `git tag v0.2.0`).
2. In any downstream research repository (with a clean working tree), run:

```bash
uvx copier update --defaults
```

Copier performs a 3-way Git merge: universal files update cleanly, while `.trellis/spec/project/`, `README.md`, `inbox.md`, and `references.bib` remain untouched.

## Adopting `research-kit` in an existing repository

Run `uvx copier copy --skip-answered https://github.com/Dawntown/research-kit.git .` once inside the existing repo, review the diff, and commit `.copier-answers.yml`. Future updates then use `uvx copier update`.
