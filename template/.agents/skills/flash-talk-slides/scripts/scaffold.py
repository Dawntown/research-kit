#!/usr/bin/env python3
"""Instantiate the bundled flash-talk template using only Python's standard library."""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path


ASSETS = Path(__file__).resolve().parent.parent / "assets"


def absolute_path(value):
    """Explicit CLI paths are relative to the caller's working directory."""
    return Path(value).expanduser().resolve()


def project_ancestors(directory):
    """Search near the output first, stopping at an enclosing repository root."""
    ancestors = []
    for candidate in (directory, *directory.parents):
        ancestors.append(candidate)
        if (candidate / ".git").exists():
            break
    return ancestors


def relative_path(path, directory):
    """Use deck-relative filenames; retain absolute paths across Windows drives."""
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
        description="Create a self-contained Beamer flash-talk draft and copy its theme assets.",
        epilog=(
            "All explicit paths are resolved from the working directory where this command "
            "is invoked. Figure, bibliography, and note paths are stored relative to the "
            "deck directory. An absent bibliography is created as an empty .bib file; "
            "existing bibliography and theme files are preserved."
        ),
    )
    parser.add_argument("short", help="lowercase paper slug, e.g. saffron or cell-flow")
    parser.add_argument("output", help="output .tex file")
    parser.add_argument("--figdir", help="paper PDF and figure folder")
    parser.add_argument("--bib", help="bibliography file")
    parser.add_argument("--author", default=defaults.get("author_name", "Xiaocheng Zhou"), help="author in LaTeX notation")
    parser.add_argument("--short-author", help="short author for footline (defaults to --author)")
    parser.add_argument(
        "--institute",
        default=defaults.get(
            "affiliation",
            r"Department of Statistics and Data Science,\\ The Chinese University of Hong Kong",
        ),
        help="institute in LaTeX notation",
    )
    parser.add_argument("--short-institute", default=defaults.get("short_affiliation", "STA, CUHK"), help="short institute for footline")
    parser.add_argument("--zotero-key", help="Zotero item key for the source comment header")
    parser.add_argument("--note", help="reading-note path for the source comment header")
    parser.add_argument("--force", action="store_true", help="replace an existing deck")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.short):
        parser.error("short must contain lowercase letters/digits separated by single hyphens")
    if Path(args.output).suffix.lower() != ".tex":
        parser.error("output must be a .tex file")
    if any("\n" in value or "\r" in value for value in (
        args.author,
        args.short_author or "",
        args.short_institute,
        args.zotero_key or "",
    )):
        parser.error("author, short-author, short-institute, and Zotero key must each fit on one line")
    return parser, args


def main():
    parser, args = parse_args()
    try:
        output = absolute_path(args.output)
        if output.exists() and not args.force:
            parser.error(f"refusing to overwrite {output}; pass --force to replace it")
        if output.exists() and not output.is_file():
            parser.error(f"output is not a regular file: {output}")

        ancestors = project_ancestors(output.parent)
        figdir = absolute_path(args.figdir) if args.figdir else output.parent / "figs" / args.short

        # Prefer repository-root references.bib over local fallbacks.
        candidates = []
        if (ancestors[-1] / ".git").exists():
            for name in ("references.bib", "ref.bib", "reference.bib"):
                candidates.append(ancestors[-1] / name)
        candidates.extend(
            directory / name
            for directory in ancestors
            for name in ("references.bib", "ref.bib", "reference.bib")
        )
        bibliography = absolute_path(args.bib) if args.bib else next(
            (candidate for candidate in candidates if candidate.is_file()),
            output.parent / "references.bib",
        )
        if bibliography.exists() and not bibliography.is_file():
            parser.error(f"bibliography is not a regular file: {bibliography}")
        if figdir.exists() and not figdir.is_dir():
            parser.error(f"figure folder is not a directory: {figdir}")
        if bibliography == output:
            parser.error("bibliography and output must be different files")

        short_author = args.short_author or args.author
        replacements = {
            "@@SHORT@@": args.short,
            "@@SHORTTITLE@@": args.short,
            "@@CUHKSTY@@": "CUHK",
            "@@LOGO@@": "CUHK_SF_STAT.png",
            "@@FIGDIR@@": relative_path(figdir, output.parent),
            "@@BIBFILE@@": relative_path(bibliography, output.parent),
            "@@AUTHOR@@": args.author,
            "@@SHORTAUTHOR@@": short_author,
            "@@INSTITUTE@@": args.institute,
            "@@SHORTINSTITUTE@@": args.short_institute,
        }
        note = relative_path(absolute_path(args.note), output.parent) if args.note else None
        template = (ASSETS / "template.tex").read_text(encoding="utf-8")
        # One literal substitution pass leaves replacement text untouched, even if
        # it contains &, backslashes, or text resembling another template token.
        content = re.sub(
            "|".join(re.escape(token) for token in replacements),
            lambda match: replacements[match.group(0)],
            template,
        )
        if args.zotero_key or note:
            header = ["% ---------------------------------------------------------------"]
            if args.zotero_key:
                header.extend([
                    f"% Zotero: {args.zotero_key}",
                    f"%   zotero://select/library/items/{args.zotero_key}",
                ])
            if note:
                header.append(f"% Reading note: {note}")
            header.append("% ---------------------------------------------------------------")
            first, separator, rest = content.partition("\n")
            content = first + "\n" + "\n".join(header) + "\n" + rest if separator else content

        output.parent.mkdir(parents=True, exist_ok=True)
        figdir.mkdir(parents=True, exist_ok=True)
        for name in ("CUHK.sty", "CUHK_SF_STAT.png"):
            destination = output.parent / name
            if not destination.exists():
                shutil.copyfile(ASSETS / name, destination)

        created_bib = False
        if not bibliography.exists():
            bibliography.parent.mkdir(parents=True, exist_ok=True)
            try:
                # Exclusive creation preserves an existing file even if another
                # invocation created it after the existence check above.
                with bibliography.open("x", encoding="utf-8") as stream:
                    stream.write("% Add the paper's BibTeX entry here before final citation checks.\n")
                created_bib = True
            except FileExistsError:
                pass

        with output.open("w" if args.force else "x", encoding="utf-8") as stream:
            stream.write(content)

        print(f"Wrote {output}")
        print(f"  figdir : {replacements['@@FIGDIR@@']}   (put the paper PDF here)")
        print(f"  bib    : {replacements['@@BIBFILE@@']}")
        if created_bib:
            print("  Created an empty bibliography for the draft; add real entries before citation checks.")
        print("  assets : CUHK.sty, CUHK_SF_STAT.png (existing copies preserved)")
        if args.zotero_key:
            print(f"  zotero : {args.zotero_key}")
        if note:
            print(f"  note   : {note}")
        remaining = sum("@@" in line for line in content.splitlines())
        print(f"  {remaining} line(s) still contain content placeholders (@@...@@).")
        return 0
    except (OSError, ValueError) as error:
        print(f"scaffold: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
