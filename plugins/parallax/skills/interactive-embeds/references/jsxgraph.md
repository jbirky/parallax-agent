# JSXGraph in a Parallax embed

For math people drag: points on curves, sliders, constructions whose numbers update live. A plain function plot with sliders is simpler as a `graph` element.

## Loading

```html
<div id="board" style="width:100%;height:100%"></div>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/jsxgraph@1.11.1/distrib/jsxgraph.css">
<script src="https://cdn.jsdelivr.net/npm/jsxgraph@1.11.1/distrib/jsxgraphcore.js"></script>
```

The global is `JXG`. The board follows its container's size by itself.

## The board

```js
const board = JXG.JSXGraph.initBoard('board', {
  boundingbox: [xmin, ymax, xmax, ymin],   // note the order: left, top, right, bottom
  axis: true, defaultAxes: { x: axis, y: axis },
  showCopyright: false, showNavigation: false,
  pan: { enabled: false }, zoom: { enabled: false },   // a stray drag or scroll mid-talk mustn't move the view
})
```

Add `keepAspectRatio: true` for geometry, where circles must stay round.

## Colors and sizes

JSXGraph's defaults are for white paper: black axes, 12 px text, and blue and red points that light up on hover. Set them before making anything:

```js
JXG.Options.text.fontSize = 24
JXG.Options.text.strokeColor = C.colors.ink       // a text's color is its strokeColor
const axis = { strokeColor: C.colors.grid, strokeWidth: 2,
  ticks: { strokeColor: C.colors.grid, label: { fontSize: 18, strokeColor: C.colors.ink } } }
```

- Give every element its colors (`strokeColor`, `fillColor`) and `highlight: false`, since hover highlighting flickers on a projector.
- Lines `strokeWidth: 3` or more; draggable points `size: 8` or more.
- `fixed: true` on anything that shouldn't move when dragged by accident.

## Things to drag

- `board.create('glider', [x, y, curve])`: a point that stays on a curve.
- `board.create('slider', [[x1, y], [x2, y], [min, start, max]], { name: 'a', snapWidth: 0.1, label: { fontSize: 22 } })`, then `a.Value()`.
- `board.create('point', [x, y], { snapToGrid: true })`.
- Anything that depends on them takes functions: `board.create('text', [() => p.X() + 0.2, () => p.Y(), () => 'x = ' + p.X().toFixed(2)])`.

Useful elements: `functiongraph`, `curve` (parametric), `integral` (shaded area), `tangent`, `normal`, `intersection`, `circle`, `polygon`, `arrow`, `angle`.

## Steps

Show and hide elements, then update:

```js
parallax.onStep(step => {
  tangent.setAttribute({ visible: step >= 1 })
  label.setAttribute({ visible: step >= 2 })
  board.update()
})
```

To animate a step, move a point with `p.moveTo([x, y], 600)` when `step === from + 1`, and set it straight with `p.moveTo([x, y])` otherwise.
