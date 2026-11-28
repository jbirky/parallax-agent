---
name: diagrams
description: Add graphs, diagrams and other built-in figures to Parallax slides, choosing the element that fits the subject (graph, circuit, Feynman, logic, free-body, Venn, timing, geometry, periodic table, spherical harmonics, TikZ, timeline, table, code, HTML embed). Use when a slide needs a plot, a circuit, a physics or chemistry diagram, a construction, a timeline or an interactive figure.
---

# Diagrams and figures in Parallax

Parallax draws many scientific figures itself, live and editable, so prefer a built-in element over a picture. Each element type has a guide: read it with `get_element_guide` before adding one, and never guess its spec.

## Pick the element by subject

| Subject | Element | Notes |
|---|---|---|
| A function, curve, region, data, vector field, ODE, 3D surface | `graph` | Desmos-like. Lines can appear at steps. Plots a linked dataset by name (`list_datasets`). |
| An equation to explain | `equation` | Labels, braces and callouts on its parts, one at a time at steps |
| An electric circuit | `circuit` | Works out currents and meter readings; switches flip at steps. Templates: lamp, parallel, divider, bridge, diode, rc, rlc |
| Particle interactions | `feynman` | Lines drawn in at steps. Templates: ee, ggf, compton, moller, self, vacpol, vertex, beta |
| Gates, flip-flops, truth tables | `logic` | Inputs flip at steps. Templates: half, mux, latch, counter |
| Forces on a body | `freebody` | Sums the forces |
| Overlapping sets | `venn` | |
| Digital signals over time | `timing` | WaveDrom |
| Ruler-and-compass constructions | `geometry` | |
| Elements and their properties | `periodic` | |
| Orbitals, spherical harmonics | `harmonics` | |
| Anything else drawable in LaTeX | `latex` | TikZ, a tabular, or display math. On a dark slide, draw with `[color=white]` |
| Events over time | `timeline` | |
| Rows and columns of values | `table` | Plain-text cells, a header row |
| Source code | `code` | Highlighted by language |
| A custom interactive plot, animation or simulation | `html` | Your own HTML and JavaScript (JSXGraph, D3, anime.js, three.js, p5.js): follow the interactive-embeds skill. Last resort: the others are editable in the editor's panels |

`get_element_guide` with no type lists them all.

## Add one

1. `get_element_guide` with the type. Read its fields, templates and example.
2. Make room for it on the slide. An element without a position lands in the slide's center. For a figure under a title: add the slide in `title-content` with no body, `get_slide` to read the empty body placeholder's box (x, y, width, height), then add the element with that box and delete the placeholder (`delete_element`). Slides are 960×540 pixels.
3. `add_element` with `type`, the box, and `spec` (or a diagram's `template`, changed by `spec`). The tool refuses a spec it can't read and says what to fix.
4. `render_slide` to see it. Check labels are readable, nothing overlaps the title, and steps reveal in a sensible order.
5. Change it with `update_element`: the `spec` fields you give replace the element's own.

## Make it teach

- Put the takeaway in the slide title; let the figure be the evidence.
- Use steps to build a figure in the order you will talk through it: axes, then the data, then the fit; the circuit, then the switch closing.
- Label directly on the figure instead of a legend when there are three or fewer series.
- Keep a graph's view to the range that matters, with axis labels and units.
- Use the theme's colors; add a color only to mean something.

## When it can't be built here

A figure that exists only as a picture (a photograph, a figure from a paper) goes in with `add_image`; the paper-to-talk skill shows how. Video, molecules (3D structures) and community plugins can't be added through these tools yet: leave a text box describing what goes there and tell the person, who can add it in the editor.
