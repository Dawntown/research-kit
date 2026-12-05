# Platform setup

This is one Agent Skills package: `SKILL.md`, `scripts/`, `references/`, and
`assets/`. Copy the **whole directory**, preserving sibling resources. Instructions
use capabilities rather than platform tool names, MCP servers, or tool allowlists.

## This repository

The maintained package is `.agents/skills/flash-talk-slides/`. Codex and Cursor
discover project skills there. `.claude/skills/flash-talk-slides` and
`.zcode/skills/flash-talk-slides` are relative symlinks to it for compatibility.
Edit the maintained package once; both aliases use the same resources.

| Host | Project discovery path | Explicit use |
|---|---|---|
| Codex | `.agents/skills/flash-talk-slides/` | `$flash-talk-slides` |
| Cursor | `.agents/skills/flash-talk-slides/` or `.cursor/skills/flash-talk-slides/` | `/flash-talk-slides` in Agent chat |
| ZCode Agent | `.zcode/skills/flash-talk-slides/` compatibility alias | `$flash-talk-slides`; refresh in Settings → Skills if needed |
| Claude Code | `.claude/skills/flash-talk-slides/` compatibility alias | `/flash-talk-slides` |
| Other agents | The host's documented skills directory | Select the skill, or explicitly read its `SKILL.md` |

Codex's repository/user search locations and symlink support are documented in
[official OpenAI documentation](https://learn.chatgpt.com/docs/build-skills).
Cursor's shared `.agents/skills` locations and slash invocation are documented in
[Cursor Agent Skills](https://cursor.com/docs/skills). ZCode documents `$` invocation,
refresh, and project/global import using a symlink or copy in
[ZCode Skills](https://zcode.z.ai/cn/docs/skill).

If a host displays the same skill through multiple compatibility paths, keep one
entry enabled or install one copy in that host's preferred directory.

## Install outside this repository

For Codex and Cursor, copy the package to the target project's
`.agents/skills/flash-talk-slides/`, or to `~/.agents/skills/flash-talk-slides/`
for local user-wide discovery. Cursor also supports `~/.cursor/skills/`.

For ZCode, use Settings → Skills → Import, choosing project/global scope and
symlink/copy. Its documented user directory is
`~/.zcode/skills/flash-talk-slides/`. This repository provides a `.zcode/skills`
workspace alias; use the import UI if your version does not discover that alias.

For other hosts, use their supported installation locations. Without automatic
discovery, prompt explicitly, replacing the path:

> Read `/absolute/path/flash-talk-slides/SKILL.md` and use it to make a six-minute
> Beamer talk from this paper. Resolve scripts and references relative to that file.

On systems without symlink support, copy the canonical package into the chosen
host's skills directory. Run Python scripts directly if Bash is absent. Discovery
does not install LaTeX/Poppler or sync executables to remote workers; the package
and required tools must exist in the agent's actual execution environment.

Shell snippets assume a POSIX shell. In PowerShell or another shell, use its path
and variable syntax, a writable temporary directory instead of `/tmp`, and the
available Python 3 launcher (`python`, `python3`, or `py -3`). The Python helpers
need only the standard library.

## Resolve resource paths

`SKILL_DIR` is documentation shorthand, not an assumed host variable. Set it to the
absolute directory containing the loaded `SKILL.md`. From a project-local install:

```bash
SKILL_DIR="$(pwd)/.agents/skills/flash-talk-slides"
python3 "$SKILL_DIR/scripts/scaffold.py" --help
```

For a global install, substitute that global path. Keep the project's working
directory for input/output paths; changing to the skill's installation directory
would create output in the wrong place.
