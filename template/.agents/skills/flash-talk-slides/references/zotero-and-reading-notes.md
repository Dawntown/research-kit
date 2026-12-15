# Zotero lookup and reading notes

The deck and a reading-note draft share an outline. Zotero lookup is a required
intake check; link both artifacts to the matched entry when its key is known.
Complete the blocking source and note-destination checks before drafting.

## Finding the paper in Zotero

**Never write to the Zotero database.** It is a live SQLite file with WAL sidecars;
a bad write corrupts the whole library. All lookup is read-only, through a bundled
script:

```bash
python3 "$SKILL_DIR/scripts/zotero_find.py" --title "spatial transcriptomics foundation"
python3 "$SKILL_DIR/scripts/zotero_find.py" --doi 10.64898/2026.08.01.742217
python3 "$SKILL_DIR/scripts/zotero_find.py" --key 3QF6Y9AU
# Default: ~/Zotero/zotero.sqlite. Override for a custom/Windows data directory:
python3 "$SKILL_DIR/scripts/zotero_find.py" --db "/path/to/zotero.sqlite" --title "<title>"
```

`SKILL_DIR` is resolved as described in `SKILL.md`, not a host-provided variable.
The script opens the database read-only and attempts a temporary copy if opening or
querying fails. A running Zotero instance does not always prevent read-only access.
Output is JSON with the item key, title, DOI,
creators, child-note count, and a `zotero://select/library/items/<key>` URI.
Check both the exit code and JSON `count`/`items`. The script returns exit code 0
with `count: 0` for no matches; this is an absent-paper blocker, not success.

**Handle duplicates deliberately.** When a library contains both preprint and
published versions of the same work and more than one candidate comes back:

- If `references.bib` already cites one of them, match that one.
- Otherwise prefer the **published version** for a talk.
- If neither rule decides it, **ask** rather than picking silently. Attaching a deck to
  the wrong entry is worse than a question.

**Fallback to `refs/` and `refs/tmp/`.** If Zotero itself is missing or errors, report
the problem first. When Zotero has no local original PDF/HTML, follow
`.trellis/spec/research/writing.md` Rule 10: reuse a matching file in `refs/` or
download the primary publication/preprint PDF unchanged to `refs/tmp/<short>.pdf`.
Pause only if no readable original text can be obtained from Zotero, `refs/`, or
primary download. Never invent an item key or citation key.

## Linking the outputs

Both artifacts carry the Zotero key:

- **The deck**: a comment block at the top of the `.tex`, written by
  `scaffold.sh --zotero-key <key>`:

  ```latex
  % Zotero: 3QF6Y9AU   zotero://select/library/items/3QF6Y9AU
  % Reading note: <vault note path or wikilink>
  ```

  A comment, not a slide element — the link is for whoever maintains the deck, and the
  audience should never see a database key.

- **The reading note**: a `zotero:` field in the frontmatter and the select URI in the
  body.

## Optional reading note draft

Write a reading-note draft only when the user explicitly requests one and provides
a local `--note` destination (accessing an Obsidian Wiki vault requires explicit user
invocation of a `wiki-*` skill under `.trellis/spec/research/growth.md` Rule 13).

If writing a local note draft, keep YAML frontmatter structured cleanly:

```markdown
---
title: <Paper short title>
category: reference
summary: >-
  <1-2 sentences, <=200 chars>
tags:
  - research
  - reference
zotero: <item key>
zotero_uri: zotero://select/library/items/<key>
sources:
  - <paper DOI or URL>
created: <ISO-8601>
updated: <ISO-8601>
provenance:
  extracted: 0.X
  inferred: 0.X
  ambiguous: 0.X
---

# <Title>

> <Authors>. *<Full title>*. <Venue>, <year>. DOI: <doi>
> Zotero: `zotero://select/library/items/<key>`

## Problem
<The gap; attribute brief exact wording when it matters>
<!-- Source: <citation key or DOI>; <PDF page / section / paragraph>.
Original: "<brief exact wording from the paper supporting the claim above>"
-->

## Data
<Format, shapes, what each observation is>

## Model
<The core mechanism, with the few equations that carry it — following the
notation conventions in notation-and-prose.md>

## Output
<What is emitted and how to read it>

## Key results
<The one or two deciding findings; distinguish author claims from interpretation>
<!-- Source: <citation key or DOI>; <PDF page / Results section / figure panel>.
Original: "<brief exact wording from the paper supporting the claim above>"
-->

## Limitations
<What the paper does not establish>

## Open questions
<What it raises but leaves unanswered — omit if none>
```

Edit the prose before saving, using the checklist in `notation-and-prose.md`.
Every paper-derived claim, including a paraphrase or translation, must retain its
supporting original wording and locator in an adjacent HTML comment. Preserve
those comments during editing. If installed, `humanizer` / `humanizer-zh` can
assist with prose; neither is required.

## Two directions of work

**Paper → slides (the default).** Find the paper in Zotero, download the PDF, write the
reading note and the deck together, then hand both over with the placeholder list. The
note and the deck share a frame skeleton, so the note doubles as the deck's outline.
If Zotero or the original text is unavailable, stop at the source check above and
wait for the user to resolve it before continuing. Resolve a missing Wiki
destination with the user before writing either artifact.

**Reading note → slides.** When the user supplies a reading note they have already
written, treat it as the authoritative framework: it fixes the argument, the emphasis,
and often the symbol names. Build the deck to its structure rather than imposing the
default 7-frame skeleton. This direction still requires the source and destination
checks above. Read the original to verify and retain supporting excerpts/locators
for each paper-derived claim, including claims already paraphrased in the note.
Also fill gaps: equations the note names but does not write out, figure panels it
references, and results it mentions without numbers.

The note governs structure, not exceptions to source access or evidence comments.
If its structure conflicts with the skeleton in `SKILL.md`, the note wins.
