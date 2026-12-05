# Extracting figure panels from a paper PDF

The deck shows **cropped panels**, not full pages. Each one is a PNG named after its
panel location (`fig1_abc.png`, `fig2_ab.png`, `fig4_ab.png`) living in the paper's
raw-materials folder.

## Why crops rather than page renders

A full journal page at readable size is illegible on a projected 16:9 slide, and a
whole-figure image is usually too tall for the frame. Cropping to the panels that
carry the argument is what makes the key-results frame work. It also keeps the deck
small -- a page render is 1--3 MB, a panel crop is 100--400 KB.

## Locate the panels

```bash
FIGDIR="<resolved raw-materials directory>"
pdftotext -layout "$FIGDIR/<short>.pdf" "$FIGDIR/<short>.txt"
grep -n "Figure [0-9]" "$FIGDIR/<short>.txt" | head -30
```

Read the captions to learn what each panel shows and how they are lettered. Then find
the page each figure sits on. The text dump puts figure captions near their page, and
`pdfimages -list` reports which page the embedded rasters are on:

```bash
pdfimages -list "$FIGDIR/<short>.pdf" | awk 'NR<=2 || $1>=1' | head -40
```

## Find the crop box

Render the page at low resolution first and look at it. Reading off coordinates by eye
is more reliable than guessing from the text layout:

```bash
pdftoppm -png -r 80 -f 3 -l 3 "$FIGDIR/<short>.pdf" /tmp/page
# inspect the actual output PNG with the agent's image viewer; note the panel box
```

Then convert that reading into a crop. At `-r R`, the rendered page is
`R * (page width in inches)` pixels wide, so a panel occupying the left 60% of a
7.5-inch-wide page starts at `x = 0` and is `W = 0.6 * 7.5 * R` pixels wide. Work in
dpi-normalised fractions rather than absolute pixels so the numbers transfer between
`-r` values:

```bash
# x0,y0,x1,y1 as fractions of the page, from looking at the low-res render
python3 - <<'EOF'
r = 200; pw, ph = 8.5, 11.0      # page size in inches, check with pdfinfo
x0, y0, x1, y1 = 0.06, 0.12, 0.95, 0.42
print(f"-x {int(x0*pw*r)} -y {int(y0*ph*r)} -W {int((x1-x0)*pw*r)} -H {int((y1-y0)*ph*r)}")
EOF
```

```bash
pdftoppm -png -r 200 -f 3 -l 3 -x 102 -y 264 -W 1513 -H 660 \
  "$FIGDIR/<short>.pdf" "$FIGDIR/fig1_abc"
```

`pdftoppm` appends the page number to the output name, so a single-page crop lands as
`fig1_abc-03.png`. Rename it:

```bash
mv "$FIGDIR/fig1_abc-03.png" "$FIGDIR/fig1_abc.png"
```

## Resolution and quality

| Content | `-r` |
|---|---|
| Scatter / UMAP / heatmap panels | 300 |
| Bar charts, schematics, boxplots | 200 |
| Full-width overview figure | 150--200 |

For vector panels (schematic diagrams, network architectures), `pdftocairo` renders
crisper edges:

```bash
pdftocairo -png -singlefile -f 3 -l 3 -r 200 -x 102 -y 264 -W 1513 -H 660 \
  "$FIGDIR/<short>.pdf" "$FIGDIR/fig3_abcd"
```

`-singlefile` suppresses the page-number suffix.

## Multi-panel figures

When a figure has panels a--f but the slide needs a, b, and d, either crop them
together in one image and label it `fig2_abd.png`, or render the whole figure and
crop twice into separate files. Prefer one combined crop when the panels are read
together on the slide -- it preserves the shared axis labels and legend.

For tables, crop the same way and name them `tab1.png`, `tabs1.png` (supplementary).

## When to stop

The source check in `SKILL.md` must already be resolved: the original paper and
relevant figure page must be readable. An image placeholder handles a difficult
crop; it cannot substitute for unavailable original evidence.

If placing a crop needs more than two attempts -- overlapping panels, a legend outside
the box, a figure that spans a column break -- **stop and leave the placeholder**.
The `\figph` macro in the deck renders a labelled box naming the intended file, so the
user sees exactly what to crop and where it goes. Three placeholders and a deck that
compiles beats a broken layout.

Report which panels are placeholders in the hand-off, with a one-line description of
what each should contain.

## Storage

The paper PDF is the only large artifact that belongs in the raw-materials folder.
Panel crops sit beside it. Do not commit the PDF if the project's `.gitignore` excludes
it -- check before adding.

```bash
FIGDIR="<resolved raw-materials directory>"
ls -la "$FIGDIR"     # expect <short>.pdf, <short>.txt, and fig*.png
```
