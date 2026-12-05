# Deck conventions: frame-by-frame content patterns

Read this when planning what goes on each frame. It covers the argument each frame
makes, the equation style, and how to choose appendix material.

## Contents

- [What the audience already knows](#what-the-audience-already-knows)
- [Frame 1: big picture](#frame-1-big-picture)
- [Frame 2: data format](#frame-2-data-format)
- [Frame 3: model structure](#frame-3-model-structure)
- [Frame 4: model output](#frame-4-model-output)
- [Frame 5: biological question](#frame-5-biological-question)
- [Frame 6: key results](#frame-6-key-results)
- [Frame 7: take-away](#frame-7-take-away)
- [Appendix selection](#appendix-selection)
- [Equation style](#equation-style)
- [Claims discipline](#claims-discipline)

## What the audience already knows

PhD-level statistics, ML, and computational biology. Assume fluency in: VAEs and
ELBO, attention and transformers, GNNs and message passing, diffusion and flow
matching, optimal transport, single-cell and spatial/temporal omics, histological
imaging.

Never spend a frame on any of it. If a frame's goldbox would be common knowledge to
this audience, the frame is dead weight -- cut it or fold it into a clause.

The corollary matters more than the rule: **the slides should be dense with what is
specific to this paper.** Because the background is shared, a 6-minute talk can carry
real mathematical content. Do not pad with motivation the audience does not need.

## Frame 1: big picture

The problem, in one frame. What is being predicted or estimated, from what, and why
the obvious approach fails. The failure mode of the naive approach is usually the
sharpest way in: it states the problem and justifies the paper's existence at once.

Titles like `Motivation: are spatial foundation models actually spatial?` or
`Challenge: the pre-transition state of a target cell is unobserved` do this well --
each names the tension.

One figure or one small diagram. Goldbox states the gap.

## Frame 2: data format

What goes in, as tensors and dimensions. Be concrete:

$$\mathbf{X}_c \in \mathbb{R}_+^{C \times G}, \qquad c = 1,\dots,N \text{ conditions}$$

Say what the indices mean and what each observation is. This frame is short and
unglamorous but it is what lets every later frame be terse -- once shapes are fixed,
the model frame can be written almost purely as formulas.

Put the experimental-design figure here if the paper has one (a schematic of the assay,
not a results panel).

## Frame 3: model structure

The core idea, in the fewest equations that pin it down. Typically one or two display
equations: the generative or encoder form, plus the loss or objective. Anything that is
standard machinery (an ELBO, a softmax attention, a GNN aggregation) can be named
rather than written out.

Pair the math with the architecture figure. Two columns, math left, figure right, is
the workhorse layout.

If the paper's novelty is architectural, show the one operation that is new and say
which standard components it replaces. If it is statistical, show the estimator and
name the assumption it rests on.

## Frame 4: model output

What is emitted, what shape it has, and how a reader should interpret one number from
it. This frame is often skipped and should not be: without it, the results frame shows
plots whose axes the audience cannot map back to the model.

State the output object and its dimensions, then one sentence on interpretation
("$\rho_m$ is the Spearman correlation between feature $m$'s activation and the
reference spatial measure, so large $|\rho_m|$ means the feature tracks that axis").

## Frame 5: biological question

The question this method buys you, asked the way a biologist would ask it, followed by
what the model actually answers. This is where you connect the statistics to the
biology -- it is the frame that makes the talk worth attending for an experimentalist
in the room.

Keep it to one question and one figure. If the paper has multiple applications, pick
the one with the strongest validation.

## Frame 6: key results

The one or two panels that decide the paper. Resist listing every benchmark. Ask: if
the audience remembers one plot, which one is it? Usually that is the comparison
against the strongest baseline on the hardest split, or the validation that is
independent of the training data.

The goldbox here should be the *careful* version of the claim. If the authors claim
more than the panel shows, state what the panel shows. Example of a good one:
"Novae is the strongest SFM, but not stronger than PCA" -- it reports the result and
its limit in one line.

Include the limitations box when the result has a known confound (unmatched
comparison arms, a baseline derived from the same data, a reference measure that is
not ground truth).

## Frame 7: take-away

Three numbered claims, then one design implication, then a limitations box. The
implication is forward-looking: what should the next method do differently.

The final goldbox is the single sentence worth remembering. It should be sayable from
memory without the slide, because that is the line that survives the session.

## Appendix selection

Hard cap 5 frames. Criteria for what belongs:

- **Background worth learning but slow to derive on stage.** A DDIM reverse-step
  derivation, an OT or Schrödinger-bridge formulation, a graph-theoretic prerequisite
  (feedback vertex sets), a causal-inference assumption (do-calculus, backdoor
  adjustment).
- **Ablations and secondary benchmarks** that a questioner might ask about.
- **Alternative derivations or parameter choices** the paper reports but does not
  feature.

Do not put there: anything the main talk needs, or anything the audience already knows.
Appendix frames are excluded from the timing budget but are part of the file, so they
should be self-contained and readable without narration.

The repo's `slides/techniques/` files (OT, DDPM, causal concepts, hypergraphs) are
good models for appendix frame style. Reuse an existing technique file by copying the
relevant frames after the deck's `\appendix` rather than re-deriving them. Omit a
`\section{Backup}` header so it does not repeat across appendix pages.

## Equation style

Intuitive and few. Show the object the method is built from and the one identity that
makes it work.

- Colour the learned parameters and the estimated quantity so the eye can track them
  across frames: `\paramp{}` purple for learned, `\paramy{}` gold for estimated.
- Use `gather*` / `align*` for display math; inline `$...$` in bullets.
- Name standard components instead of expanding them: "a $\beta$-VAE" rather than the
  full ELBO derivation.
- If a derivation needs more than three lines, it goes in the appendix.
- Define every symbol the first time it appears on a frame. An undefined $\rho_m$ the
  audience has to reconstruct costs more attention than the equation saved.

## Claims discipline

For every paper-derived claim, retain a brief exact supporting passage and source
locator in adjacent comments even when the visible claim is paraphrased or
translated. Follow `notation-and-prose.md` for LaTeX and Markdown comment formats.

The talk should not claim more than the paper establishes. Where the paper's framing
outruns its evidence, say so on the slide -- a limitations box, or a carefully worded
goldbox.

Keep three things separate when they differ:

1. **What the authors claim.**
2. **What the presenter infers.**
3. **What remains unestablished.**

Flag the frames where these diverge in the hand-off message so the user can decide how
to present it. This is the highest-value thing the skill does beyond formatting: a
flash talk that overclaims is worse than one that hedges precisely.
