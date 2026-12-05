# Notation and prose conventions

Read this before writing any equation or prose into a deck.

## Mathematical notation

Dimensionality decides the typesetting; case decides the role within it. The goal is
that a reader can tell what an object *is* from how it is written.

| Object | Notation | Example |
|---|---|---|
| n-D matrix / tensor | uppercase Latin in `\mathbf{}` | `\mathbf{A}`, `\mathbf{W}`, `\mathbf{L}` |
| Element of a matrix | plain uppercase with indices | `A_{i,j}` is entry $(i,j)$ of `\mathbf{A}` |
| Vector extracted from a matrix | uppercase Latin in `\bm{}` with an index | `\bm{A}_{\cdot,j}` is column $j$ of `\mathbf{A}` |
| Vector | lowercase Latin in `\bm{}` | `\bm{x}`, `\bm{z}`, `\bm{h}^{(n)}` |
| Scalar | plain lowercase | `n`, `d`, `\beta_t` |
| Parameters | Greek, wrapped in `\paramp{}` when learned | `f^{\text{enc}}_{\paramp{\bm{\theta}}}` |
| Sets of indices / models / elements | `\mathcal{}` | `\mathcal{C}`, `\mathcal{M}`, `(\mathcal{G},\mathcal{E})` |
| Random variable | uppercase, regardless of the object's usual case | `X`, `X_i` — a realization is `x`, `x_i` |

The same symbol keeps its role across the whole deck: if `\mathbf{A}` is a matrix, then
`\bm{A}_{\cdot,j}` and `A_{i,j}` are how that matrix is indexed — never a different
object. Introducing `\mathbf{A}` early and later writing a bare `\bm{A}` for something
else is the most common way a deck becomes unreadable.

### Random variables override the case rule

Case normally follows dimensionality, but **a random variable is uppercase whatever its
dimensionality**. When emphasis matters, the case contrast should be visible in a single
expression so the reader can see which is the variable and which is the value:

$$p(X_i = x_i), \qquad \mathbb{E}[X], \quad \text{but } \mathbb{E}[x] \text{ is a mistake}$$

This applies where generation or sampling is the point — `\bm{X}_t` in a diffusion
process, `X \sim p_\theta(X)`. Where a symbol is just a data array with no distributional
role, the plain dimensionality rule stands.

The trap is inconsistency within one deck: writing `X` for the random variable on the
model frame and `x` for the same object on the results frame reads as two different
things. Fix the choice when the symbol is introduced.

Parameter colouring follows the bundled template: `\paramp{}` (purple) marks learned or
free parameters, `\paramy{}` (gold) marks the quantity being estimated. A reader should
be able to scan a frame and see what the model is fitting versus what it is given.

**Watch for inherited mistakes.** Existing decks can use `\bm{}` for matrices as
well as vectors. When borrowing frames, follow these rules rather than copying
inconsistent notation. Project-specific examples are in `project-conventions.md`.

## Prose: use the paper's own words

For **motivation** and **results**, use brief attributed quotations when exact wording
matters; otherwise paraphrase faithfully. Keep the paper's precise claim and evidence
boundary. Published and preprint wording both need checking against the results.

**Original wording in comments is required even when the visible prose is
paraphrased or translated.** For each paper-derived claim in a deck or reading note,
place a brief exact supporting excerpt adjacent to the claim in a source comment.
This also applies to titles or goldboxes that state the paper's findings. Include
the citation key or DOI plus a PDF page, section/paragraph, or figure-panel locator.
Keep the excerpt in its original language so the user can search the paper for it.
Use the PDF's page index when printed numbering differs, and identify which one it
is. For synthesis from multiple passages, retain each relevant excerpt and locator.

In `.tex`, prefix every line of the evidence comment with `%`:

```latex
% Source: <citation key or DOI>; PDF p. <page>; Results, <paragraph / figure>.
% Original: "<brief exact wording copied from the paper>"
\item <faithful paraphrase or translation> \supcf{key}
```

In Markdown reading notes, use an adjacent HTML comment:

```markdown
<faithful paraphrase or translation>
<!-- Source: <citation key or DOI>; PDF p. <page>; <section / figure>.
Original: "<brief exact wording copied from the paper>"
-->
```

Evidence comments supplement visible citations. Copy excerpts from the readable
original, not from memory or an invented reconstruction; keep them brief and
within applicable source limits. Preserve wording exactly and mark omissions.
Mark presenter inferences separately from author claims and retain their supporting
passages without presenting the inference itself as an author quotation.

- Pull the motivation from the abstract and introduction; pull results from the
  results-section topic sentences.
- Keep quotes brief and within applicable source limits. Preserve exact wording;
  mark omissions with ellipses without changing meaning.
- Attribute with a `\supcf{key}` citation or an explicit author/source label.
  Italics can mark verbatim wording but do not replace attribution.

This makes provenance visible in review: the user can see at a glance which sentences
are the authors' and which are the presenter's framing. Where the deck adds an
interpretation the paper does not make, that goes in the goldbox or a
`bluevertblock`, not in the quoted bullet.

## Prose: edit directly or use optional humanizer skills

After drafting, edit slide prose and notes for direct, specific language. If the
appropriate humanizer skill is installed, it can assist:

- **English** → `humanizer`
- **Chinese** → `humanizer-zh`

Both are editing skills that detect inflated symbolism, promotional language,
superficial `-ing` analyses, vague attribution, em-dash overuse, rule-of-three
constructions, and AI vocabulary.

Without those skills, apply this checklist directly: use concrete subjects and
verbs; remove promotional/filler phrasing; name baselines, quantities, and evidence
instead of vague praise; keep one claim per bullet; preserve caveats. Keep the
draft short rather than turning provisional wording into polished paragraphs.

**Scope it to prose only.** Neither skill knows LaTeX. Pointed at a whole `.tex` file
they may rewrite `\textbf{}` wrappers, "fix" an equation as though it were a sentence,
or strip a citation. Apply them to:

- goldbox and `bluevertblock` text,
- bullet prose,
- the reading note in Markdown.

Preserve original-evidence comments, verbatim quotations, equations, macro names,
`\supcf{}` citations, and anything inside math mode. Edit frame titles only for
their argument and clarity, retaining their evidence comments.

The cheapest way to do this reliably is to draft prose in the Markdown reading note
first, humanize there, then lift the polished sentences into the `.tex`.
