# Host-Agent Built-in Image Generation & Prompt Spec

Use this workflow whenever creating or revising a **model architecture diagram**
or **overall conceptual / big-picture method overview figure**.

## 1. Tracked Prompt Spec (`<figdir>/<stem>.prompt.md`)

Always write `<figdir>/<stem>.prompt.md` **before** calling the image generator
(or before running the `matplotlib` fallback on hosts without built-in image
generation). Keeping `<stem>.prompt.md` tracked in Git preserves full
reproducibility even when `<figdir>/<stem>.png` is gitignored.

Required fields in `<figdir>/<stem>.prompt.md`:

```markdown
# Figure Spec: <stem>

- **Target file:** `<figdir>/<stem>.png`
- **Role:** `model-architecture` | `conceptual-overview`
- **Aspect ratio:** `16:9` (or `3:2` / `4:3` for two-column slide layout)
- **Reading path:** `left-to-right` | `top-to-bottom`
- **One-sentence message:** <the single takeaway the reader must grasp>

## Module & Arrow Inventory
- Input: ...
- Core blocks: ...
- Output / Supervision: ...
- Directed connections: `<A> -> <B> (<short label>)`, ...

## Verbatim Labels (Allowlist — <= 12 short labels, <= 5 words each)
1. "..."
2. "..."

## Prompt
<structured prompt sent to the host agent's built-in image generator>
```

## 2. Host-Agent Dispatch Rules

Detect the active host environment and pick the single matching path:

| Host / Agent | Built-in capability | Action & output path |
|---|---|---|
| **Antigravity (CLI / App / IDE)** | Built-in `image-generator` subagent (Nano Banana) | Call `invoke_subagent` (`TypeName: "image-generator"`) with the structured prompt and save/copy the selected image to `<figdir>/<stem>.png`. |
| **Codex** | Built-in `$imagegen` (`image_gen` tool) | Use the built-in `image_gen` tool with `Use case: scientific-educational` or `infographic-diagram`. Copy the chosen output from `$CODEX_HOME/generated_images/...` to `<figdir>/<stem>.png` (never leave project assets only in `$CODEX_HOME`). Stay on built-in `image_gen`; do not switch to CLI/API fallback without explicit user confirmation. |
| **Other host with native image-gen** | Native built-in image generation tool | Call the native built-in image tool and save `<figdir>/<stem>.png`. |
| **No built-in image-gen (Claude Code, Cursor, ZCode, Copilot)** | None built in | Keep `<figdir>/<stem>.prompt.md`, write a reproducible Python `matplotlib` script outside `figs/` (e.g., `report/make_figs.py` or `scripts/plot_workflow.py`) exporting `<figdir>/<stem>.svg` + `<figdir>/<stem>.pdf`, and note at handoff that `<stem>.prompt.md` can be rendered in Antigravity or Codex. |

## 3. Publication Style & Label Safety Constraints

- **Canvas & medium:** pure solid white `#FFFFFF` background, flat 2D scientific
  publication vector-illustration style (Nature / Cell / NeurIPS schematic),
  clean rounded rectangles, crisp `1–1.5 px` borders, generous whitespace, and an
  unambiguous `left-to-right` or `top-to-bottom` reading flow.
- **Restrained semantic palette** (aligned with CUHK Beamer & `myplotoolkits`):
  - Input / data / context blocks: muted slate-blue (`#2D6FB1` border, `#EEF4FA` fill)
  - Core learned modules / encoders / mechanisms: CUHK purple (`#750F6D` border, `#F6ECF5` fill)
  - Predicted / estimated outputs / objectives: warm gold (`#DDA300` border, `#FDF7E6` fill)
  - Neutral connectors & labels: dark charcoal (`#23232A`)
- **Label budget:** keep at most 8–12 short plain-English labels (each <= 3–5 words)
  from the Verbatim Labels allowlist.
- **No dense LaTeX inside raster prompts:** put multi-symbol equations, Greek
  parameters, subscripts/superscripts, and loss definitions in the adjacent
  Beamer slide or manuscript text. Never write literal `\mathbf{...}`,
  `\boldsymbol{...}`, or raw ASCII `A_b`, `C^d`, `->` inside image-gen text
  labels; at most use clean single-letter tokens (`X`, `Z`, `Y`) alongside plain
  English names.
- **Exclude:** 3D sci-fi glow, dark backgrounds, decorative stock icons,
  watermarks, fabricated numbers, or unverified claims.

## 4. Prompt Templates

### Template A: Model Architecture Diagram (`model-architecture`)

```text
Style: Clean flat 2D scientific paper architecture schematic on a pure solid white (#FFFFFF) background, crisp vector-like geometric boxes, thin dark-charcoal (#23232A) arrows, generous padding, high legibility, publication-ready Nature/NeurIPS diagram aesthetic.
Reading flow: Left to right across three clear stages (Inputs -> Core Model -> Outputs & Objectives).
Color palette: Muted slate-blue (#2D6FB1 / #EEF4FA) for inputs, deep purple (#750F6D / #F6ECF5) for core learned neural modules, warm gold (#DDA300 / #FDF7E6) for estimated outputs and objectives, charcoal (#23232A) typography.
Layout & modules:
- Left input stage: [list input modalities/tensors and compact shape boxes]
- Center model stage: [list encoder, attention/graph/SDE blocks, fusion connections, and skip/conditioning arrows]
- Right output stage: [list predicted targets and training objective boxes]
Exact verbatim text labels (render cleanly in sans-serif, no extra words):
- "[Label 1]"
- "[Label 2]"
Constraints: Pure white background, crisp horizontal/orthogonal alignment, no overlapping arrows, no 3D shading, no glow, no decorative icons, no fabricated numbers, no raw LaTeX backslashes, no watermark.
```

### Template B: Overall Conceptual / Big-Picture Overview (`conceptual-overview`)

```text
Style: Clean flat 2D scientific conceptual overview diagram on a pure solid white (#FFFFFF) background, publication-grade Nature Methods / Cell graphical overview aesthetic, uncluttered panels, crisp vector-style shapes and directional arrows.
Reading flow: Left to right (or top to bottom) illustrating the scientific problem, core conceptual insight, and downstream capability.
Color palette: Muted slate-blue (#2D6FB1 / #EEF4FA) for biological/data context, deep purple (#750F6D / #F6ECF5) for the proposed mechanism, warm gold (#DDA300 / #FDF7E6) for validated biological readout, charcoal (#23232A) labels.
Panels & flow:
- Panel 1 (Context / Challenge): [describe visual motif and arrow]
- Panel 2 (Core Idea / Mechanism): [describe how the method bridges the gap]
- Panel 3 (Outcome / Insight): [describe downstream readout or decision]
Exact verbatim text labels (render cleanly in sans-serif, no extra words):
- "[Label 1]"
- "[Label 2]"
Constraints: Pure white background, balanced whitespace, minimal short labels only, no dense paragraphs, no 3D glow, no decorative clutter, no fabricated data curves, no watermark.
```

### Template C: Targeted Iterative Edit

When a generated image has a small label typo, overlapping arrow, or layout
issue, perform a non-destructive edit referencing the existing image:

```text
Edit the existing diagram to fix only: [exact single change, e.g., change label "Latent Encodr" to "Latent Encoder" and route the top skip arrow cleanly above the fusion block].
Preserve all other modules, box positions, arrows, colors, pure white (#FFFFFF) background, and exact labels unchanged.
```
