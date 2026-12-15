# Math Typesetting in Diagrams

Keep all schematic labels consistent with `notation-and-prose.md` across
`weekly-report` and `flash-talk-slides` (in Beamer equations, learned parameters
use `\paramp{}` `#750F6D` and estimated quantities use `\paramy{}` `#DDA300`; in
diagrams, keep math rendered with MathJax or Matplotlib mathtext and optionally
match those accents when mirroring slide equations).

## Engine Mapping

| Object | Beamer `.tex` | Draw.io (`math=1` / MathJax) | Matplotlib `$...$` mathtext |
|---|---|---|---|
| Matrix | `\mathbf{D}_s^m` | `$\mathbf{D}_s^m$` | `r"$\mathbf{D}_s^m$"` |
| Vector | `\bm{u}^P` | `$\boldsymbol{u}^P$` | `r"$\boldsymbol{u}^P$"` |
| Scalar | `q_m`, `r_0`, `k` | `$q_m$`, `$r_0$`, `$k$` | `r"$q_m$"`, `r"$r_0$"`, `r"$k$"` |
| Roman subscript | `L_{\mathrm{cross}}` | `$L_{\mathrm{cross}}$` | `r"$L_{\mathrm{cross}}$"` |
| Greek / unit | `150.8\,\mu\text{m}` | `$150.8\,\mu\mathrm{m}$` | `r"$150.8\,\mu\mathrm{m}$"` |
| Arrow / mult | `\rightarrow`, `\times` | `$\rightarrow$`, `$\times$` | `r"$\rightarrow$"`, `r"$\times$"` |

Note: Matplotlib's built-in mathtext parser does **not** support `\bm{}` or
`\text{}` without `usetex=True`. Always use `\boldsymbol{}` and `\mathrm{}`
inside raw strings `r"..."`.

## Bad vs. Good Checklist

| Bad (Raw ASCII) | Good (Rendered Math) |
|---|---|
| `u^P > s^P` | `$\boldsymbol{u}^P > \boldsymbol{s}^P$` |
| `L_cross + L_align (beta=0.5)` | `$L_{\mathrm{cross}} + L_{\mathrm{align}}\;(\beta=0.5)$` |
| `h^P - sg(h_cross^P)` | `$\boldsymbol{h}^P - \mathrm{sg}(\hat{\boldsymbol{h}}_{\mathrm{cross}}^P)$` |
| `150.8 um`, `224 x 224 px` | `$150.8\,\mu\mathrm{m}$`, `$224\times 224$ px` |
| `r0=0.754`, `-> E_H` | `$r_0 = 0.754$`, `$\rightarrow E_H$` |
