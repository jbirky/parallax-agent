---
name: interactive-embeds
description: Build custom interactive or animated figures on Parallax slides as HTML embeds, with JSXGraph, D3, anime.js, three.js or p5.js, such as draggable constructions, simulations, layouts drawn from data, 3D models to turn, and diagrams that assemble click by click. Use when a slide needs interaction or motion the built-in elements can't give, or someone asks for a JSXGraph, D3, anime.js, three.js, p5 or other custom interactive figure.
---

# Interactive figures as HTML embeds

An HTML embed is a small web page in a box on the slide. It can draw what the built-in elements can't, but nothing checks it except you, and people can change it only through its code or its content form. So build it from this skill's templates, keep its words and numbers in its content block, and check every version with `render_slide`.

## First: does a built-in element do it?

| The figure | Use instead |
|---|---|
| A function, a data plot, sliders on a formula, a vector field, an ODE | `graph` |
| A ruler-and-compass construction | `geometry` |
| An equation explained part by part | `equation` |
| A circuit, Feynman, logic, free-body, Venn or timing diagram | its own element (the diagrams skill) |
| Boxes and arrows that appear click by click, with no motion | text boxes and shapes that appear on click |

Built-in elements follow the theme, change in the editor's panels, and print to PDF. Use an embed when the figure needs dragging, a running simulation, a layout computed from data (a network, a tree, a map), choreographed motion, or 3D.

## Pick the library

| Job | Library | Start from |
|---|---|---|
| Draggable math: points on curves, sliders, constructions with live numbers | JSXGraph | `templates/jsxgraph.html`, [references/jsxgraph.md](references/jsxgraph.md) |
| Charts and layouts drawn from data | D3 | `templates/d3.html`, [references/d3.md](references/d3.md) |
| A diagram that assembles or moves on cue: a flow, a mechanism, a cycle | anime.js with SVG | `templates/anime.html`, [references/anime.md](references/anime.md) |
| 3D to turn: orbits, crystal lattices, surfaces | three.js | `templates/three.html`, [references/three.md](references/three.md) |
| A simulation that runs: particles, pendulums, cellular automata | p5.js | `templates/p5.html`, [references/p5.md](references/p5.md) |
| None of these | plain SVG or canvas | `templates/base.html` |

The templates are in this skill's folder. Each links its library at the version Parallax bundles, so it works offline and in exports; `get_element_guide` lists those versions. Read the library's reference before writing.

## Build it

1. `get_element_guide` with `html`: the embed's rules, its content block and its steps.
2. `get_theme`: the slide's background, text and accent colors. The embed can't read the theme, and its background is transparent, so its colors go in the content block's `colors`.
3. `get_slide`: the free box. An empty body placeholder where the figure will go is deleted with `delete_element` once the figure is in (the building-a-talk skill shows this); a body with text stays, and the figure goes beside it. The embed's pixels are the slide's, so 20 px in the embed is 20 px on the 960×540 slide.
4. Read the template and change it to the figure. Keep three things from it:
   - **The content block.** Every word, number and color someone might change goes there; the editor shows it as a form.
   - **The key forwarding.** It keeps the arrow keys moving through the slides after someone clicks into the figure.
   - **Drawing in `parallax.onStep`**, with motion started in `parallax.onShow`.
5. `add_element` with `type: "html"`, the box, and `spec: { "content": …, "steps": N }`. Leave steps out for a figure that doesn't build up.
6. `render_slide`. It shows the embed at its last step, and under the picture it lists what the embed reported: errors with their line in the content, libraries that didn't load, and console.error lines. Fix with `update_element` (spec content) and render again. After four rounds, stop and tell the person what's still wrong.
7. Speaker notes: what the presenter drags or clicks, and what each step shows.

## Steps and motion

- **Draw states, not histories.** `parallax.onStep((step, from) => …)` runs at once and at every click. Stepping back onto a slide jumps from 0 straight to the last step, so draw what step n looks like whatever came before, and animate only when `step === from + 1`.
- **Motion waits for its slide.** A deck loads every slide's embeds when it opens. Start animations and simulations in `parallax.onShow`, and stop them in `parallax.onHide`.
- **The last step is the whole figure.** The editor, the slide panel and `render_slide` show the embed at its last step, without motion. That state must be the complete, readable figure.
- **Calm.** When the viewer's system asks for reduced motion (the templates' `calm`), jump to each state instead of animating.
- **Count with the slide.** The embed's step k is the slide's click stepStart − 1 + k. If a text box appears at click 1 and the embed should build after it, give `stepStart: 2`.
- **Short.** Keep each click's animation under a second, so the presenter never waits for it.

## Readable from the back of the room

- Text 18 px or larger, labels that matter 24 px. JSXGraph and D3 default to far smaller (their references say how to change it).
- Lines 3 px or more. Points and handles 16 px or more across, so a presenter can grab them with a trackpad.
- The theme's colors, at most four, with one accent for what's being talked about. Label directly instead of with a legend.
- One interaction per figure. The audience follows the presenter's hand, and two sliders tell two stories.
- About 20 px of margin inside the box: labels at the edge get clipped.

## When it isn't right

| `render_slide` shows | Likely cause |
|---|---|
| Couldn't load https://cdn.jsdelivr.net/… | A version or file path Parallax doesn't have, or a typo: copy the template's link |
| … is not defined | The library's global: `JXG`, `d3`, `anime`, `p5`. three.js is imported in a module script through the import map |
| Identifier '…' has already been declared | A top-level name that's also a window property (top, name, parent, status, length, origin): rename it |
| A blank box and no problems | The root isn't 100% high, the colors match the slide's background, or the drawing waits for data that never came |
| Text far too small | The library's default size: set it (see its reference) |
| A blurry canvas | Draw at twice the pixels: the three.js and p5 templates show how |

## Tell the person

End with a handover, even after several rounds of fixes: the slide, what the presenter drags or clicks, what each step shows, and anything you couldn't check. Then:

- An embed prints to PDF as an empty box marked `</>`. If the talk will be shared as a PDF, say so: the slide's title and notes should carry its point, and the person can put a screenshot of the figure on a backup slide.
- They can change its words, numbers and colors without code: double-click it in the editor. Its steps are in its Format panel.
