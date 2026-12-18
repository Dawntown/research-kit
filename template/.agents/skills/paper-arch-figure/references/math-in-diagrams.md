# Math & Label Typography in Diagrams

Keep all schematic labels consistent with `notation-and-prose.md` across
`weekly-report` and `flash-talk-slides` (in Beamer equations, learned parameters
use `\paramp{}` `#750F6D` and estimated quantities use `\paramy{}` `#DDA300`;
code-drawn local schematics render math with Matplotlib mathtext, while
agent-generated `.png` architecture/conceptual figures use short plain-English
labels and leave dense equations in adjacent LaTeX).

## Engine Mapping

| Object | Beamer `.tex` | Host-Agent Image-Gen (`.png`) | Matplotlib `$...$` mathtext |
|---|---|---|---|
| Matrix | `\mathbf{D}_s^m` | Plain name (e.g., `"Gene Matrix D"`) | `r"$\mathbf{D}_s^m$"` |
| Vector | `\bm{u}^P` | Plain name or single symbol (`"Latent u"`) | `r"$\boldsymbol{u}^P$"` |
| Scalar / index | `q_m`, `r_0`, `k` | Keep in slide text/equations | `r"$q_m$"`, `r"$r_0$"`, `r"$k$"` |
| Roman subscript | `L_{\mathrm{cross}}` | Plain name (`"Cross-Modal Loss"`) | `r"$L_{\mathrm{cross}}$"` |
| Greek / unit | `150.8\,\mu\text{m}` | Plain unit (`"150.8 um"` -> avoid; use `"150.8 μm"` or slide text) | `r"$150.8\,\mu\mathrm{m}$"` |
| Arrow / mult | `\rightarrow`, `\times` | Drawn arrow / `"224 × 224"` | `r"$\rightarrow$"`, `r"$\times$"` |

Notes:
- **Host-agent image generation:** never pass literal LaTeX commands (`\mathbf{`,
  `\boldsymbol{`, `\mathrm{}`) or raw ASCII math (`A_b`, `C^d`, `->`) into
  image-generation prompts. Put multi-symbol equations in the slide or caption
  and keep diagram text to short verbatim English labels.
- **Matplotlib mathtext:** Matplotlib's built-in mathtext parser does **not**
  support `\bm{}` or `\text{}` without `usetex=True`. Always use
  `\boldsymbol{}` and `\mathrm{}` inside raw strings `r"..."`.
- **Explicit-only Draw.io sessions:** if the user explicitly invokes `drawio` /
  `drawio-academic-skills`, render math via Draw.io MathJax (`math=1`) using
  `$\mathbf{...}$`, `$\boldsymbol{...}$`, and `$\mathrm{...}$`.

## Bad vs. Good Checklist (Code-Drawn & LaTeX)

| Bad (Raw ASCII) | Good (Rendered Math) |
|---|---|
| `u^P > s^P` | `$\boldsymbol{u}^P > \boldsymbol{s}^P$` |
| `L_cross + L_align (beta=0.5)` | `$L_{\mathrm{cross}} + L_{\mathrm{align}}\;(\beta=0.5)$` |
| `h^P - sg(h_cross^P)` | `$\boldsymbol{h}^P - \mathrm{sg}(\hat{\boldsymbol{h}}_{\mathrm{cross}}^P)$` |
| `150.8 um`, `224 x 224 px` | `$150.8\,\mu\mathrm{m}$`, `$224\times 224$ px` |
| `r0=0.754`, `-> E_H` | `$r_0 = 0.754$`, `$\rightarrow E_H$` |
