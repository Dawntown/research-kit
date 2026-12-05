---
name: flash-talk-slides
description: Create or revise a 5–7 minute single-paper Beamer flash talk with timed frames, figure placeholders, appendix backups, and a reading-note draft. Use for short paper presentations or lightning talks from a paper or reading note.
---

# Flash Talk Slides

Turn one paper into a 5–7 minute Beamer deck with at most five appendix frames.
The default audience is PhD-level statistics, ML, and computational biology: assume
familiarity with VAEs, transformers, GNNs, diffusion/flow models, and single-cell
and spatial omics. Spend the talk on what is specific to this paper. Adapt to an
explicit audience or duration supplied by the user.

The workflow is **placeholder-first**. Finish structure, timing, equations, and
evidence selection; keep prose short and figures provisional for the user's own
editing. A labelled missing panel is acceptable. Unfilled content tokens
(`@@...@@`) are scaffolding and must be replaced before handoff.

## Runtime and paths

Use the current agent's file, shell, web/PDF, and image-viewing capabilities.
This skill has no dependency on a provider-specific tool name, MCP server, or
another installed skill. For installation, discovery, and invocation, read
[references/platform-setup.md](references/platform-setup.md).

`SKILL_DIR` in commands means the absolute directory containing **this**
`SKILL.md`, resolved from the loaded skill's path. Set it to that actual path;
the host does not necessarily provide this environment variable. Resolve
`scripts/`, `references/`, and `assets/` against it, including global or symlinked
installations. Run project commands from the target project root unless explicitly
instructed to change directory.

Scaffolding needs Python 3; Bash is only needed for the compatibility wrapper.
PDF extraction/rendering uses Poppler (`pdftotext`, `pdfinfo`, `pdfimages`, `pdftoppm`).
Compilation needs LaTeX with `pdflatex`, `biber`, and the template's packages.
Check the tools needed for the current task. If one is missing, continue independent
work and report the exact unverified step, subject to the blocking input checks
below. Zotero lookup and readable paper text are required intake checks;
prose-editing skills remain optional.

## 1. Resolve the input and destinations

Read the user's request and project conventions before creating files. Resolve
these from what is already supplied; ask only for missing choices that materially
affect the output:

- Source: PDF/HTML path, URL, DOI/arXiv ID, or pasted text.
- Direction: paper → slides, or existing reading note → slides. A user note fixes
  the argument, emphasis, and notation; read the paper to fill gaps.
- A lowercase slug such as `saffron`, raw-materials folder, slide `.tex` path, and
  reading-note destination. Use established paths for the deck and raw materials;
  resolve the note destination using the mandatory check below.

For PerturbSDE-paper, use
[references/project-conventions.md](references/project-conventions.md). Other
projects use their own deck/figure paths and metadata. The following note and
source checks apply in every project and precede scaffolding or drafting.

**Reading-note destination.** Locate Xiaocheng-Wiki using its known/configured path
(normally `~/manuscripts/Xiaocheng-Wiki`). When the vault exists, write the note
normally to `references/<slug>.md`, following its instructions and schema, and
report the resolved absolute note path before writing and at handoff. If the vault
is missing or inaccessible, report the checked path and **pause**. Wait for the
user to choose a destination; do not silently use the deck's folder, create a new
vault, or omit the note. An explicitly chosen alternative destination resolves this
check; report that path as well.

**Zotero and original text.** Always look up the paper in the local Zotero library
or a configured Zotero connector before drafting:

```bash
python3 "$SKILL_DIR/scripts/zotero_find.py" --title "<paper title>"
# For a non-default library, add --db "/path/to/zotero.sqlite".
```

Lookup is read-only. Prefer the entry already cited by the deck, then the published
version; ask if duplicates remain ambiguous. Check both command success and the
returned JSON `count`/`items`; exit code 0 with no items is an absent paper, not a
successful match. A missing/unreadable library, failed
lookup, absent paper, or inaccessible original text is a **blocker**: tell the user
which check failed and **pause**. Wait for the user to restore access or provide or
confirm a readable copy of the original paper before resuming. Do not automatically
bypass a failed Zotero check by downloading another source. Metadata, an abstract,
or a reading note alone does not replace the original text. If the user resolves
the blocker with a direct paper copy while Zotero remains unavailable, report the
Zotero gap and omit unknown keys rather than inventing them. Read
[references/zotero-and-reading-notes.md](references/zotero-and-reading-notes.md)
for lookup options, provenance links, and the note template.

## 2. Read the paper and select evidence

Download a remote paper once into the resolved raw-materials folder; reuse local
sources. Verify it is a PDF rather than an HTML error page. For HTML, read captions
and find the PDF through page metadata or links.

```bash
# FIGDIR and SHORT are resolved project paths/slug, not skill paths.
mkdir -p "$FIGDIR"
curl -fL -o "$FIGDIR/$SHORT.pdf" "<pdf-url>"
file "$FIGDIR/$SHORT.pdf"
pdftotext -layout "$FIGDIR/$SHORT.pdf" "$FIGDIR/$SHORT.txt"
pdfimages -list "$FIGDIR/$SHORT.pdf" | head -40
```

Read the abstract, main results, and model/methods before planning frames. Identify
input shapes, core mechanism, output semantics, strongest validation, and limitations.
Choose the one or two results the paper rests on. Separate the authors' claims,
presenter interpretation, and unestablished claims.

Draft the note as the prose outline: Problem / Data / Model / Output / Key results /
Limitations. Follow a supplied note's structure instead of imposing the default
skeleton; verify questionable claims against the source.

## 3. Scaffold and fill the deck

Read [assets/template.tex](assets/template.tex) and
[references/notation-and-prose.md](references/notation-and-prose.md) before writing
frames. For detailed frame patterns, consult
[references/deck-conventions.md](references/deck-conventions.md).

```bash
bash "$SKILL_DIR/scripts/scaffold.sh" "$SHORT" "$DECK" \
  --figdir "$FIGDIR" --bib "$BIBFILE"
# Add --author '<LaTeX author text>', --zotero-key <key>, --note <path> if known.
# Without Bash: python3 "$SKILL_DIR/scripts/scaffold.py" with the same arguments.
```

Explicit filesystem arguments are absolute or relative to the invoking working
directory. The script stores figure/bibliography paths relative to the deck and
copies `CUHK.sty` and the logo beside it. Run `--help` for options.
`--force` replaces an existing deck only when replacement is intended.
Author text is LaTeX: escape special characters, e.g. `\&`.
The bundled author and CUHK affiliation are project defaults; replace them for other
authors/projects. Add real bibliography records before using citation keys; an
empty fallback bibliography is only for scaffolding.
It does not resolve a Zotero/original-text blocker or a missing note destination.

The template is self-contained, without a shared `preamble.tex`:

| Macro/environment | Purpose |
|---|---|
| `\figdir` | Paper's rendered panel folder |
| `\figph{file}{text}` | Panel if present, labelled placeholder otherwise; text describes the intended panel |
| `\showfigcaptions` / `\hidefigcaptions` | Captions for placement checking; off for presented decks |
| `goldvertblock` / `bluevertblock` | A frame's claim / assumption or caveat |
| `keybox` / `notebox` | A frame's question / titled side note |
| `\paramp{}` / `\paramy{}` | Learned parameters (purple) / estimated quantity (gold) |
| `\supcf{key}` | Superscript author-year citation using biber |

Use `\mathbf{}` for matrices/tensors, `\bm{}` for vectors (including
`\bm{A}_{\cdot,j}`), plain for scalars/elements, Greek for learned parameters,
and `\mathcal{}` for sets. Random variables are uppercase regardless of
dimensionality. Keep symbol meanings consistent throughout.

Use brief attributed quotations where exact motivation/result wording matters;
otherwise paraphrase faithfully. **Even when paraphrasing or translating, retain the
supporting original wording in adjacent source comments**: `%` comments in `.tex`,
HTML comments in Markdown notes. Include the citation key/DOI and a page, section,
or figure locator so the user can find the evidence in the paper. Follow the format
in `references/notation-and-prose.md`. Mark presenter interpretation as such.
Polish prose only, preserving original-evidence comments, quotations, math, macros,
and citations. If available,
`humanizer` / `humanizer-zh` can help; otherwise use the checklist in the notation
reference directly.

### Default argument and timing

| Frame | Job | Slot |
|---|---|---|
| Title | Title, source citation, logo | 0:00–0:20 |
| Big picture | Problem and why it is hard | 0:20–1:00 |
| Data format | Input tensors, shapes, semantics | 1:00–1:40 |
| Model structure | Core mechanism, fewest sufficient equations | 1:40–2:30 |
| Model output | What comes out and how to read a number | 2:30–3:10 |
| Biological question | Scientific question this enables | 3:10–3:50 |
| Key results | The one or two deciding panels | 3:50–4:50 |
| Take-away | Three claims, design implication, limitations | 4:50–5:40 |

These slots total **5:40 including the title**. Leave room inside the 5–7 minute
budget for transitions and spoken references. Adapt the argument to the paper or
supplied note, updating all timing markers together.

Titles should let a reader follow the argument without the body. Claim frames end
in a `goldvertblock` stating the claim rather than repeating the title. A signpost
can omit it. Name standard machinery; put derivations longer than three lines in
the appendix. Use `gather*` / `align*` for display math.

Mark every main frame with a stable job slug and clock slot, and declare the total:

```latex
% Declared total: 5:40
% Frame: results | 3:50--4:50 | 60 seconds
\begin{frame}{<argument-carrying title>}
```

Appendix: `\appendix` alone followed by at most five backup frames outside the
timing budget. Avoid `\section{Backup}` because it prints on appendix headers.
Use backups for slow prerequisites, derivations, ablations, or secondary validation.

## 4. Place figures

Prefer cropped panels named by location (`fig1_abc.png`, `fig2_ab.png`) to journal
pages. Read [references/figure-extraction.md](references/figure-extraction.md)
when extracting panels. Render a page, inspect it with the agent's image viewer,
then crop at 200–300 dpi using normalized page coordinates.

After two unsuccessful crop attempts, keep a `\figph` with the intended filename
and panel description. Check captions temporarily to detect misplaced panels, then
hide them unless the deck is intended to be read. Flag statistical panels whose
numbers become illegible at the chosen width.

## 5. Compile, inspect, and audit

Use an existing project build command only after inspecting it. It must run biber
after the first LaTeX pass. The portable sequence, from the deck's directory, is:

```bash
pdflatex -interaction=nonstopmode -halt-on-error "<short>.tex"
biber "<short>"
pdflatex -interaction=nonstopmode -halt-on-error "<short>.tex"
pdflatex -interaction=nonstopmode -halt-on-error "<short>.tex"
```

`bibtex` cannot replace biber: biblatex emits `.bcf`, which biber consumes.
Check logs for unresolved citations and verify `\supcf{}` renders an author-year
label rather than a raw key. Add missing bibliography records rather than dropping
citations. Render representative pages with `pdftoppm` and inspect the PNGs.
State explicitly when compilation or visual inspection was unavailable.

Run the audit after creation and whenever a deck is revised:

```bash
python3 "$SKILL_DIR/scripts/deck_audit.py" "$DECK"
# --no-build performs only static checks.
```

It reports timing, frame markers, duplicate slugs, missing goldboxes, appendix size,
unused preamble definitions, missing figures, and build warnings. Build inspection
uses a temporary output directory; the deck and its folder remain intact.
The audit is advisory: read findings rather than equating exit code 0 with no issues.

Report findings with causes and options. Preserve user-reviewed layout choices;
overflows, signposts without goldboxes, and spare macros may be intentional.
Apply fixes already authorized by the task; otherwise leave aesthetic choices for
the user instead of reflowing accepted slides solely to silence warnings.

## 6. Hand off

Save the note draft at the resolved destination with the same argument and any
available Zotero key as the deck. Reuse a supplied note without restructuring it
unless asked. Report briefly:

- Deck and note paths, compile/visual-check status, and Zotero match or gap.
- Confirmation that paraphrased paper claims retain original wording and source
  locators in comments.
- Frame list and timings.
- Placeholder panels and what each should show.
- Audit findings left for review.
- One or two evidence limits relevant to presenting the paper accurately.

Link the artifacts; do not paste the full `.tex` into chat.
