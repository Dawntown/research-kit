#!/usr/bin/env python3
r"""Audit a weekly-report Beamer deck. READ-ONLY: never modifies the deck.

Checks:
  structure  frame markers, unique slugs, required order (recap -> method ->
             data -> results -> next-steps), no legacy timing markers
  style      forbids flashy font colors (\textcolor/\color) and enlarged body
             fonts (\Large/\LARGE/\huge/\Huge) inside content frames
  diagrams   whole-project/report method overview uses a standalone
             paper-arch-figure asset (.png + .prompt.md, or .svg + .pdf fallback)
             rather than unlabelled inline TikZ
  crowding   one-message-per-slide heuristics (excess bullets, multiple plots,
             tiny shrinkage, excessive line count)
  claims     unfilled @@...@@ placeholders and missing goldvertblock/bluevertblock
  figures    missing \figph or \includegraphics targets
  preamble   unused macros, environments, or known packages
  build      fresh pdflatex draft pass for compile errors and Overfull boxes

Usage:
    python3 deck_audit.py <deck.tex> [--no-build]
"""

import argparse
import datetime
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


AUX_EXTS = (
    ".aux",
    ".bbl",
    ".bcf",
    ".blg",
    ".log",
    ".nav",
    ".out",
    ".run.xml",
    ".snm",
    ".toc",
    ".vrb",
    ".fls",
    ".fdb_latexmk",
    ".lof",
    ".lot",
)


FRAME_MARKER = re.compile(r"^%\s*Frame:\s*(?P<slug>[\w-]+)", re.MULTILINE)
LEGACY_TIMING = re.compile(
    r"^%\s*(?:Declared total:\s*\d+:\d+|Frame:\s*[\w-]+\s*\|\s*\d+:\d+\s*--\s*\d+:\d+)",
    re.MULTILINE,
)

# Narrative stage classification from frame slug
STAGE_ORDER = ["recap", "method", "data", "result", "next"]
STAGE_LABELS = {
    "recap": "Recap & Context (recap*)",
    "method": "Method: Big-picture & Equations (method*)",
    "data": "Data Source (data*)",
    "result": "Experimental Results (result*)",
    "next": "Next Steps (next* / plan*)",
}


def strip_comments(text):
    """Strip full-line and unescaped inline LaTeX comments."""
    cleaned = []
    for line in text.splitlines():
        if line.lstrip().startswith("%"):
            continue
        cleaned.append(re.sub(r"(?<!\\)%.*", "", line))
    return "\n".join(cleaned)


def split_document(text):
    preamble, _, body = text.partition(r"\begin{document}")
    if not body:
        return text, "", ""
    main, sep, appendix = body.partition(r"\appendix")
    return preamble, main, appendix if sep else ""


def _extract_frame_title(frame_content):
    """Extract balanced-brace {title} after optional [opts], returning (title, body_start)."""
    idx = 0
    n = len(frame_content)
    while idx < n and frame_content[idx].isspace():
        idx += 1
    if idx < n and frame_content[idx] == "[":
        depth = 0
        while idx < n:
            if frame_content[idx] == "[":
                depth += 1
            elif frame_content[idx] == "]":
                depth -= 1
                if depth == 0:
                    idx += 1
                    break
            idx += 1
        while idx < n and frame_content[idx].isspace():
            idx += 1
    if idx >= n or frame_content[idx] != "{":
        return "", 0
    start = idx + 1
    depth = 0
    while idx < n:
        ch = frame_content[idx]
        if ch == "\\" and idx + 1 < n:
            idx += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return frame_content[start:idx].strip(), idx + 1
        idx += 1
    return "", 0


def extract_frames(section_text):
    """Return list of dicts with slug, title, body, raw_header for each frame."""
    frames = []
    for match in re.finditer(r"\\begin\{frame\}", section_text):
        head = section_text[:match.start()]
        tail = re.split(r"\n(?![ \t]*%|\s*$)", head)[-1]
        m_slug = FRAME_MARKER.search(tail)
        slug = m_slug.group("slug") if m_slug else None

        rest = section_text[match.end():]
        end_idx = rest.find(r"\end{frame}")
        frame_content = rest[:end_idx] if end_idx != -1 else rest

        title, body_start = _extract_frame_title(frame_content)
        body = frame_content[body_start:]
        is_title = r"\titlepage" in body
        is_refs = r"\printbibliography" in body or "allowframebreaks" in frame_content[:40]
        frames.append({
            "slug": slug,
            "title": title or ("(title frame)" if is_title else "(untitled)"),
            "body": body,
            "raw_header": tail,
            "is_title": is_title,
            "is_refs": is_refs,
        })
    return frames


def classify_stage(slug):
    if not slug:
        return None
    s = slug.lower()
    if s.startswith(("recap", "review", "context", "background")):
        return "recap"
    if s.startswith(("method", "model", "framework", "workflow", "overview", "equation")):
        return "method"
    if s.startswith(("data", "dataset", "cohort")):
        return "data"
    if s.startswith(("result", "exp", "finding", "eval", "ablation")):
        return "result"
    if s.startswith(("next", "plan", "todo", "roadmap")):
        return "next"
    return None


def audit_structure(text, main_frames, appendix_frames, out):
    if LEGACY_TIMING.search(text):
        out.append((
            "structure",
            "legacy timing markers found (e.g. '% Declared total:' or clock slots)",
            "weekly reports omit timing budgets; keep plain '% Frame: <slug>' markers only",
        ))

    unmarked = [
        f["title"][:45] for f in main_frames
        if not f["slug"] and not f["is_title"] and not f["is_refs"]
    ]
    if unmarked:
        out.append((
            "structure",
            f"{len(unmarked)} main frame(s) missing '% Frame: <slug>': {'; '.join(unmarked)}",
            "mark each content frame so section order can be verified",
        ))

    all_slugs = [f["slug"] for f in main_frames + appendix_frames if f["slug"]]
    dupes = sorted({s for s in all_slugs if all_slugs.count(s) > 1})
    if dupes:
        out.append((
            "structure",
            f"duplicate frame slug(s): {', '.join(dupes)}",
            "use unique slugs per frame (e.g. result-1, result-2)",
        ))

    # Stage presence & order on main frames
    seen_stages = []
    first_idx = {}
    last_idx = {}
    for idx, f in enumerate(main_frames):
        st = classify_stage(f["slug"])
        if st:
            seen_stages.append((idx, st, f["slug"]))
            first_idx.setdefault(st, idx)
            last_idx[st] = idx

    for st in STAGE_ORDER:
        if st not in first_idx:
            out.append((
                "structure",
                f"missing required section: {STAGE_LABELS[st]}",
                "verify whether an experiment/artifact is missing and flag it to the user",
            ))

    # Strict ordering checks
    pairs = [
        ("recap", "method", "Recap should precede Method"),
        ("method", "data", "Method (diagram + equations) must precede Data Source"),
        ("data", "result", "Data Source must be stated BEFORE Experimental Results"),
        ("result", "next", "Next Steps should appear after Results"),
    ]
    for a, b, reason in pairs:
        if a in first_idx and b in first_idx and first_idx[a] > first_idx[b]:
            out.append((
                "structure",
                f"section order violation: '{b}' appears before '{a}'",
                reason,
            ))


def audit_style(main_frames, appendix_frames, out):
    color_pat = re.compile(r"\\(?:textcolor|color)\s*\{[^}]+\}")
    size_pat = re.compile(r"\\(?:Large|LARGE|huge|Huge)\b")
    eyebrow_pat = re.compile(r"\\eyebrow\b")

    for f in main_frames + appendix_frames:
        if f["is_title"] or f["is_refs"]:
            continue
        code = strip_comments(f["body"])
        # Strip tikzpicture blocks (local diagrams may use muted structural strokes)
        code_no_tikz = re.sub(
            r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}",
            "",
            code,
            flags=re.DOTALL,
        )
        colors = color_pat.findall(code_no_tikz)
        if colors:
            out.append((
                "style",
                f"'{f['title']}' uses colored body text: {', '.join(colors[:4])}",
                "use plain \\textbf{} / \\emph{} for emphasis; avoid flashy font colors",
            ))
        sizes = size_pat.findall(code_no_tikz)
        if sizes:
            out.append((
                "style",
                f"'{f['title']}' enlarges body font: {', '.join(sorted(set(sizes)))}",
                "keep standard body font size; do not use \\Large/\\huge callouts in frames",
            ))
        if eyebrow_pat.search(code):
            out.append((
                "style",
                f"'{f['title']}' uses colored \\eyebrow banner",
                "remove eyebrow banners; keep a restrained title + footnote style",
            ))


def audit_diagrams(deck, text, main_frames, appendix_frames, out):
    figdir_m = re.search(r"\\newcommand\{\\figdir\}\{([^}]*)\}", text)
    base = (deck.parent / figdir_m.group(1)).resolve() if figdir_m else deck.parent

    for f in main_frames + appendix_frames:
        slug = (f["slug"] or "").lower()
        code = strip_comments(f["body"])
        has_tikz = r"\begin{tikzpicture}" in code
        has_ext_fig = bool(re.search(r"\\(?:figph|includegraphics)", code))

        is_ext_model_card = (f in appendix_frames and "model" in slug) or any(
            tok in slug for tok in ("ext-model", "external-model", "model-card", "appendix-model")
        )
        if is_ext_model_card and not has_ext_fig and not has_tikz:
            out.append((
                "diagrams",
                f"external model card '{f['title']}' lacks an architecture diagram",
                "fetch architecture figure from the original paper/repo (cache in refs/tmp/) or generate via paper-arch-figure (.png + .prompt.md, or .svg + .pdf fallback)",
            ))

        if not any(tok in slug for tok in ("method-overview", "big-picture", "workflow", "overview")):
            continue
        is_temp_tikz = "temporary conceptual tikz placeholder" in (f["raw_header"] + f["body"]).lower()

        if has_tikz and not is_temp_tikz:
            out.append((
                "diagrams",
                f"'{f['title']}' draws big-picture workflow with inline TikZ",
                "use a standalone paper-arch-figure asset (.png + .prompt.md, or .svg + .pdf fallback) via \\figph (or mark explicitly as temporary conceptual placeholder)",
            ))
        if not has_ext_fig and not has_tikz:
            out.append((
                "diagrams",
                f"'{f['title']}' has no workflow diagram",
                "include a standalone big-picture conceptual/architecture diagram (.png + .prompt.md, or .svg + .pdf fallback) before equations",
            ))

        # Check matching .prompt.md or .svg companion for standalone overview diagrams
        fig_targets = []
        for m in re.finditer(r"\\figph(?:\[[^\]]*\])?\{([^}]+\.(?:png|pdf|jpe?g))\}", code, re.IGNORECASE):
            target = m.group(1).strip()
            if "@@" not in target:
                fig_targets.append((target, (base / target).resolve()))
        for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+\.(?:png|pdf|jpe?g))\}", code, re.IGNORECASE):
            target = m.group(1).strip()
            if "@@" in target or "#1" in target or "#2" in target:
                continue
            if target.startswith(r"\figdir/"):
                fig_path = (base / target[len(r"\figdir/"):]).resolve()
            elif r"\figdir" in target:
                continue
            else:
                fig_path = (deck.parent / target).resolve()
            fig_targets.append((target, fig_path))

        for target, fig_path in fig_targets:
            if not fig_path.exists():
                continue
            companions = (
                fig_path.with_name(f"{fig_path.stem}.prompt.md"),
                deck.parent / f"{fig_path.stem}.prompt.md",
                fig_path.with_suffix(".svg"),
            )
            if not any(comp.exists() for comp in companions):
                out.append((
                    "diagrams",
                    f"overview diagram '{target}' has no companion .prompt.md or .svg source",
                    f"save {fig_path.stem}.prompt.md (agent image-gen) or {fig_path.stem}.svg (matplotlib fallback) beside {fig_path.name} for reproducible editing",
                ))


def _plain_word_count(code):
    cleaned = re.sub(r"\\begin\{[^}]+\}(?:\[[^\]]*\])?|\\end\{[^}]+\}", " ", code)
    cleaned = re.sub(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?", " ", cleaned)
    cleaned = re.sub(r"[{}~$^_\\&]", " ", cleaned)
    return len(re.findall(r"[A-Za-z0-9]+", cleaned))


def audit_crowding(main_frames, appendix_frames, out):
    visual_or_struct = re.compile(
        r"\\(?:figph|includegraphics|input)\b|\\begin\{(?:tikzpicture|tabular|gather\*?|align\*?|equation\*?)\}|\\\["
    )
    for f in main_frames + appendix_frames:
        if f["is_title"] or f["is_refs"]:
            continue
        code = strip_comments(f["body"])
        n_items = len(re.findall(r"\\item\b", code))
        n_figs = len(re.findall(r"\\(?:figph|includegraphics)\b", code))
        non_empty = [l for l in code.splitlines() if l.strip()]

        if n_items > 5:
            out.append((
                "crowding",
                f"'{f['title']}' has {n_items} list items (recommended <= 4–5)",
                "one message per slide: split crowded bullets across two frames",
            ))
        if n_figs > 2:
            out.append((
                "crowding",
                f"'{f['title']}' includes {n_figs} figures on one slide",
                "split multi-panel evidence across separate slides",
            ))
        if re.search(r"\\tiny\b", code):
            out.append((
                "crowding",
                f"'{f['title']}' shrinks text to \\tiny",
                "split crowded content across slides instead of shrinking fonts",
            ))
        if len(non_empty) > 45:
            out.append((
                "crowding",
                f"'{f['title']}' has {len(non_empty)} content lines (may be dense)",
                "check rendered PDF and split if the frame carries more than one message",
            ))
        if not visual_or_struct.search(code):
            n_words = _plain_word_count(code)
            if n_words > 75:
                out.append((
                    "crowding",
                    f"'{f['title']}' is text-heavy ({n_words} words) without a figure, table, or schematic",
                    "shorten prose or add a schematic diagram so the slide core is clear at a glance",
                ))


def audit_claims(text, main_frames, out):
    unfilled = sorted(set(re.findall(r"@@[^@\n]+@@", strip_comments(text))))
    if unfilled:
        sample = ", ".join(unfilled[:6])
        more = f" (+{len(unfilled) - 6} more)" if len(unfilled) > 6 else ""
        out.append((
            "claims",
            f"{len(unfilled)} unfilled template token(s): {sample}{more}",
            "replace every @@...@@ placeholder before handoff",
        ))

    for f in main_frames:
        if f["is_title"] or f["is_refs"]:
            continue
        if classify_stage(f["slug"]) == "next":
            continue
        if len(strip_comments(f["body"]).strip()) > 120 and "vertblock" not in f["body"]:
            out.append((
                "claims",
                f"'{f['title']}' has no goldvertblock/bluevertblock takeaway",
                "claim frames should state a crisp one-sentence takeaway (fine to omit on a signpost)",
            ))


def audit_figures(deck, text, out):
    code = strip_comments(text)
    figdir_m = re.search(r"\\newcommand\{\\figdir\}\{([^}]*)\}", text)
    base = (deck.parent / figdir_m.group(1)).resolve() if figdir_m else deck.parent

    for m in re.finditer(r"\\figph(?:\[[^\]]*\])?\{([^}]*)\}", code):
        target = m.group(1).strip()
        if not target or "@@" in target:
            continue
        path = base / target
        if not path.exists():
            out.append((
                "figures",
                f"\\figph target missing: {target} -> renders as placeholder box",
                f"looked in {path}",
            ))

    for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", code):
        target = m.group(1).strip()
        if not target or "@@" in target or "#1" in target or "#2" in target or r"\figdir" in target:
            continue
        path = (deck.parent / target).resolve()
        if not path.exists():
            out.append((
                "figures",
                f"\\includegraphics target missing: {target}",
                f"looked in {path}",
            ))


def audit_preamble(preamble, text, out):
    code = strip_comments(text)

    def used_after(name, def_match):
        for m in re.finditer(r"\\" + re.escape(name) + r"\b", code):
            if not (def_match.start() <= m.start() <= def_match.end()):
                return True
        return False

    for m in re.finditer(r"\\(?:newcommand|newrobustcmd)\*?\{?\\([\w@]+)\}?", preamble):
        name = m.group(1)
        if name in ("showfigcaptions", "hidefigcaptions", "supcfyear", "mkbibsupcf", "paramp", "paramy"):
            continue
        if not used_after(name, m):
            out.append((
                "preamble",
                f"\\{name} is defined but never used",
                "remove unused macros or keep deliberately if part of the template",
            ))

    for m in re.finditer(r"\\new(?:tcolorbox|environment)\{([\w@]+)\}", preamble):
        name = m.group(1)
        if name == "vertlineblock":
            continue
        if f"\\begin{{{name}}}" not in code:
            out.append(("preamble", f"environment '{name}' is defined but never used", ""))


def _extract_iso_date(name):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", name)
    if not m:
        return None
    try:
        return datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return None


def audit_hygiene(deck, text, out):
    deck_date = _extract_iso_date(deck.stem)
    if deck_date is not None:
        if deck_date.weekday() != 6:
            sunday = (deck_date + datetime.timedelta(days=6 - deck_date.weekday())).isoformat()
            out.append((
                "hygiene",
                f"deck filename date {deck_date.isoformat()} is not an ISO-week ending Sunday",
                f"rename to weekly_report_{sunday}.tex (Monday-Sunday ISO week ends on Sunday)",
            ))
        date_m = re.search(r"\\date\{([^}]*)\}", strip_comments(text))
        if date_m and date_m.group(1).strip() != deck_date.isoformat():
            out.append((
                "hygiene",
                f"\\date{{{date_m.group(1).strip()}}} does not match filename date {deck_date.isoformat()}",
                f"set \\date{{{deck_date.isoformat()}}}",
            ))
        deck_week = deck_date.isocalendar()[:2]
        siblings = []
        for sibling in sorted(deck.parent.glob("*.tex")):
            if sibling.resolve() == deck or "weekly" not in sibling.name.lower():
                continue
            sib_date = _extract_iso_date(sibling.stem)
            if sib_date and sib_date.isocalendar()[:2] == deck_week:
                siblings.append(sibling.name)
        if siblings:
            out.append((
                "hygiene",
                f"multiple weekly reports in ISO week {deck_week[0]}-W{deck_week[1]:02d}: {', '.join(siblings)}",
                "merge updates into a single report per week and remove duplicates",
            ))

    leftovers = [
        f"{deck.stem}{ext}"
        for ext in AUX_EXTS
        if (deck.parent / f"{deck.stem}{ext}").exists()
    ]
    if leftovers:
        out.append((
            "hygiene",
            f"{len(leftovers)} leftover LaTeX auxiliary file(s): {', '.join(leftovers[:6])}"
            + (" ..." if len(leftovers) > 6 else ""),
            "delete auxiliary files after successful compilation",
        ))


def audit_build(deck, out):
    if not shutil.which("pdflatex"):
        out.append(("build", "pdflatex not on PATH; skipped build check", ""))
        return
    try:
        with tempfile.TemporaryDirectory(prefix="weekly-report-audit-") as output:
            output_dir = Path(output)
            bbl = deck.with_suffix(".bbl")
            if bbl.is_file():
                shutil.copy2(bbl, output_dir / bbl.name)
            cmd = [
                "pdflatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-no-shell-escape",
                "-draftmode",
                f"-output-directory={output}",
                deck.name,
            ]
            proc = subprocess.run(
                cmd,
                cwd=deck.parent,
                capture_output=True,
                text=True,
                timeout=180,
                errors="replace",
            )
            if (
                proc.returncode == 0
                and (output_dir / f"{deck.stem}.bcf").is_file()
                and not (output_dir / f"{deck.stem}.bbl").is_file()
                and shutil.which("biber")
            ):
                biber_proc = subprocess.run(
                    ["biber", f"--output-directory={output}", deck.stem],
                    cwd=deck.parent,
                    capture_output=True,
                    text=True,
                    timeout=120,
                    errors="replace",
                )
                if biber_proc.returncode == 0:
                    proc = subprocess.run(
                        cmd,
                        cwd=deck.parent,
                        capture_output=True,
                        text=True,
                        timeout=180,
                        errors="replace",
                    )
    except subprocess.TimeoutExpired:
        out.append(("build", "pdflatex timed out", ""))
        return
    except OSError as exc:
        out.append(("build", f"pdflatex could not run: {exc}", ""))
        return

    log = proc.stdout + proc.stderr
    if proc.returncode:
        out.append((
            "build",
            f"pdflatex exited with code {proc.returncode}",
            "inspect the compile errors below and run a full pdflatex + biber build",
        ))
    for m in re.finditer(r"^(Overfull \\[vh]box.*)$", log, re.MULTILINE):
        out.append(("build", m.group(1).strip(), "verify on rendered PNG; split slide if clipped"))
    for m in re.finditer(r"^(! .*)$", log, re.MULTILINE):
        out.append(("build", m.group(1).strip(), "compile error"))
    n_undef = len(re.findall(r"Citation '.*' undefined", log))
    if n_undef:
        out.append((
            "build",
            f"{n_undef} undefined citation(s)",
            "run full pdflatex -> biber -> pdflatex twice to verify citations",
        ))


MAX_PER_GROUP = 12


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path, help="path to the weekly-report .tex file")
    parser.add_argument("--no-build", action="store_true", help="static checks only (skip pdflatex)")
    args = parser.parse_args()

    deck = args.deck.expanduser().resolve()
    if not deck.exists():
        print(f"no such deck: {deck}")
        return 1

    text = deck.read_text(encoding="utf-8", errors="replace")
    preamble, main, appendix = split_document(text)
    main_frames = extract_frames(main)
    appendix_frames = extract_frames(appendix)

    findings = []
    audit_hygiene(deck, text, findings)
    audit_structure(text, main_frames, appendix_frames, findings)
    audit_style(main_frames, appendix_frames, findings)
    audit_diagrams(deck, text, main_frames, appendix_frames, findings)
    audit_crowding(main_frames, appendix_frames, findings)
    audit_claims(text, main_frames, findings)
    audit_figures(deck, text, findings)
    audit_preamble(preamble, text, findings)
    if not args.no_build:
        audit_build(deck, findings)

    print(f"Weekly-report audit of {deck.name} -- read-only, nothing was changed.\n")
    if not findings:
        print("Clean: no findings.")
        return 0

    order = ["hygiene", "structure", "style", "diagrams", "crowding", "claims", "figures", "build", "preamble"]
    for kind in order:
        group = [f for f in findings if f[0] == kind]
        if not group:
            continue
        print(f"## {kind} ({len(group)})")
        for _, msg, note in group[:MAX_PER_GROUP]:
            print(f"  - {msg}")
            if note:
                print(f"      {note}")
        if len(group) > MAX_PER_GROUP:
            print(f"  ... and {len(group) - MAX_PER_GROUP} more")
        print()
    print(f"{len(findings)} finding(s). Review each item before editing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
