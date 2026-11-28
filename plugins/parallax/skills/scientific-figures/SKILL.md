---
name: scientific-figures
description: Put plots and data figures on Parallax slides the way they read best in a talk, rebuilding them as live Graphs from the person's data where possible and uploading pictures where not. Use when a slide needs a plot, chart or data figure, or someone gives a CSV, a data file, a matplotlib script or a figure from a paper.
---

# Scientific figures in Parallax

A figure in a talk is read in seconds from across a room. Rebuild it for that: one message, large labels, few series, built up in the order you'll talk through it. Parallax's Graph draws plots live from data, in the deck's theme, and can reveal lines at steps, so prefer it to a picture of a plot.

## Choose how to make it

| You have | Make |
|---|---|
| A figure saved from matplotlib as SVG or PDF | A **Graph** of its data, with `import_plot`: one call reads it into a dataset and a Graph, a click per layer |
| Data (CSV, TSV, JSON, or numbers in a table) | A **Graph** from a dataset |
| A formula or a model | A **Graph** of functions, regions, sliders, vector fields or ODEs |
| A matplotlib script | Its figure saved as SVG (`plt.savefig("figure.svg")`), then `import_plot`; or the data it plots as a dataset, then a **Graph**; or, for a plot too custom to rebuild, a PNG with `add_image` |
| Another plotting script (R, gnuplot, Julia) | The data it plots as a dataset, then a **Graph**; or its plot as a PNG with `add_image` |
| A PNG or screenshot of a plot, with no data, script or SVG/PDF | Its data read back from the pixels with the **png-data-layers** skill, then a **Graph**; or its series as stacked pictures |
| A figure from a paper, a photograph, a microscope image | A **picture**, with `add_image` (paper-to-talk shows how) |
| An interactive model or simulation beyond Graph | An **HTML embed** (D3, JSXGraph, p5.js): read its guide with `get_element_guide` |

Diagrams (circuits, Feynman, free-body and the rest) follow the diagrams skill.

## From a matplotlib figure: import_plot

`import_plot` reads a figure saved from matplotlib the way the editor's Plot import does: the axes from their numbered ticks, each layer's points, lines, bars and error bars from the drawing. It adds the data as a dataset and a Graph that plots it, each layer in its color at its own click.

1. Get the figure as SVG or PDF. From a script you were given to run, save it with `plt.savefig("figure.svg")` (vector, not PNG). A figure from elsewhere: its SVG or PDF as it is.
2. Send it: up to 2 MB as `data` (the SVG's text, or base64); bigger, `request_upload` with its file name, then `curl -sS -T`, and give `import_plot` the upload path.
3. `import_plot` with the slide. Options: `steps: false` to show every layer with the slide; `leaveOut` to drop layers by name; `panel` for one panel of a figure with several (its answer lists them); `name` for the dataset.
4. Read its answer: the axes it read, each layer with its points and color, and what to check. A line marked "as drawn" has only the points the file draws it through, which is right for a smooth model but not for raw data.
5. `render_slide`, then tidy with `update_element`: axis labels with units, a cropped view, colors that suit the theme, and the steps in the order you'll talk.

When it can't read the figure (no numbered ticks, a heatmap or an image inside the axes, a 3D plot), it says why: fall back to the data the script plots, or to a PNG.

## Data into the deck

1. Look at the data first: its columns, units, size and the range that matters.
2. Small data (up to 1 MB): `add_dataset` with the text, a `name` and its `format`. Bigger: `request_upload` with the file's name (and a `name` for the dataset), then `curl -sS -T <file> <address>`. Either way the dataset joins the person's datasets and is linked to the deck. A name already in use gets `_2`, so use the name the tool gives back.
3. `list_datasets` describes it: columns, their types and ranges, and the first rows.

Prepare the file before sending when it needs it: one header row, one column per variable, numbers without units in the cells (units go in the column name: `period_days`), only the rows and columns the figure uses.

## Build the Graph

1. `get_element_guide` with `graph`: data lines name a dataset and its columns (`x`, `y`, `mark`), with optional `colorBy`, `sizeBy`, `label`, `xErr`, `yErr`.
2. Make room under the title (building-a-talk shows how), then `add_element` with `type: "graph"` and its `spec`.
3. `render_slide`, and adjust with `update_element`.

## Make it readable in a talk

- **The title is the finding**: "Hotter stars host fewer giant planets", not "Planet occurrence vs. stellar temperature".
- **Axes**: labels with units (`xLabel`, `yLabel`); a view cropped to the range that matters; log scales (`xScale`, `yScale`) when the data spans decades.
- **Few series**: at most four. Label them on the plot rather than in a legend when there are three or fewer.
- **Color**: the theme's colors, or a colorblind-safe set (Okabe–Ito: `#0072B2`, `#E69F00`, `#009E73`, `#D55E00`, `#CC79A7`, `#56B4E9`). Never color alone: vary marks or dashes too. Hatched fills read in grayscale.
- **Uncertainty**: error bars (`xErr`, `yErr`) or a shaded band when the audience needs to judge it.
- **Steps**: reveal in the order you'll speak: axes and the reference line, then the data, then the fit or the outlier you'll point at.
- **One figure, one message**: split a busy figure across slides.

## Credit

Data or figures that aren't the person's own get a short credit on the slide ("Data: NASA Exoplanet Archive", "Figure 2, Smith et al. 2024").
