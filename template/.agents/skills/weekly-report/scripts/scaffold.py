#!/usr/bin/env python3
"""Instantiate the bundled weekly-report Beamer template using Python's stdlib."""

import argparse
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path


ASSETS = Path(__file__).resolve().parent.parent / "assets"


def iso_week_sunday(ref_date=None):
    """Return the ending Sunday of the ISO week (Mon-Sun) containing ref_date."""
    day = ref_date or datetime.date.today()
    return day + datetime.timedelta(days=6 - day.weekday())


def extract_iso_date(name):
    """Extract YYYY-MM-DD date from a filename stem if valid, else None."""
    m = re.search(r"(\d{4}-\d{2}-\d{2})", name)
    if not m:
        return None
    try:
        return datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return None


def absolute_path(value):
    return Path(value).expanduser().resolve()


def project_ancestors(directory):
    """Walk up to the enclosing repository root (.git), if any."""
    ancestors = []
    for candidate in (directory, *directory.parents):
        ancestors.append(candidate)
        if (candidate / ".git").exists():
            break
    return ancestors


def relative_path(path, directory):
    """Store deck-relative POSIX paths when on the same drive."""
    try:
        value = Path(os.path.relpath(path, directory)).as_posix()
    except ValueError:
        value = path.as_posix()
    if any(char in value for char in "\n\r%#{}\\"):
        raise ValueError(
            f"path contains characters unsafe in the LaTeX template: {path}; "
            "use a path without %, #, braces, backslashes, or newlines"
        )
    return value


def find_latest_previous_report(ancestors, output_path):
    """Best-effort discovery of the latest prior weekly report from an earlier ISO week."""
    root = ancestors[-1]
    out_date = extract_iso_date(output_path.stem)
    out_week = out_date.isocalendar()[:2] if out_date else None
    search_dirs = [output_path.parent, root / "outputs", root / "reports", root / "slides"]
    ideas_dir = root / "ideas"
    if ideas_dir.is_dir():
        for pattern in ("*/slides", "*/report/slides"):
            search_dirs.extend(p for p in ideas_dir.glob(pattern) if p.is_dir())
    seen = set()
    candidates = []
    for folder in search_dirs:
        if not folder.is_dir():
            continue
        for ext in ("*.pdf", "*.tex"):
            for item in folder.glob(ext):
                resolved = item.resolve()
                if resolved in seen:
                    continue
                seen.add(resolved)
                if resolved in (output_path, output_path.with_suffix(".pdf")):
                    continue
                if "weekly" not in item.name.lower():
                    continue
                cand_date = extract_iso_date(item.stem)
                if out_week and cand_date and cand_date.isocalendar()[:2] == out_week:
                    continue
                candidates.append(item)
    if not candidates:
        return None
    candidates.sort(key=lambda p: (p.name, p.stat().st_mtime))
    return candidates[-1]


def load_defaults():
    """Load author and affiliation defaults rendered into assets/defaults.json if present."""
    path = ASSETS / "defaults.json"
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, ValueError):
            pass
    return {}


def parse_args():
    defaults = load_defaults()
    parser = argparse.ArgumentParser(
        description="Create a self-contained weekly advisor report Beamer draft and copy theme assets.",
        epilog=(
            "All explicit paths resolve against the current working directory. "
            "Figure, bibliography, and values paths are stored relative to the deck folder."
        ),
    )
    parser.add_argument("slug", help="lowercase report slug, e.g. weekly-20261205 or dgrn-week4")
    parser.add_argument("output", help="output .tex file")
    parser.add_argument("--figdir", help="figure directory (default: figs/ beside deck)")
    parser.add_argument("--bib", help="bibliography .bib file (auto-detected if omitted)")
    parser.add_argument("--values", help="optional scripted values .tex file (e.g. weekly_values.tex)")
    parser.add_argument("--prev-report", help="path to previous weekly report inspected for continuity")
    parser.add_argument("--author", default=defaults.get("author_name", "Xiaocheng Zhou"), help="author name in LaTeX")
    parser.add_argument("--short-author", help="short author for footline (defaults to --author)")
    parser.add_argument(
        "--institute",
        default=defaults.get(
            "affiliation",
            r"Department of Statistics and Data Science,\\ The Chinese University of Hong Kong",
        ),
        help="institute in LaTeX",
    )
    parser.add_argument("--short-institute", default=defaults.get("short_affiliation", "STA, CUHK"), help="short institute for footline")
    parser.add_argument("--date", default=None, help="date string in LaTeX (default: ISO week Sunday)")
    parser.add_argument("--force", action="store_true", help="overwrite an existing .tex file")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
        parser.error("slug must contain lowercase letters/digits separated by single hyphens")
    if Path(args.output).suffix.lower() != ".tex":
        parser.error("output must be a .tex file")
    for field_name, val in (
        ("author", args.author),
        ("short-author", args.short_author or ""),
        ("short-institute", args.short_institute),
        ("date", args.date or ""),
        ("prev-report", args.prev_report or ""),
    ):
        if "\n" in val or "\r" in val:
            parser.error(f"--{field_name} must fit on a single line")
    return parser, args


def main():
    parser, args = parse_args()
    try:
        output = absolute_path(args.output)
        if output.exists() and not args.force:
            parser.error(f"refusing to overwrite {output}; pass --force to replace it")
        if output.exists() and not output.is_file():
            parser.error(f"output is not a regular file: {output}")

        out_date = extract_iso_date(output.stem)
        if out_date is not None:
            if out_date.weekday() != 6:
                sunday = iso_week_sunday(out_date).isoformat()
                parser.error(
                    f"weekly report date {out_date.isoformat()} is not an ISO-week ending Sunday; use {sunday}"
                )
            if output.parent.is_dir():
                out_week = out_date.isocalendar()[:2]
                for sibling in sorted(output.parent.glob("*.tex")):
                    if sibling.resolve() == output or "weekly" not in sibling.name.lower():
                        continue
                    sib_date = extract_iso_date(sibling.stem)
                    if sib_date and sib_date.isocalendar()[:2] == out_week and not args.force:
                        parser.error(
                            f"a weekly report for ISO week {out_week[0]}-W{out_week[1]:02d} already exists "
                            f"({sibling.name}); update it in place instead of creating {output.name}"
                        )
        resolved_date = args.date or (
            out_date.isoformat() if out_date is not None else iso_week_sunday().isoformat()
        )

        ancestors = project_ancestors(output.parent)
        figdir = absolute_path(args.figdir) if args.figdir else output.parent / "figs"

        # Prefer repo-root references.bib / ref.bib, then ancestor fallbacks.
        bib_candidates = []
        if (ancestors[-1] / ".git").exists():
            for name in ("references.bib", "ref.bib", "reference.bib"):
                bib_candidates.append(ancestors[-1] / name)
        for directory in ancestors:
            for name in ("references.bib", "ref.bib", "reference.bib"):
                bib_candidates.append(directory / name)
        bibliography = absolute_path(args.bib) if args.bib else next(
            (cand for cand in bib_candidates if cand.is_file()),
            output.parent / "references.bib",
        )
        if bibliography.exists() and not bibliography.is_file():
            parser.error(f"bibliography is not a regular file: {bibliography}")
        if figdir.exists() and not figdir.is_dir():
            parser.error(f"figure folder is not a directory: {figdir}")
        if bibliography == output:
            parser.error("bibliography and output must be different files")

        if args.prev_report:
            prev_path = absolute_path(args.prev_report)
            repo_root = ancestors[-1] if (ancestors[-1] / ".git").exists() else Path.cwd().resolve()
            if prev_path.exists():
                try:
                    prev_display = prev_path.relative_to(repo_root).as_posix()
                except ValueError:
                    prev_display = prev_path.name
            else:
                prev_display = args.prev_report
        else:
            detected = find_latest_previous_report(ancestors, output)
            repo_root = ancestors[-1] if (ancestors[-1] / ".git").exists() else Path.cwd().resolve()
            prev_display = (
                detected.relative_to(repo_root).as_posix()
                if detected
                else "TBD (confirm Week 1 or supply --prev-report)"
            )

        if args.values:
            values_rel = relative_path(absolute_path(args.values), output.parent)
            values_line = rf"\IfFileExists{{{values_rel}}}{{\input{{{values_rel}}}}}{{}}"
        else:
            values_line = "% \\input{weekly_values.tex}  % Optional: generate metrics from CSV/JSON tables"

        short_author = args.short_author or args.author
        replacements = {
            "@@SLUG@@": args.slug,
            "@@SHORTTITLE@@": args.slug,
            "@@CUHKSTY@@": "CUHK",
            "@@LOGO@@": "CUHK_SF_STAT.png",
            "@@FIGDIR@@": relative_path(figdir, output.parent),
            "@@BIBFILE@@": relative_path(bibliography, output.parent),
            "@@AUTHOR@@": args.author,
            "@@SHORTAUTHOR@@": short_author,
            "@@INSTITUTE@@": args.institute,
            "@@SHORTINSTITUTE@@": args.short_institute,
            "@@DATE@@": resolved_date,
            "@@PREV_REPORT@@": prev_display,
            "@@VALUES_INPUT@@": values_line,
        }

        template = (ASSETS / "template.tex").read_text(encoding="utf-8")
        content = re.sub(
            "|".join(re.escape(token) for token in replacements),
            lambda match: replacements[match.group(0)],
            template,
        )

        output.parent.mkdir(parents=True, exist_ok=True)
        figdir.mkdir(parents=True, exist_ok=True)
        for asset_name in ("CUHK.sty", "CUHK_SF_STAT.png"):
            dest = output.parent / asset_name
            if not dest.exists():
                shutil.copyfile(ASSETS / asset_name, dest)

        created_bib = False
        if not bibliography.exists():
            bibliography.parent.mkdir(parents=True, exist_ok=True)
            try:
                with bibliography.open("x", encoding="utf-8") as stream:
                    stream.write("% Add BibTeX entries before running biber.\n")
                created_bib = True
            except FileExistsError:
                pass

        with output.open("w" if args.force else "x", encoding="utf-8") as stream:
            stream.write(content)

        print(f"Wrote {output}")
        print(f"  figdir      : {replacements['@@FIGDIR@@']}")
        print(f"  bib         : {replacements['@@BIBFILE@@']}")
        print(f"  prev_report : {prev_display}")
        if args.values:
            print(f"  values      : {values_rel}")
        if created_bib:
            print("  Created an empty bibliography file; add entries before citation checks.")
        print("  assets      : CUHK.sty, CUHK_SF_STAT.png (existing copies preserved)")
        remaining = sum("@@" in line for line in content.splitlines())
        print(f"  {remaining} line(s) still contain content placeholders (@@...@@).")
        return 0
    except (OSError, ValueError) as error:
        print(f"scaffold: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
