# Platform setup and multi-agent discovery

`weekly-report` is a self-contained Agent Skills package (`SKILL.md`, `assets/`,
`references/`, `scripts/`). Edit only the canonical package; compatibility
symlinks inherit all changes automatically.

## Current repository layout

Canonical directory: `.agents/skills/weekly-report/`

| Host / Agent | Project discovery path | Invocation |
|---|---|---|
| Antigravity (CLI / App / IDE) | `.agents/skills/weekly-report/` | `/weekly-report` or automatic |
| Codex | `.agents/skills/weekly-report/` | `$weekly-report` or automatic |
| Cursor | `.agents/skills/weekly-report/` | `/weekly-report` or automatic |
| Claude Code | `.claude/skills/weekly-report` -> `../../.agents/skills/weekly-report` | `/weekly-report` |
| ZCode | `.zcode/skills/weekly-report` -> `../../.agents/skills/weekly-report` | `$weekly-report` |
| GitHub Copilot | `.github/skills/weekly-report` -> `../../.agents/skills/weekly-report` | Automatic / skill selection |

## Reuse in another project

Copy the full `.agents/skills/weekly-report/` folder into the target repository's
`.agents/skills/weekly-report/` (or into `~/.agents/skills/weekly-report/` for
user-wide access across repositories), and create relative symlinks in
`.claude/skills/`, `.zcode/skills/`, or `.github/skills/` if those agents are
used there.

## Resolving `SKILL_DIR`

`SKILL_DIR` in `SKILL.md` is documentation shorthand for the absolute directory
holding the loaded `SKILL.md`:

```bash
SKILL_DIR="$(pwd)/.agents/skills/weekly-report"
python3 "$SKILL_DIR/scripts/scaffold.py" --help
python3 "$SKILL_DIR/scripts/deck_audit.py" --help
```

Always keep the shell's working directory at the target project root so relative
project paths resolve correctly.
