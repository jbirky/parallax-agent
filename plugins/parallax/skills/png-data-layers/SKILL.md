---
name: png-data-layers
description: Pull the data and the layers out of a picture of a plot (PNG or JPEG) when there is no data file, script or vector figure, so it can be rebuilt as a live Parallax Graph that builds up at steps, or stacked as one picture per layer. Use when someone gives a screenshot or a PNG of a chart and wants its data, wants to rebuild it, restyle it, or show its series one at a time.
---

# Data and layers from a picture of a plot

A PNG of a plot has no data in it, only pixels. This skill gets the data back for plots with a rectangular frame and series in distinct colors: lines, scatter points with or without error bars, bars and shaded bands, on linear or log axes. You do the reading (tick labels, the legend, which color is which), and `scripts/png_layers.py`, in this skill's directory, does the pixel work. You check its result by eye before using it.

Prefer better sources first: the person's data file or script, or the figure saved as SVG or PDF from matplotlib (Parallax's own Import plot reads those exactly). Ask once whether they have one. Use this skill when they don't.

## Run the script

It needs Python 3 with numpy, pillow and scipy. Run it with `uv run "${CLAUDE_SKILL_DIR}/scripts/png_layers.py" …` (uv installs these itself), or with `python3` when they're installed (`python3 -m pip install numpy pillow scipy`). Work in a folder of your own under `${TMPDIR:-/tmp}`.

### 1. Inspect

```bash
uv run "${CLAUDE_SKILL_DIR}/scripts/png_layers.py" inspect plot.png --out work
```

It prints `inspect.json` and writes pictures to look at with Read:

- `annotated.png`: the plot frame it found in magenta, the ticks it found numbered (x ticks along the top, y ticks down the right).
- `xaxis.png`, `yaxis.png`: the tick labels, zoomed.
- `palette.png`: the colors drawn inside the frame, most first. Grays and black are marked "ink" (text, grid lines or a black series).

Check that the frame is the plot's axes and that the ticks are on the labeled ticks. If not, read the frame's corners (in the image's pixels) from the picture and give `frame` in the config.

### 2. Write the config

Pair each tick's pixel from `inspect.json` with the value of its label, read from `xaxis.png` and `yaxis.png`. Give at least three ticks per axis. Use every labeled tick, not the unlabeled minor ones. Read the legend for the series' names and match them to the palette colors. Put a box over the legend, and over any text inside the frame, in `exclude`.

```json
{
  "x": {"ticks": [{"pixel": 103, "value": 0}, {"pixel": 193, "value": 2}, {"pixel": 283, "value": 4}]},
  "y": {"ticks": [{"pixel": 72, "value": 1000}, {"pixel": 139, "value": 100}, {"pixel": 207, "value": 10}], "scale": "log"},
  "exclude": [[470, 40, 560, 100]],
  "layers": [
    {"name": "model", "color": "#d62829"},
    {"name": "observed", "color": "#1f77b4", "kind": "points"}
  ]
}
```

- `scale`: `auto` (the default) fits linear and log and keeps the better one. Say `log` when the labels are powers of ten.
- `kind`: `auto` (the default), `line`, `points`, `bars` or `band`. Set it when you can see what the series is.
- `tolerance` (default 45, in RGB units) on a layer: raise it for a JPEG or a faint series, lower it when two series' colors are close.
- For a JPEG, take each series' color from its legend swatch rather than from the palette: compression smears thin colored lines.
- Pixels are the image's own, counted from its top left, as in `inspect.json`.

### 3. Extract

```bash
uv run "${CLAUDE_SKILL_DIR}/scripts/png_layers.py" extract plot.png --config work/config.json --out work
```

For each layer it writes `<name>.csv` (in the axes' units) and `<name>.png`. It also writes `base.png`, the figure without its layers, and `overlay.png`, plus `summary.json` with each layer's kind, row count and warnings.

| kind | CSV columns |
|---|---|
| line | `x`, `y`: one row per pixel column; gaps where the line is hidden or dashed |
| points | `x`, `y`; with error bars, also `y_err`, `x_err` (half the bar), and `y_lo`, `y_hi`, `x_lo`, `x_hi` (the ends, for asymmetric or log errors) |
| bars | `x` (center), `y` (top), `x_left`, `x_right` |
| band | `x`, `y_lo`, `y_hi` |

### 4. Check it, every time

Look at `overlay.png` with Read. The figure is faded and the extracted data is drawn over it, with the tick values put back in green where the calibration says they are.

- The green tick marks should sit on the figure's own ticks. If not, a tick value is misread: fix it and run extract again. `summary.json` warns when the ticks don't fit a straight line (or a log one) to within 1.5 px.
- Lines should follow the curves. Each point mark should sit on a marker, one per marker. Boxes should sit on bars.
- A layer read as the wrong kind: set `kind`. Missing pixels: check the color and `tolerance`. Text or the legend taken for data: `exclude` it.

Rerun extract until the overlay matches; it takes a second. Tell the person how good the result is in plain terms: "the curves are within a pixel, about 0.5% of the y range; two overlapping points were split by size and may be off".

## Use the result in Parallax

**As a live Graph.** This is the better choice, and the way to show the series one at a time:

1. Thin long line CSVs to a few hundred rows if needed (every other row is fine).
2. Add each CSV with `add_dataset` (name it for the series), or join them into one file first.
3. Build a Graph as the scientific-figures skill says. Use the extracted axis ranges and scales, give each data line a `step`, put errors on `yErr`/`xErr`, and use the series' own names.
4. Credit the source on the slide: "Data read from Figure 3, Smith et al. 2024".

**As stacked pictures**, to keep the original look: upload `base.png` and each `<name>.png` with `request_upload` and `add_image`, all at the same x, y, width and height, with `base.png` first. Each layer PNG is the full figure's size with only that series on a transparent ground, so they line up. The tools can't make a picture appear at a step, so tell the person to set each layer's step in the editor (select it, then Animate › Appear on click).

## Limits: say these when they apply

- Series of the same color can't be told apart; neither can a black series and the axes' text. Exclude regions to separate them, or extract them as one layer and say so.
- Markers hidden under other series are lost, and points piled on each other are split by size, which is approximate.
- Pie charts, polar or 3D plots, heat maps and images have no frame and ticks to calibrate from; this skill doesn't read them.
- The data is as precise as the picture: about one pixel. Say so if the person means to fit it or publish numbers from it.
