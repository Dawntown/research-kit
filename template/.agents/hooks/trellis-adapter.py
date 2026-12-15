#!/usr/bin/env python3
"""Antigravity lifecycle hook adapter for Trellis.

Bridges Antigravity's camelCase `SessionStart` / `PreInvocation` stdin/stdout
JSON contract to the repository's existing Trellis hook scripts
(`session-start.py` and `inject-workflow-state.py`).

Design notes:
- Keeps all Trellis logic in the existing `.claude/hooks/` (with fallback to
  `.codex/hooks/` or `.cursor/hooks/`) so `trellis update` improvements carry
  over automatically.
- Deduplicates `PreInvocation` to fire once per user turn (using
  `initialNumSteps` + `lastUserInput`) instead of repeating on every tool-call
  invocation within the same turn.
- Binds `TRELLIS_CONTEXT_ID=antigravity_<conversationId>` consistently across
  `SessionStart` and `PreInvocation`, and informs the agent of that key in
  `SessionStart` so shell calls to `task.py start|current|finish` can bind to
  the same conversation without altering Antigravity's `PreToolUse` permissions.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

for _stream_name in ("stdin", "stdout", "stderr"):
    _stream = getattr(sys, _stream_name, None)
    if _stream is not None and hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            pass

DIR_TRELLIS = ".trellis"
DIR_TURN_STATE = "antigravity-turns"
TURN_STATE_TTL_SECONDS = 7 * 24 * 3600

# Strip foreign host env vars before invoking Trellis hook scripts so they do
# not mis-detect another IDE or append to another tool's env file.
FOREIGN_HOST_ENV_VARS = (
    "CLAUDE_ENV_FILE",
    "CLAUDE_PROJECT_DIR",
    "CLAUDE_CODE_SESSION_ID",
    "CURSOR_PROJECT_DIR",
    "CURSOR_CONVERSATION_ID",
    "CURSOR_CONVERSATIONID",
    "CURSOR_TRANSCRIPT_PATH",
    "CODEX_THREAD_ID",
    "GEMINI_PROJECT_DIR",
    "GEMINI_SESSION_ID",
    "GEMINI_TRANSCRIPT_PATH",
    "QODER_PROJECT_DIR",
    "QODER_SESSION_ID",
    "CODEBUDDY_PROJECT_DIR",
    "FACTORY_PROJECT_DIR",
    "KIRO_PROJECT_DIR",
    "COPILOT_PROJECT_DIR",
    "TRAE_PROJECT_DIR",
    "ZCODE_PROJECT_DIR",
    "DSH_SESSION_ID",
    "SNOW_SESSION_ID",
)

HOOK_SEARCH_DIRS = (
    ".claude/hooks",
    ".codex/hooks",
    ".cursor/hooks",
)


def _emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False), flush=True)


def _inject_system_message(text: str) -> dict[str, Any]:
    return {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": text,
                }
            }
        ]
    }


def _read_stdin_json() -> dict[str, Any]:
    try:
        raw = sys.stdin.read()
    except OSError:
        return {}
    if not raw or not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _find_trellis_root(start: Path) -> Path | None:
    try:
        current = start.resolve()
    except OSError:
        return None
    while True:
        if (current / DIR_TRELLIS).is_dir():
            return current
        if current == current.parent:
            return None
        current = current.parent


def _resolve_repo_root(hook_input: dict[str, Any]) -> Path | None:
    candidates: list[Path] = []
    cwd_val = hook_input.get("cwd")
    if isinstance(cwd_val, str) and cwd_val.strip():
        candidates.append(Path(cwd_val.strip()))

    ws_paths = hook_input.get("workspacePaths")
    if isinstance(ws_paths, list):
        for entry in ws_paths:
            if isinstance(entry, str) and entry.strip():
                candidates.append(Path(entry.strip()))

    candidates.append(Path(__file__).resolve().parent)
    try:
        candidates.append(Path.cwd())
    except OSError:
        pass

    for candidate in candidates:
        root = _find_trellis_root(candidate)
        if root is not None:
            return root
    return None


def _is_trellis_initialized(repo_root: Path) -> bool:
    """Return True only when Trellis runtime scripts or hooks exist in repo_root."""
    if (repo_root / DIR_TRELLIS / "scripts").is_dir():
        return True
    if (repo_root / DIR_TRELLIS / "workflow.md").is_file():
        return True
    return any((repo_root / rel_dir).is_dir() for rel_dir in HOOK_SEARCH_DIRS)


def _resolve_context_key(repo_root: Path, hook_input: dict[str, Any]) -> str | None:
    scripts_dir = repo_root / DIR_TRELLIS / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    try:
        from common.active_task import resolve_context_key  # type: ignore[import-not-found]
    except Exception:
        return None
    return resolve_context_key(
        hook_input,
        platform="antigravity",
        allow_environment_context=False,
    )


def _find_trellis_hook_script(repo_root: Path, filename: str) -> Path | None:
    for rel_dir in HOOK_SEARCH_DIRS:
        candidate = repo_root / rel_dir / filename
        if candidate.is_file():
            return candidate
    return None


def _build_child_env(context_key: str | None) -> dict[str, str]:
    env = dict(os.environ)
    for var in FOREIGN_HOST_ENV_VARS:
        env.pop(var, None)
    if context_key:
        env["TRELLIS_CONTEXT_ID"] = context_key
    else:
        env.pop("TRELLIS_CONTEXT_ID", None)
    env["PYTHONUTF8"] = "1"
    return env


def _run_trellis_script(
    script_path: Path,
    repo_root: Path,
    child_input: dict[str, Any],
    context_key: str | None,
    timeout_s: int,
) -> tuple[str | None, str | None]:
    """Run a Trellis hook script and extract its injected context text.

    Returns (context_text, error_message).
    """
    try:
        proc = subprocess.run(
            [sys.executable, "-X", "utf8", str(script_path)],
            input=json.dumps(child_input, ensure_ascii=False),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(repo_root),
            env=_build_child_env(context_key),
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, f"{script_path.name} timed out after {timeout_s}s"
    except OSError as exc:
        return None, f"failed to launch {script_path.name}: {exc}"

    if proc.returncode != 0:
        stderr = (proc.stderr or "").strip()
        detail = f": {stderr[:200]}" if stderr else ""
        return None, f"{script_path.name} exited with code {proc.returncode}{detail}"

    raw_out = (proc.stdout or "").strip()
    if not raw_out:
        return None, None

    try:
        parsed = json.loads(raw_out)
    except (json.JSONDecodeError, ValueError):
        return raw_out, None

    if not isinstance(parsed, dict):
        return None, None

    hook_out = parsed.get("hookSpecificOutput")
    if isinstance(hook_out, dict):
        ctx = hook_out.get("additionalContext")
        if isinstance(ctx, str) and ctx.strip():
            return ctx, None

    alt = parsed.get("additional_context")
    if isinstance(alt, str) and alt.strip():
        return alt, None

    return None, None


def _turn_state_path(repo_root: Path, context_key: str) -> Path:
    safe_name = hashlib.sha256(context_key.encode("utf-8")).hexdigest()[:24]
    return repo_root / DIR_TRELLIS / ".runtime" / DIR_TURN_STATE / f"{safe_name}.json"


def _cleanup_stale_turn_files(state_dir: Path, now: float) -> None:
    if not state_dir.is_dir():
        return
    cutoff = now - TURN_STATE_TTL_SECONDS
    for path in state_dir.glob("*.json"):
        try:
            if path.stat().st_mtime < cutoff:
                path.unlink()
        except OSError:
            pass


def _compute_turn_token(hook_input: dict[str, Any]) -> tuple[str | None, bool]:
    """Compute a per-user-turn token and whether this invocation should run.

    `PreInvocation` fires before every model call in a turn (including after
    tool calls). `initialNumSteps` stays constant across all invocations within
    one user turn and increases on the next turn.
    """
    last_input = hook_input.get("lastUserInput")
    prompt_str = last_input if isinstance(last_input, str) else ""
    prompt_hash = hashlib.sha256(prompt_str.encode("utf-8")).hexdigest()[:16]

    initial_steps = hook_input.get("initialNumSteps")
    if isinstance(initial_steps, int) and not isinstance(initial_steps, bool):
        return f"steps:{initial_steps}:{prompt_hash}", True

    inv_num = hook_input.get("invocationNum")
    if isinstance(inv_num, int) and not isinstance(inv_num, bool):
        if inv_num > 1:
            return None, False
        return f"inv:{inv_num}:{prompt_hash}", True

    return f"prompt:{prompt_hash}", True


def _already_injected_turn(state_path: Path, turn_token: str) -> bool:
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError):
        return False
    return isinstance(data, dict) and data.get("turn_token") == turn_token


def _record_injected_turn(state_path: Path, turn_token: str, context_key: str) -> None:
    now = time.time()
    try:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        _cleanup_stale_turn_files(state_path.parent, now)
        tmp_path = state_path.with_suffix(".json.tmp")
        tmp_path.write_text(
            json.dumps(
                {
                    "context_key": context_key,
                    "turn_token": turn_token,
                    "updated_at": now,
                },
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        tmp_path.replace(state_path)
    except OSError:
        pass


def handle_session_start(hook_input: dict[str, Any], repo_root: Path) -> None:
    script_path = _find_trellis_hook_script(repo_root, "session-start.py")
    if script_path is None:
        _emit(
            _inject_system_message(
                "[Trellis hook warning] session-start.py not found under "
                ".claude/hooks, .codex/hooks, or .cursor/hooks."
            )
        )
        return

    context_key = _resolve_context_key(repo_root, hook_input)
    child_input = {
        "cwd": str(repo_root),
        "conversationId": hook_input.get("conversationId", ""),
        "transcriptPath": hook_input.get("transcriptPath", ""),
        "source": "startup",
    }
    context_text, err = _run_trellis_script(
        script_path, repo_root, child_input, context_key, timeout_s=25
    )
    if err:
        _emit(_inject_system_message(f"[Trellis SessionStart warning] {err}"))
        return
    if not context_text:
        _emit({})
        return

    if context_key:
        bridge_note = (
            "\n\n<antigravity-session-bridge>\n"
            f"Session context key: `TRELLIS_CONTEXT_ID={context_key}`.\n"
            "When running `.trellis/scripts/task.py start`, `current`, or `finish` "
            "via shell commands, prefix the command with "
            f"`TRELLIS_CONTEXT_ID={context_key}` so active-task state stays bound "
            "to this conversation.\n"
            "</antigravity-session-bridge>"
        )
        context_text = context_text + bridge_note

    _emit(_inject_system_message(context_text))


def handle_pre_invocation(hook_input: dict[str, Any], repo_root: Path) -> None:
    turn_token, should_run = _compute_turn_token(hook_input)
    if not should_run:
        _emit({})
        return

    context_key = _resolve_context_key(repo_root, hook_input)
    dedup_key = context_key or f"conv:{hook_input.get('conversationId') or 'default'}"
    state_path: Path | None = None
    if turn_token:
        state_path = _turn_state_path(repo_root, dedup_key)
        if _already_injected_turn(state_path, turn_token):
            _emit({})
            return

    script_path = _find_trellis_hook_script(repo_root, "inject-workflow-state.py")
    if script_path is None:
        if state_path is not None and turn_token:
            _record_injected_turn(state_path, turn_token, dedup_key)
        _emit(
            _inject_system_message(
                "[Trellis hook warning] inject-workflow-state.py not found under "
                ".claude/hooks, .codex/hooks, or .cursor/hooks."
            )
        )
        return

    last_input = hook_input.get("lastUserInput")
    child_input = {
        "cwd": str(repo_root),
        "conversationId": hook_input.get("conversationId", ""),
        "transcriptPath": hook_input.get("transcriptPath", ""),
        "prompt": last_input if isinstance(last_input, str) else "",
    }
    breadcrumb, err = _run_trellis_script(
        script_path, repo_root, child_input, context_key, timeout_s=12
    )
    if state_path is not None and turn_token:
        _record_injected_turn(state_path, turn_token, dedup_key)

    if err:
        _emit(_inject_system_message(f"[Trellis PreInvocation warning] {err}"))
        return
    if not breadcrumb:
        _emit({})
        return

    _emit(_inject_system_message(breadcrumb))


def main() -> int:
    if (
        os.environ.get("TRELLIS_HOOKS") == "0"
        or os.environ.get("TRELLIS_DISABLE_HOOKS") == "1"
    ):
        _emit({})
        return 0

    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    hook_input = _read_stdin_json()
    repo_root = _resolve_repo_root(hook_input)
    if repo_root is None or not _is_trellis_initialized(repo_root):
        _emit({})
        return 0

    if mode == "session-start":
        handle_session_start(hook_input, repo_root)
    elif mode == "pre-invocation":
        handle_pre_invocation(hook_input, repo_root)
    else:
        _emit({})
    return 0


if __name__ == "__main__":
    sys.exit(main())
