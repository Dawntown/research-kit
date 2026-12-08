# Documents, Figures, References, Code Style, Writing

## Rule 9. Documents and figures

- Jupyter notebooks are for exploration; Markdown is for notes and records. Do not keep two copies of one analysis.
- A tutorial on an external tool (a simulator, package or method someone else wrote) goes in `tutorials/tut-<slug>/`, where `<slug>` names the tool (`tut-dyngen`). It is tracked, reruns end to end from a clean checkout, writes scratch output to a temporary directory, and states which claims come from the tool's source and which from the run. Idea-specific analysis stays in `ideas/<slug>/`.
- Generate figures by script from saved tables, never from hand-typed values. Each panel table includes the plotted values and any fitted/reference markers or annotations. Provide a way to replot from those tracked tables without ignored run logs or rerunning fits; test that path separately from table extraction. Where the table and image live: rule 8, [execution.md](execution.md).
- Plot with `refs/myplotoolkits` (bootstrap on a fresh clone via `bash scripts/bootstrap_refs.sh`, and consult `refs/myplotoolkits/AI_QUICK_REFERENCE.md` for API/palette reference). Do not install it: prepend `<repo>/refs/myplotoolkits/src` to `sys.path` in the plotting script itself, then `import plotoolkits as ptk`. If the import fails, stop and tell the user the path is missing — `refs/` is untracked, so a fresh clone may not have it.
- Default `ptk.context("journal", palette="good_start")`; `conference`, `report`, `presentation`, `notebook` switch size and font for their target. Palettes: `good_start` or `tol_light` for categories, `Purples` sequential, `vlag` for signed effects. Use the package's existing palette, font and figure specifications; if a needed style is missing, report the missing capability and follow the adapter-only integration rule in [data.md](data.md#rule-15-libraries), keeping the downloaded package unchanged.
- Cite sources checked by DOI, PMID or a stable publication URL, inline in pandoc form: `[@key]`, or `[@a; @b]` for several. No bare DOIs and no hand-typed reference lists.
- Use Zotero's Better BibTeX `citationKey` verbatim (e.g. `wangRegVeloGeneregulatoryinformedDynamics`, `weilerCellRankUnifiedFate2024`), matching the title, authors and DOI/PMID or publication URL to the cited version. Keep the same key in the root `references.bib` and inline citations; if an item is missing from Zotero, retain its existing key and report it rather than inventing a replacement.
- Every key has an entry with a `doi`, `pmid` or stable publication `url` in the root `references.bib`; create it with the first citation.
- Obtain the paper's original text through rule 10 before explaining or citing its scientific claims, and read the passages that support them. Titles, author lists, journal names, abstracts and search snippets do not replace the required original PDF or full-article HTML.
- Support paper-specific claims about methods, data, results, definitions, equations and interpretations with source text actually read. Metadata identifies a paper; it does not establish its scientific claims.
- Put supporting citations at the end of the paragraph when they support the whole paragraph; split paragraphs or place citations next to claims when the support differs. A citation must support the attached claim, and each paper in a comparison needs its own evidence; never transfer one paper's methods or results to another.
- In ordinary explanatory prose, identify papers by verified author and year, adding a short title or version when needed; use the title if the author is missing and `n.d.` if the year is missing. Keep exact Zotero keys in Pandoc citations and technical records, and do not use internal item IDs as paper names.
- Quote only when the exact wording helps answer the question, copy the verified passage verbatim in its original language, and attach a source citation with a locator only if verified. Reserve `>` blockquotes for original source text; put translations and interpretations outside the quote and explain what the passage supports, implies or leaves unresolved.
- Render with `pandoc FILE.md --citeproc --bibliography=references.bib -o FILE.pdf`. A key missing from the bib shows as `(key?)` with a warning.
- Never report a result that was not run.
- Advisor-facing weekly report decks follow the `weekly-report` skill. Keep at most one weekly report per ISO week (Monday–Sunday), named `weekly_report_<YYYY-MM-DD>.tex` with matching `\date{<YYYY-MM-DD>}` stamped with that week's ending Sunday; apply all mid-week updates in place to that file instead of starting a new `.tex`. After every successful `pdflatex -synctex=1` + `biber` compilation, delete LaTeX auxiliary files (`.aux`, `.bbl`, `.bcf`, `.blg`, `.log`, `.nav`, `.out`, `.run.xml`, `.snm`, `.toc`, `.vrb`, `.fls`, `.fdb_latexmk`, `.lof`, `.lot`), keeping `.tex`, compiled `.pdf`, `.synctex.gz` (for SyncTeX bidirectional navigation; `*.synctex.gz` stays gitignored), figures, and required theme/script inputs. Compiled deck PDFs (`**/slides/*.pdf`) and report figure outputs (`ideas/*/report/figs/`) are gitignored; keep `.tex` sources and figure-generating scripts (outside `report/figs/`) tracked, and source empirical numbers from tracked `exp-NN/figs/` tables or `result.md`. Every slide containing a plot must explicitly define both its x-axis and y-axis (including categorical tick labels, symbols, and units) in concise text, a key, or `\slidenote{...}`; if crowded, paginate onto sequential slides (`result-Xa`, `result-Xb`) keeping the same single message grouped together. Avoid walls of text on any slide: shorten prose or use compact tables, and whenever dense text is unavoidable, include a visual schematic (`paper-arch-figure` routing conceptual/architecture diagrams to `drawio-academic-skills` or a mathtext vector script; `diagram-design` only on explicit user trigger for result diagrams). All schematic text must render subscripts, superscripts, bold vectors, and Greek units via LaTeX/MathJax/mathtext (never bare ASCII `A_b`, `C^d`, `um`, `->`). Whenever a report introduces any newly added external model (foundation backbone, external baseline, or adapted literature method), include a dedicated Appendix slide covering its target problem, network architecture, training data, training objective/loss, and exact adaptation/role plus citation: follow `paper-arch-figure` to search the original paper or official repository for an architecture diagram first (caching downloaded originals in `refs/tmp/` per rule 10) and include it with provenance, or draw a clean schematic when none exists, paired with a compact 5-row spec table rather than prose paragraphs.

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
- Source-audit locators must survive task archiving. Identify the Trellis task ID and research filename; `.trellis/tasks/<task>/...` alone is insufficient because archive moves it. Before archiving, search scoped Markdown for the active prefix and replace sole active locators with task/record identities or verified final archive paths. Dated historical audit locators may remain unchanged.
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
- Follow the claim and calculation rules in [rigor.md](rigor.md#rule-1-claim-level). Put each condition or limitation in the sentence making the claim it qualifies, rather than appending a generic caveat paragraph; retain any substantive limitations or rival explanations required by the document.
- Mark required missing fields as `[TODO: missing detail]`; use `not reported` for absent source information and `not run` for work not executed. A labeled guess does not fill an evidence gap.
- Use equations when they make the hypothesis or reasoning more precise, define symbols at first use, and explain the relation in plain language. Use `$...$` and `$$...$$`, with `\mathbf` for matrices; include derivation steps when the conclusion depends on them.
- Use tables for structured comparisons when they clarify the decision, and diagrams only when they make supported relationships easier to understand. Scientific figures still follow rule 9.
- Text in `ideas/<slug>/paper/` follows the `nature-writing` skill for manuscript structure and style, together with the evidence rules above. Install it when the first paper starts: `npx skills add Yuan1z0825/nature-skills@nature-writing`.
