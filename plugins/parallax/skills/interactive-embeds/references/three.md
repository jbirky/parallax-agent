# three.js in a Parallax embed

For 3D the audience should see turn: orbits, lattices, surfaces, vector fields in space. A molecule from a structure file is better as Parallax's own molecule element, which the person adds in the editor.

## Loading: an import map and a module

```html
<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.162.0/build/three.module.js",
  "three/addons/controls/OrbitControls.js": "https://cdn.jsdelivr.net/npm/three@0.162.0/examples/jsm/controls/OrbitControls.js"
} }
</script>
<script type="module">
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
</script>
```

Parallax bundles three.js 0.162.0 and these add-ons:

- `examples/jsm/controls/OrbitControls.js`
- `examples/jsm/loaders/GLTFLoader.js`
- `examples/jsm/loaders/STLLoader.js`
- `examples/jsm/utils/BufferGeometryUtils.js`
- `examples/jsm/environments/RoomEnvironment.js`

Map each add-on by its whole path, as above. A folder mapping (`"three/addons/": ".../examples/jsm/"`) works too, but then the add-ons load from the network. Others (CSS2DRenderer, TextGeometry's fonts) also come from the network.

## The renderer

```js
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })   // transparent: the slide shows through
renderer.setPixelRatio(Math.max(2, devicePixelRatio))
```

Twice the pixels, because the deck enlarges slides on big screens with a CSS transform the embed can't see. Size it from its container with a ResizeObserver: `renderer.setSize(w, h, false)`, then the canvas's CSS size 100%, then `camera.aspect = w / h` and `camera.updateProjectionMatrix()`. The template does all of this.

## Render on demand

Render when something changes: on the controls' `change`, at each step, on resize. Run an animation loop only between `parallax.onShow` and `parallax.onHide`, so hidden slides don't spend the presenter's GPU:

```js
let frame = 0
const turn = () => { planet.rotation.y += 0.004; draw(); frame = requestAnimationFrame(turn) }
parallax.onShow(() => { if (!calm && !frame) turn() })
parallax.onHide(() => { cancelAnimationFrame(frame); frame = 0 })
```

## Controls

`OrbitControls` with `enableZoom = false` and `enablePan = false`: a laptop's scroll gesture shouldn't fly the camera into the model mid-talk. Dragging to turn is the one interaction.

## Look

- `MeshStandardMaterial` needs light: an `AmbientLight` around 0.5 and a `DirectionalLight` around 2.
- `MeshBasicMaterial` and line materials keep their color whatever the light: use them for axes, orbits and guides.
- Lines are always 1 px in WebGL. For a line people must see, use a thin `CylinderGeometry` or `TorusGeometry`.
- Labels: HTML elements positioned over the canvas, placed with `vector.clone().project(camera)` in `draw()`. They stay sharp and take the page's fonts.

## In render_slide

`render_slide` draws WebGL in software. Keep models modest (a few hundred thousand triangles at most), and give it a still frame that shows the figure: the camera's starting view should already show what matters.
