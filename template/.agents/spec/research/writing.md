# Documents, Figures, References, Code Style, Writing

## Rule 9. Documents and figures

- Jupyter notebooks are for exploration; Markdown is for notes and records. Do not keep two copies of one analysis.
- A tutorial or module reproduction on an external tool, anchor model, or mathematical building block goes in `tutorials/tut-<slug>/`, where `<slug>` names the tool or module (`tut-dyngen`, `tut-cytobridge-wfr`). It runs in the root `environment.yml`, is tracked, reruns end to end from a clean checkout, writes scratch output to a temporary directory, keeps `refs/` untouched, and states which claims come from the upstream source and which from the run. Idea-specific analysis stays in `ideas/<slug>/`.
- Generate figures by script from saved tables, never from hand-typed values. Alongside scalar summary charts, pair empirical analyses with intuitive visualizations on raw or minimally processed data (e.g., raw counts / `log1p` distributions, observed-vs-predicted scatters, `obsm["spatial"]` maps, trajectories, or UMAP / t-SNE / model latent-space projections that convey an intuitive impression of the data). Each panel table includes the plotted values and any fitted/reference markers or annotations. Provide a way to replot from those tracked tables without ignored run logs or rerunning fits; test that path separately from table extraction. Where the table and image live: rule 8, [execution.md](execution.md).
- Plot with `refs/myplotoolkits` (bootstrap on a fresh clone via `bash scripts/bootstrap_refs.sh`, and consult `refs/myplotoolkits/AI_QUICK_REFERENCE.md` for API/palette reference). Do not install it: prepend `<repo>/refs/myplotoolkits/src` to `sys.path` in the plotting script itself, then `import plotoolkits as ptk`. If the import fails, stop and tell the user the path is missing — `refs/` is untracked, so a fresh clone may not have it.
- Default `ptk.context("journal", palette="good_start")`; `conference`, `report`, `presentation`, `notebook` switch size and font for their target. Palettes: `good_start` or `tol_light` for categories, `Purples` sequential, `vlag` for signed effects. Use the package's existing palette, font and figure specifications; if a needed style is missing, report the missing capability and follow the adapter-only integration rule in [data.md](data.md#rule-15-libraries), keeping the downloaded package unchanged.
- Cite sources checked by DOI, PMID or a stable publication URL, inline in pandoc form: `[@key]`, or `[@a; @b]` for several. No bare DOIs and no hand-typed reference lists.
- Use Zotero's Better BibTeX `citationKey` verbatim (e.g. `wangRegVeloGeneregulatoryinformedDynamics`, `weilerCellRankUnifiedFate2024`), matching the title, authors and DOI/PMID or publication URL to the cited version. Keep the same key in the root `references.bib` and inline citations; if an item is missing from Zotero, retain its existing key and report it rather than inventing a replacement.
- Every key has an entry with a `doi`, `pmid` or stable publication `url` in the root `references.bib`; create it with the first citation. `surveys/`, `proposals/`, `tutorials/`, and `ideas/` (including `deep-research` and `researchwrite` outputs) all share this single root `references.bib` — do not create separate sub-folder `.bib` files.
- Obtain the paper's original text through rule 10 before explaining or citing its scientific claims, and read the passages that support them. Titles, author lists, journal names, abstracts and search snippets do not replace the required original PDF or full-article HTML. In broad `surveys/`, secondary landscape entries may cite verified passages/metadata with explicit provenance, whereas **anchor papers** driving mathematical formulations, taxonomy boundaries, or proposal failure-mode claims require full-text inspection (plus unmodified `refs/<repo>/` source inspection whenever code behavior is claimed).
- Support paper-specific claims about methods, data, results, definitions, equations and interpretations with source text actually read. Metadata identifies a paper; it does not establish its scientific claims.
- Put supporting citations at the end of the paragraph when they support the whole paragraph; split paragraphs or place citations next to claims when the support differs. A citation must support the attached claim, and each paper in a comparison needs its own evidence; never transfer one paper's methods or results to another.
- In ordinary explanatory prose, identify papers by verified author and year, adding a short title or version when needed; use the title if the author is missing and `n.d.` if the year is missing. Keep exact Zotero keys in Pandoc citations and technical records, and do not use internal item IDs as paper names.
- Quote only when the exact wording helps answer the question, copy the verified passage verbatim in its original language, and attach a source citation with a locator only if verified. Reserve `>` blockquotes for original source text; put translations and interpretations outside the quote and explain what the passage supports, implies or leaves unresolved.
- Render with `pandoc FILE.md --citeproc --bibliography=references.bib -o FILE.pdf`. A key missing from the bib shows as `(key?)` with a warning.
- Never report a result that was not run.
- Advisor-facing weekly report decks live in `ideas/<slug>/report/weekly_report_<YYYY-MM-DD>.tex` (one per ISO week stamped with the ending Sunday, updated in place mid-week) and follow `.agents/skills/weekly-report/SKILL.md`. Source empirical numbers from tracked `exp-NN/figs/` tables or `result.md`, lay out Result frames on demand around one message per slide (placing panels/tables side by side only when direct visual comparison requires it), define metrics and plot axes before or alongside reported values, and delete LaTeX auxiliary files after `pdflatex -synctex=1` + `biber` builds while keeping `.synctex.gz`.

## Rule 10. References folder

`refs/` holds original external sources and is gitignored. All downloaded files and cloned checkouts are immutable after acquisition: do not edit, patch, reformat, overwrite or replace them.

1. Search the local Zotero libraries first, matching title, authors, DOI or arXiv ID and the cited publication version. Inspect local PDF or full-article HTML attachments and use that original as the primary source; a metadata-only item or note is not a local original, and a failed Zotero lookup must be reported rather than treated as absence.
2. If a local original exists but cannot be opened or read, report the access or file problem instead of treating the paper as absent or silently replacing it with a web version. Readable text extracted from the identified local attachment may be used to inspect its passages.
3. If Zotero has no local original, reuse a matching original already in `refs/`; only when no local original is available, fetch it from the primary publication or preprint source and download the PDF or full-article HTML to `refs/tmp/`. Check that the saved file opens, contains the original article and matches the identified version; record its source URL and version in the existing research record.
4. Clone original reference code into `refs/<repo>/` and record the repository URL and checked-out commit or tag in the existing research record. Inspect a matching existing checkout before cloning; preserve it without automatic pulls, replacement or edits.
5. If network restrictions prevent a download or clone, tell the user which source is unavailable, its URL and the exact intended destination under `refs/tmp/` or `refs/<repo>/`, so the user can place it there. Mark the original as unavailable until it is present and inspected; do not substitute metadata or claim to have read it.

- Agents may add the downloads and clones above, but must preserve existing source files and checkouts. Save extracted text, converted data and runtime outputs separately, following the data and output layout rules; create acquisition folders only when needed, and treat cloning separately from installing dependencies or executing code.
- Import or promote papers and attachments into Zotero only on the user's explicit request. Judging a paper important, downloading it, or needing a citation key does not authorize a Zotero write.
- Integrate an external repository through a project-owned adapter in `exp-NN/lib/`, following rule 15 ([data.md](data.md#rule-15-libraries)). The adapter calls the original API or CLI and converts inputs or outputs; keep upstream code in place, including packages such as `refs/myplotoolkits`.
- A cited paper or repository needs a `references.bib` entry and inspected source content supporting the claim. Cite by `[@key]`; a `refs/` file path is a local locator, not a citation.
- A fresh clone of this project lacks `refs/`; reacquire needed originals through this sequence or ask the user to supply sources that cannot be fetched.

## Rule 11. Code style

Minimalist.

- Write the smallest implementation that does the job. No speculative features, defensive fallbacks, or abstractions for a single use.
- Keep functions short, doing one thing, with names that say what they do. Prefix internal helpers with `_`.
- Describe each function in one line. Add array shapes only when they are not obvious. No Args/Returns blocks.
- Comment only non-obvious scientific or implementation decisions.
- Follow PEP 8. No mandatory formatter.

```python
def cpm(counts):
    """Counts per million per cell. [n_cells, n_genes] -> same shape."""
    return counts / counts.sum(axis=1, keepdims=True) * 1e6
```

## Rule 12. Writing

Keep documents concise, concrete and complete enough to assess the claim or reproduce the work. There are no fixed document line, sentence, list-item or formula counts; remove repetition and filler, not necessary evidence or reasoning.

- Use the sections in the template. Add detail where the reader needs it to understand the question, verify evidence or carry out the next action; do not add generic summaries, changelogs or new files.
- Lead with the conclusion or the next action. Name the system, data, operation, comparison and observable outcome where relevant; prefer "compare held-out perturbation error against baseline X" to "explore robust generalization".
- Write in your own words and use calibrated verbs (`show`, `suggest`, `may`) that match the evidence. Avoid abstract promises, promotional wording and paraphrase that merely repeats a source without explaining its relevance.
- Follow the claim and calculation rules in [rigor.md](rigor.md#rule-1-claim-level). Before reporting any evaluation metric in `plan.md`, `result.md`, slides, or `paper/`, state what the metric computes (granularity, direction $\uparrow/\downarrow$, null/baseline reference) and give an intuitive plain-language explanation of what property it evaluates. Put each condition or limitation in the sentence making the claim it qualifies, rather than appending a generic caveat paragraph; retain any substantive limitations or rival explanations required by the document.
- Mark required missing fields as `[TODO: missing detail]`; use `not reported` for absent source information and `not run` for work not executed. A labeled guess does not fill an evidence gap.
- Use equations when they make the hypothesis or reasoning more precise, define symbols at first use, and explain the relation in plain language. Use `$...$` and `$$...$$`, with `\mathbf` for matrices; include derivation steps when the conclusion depends on them.
- Use tables for structured comparisons when they clarify the decision, and diagrams only when they make supported relationships easier to understand. Empirical data plots follow rule 9 (`refs/myplotoolkits` from saved tables); model architecture diagrams and overall conceptual figures follow `.agents/skills/paper-arch-figure/SKILL.md` using the host agent's built-in image-generation skill (with tracked `.prompt.md` and `matplotlib` vector fallback when unavailable).
- Upstream stage routing (keep all outputs inside the repo rather than external `~/Documents/` or `<outputs>/` folders):
  - Domain surveys (`surveys/<slug>/survey.md`) use `templates/survey.md`, or `.agents/skills/deep-research/SKILL.md` for ledgered multi-source reviews (writing `sources.jsonl`, `evidence.jsonl`, `claims.jsonl`, and reports directly inside `surveys/<slug>/`).
  - Single-paper deep-reading cards (`surveys/<slug>/cards/` or `proposals/<slug>/cards/`) follow `.agents/skills/nature-paper-card/SKILL.md`.
  - Candidate research proposals (`proposals/<slug>/proposal.md`) use `templates/proposal.md` for lightweight framing, or `.agents/skills/researchwrite/SKILL.md` (writing foundation files, drafts, QA logs, and exports directly inside `proposals/<slug>/`) for full proposal-first packages.
- Text in `ideas/<slug>/paper/` and standalone review manuscripts in `surveys/<slug>/paper/` follow the bundled `.agents/skills/nature-writing/SKILL.md` (backed by `.agents/skills/nature-shared/`) for manuscript structure and style, together with the evidence and metric-explanation rules above.
