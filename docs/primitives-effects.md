# Primitives, composition and effects

Drawing functions mutate a supplied Canvas and return it. Effects return a new,
independent Canvas. Pillow remains available through `canvas.image` and
`canvas.draw()` for operations beyond these helpers.

```python
from indie_asset_kit import Canvas
from indie_asset_kit.effects import outline, pixel_scale
from indie_asset_kit.primitives import ellipse, grid, polygon

canvas = Canvas(32, 32)
grid(canvas, spacing=8, color="#29395840")
polygon(canvas, [(16, 4), (27, 25), (5, 25)], fill="#5875A6")
ellipse(canvas, (12, 12, 20, 20), fill="#FFB65C")
pixel_scale(outline(canvas, width=1), factor=4).save("primitives.png")
```

## Drawing building blocks

Import these functions from `indie_asset_kit.primitives`:

| Function | Behavior |
|---|---|
| `line(canvas, start, end, color, width=1)` | Straight clipped line; width 1–256 |
| `rectangle(canvas, box, fill, *, outline=None, width=1)` | Filled rectangle, optional border |
| `ellipse(canvas, box, fill)` | Ellipse inside a bounding box; square box produces a circle |
| `polygon(canvas, points, fill)` | Filled polygon with at least three points |
| `grid(canvas, spacing=8, color=(255,255,255,64))` | Repeated horizontal/vertical lines; spacing 1–2048 |
| `gradient(width, height, start, end, *, vertical=True)` | New linear RGBA ramp including endpoints |
| `noise(width, height, *, seed=0, palette="retro_space")` | New independently sampled palette pixels |
| `periodic_noise(width, height, *, seed=0, waves=8)` | L-mode grayscale field from periodic cosine waves |
| `mask(canvas, alpha)` | New canvas with source alpha multiplied by a matching L-mode mask |

Points are `(x, y)` pairs. Boxes are `(left, top, right, bottom)`, using Pillow's
inclusive drawing coordinates. Drawing clips at the canvas boundary. A one-pixel
gradient uses its start color. `periodic_noise` uses 1–32 integer-frequency
waves and duplicates boundary samples; it is not the texture generator's value
noise algorithm.

## Effects

Import these functions from `indie_asset_kit.effects`:

| Function | Behavior |
|---|---|
| `outline(canvas, color="#090D18", width=1)` | Outside square-neighborhood outline; width 1–8 |
| `mirror(canvas, *, horizontal=True)` | Left/right flip, or top/bottom when false |
| `pixel_scale(canvas, factor=4)` | Integer nearest-neighbor enlargement; factor 1–32 |
| `replace_color(canvas, source, target)` | Exact RGBA replacement |
| `palette_map(canvas, palette)` | Luminance-bin mapping; multiplies source/palette alpha |
| `glow(canvas, color="#85B8DB", radius=2.0)` | Blurred source-alpha halo; finite radius 0–32 |

Outline and glow remain within existing dimensions and are clipped at edges.
Leave transparent margins if the entire effect must remain visible. Pixel scale
checks final dimensions before allocation. Effects preserve input canvases.
Dithering and an animation/effect graph are future work.

`canvas.compose(layer, x=0, y=0)` mutates the destination with alpha composition.
Call order defines layer order; coordinates can be negative for clipping. This
small composition model is sufficient for the MVP and avoids a graph runtime.
