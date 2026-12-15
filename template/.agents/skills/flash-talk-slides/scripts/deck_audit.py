#!/usr/bin/env python3
"""Audit a flash-talk deck. READ-ONLY: never writes to the deck or its folder.

Checks that are mechanical:

  timing     frame markers sum to the declared total, no clock gaps
  frames     every content frame is marked; slugs are unique
  claims     frames carrying a claim end in a goldvertblock
  preamble   macros and packages defined but never used
  figures    \\figph targets that do not exist (they render as placeholders)
  build      Overfull boxes and undefined-command lines from a fresh pdflatex

Every finding is reported, none is fixed. Some findings are deliberate -- a small
overfull the user has looked at and accepted, a frame with no goldbox because it
is a signpost. Report, then stop.

Usage:
    python3 deck_audit.py <deck.tex> [--no-build]
"""

import argparse
import re
import subprocess
import shutil
import sys
import tempfile
from pathlib import Path

# --- marker parsing ---------------------------------------------------------
# "Frame: <slug> | <start>--<end> | <N> seconds", the format the template uses.
# Also accepts the older "Main NN | a--b | N seconds" so existing decks audit.
MARKER = re.compile(
    r"^%\s*(?:Frame:\s*(?P<slug>[\w-]+)|Main\s+(?P<main>\w+))"
    r"\s*\|\s*(?P<start>\d+:\d+)\s*--\s*(?P<end>\d+:\d+)"
    r"\s*\|\s*(?P<dur>\d+)\s*second",
    re.MULTILINE,
)
DECLARED = re.compile(r"^%\s*Declared total:\s*(?P<total>\d+:\d+)", re.MULTILINE)


def secs(mmss):
    m, s = mmss.split(":")
    return int(m) * 60 + int(s)


def audit_timing(text, out):
    markers = list(MARKER.finditer(text))
    if not markers:
        out.append(("timing", "no frame markers found",
                    "expected '% Frame: <slug> | 0:00--0:20 | 20 seconds'"))
        return

    total = sum(int(m.group("dur")) for m in markers)
    declared = DECLARED.search(text)
    declared_s = secs(declared.group("total")) if declared else None

    out.append(("timing", f"frame markers sum to {total // 60}:{total % 60:02d} ({total}s)",
                f"{len(markers)} marked frame(s)"))

    if declared_s is None:
        out.append(("timing", "no declared total in the header",
                    "add '% Declared total: M:SS' so the sum has something to check against"))
    elif total != declared_s:
        delta = total - declared_s
        sign = "over" if delta > 0 else "under"
        out.append(("timing",
                    f"MISMATCH: markers sum to {total}s but header declares {declared_s}s "
                    f"({abs(delta)}s {sign})",
                    "the talk will not fit the stated budget"))

    # Clock continuity: an unmarked frame between two marked ones is fine, but a
    # gap between consecutive slots means a frame was cut or added without
    # renumbering -- which is what leaves orphaned slots like a missing Main 03.
    for prev, cur in zip(markers, markers[1:]):
        if prev.group("end") != cur.group("start"):
            gap = secs(cur.group("start")) - secs(prev.group("end"))
            label = prev.group("slug") or f"Main {prev.group('main')}"
            nxt = cur.group("slug") or f"Main {cur.group('main')}"
            out.append(("timing",
                        f"clock gap {prev.group('end')} -> {cur.group('start')} "
                        f"({gap}s) between '{label}' and '{nxt}'",
                        "either an unmarked frame sits here, or the slots need renumbering"))


def _extract_frame_title(frame_content):
    """Extract balanced-brace {title} after optional [opts], returning title string."""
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
        return ""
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
                return frame_content[start:idx].strip()
        idx += 1
    return ""


def audit_frames(text, out):
    body = text.split(r"\begin{document}", 1)[-1]
    appendix = body.split(r"\appendix", 1)[-1] if r"\appendix" in body else ""
    main = body.split(r"\appendix", 1)[0] if r"\appendix" in body else body

    # Walk each frame and look at the comment lines immediately above it. Do NOT
    # compare "frames with a title" against "frames with a marker" -- the title
    # frame is marked but has no {title} argument, so the two sets differ by one
    # and the subtraction silently never fires.
    marker = re.compile(r"^%\s*(?:Frame:\s*[\w-]+|Main\s+\w+)\s*\|", re.MULTILINE)
    unmarked = []
    for m in re.finditer(r"\\begin\{frame\}", main):
        head = main[:m.start()]
        # The comment block directly above: take the trailing run of comment or
        # blank lines.
        tail = re.split(r"\n(?![ \t]*%|\s*$)", head)[-1]
        if marker.search(tail):
            continue
        title = _extract_frame_title(main[m.end():])
        label = title if title else "(title frame)"
        # The References frame is generated, not authored, and is deliberately
        # outside the budget -- it is not a content frame with a missing marker.
        if "allowframebreaks" in main[m.start():m.end() + 60] or "printbibliography" in \
                main[m.end():m.end() + 400]:
            continue
        unmarked.append(label[:40])
    if unmarked:
        out.append(("frames", f"{len(unmarked)} frame(s) carry no timing marker: "
                              f"{'; '.join(unmarked)}",
                    "every content frame should be marked so the budget stays honest"))

    slugs = re.findall(r"^%\s*Frame:\s*([\w-]+)", body, re.MULTILINE)
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        out.append(("frames", f"duplicate frame slug(s): {', '.join(sorted(dupes))}",
                    "slugs are meant to be stable identifiers"))

    app_frames = len(re.findall(r"\\begin\{frame\}", appendix))
    if app_frames > 5:
        out.append(("frames", f"appendix holds {app_frames} frames (hard cap 5)",
                    "appendix is for questions, not a second talk"))


def audit_claims(text, out):
    """Frames that state a claim should end in a goldvertblock."""
    body = text.split(r"\begin{document}", 1)[-1]
    main = body.split(r"\appendix", 1)[0]
    frames = re.split(r"\\begin\{frame\}", main)[1:]
    for i, f in enumerate(frames):
        title = _extract_frame_title(f)
        name = title if title else f"(untitled frame {i})"
        body_f = f.split(r"\end{frame}")[0]
        # Title/reference frames are exempt: they carry no argument of their own
        # or are generated, so there is no claim to state.
        if re.match(r"^\s*(\\titlepage|\\printbibliography)", body_f) or not title:
            continue
        if len(body_f.strip()) > 120 and "vertblock" not in body_f:
            out.append(("claims", f"'{name}' has no goldvertblock",
                        "fine for a signpost frame; otherwise the frame states no claim"))


def strip_comments(text):
    """Drop LaTeX full-line and unescaped inline comments."""
    cleaned = []
    for line in text.splitlines():
        if line.lstrip().startswith("%"):
            continue
        cleaned.append(re.sub(r"(?<!\\)%.*", "", line))
    return "\n".join(cleaned)


def audit_preamble(text, out):
    """Macros and packages defined but never called.

    Usage is counted across the *whole* file, not just the body: \\supcf is used
    in the subtitle and \\figdir inside \\figph, both of which live in the
    preamble. The definition site itself does not count as a use.
    """
    preamble = text.split(r"\begin{document}", 1)[0]
    code = strip_comments(text)

    def used_after_definition(name, def_match):
        for m in re.finditer(r"\\" + re.escape(name) + r"\b", code):
            if not (def_match.start() <= m.start() <= def_match.end()):
                return True
        return False

    EXEMPT_MACROS = {
        "gene", "paramp", "paramy", "supcfyear", "mkbibsupcf",
        "showfigcaptions", "hidefigcaptions", "figdir", "figph",
    }
    EXEMPT_ENVS = {"vertlineblock", "goldvertblock", "bluevertblock", "keybox", "notebox"}
    EXEMPT_COLORS = {"cuhkpurple", "cuhkgold", "myblue", "mygreen", "deepred"}

    for m in re.finditer(r"\\(?:newcommand|newrobustcmd)\*?\{?\\([\w@]+)\}?", preamble):
        name = m.group(1)
        if name in EXEMPT_MACROS:
            continue
        if not used_after_definition(name, m):
            out.append(("preamble", f"\\{name} is defined but never used",
                        "dead preamble propagates into every deck scaffolded from this"))

    for m in re.finditer(r"\\DeclareCiteCommand\{\\([\w@]+)\}", preamble):
        name = m.group(1)
        if not used_after_definition(name, m):
            out.append(("preamble", f"cite command \\{name} is defined but never used",
                        "dead preamble propagates into every deck scaffolded from this"))

    for m in re.finditer(r"\\new(?:tcolorbox|environment)\{([\w@]+)\}", preamble):
        name = m.group(1)
        if name in EXEMPT_ENVS:
            continue
        if f"\\begin{{{name}}}" not in code:
            out.append(("preamble", f"environment '{name}' is defined but never used", ""))

    for m in re.finditer(r"\\definecolor\{([\w@]+)\}", preamble):
        name = m.group(1)
        if name in EXEMPT_COLORS:
            continue
        if not re.search(re.escape(name), code):
            out.append(("preamble", f"color '{name}' is defined but never used", ""))

    # Packages whose only purpose is a command that never appears.
    pkgs = {m.group(1): m.group(0)
            for m in re.finditer(r"\\usepackage(?:\[[^\]]*\])?\{([\w,-]+)\}", preamble)}
    KNOWN = {
        "xstring": (r"\\Str\w+", "string manipulation"),
        "graphicx": (r"\\includegraphics", "including images"),
    }
    for pkg, (pat, why) in KNOWN.items():
        if pkg in pkgs and not re.search(pat, code):
            out.append(("preamble", f"package '{pkg}' is loaded but its {why} never appear",
                        "drop it, or keep it as a deliberate fallback"))


def audit_figures(deck, text, out):
    figdir = re.search(r"\\newcommand\{\\figdir\}\{([^}]*)\}", text)
    if not figdir:
        return
    # \figdir is written relative to the deck, so resolve it against the deck's
    # own folder -- not the process working directory.
    base = (deck.parent / figdir.group(1)).resolve()
    # Scan the comment-stripped text, so the doc example in the preamble is not
    # read as a call with the literal filename "file".
    for m in re.finditer(r"\\figph(?:\[[^\]]*\])?\{([^}]*)\}", strip_comments(text)):
        target = m.group(1).strip()
        if not target or "@@" in target:
            continue
        path = base / target
        if not path.exists():
            out.append(("figures", f"{target} is missing -> renders as a placeholder box",
                        f"looked in {path}"))


def audit_build(deck, out):
    """Run one draft pass with all generated files confined to a temp directory."""
    if not shutil.which("pdflatex"):
        out.append(("build", "pdflatex not on PATH; skipped", ""))
        return
    try:
        with tempfile.TemporaryDirectory(prefix="flash-talk-audit-") as output:
            # Reuse resolved citations when available, without modifying the
            # existing .bbl. The real build remains responsible for running biber.
            bbl = deck.with_suffix(".bbl")
            if bbl.is_file():
                shutil.copy2(bbl, Path(output) / bbl.name)
            proc = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                 "-no-shell-escape", "-draftmode", f"-output-directory={output}",
                 deck.name],
                cwd=deck.parent, capture_output=True, text=True, timeout=180,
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
        out.append(("build", f"pdflatex exited with code {proc.returncode}",
                    "review the reported errors and perform a full build"))
    for m in re.finditer(r"^(Overfull \\[vh]box.*)$", log, re.MULTILINE):
        out.append(("build", m.group(1).strip(),
                    "cosmetic if it survives a look at the rendered page"))
    for m in re.finditer(r"^(! .*)$", log, re.MULTILINE):
        out.append(("build", m.group(1).strip(), "compile error -- this one is real"))
    n_undef = len(re.findall(r"Citation '.*' undefined", log))
    if n_undef:
        out.append(("build", f"{n_undef} undefined citation(s)",
                    "single-pass audit: run a full biber build to verify these keys"))


MAX_PER_GROUP = 12


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path, help="path to the deck's .tex file")
    parser.add_argument("--no-build", action="store_true",
                        help="run static checks without invoking pdflatex")
    args = parser.parse_args()

    deck = args.deck.expanduser().resolve()
    if not deck.exists():
        print(f"no such deck: {deck}")
        return 1

    text = deck.read_text(errors="replace")
    findings = []
    audit_frames(text, findings)
    audit_timing(text, findings)
    audit_claims(text, findings)
    audit_preamble(text, findings)
    audit_figures(deck, text, findings)
    if not args.no_build:
        audit_build(deck, findings)

    print(f"Audit of {deck.name} -- read-only, nothing was changed.\n")
    if not findings:
        print("Clean: no findings.")
        return 0

    order = ["timing", "build", "frames", "claims", "preamble", "figures"]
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
    print(f"{len(findings)} finding(s). Review each before changing anything -- "
          f"some may be deliberate.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
