# anime.js in a Parallax embed

For diagrams that assemble or move on cue: a flow whose stages arrive one per click, a mechanism that turns, arrows that draw themselves in. Draw the diagram in SVG and let anime.js move it.

## Loading: version 3

```html
<script src="https://cdn.jsdelivr.net/npm/animejs@3.2.2/lib/anime.min.js"></script>
```

Parallax bundles anime.js **3**. Write version 3's API, with the global `anime`:

| Version 3 (use) | Version 4 (don't) |
|---|---|
| `anime({ targets, translateX: 100, duration: 500 })` | `animate(targets, { x: 100 })` |
| `anime.timeline({ easing }).add({...})` | `createTimeline().add(...)` |
| `anime.remove(targets)` | `utils.remove(targets)` |
| `anime.setDashoffset` | `svg.createDrawable` |

Version 4 isn't bundled: it loads from the network, and version 3 code doesn't run in it.

## State first, motion second

Write two functions for each part:

- `set(i, on)`: puts part i in its state at once, with no animation. Call `anime.remove` on its targets first, so a half-finished animation never fights the state.
- `arrive(i)`: animates part i into its "on" state.

```js
parallax.onStep((step, from) => {
  parts.forEach((_, i) => set(i, i <= step))
  if (!calm && step === from + 1) { set(step, false); arrive(step) }
})
parallax.onShow(() => {
  if (!calm && parallax.step === 0) { set(0, false); arrive(0) }   // the first part, as the slide comes up
})
```

Never animate on load: the deck loads every slide's embeds when it opens, so the animation would play where no one sees it.

## Useful moves

- **A line drawing itself:** `anime({ targets: path, strokeDashoffset: [anime.setDashoffset, 0], duration: 500, easing: 'easeInOutSine' })`. For a straight arrow, setting `strokeDasharray` to its length works as well (the template does this).
- **Arriving:** `opacity: [0, 1], translateY: [16, 0]`, `easing: 'easeOutCubic'`, 400–600 ms.
- **In order:** `anime.timeline()` with `.add()` for each part, an offset like `'-=200'` to overlap them.
- **Something ongoing** (a wheel turning, a current flowing): `loop: true`, started in `parallax.onShow` and paused in `parallax.onHide` (`animation.pause()`).

Transforms on SVG groups (`translateX`, `rotate`, `scale`) work as CSS transforms. For rotation about a point, set `transform-origin` and `transform-box: fill-box` on the element.

## Timing

Under a second per click. Long animations make the presenter wait, and they'll talk over them.
