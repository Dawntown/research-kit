#!/usr/bin/env python3
"""Check and update vendored external skills against upstream GitHub commits."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / ".agents" / "skills"
MANIFEST = SKILLS_DIR / "upstream-skills.json"
HOST_SKILL_DIRS = (".claude/skills", ".zcode/skills", ".github/skills")


class OfflineError(RuntimeError):
    """Raised when GitHub cannot be reached or rejects API requests."""


def _github_headers():
    """Build GitHub HTTP headers using optional local token."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "research-kit-sync-skills",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token and shutil.which("gh"):
        try:
            proc = subprocess.run(
                ["gh", "auth", "token"],
                capture_output=True,
                text=True,
                timeout=3,
            )
            if proc.returncode == 0:
                token = proc.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _http_get(url, headers=None, timeout=15):
    """Fetch raw bytes from URL or raise OfflineError."""
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            raise OfflineError(f"GitHub API rate limit or HTTP {exc.code}: {exc.reason}") from exc
        raise OfflineError(f"HTTP {exc.code}: {exc.reason}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise OfflineError(str(exc)) from exc


def _latest_subpath_commit(repo, branch, path, headers):
    """Return (sha, iso_date, first_line_message) for latest commit touching path."""
    norm_path = path.strip().strip("/")
    if norm_path == ".":
        norm_path = ""
    q_branch = urllib.parse.quote(branch, safe="")
    if norm_path:
        q_path = urllib.parse.quote(norm_path, safe="")
        url = f"https://api.github.com/repos/{repo}/commits?sha={q_branch}&path={q_path}&per_page=1"
    else:
        url = f"https://api.github.com/repos/{repo}/commits?sha={q_branch}&per_page=1"
    raw = _http_get(url, headers=headers, timeout=8)
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, list) or not data:
        raise OfflineError(f"no commits returned for {repo}:{path}")
    top = data[0]
    sha = top["sha"]
    iso_date = top["commit"]["committer"]["date"]
    msg = top["commit"]["message"].splitlines()[0].strip()
    return sha, iso_date, msg


def _strip_yaml_quotes(val):
    """Unquote a single-line YAML scalar if wrapped in single or double quotes."""
    val = val.strip()
    if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
        return val[1:-1].replace(r'\"', '"').replace(r"\\", "\\")
    if len(val) >= 2 and val[0] == "'" and val[-1] == "'":
        return val[1:-1].replace("''", "'")
    return val


def _apply_description_prefix(skill_dir, prefix):
    """Ensure SKILL.md YAML description starts with prefix using valid double-quoted YAML."""
    skill_md = skill_dir / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^(---\r?\n)(.*?)(\r?\n---\r?\n)", text, re.DOTALL)
    if not m:
        raise ValueError(f"missing YAML frontmatter in {skill_md}")
    fm_lines = m.group(2).splitlines()
    out_lines = []
    idx = 0
    patched = False
    while idx < len(fm_lines):
        line = fm_lines[idx]
        if line.startswith("description:"):
            rest = line[len("description:"):].strip()
            if rest in (">-", ">", ">+", "|-", "|", "|+", ""):
                block_lines = []
                idx += 1
                while idx < len(fm_lines) and (fm_lines[idx].startswith((" ", "\t")) or not fm_lines[idx].strip()):
                    block_lines.append(fm_lines[idx].strip())
                    idx += 1
                desc_body = " ".join(x for x in block_lines if x)
            else:
                desc_body = _strip_yaml_quotes(rest)
                idx += 1
            if not desc_body.startswith(prefix.strip()):
                desc_body = f"{prefix.rstrip()} {desc_body}".strip()
            escaped = desc_body.replace("\\", "\\\\").replace('"', '\\"')
            out_lines.append(f'description: "{escaped}"')
            patched = True
            continue
        out_lines.append(line)
        idx += 1
    if not patched:
        raise ValueError(f"missing description field in {skill_md}")
    new_text = m.group(1) + "\n".join(out_lines) + m.group(3) + text[m.end():]
    skill_md.write_text(new_text, encoding="utf-8")


def _ensure_symlinks(name):
    """Create relative compatibility symlinks across host skill folders (copy fallback if unsupported)."""
    for rel_host in HOST_SKILL_DIRS:
        host_dir = REPO_ROOT / rel_host
        if not host_dir.is_dir():
            continue
        link_path = host_dir / name
        target = f"../../.agents/skills/{name}"
        if link_path.is_symlink():
            if os.readlink(link_path) == target:
                continue
            link_path.unlink()
        elif link_path.exists():
            continue
        try:
            os.symlink(target, link_path)
        except OSError:
            src_dir = SKILLS_DIR / name
            if src_dir.is_dir():
                shutil.copytree(src_dir, link_path)


def _download_tarball(repo, sha, cache_dir, tarball_cache, headers):
    """Download and cache a GitHub repo tarball for (repo, sha)."""
    key = (repo, sha)
    if key in tarball_cache:
        return tarball_cache[key]
    url = f"https://codeload.github.com/{repo}/tar.gz/{sha}"
    raw = _http_get(url, headers=headers, timeout=60)
    archive = cache_dir / f"{repo.replace('/', '_')}_{sha[:8]}.tar.gz"
    archive.write_bytes(raw)
    tarball_cache[key] = archive
    return archive


def _extract_github_dir(archive, subpath, dest_dir):
    """Safely extract subpath from GitHub tarball into dest_dir."""
    norm_sub = subpath.strip().strip("/")
    if norm_sub == ".":
        norm_sub = ""
    with tarfile.open(archive, "r:gz") as tf:
        members = tf.getmembers()
        if not members:
            raise RuntimeError("empty tarball")
        top = members[0].name.split("/")[0]
        prefix = f"{top}/{norm_sub}/" if norm_sub else f"{top}/"
        copied = 0
        for member in members:
            if not member.name.startswith(prefix):
                continue
            rel = member.name[len(prefix):].strip("/")
            if not rel or "/.git" in member.name or rel.startswith(".git"):
                continue
            rel_parts = Path(rel).parts
            if ".." in rel_parts:
                continue
            target = dest_dir / rel
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                with tf.extractfile(member) as src, target.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                os.chmod(target, member.mode & 0o777)
                copied += 1
        if copied == 0:
            raise RuntimeError(f"subpath {norm_sub!r} not found in archive")


def _update_skill(name, entry, latest_sha, latest_date, cache_dir, tarball_cache, headers):
    """Update one external skill on disk and re-apply local patches."""
    stype = entry["type"]
    repo = entry["repo"]
    subpath = entry.get("path", "").strip()
    target_dir = SKILLS_DIR / name

    prefix = entry.get("description_prefix", "")
    if stype == "github_file":
        url = f"https://raw.githubusercontent.com/{repo}/{latest_sha}/{subpath}"
        content = _http_get(url, headers=headers, timeout=30)
        staging = cache_dir / f"stage_{name}"
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True, exist_ok=True)
        (staging / Path(subpath).name).write_bytes(content)
        if prefix:
            _apply_description_prefix(staging, prefix)
        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.move(str(staging), str(target_dir))
    elif stype == "github_dir":
        archive = _download_tarball(repo, latest_sha, cache_dir, tarball_cache, headers)
        staging = cache_dir / f"stage_{name}"
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True)
        _extract_github_dir(archive, subpath, staging)
        if prefix:
            _apply_description_prefix(staging, prefix)
        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.move(str(staging), str(target_dir))
    else:
        raise ValueError(f"unsupported skill type for update: {stype}")

    _ensure_symlinks(name)
    entry["pinned_commit"] = latest_sha
    entry["pinned_date"] = latest_date


def _check_all(manifest, headers):
    """Query upstream commit status for all manifest skills."""
    results = {}
    for name, entry in manifest["skills"].items():
        stype = entry.get("type")
        if stype == "cli_managed":
            results[name] = ("cli-managed", entry.get("update_hint", ""), "")
            continue
        pinned = entry.get("pinned_commit", "")
        sha, iso_date, msg = _latest_subpath_commit(
            entry["repo"], entry.get("branch", "main"), entry["path"], headers
        )
        if not pinned:
            status = "unpinned"
        elif pinned == sha:
            status = "up to date"
        else:
            status = "UPDATE AVAILABLE"
        results[name] = (status, sha, iso_date, msg)
    return results


def _print_status(results, manifest):
    """Print concise skill sync status table."""
    print("External skill status:")
    for name, info in results.items():
        entry = manifest["skills"][name]
        status = info[0]
        if status == "cli-managed":
            print(f"  - {name:28s} [cli-managed]  hint: {info[1]}")
            continue
        sha, iso_date, msg = info[1], info[2], info[3]
        pinned = entry.get("pinned_commit", "")
        pin_short = pinned[:8] if pinned else "none"
        print(f"  - {name:28s} [{status}] pinned={pin_short} upstream={sha[:8]} ({iso_date[:10]}) {msg[:48]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check upstream skills for updates (offline-safe)")
    parser.add_argument("--interactive", action="store_true", help="Prompt interactively if updates exist on a TTY")
    parser.add_argument("--update", nargs="+", metavar="SKILL", help="Update listed skills or 'all'")
    parser.add_argument("--refresh-pins", action="store_true", help="Record upstream HEAD commits without overwriting files")
    args = parser.parse_args()

    if not args.check and not args.update and not args.refresh_pins:
        args.check = True

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    headers = _github_headers()

    try:
        results = _check_all(manifest, headers)
    except OfflineError as exc:
        if args.update or args.refresh_pins:
            print(f"sync_skills: failed to reach GitHub: {exc}", file=sys.stderr)
            return 1
        print(f"sync_skills: offline or GitHub unavailable ({exc}); keeping pinned copies.")
        return 0

    if args.refresh_pins:
        for name, info in results.items():
            if info[0] == "cli-managed":
                continue
            manifest["skills"][name]["pinned_commit"] = info[1]
            manifest["skills"][name]["pinned_date"] = info[2]
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Refreshed pinned commits in {MANIFEST.relative_to(REPO_ROOT)}.")
        return 0

    if args.update:
        targets = (
            [k for k, v in manifest["skills"].items() if v.get("type") != "cli_managed"]
            if args.update == ["all"]
            else args.update
        )
        for name in targets:
            if name not in manifest["skills"] or manifest["skills"][name].get("type") == "cli_managed":
                print(f"sync_skills: unknown or non-GitHub skill '{name}'", file=sys.stderr)
                return 1
        with tempfile.TemporaryDirectory(prefix="sync-skills-") as tmp:
            cache_dir = Path(tmp)
            tarball_cache = {}
            for name in targets:
                _, sha, iso_date, _ = results[name]
                _update_skill(name, manifest["skills"][name], sha, iso_date, cache_dir, tarball_cache, headers)
                print(f"Updated {name} -> {sha[:8]} ({iso_date[:10]})")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return 0

    _print_status(results, manifest)
    updatable = [k for k, v in results.items() if v[0] in ("UPDATE AVAILABLE", "unpinned")]
    if not updatable or not args.interactive:
        return 0

    if not sys.stdin.isatty():
        print(f"Updates available ({', '.join(updatable)}). Run: python3 scripts/sync_skills.py --update all")
        return 0

    choice = input(
        f"Updates available for: {', '.join(updatable)}. "
        "Enter 'a' (all), comma-separated names, or Enter to keep pinned copies: "
    ).strip()
    if not choice:
        print("Kept pinned skill copies.")
        return 0

    chosen = updatable if choice.lower() in ("a", "all") else [x.strip() for x in choice.split(",") if x.strip()]
    invalid = [x for x in chosen if x not in updatable]
    if invalid:
        print(f"Ignored invalid/non-updatable selection: {', '.join(invalid)}", file=sys.stderr)
        chosen = [x for x in chosen if x in updatable]
    if not chosen:
        return 0

    with tempfile.TemporaryDirectory(prefix="sync-skills-") as tmp:
        cache_dir = Path(tmp)
        tarball_cache = {}
        for name in chosen:
            _, sha, iso_date, _ = results[name]
            _update_skill(name, manifest["skills"][name], sha, iso_date, cache_dir, tarball_cache, headers)
            print(f"Updated {name} -> {sha[:8]} ({iso_date[:10]})")
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
