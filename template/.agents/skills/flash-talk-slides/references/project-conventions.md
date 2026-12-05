# PerturbSDE-paper conventions

Use this profile only for PerturbSDE-paper. Check local files before applying it;
a copied installation can be used in an unrelated project.

- New decks: `slides/flash/<short>.tex`, self-contained with local CUHK assets.
- Paper PDF, extracted text, and cropped panels: `figcodes/figs/<short>/`.
- Bibliography: project-root `ref.bib`; pass its actual path to the scaffold.
- Author: Xiaocheng Zhou. Bundled theme/affiliation: Statistics and Data Science,
  The Chinese University of Hong Kong.
- The established local reading-note vault is
  `~/manuscripts/Xiaocheng-Wiki/references/<slug>.md`. When Xiaocheng-Wiki exists,
  write there normally, following its instructions and schema. Report the full
  resolved note path before writing and at handoff. If the vault is missing or
  inaccessible, report the checked path and pause until the user chooses the note
  destination; do not silently fall back to the deck's folder or create a new vault.
- Inspect `compile.sh` before using it. From the project root:
  `bash compile.sh slides/flash/<short>.tex`. This repository utility is not a
  bundled dependency. The manual biber sequence in `SKILL.md` works without it.
- Older `slides/flash_slides*.tex` use `slides/methods/` and shared
  `slides/preamble.tex`. Preserve existing decks when revising them; new decks use
  the self-contained layout.
- Neighbouring decks and `phd-thesis/talk/ddgi_main.tex`, when present, can suggest
  tone or structure. Their notation varies; follow `notation-and-prose.md`.
- Reuse relevant `slides/techniques/` frames, when present, by copying them after
  `\appendix`, without a `\section{Backup}` header.
