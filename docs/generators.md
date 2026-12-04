# Generator reference

All five built-ins return RGBA images and accept `width`, `height`, `seed` and
`palette` through `generate`. Default dimensions are 64×64 and default seed is
zero. The maximum dimension is 2048. Unknown parameters, wrong types and
nonfinite values are rejected. Run `iak generators info ID --json` for the
machine-readable schema, defaults, version and minimum size.

Every example below uses the real Python API. The corresponding committed
recipe can be generated with `iak generate examples/recipes/NAME.yaml --output
output/NAME` from the repository root.

## Spaceship — `spaceship`

Piecewise-random silhouette anchors create a narrow nose, broad wings and a
tapered stern. Center-distance shading, paired details and pixel reflection
preserve exact left/right symmetry. The background is transparent. Shading can
produce colors beyond the palette's listed entries; semantic roles guide it.
Minimum size is 16×16.

| Parameter | Default | Allowed |
|---|---|---|
| `complexity` | `0.65` | Number in 0–1; controls hull detail |
| `outline` | `true` | Boolean; one-pixel exterior outline |
| `engine_glow` | `true` | Boolean; pixel exhaust plume |

```python
from indie_asset_kit import generate

ship = generate("spaceship", width=32, height=32, seed=4281, complexity=0.7)
ship.save("ship.png")
```

Recipe: `examples/recipes/spaceship.yaml`. This is a top-down static sprite,
not a physically simulated spacecraft or animated engine effect.

## Seamless texture — `texture`

Noise uses wrapped random lattices and bilinear interpolation across multiple
octaves, then maps intensity bins to the palette. Both axes sample an inclusive
torus, so opposing edge pixels match exactly. This duplicates one boundary
sample per tile: useful for explicit edge matching, with a repeated texel at
the join. It is value noise, not Perlin or simplex noise. Minimum size is 2×2.

| Parameter | Default | Allowed |
|---|---|---|
| `pattern` | `noise` | `noise` or `checker` |
| `scale` | `8` | Integer 2–32; base lattice cells/pattern repetition |
| `octaves` | `3` | Integer 1–4; noise detail levels |
| `contrast` | `1.0` | Number 0.1–4; intensity contrast before palette mapping |

```python
from indie_asset_kit import generate

tile = generate("texture", width=64, height=64, seed=31415, palette="verdant", contrast=1.3)
tile.save("tile.png")
```

Recipe: `examples/recipes/texture.yaml`. Checker output has only two phase
variants; different seeds need not produce distinct checkers. A single-color
palette or tiny image also reduces variation.

## Circuit board — `circuit`

A grid guides right-angle traces; pads, vias and rectangular components add
layered visual detail. The output is a generic decorative board, not an
electrically meaningful circuit. It is not guaranteed to tile. Minimum size is
16×16; large grid spacing on small images reduces visible detail.

| Parameter | Default | Allowed |
|---|---|---|
| `density` | `0.45` | Number 0–1; visual population |
| `grid` | `8` | Integer 4–64; trace-grid spacing |
| `trace_width` | `1` | Integer 1–3; pixel line width |

```python
from indie_asset_kit import generate

board = generate("circuit", width=256, height=192, seed=2718, palette="verdant", density=0.65)
board.save("circuit.png")
```

Recipe: `examples/recipes/circuit.yaml`.

## Starfield — `starfield`

Seeded distributions form visual depth layers with different star sizes,
brightness and color. Optional glows sit behind stars. Layers are flattened to
one raster; separate parallax planes are not exported. Minimum size is 1×1.

| Parameter | Default | Allowed |
|---|---|---|
| `density` | `0.012` | Number 0–0.1; stars relative to image area |
| `layers` | `3` | Integer 1–5; visual depth layers |
| `glow` | `true` | Boolean; soft halos |

```python
from indie_asset_kit import generate

sky = generate("starfield", width=256, height=192, seed=1618, density=0.016, layers=3)
sky.save("starfield.png")
```

Recipe: `examples/recipes/starfield.yaml`. Zero density intentionally yields no
stars, and tiny images may show little seed variation.

## UI panel — `ui_panel`

Rounded borders, an inset fill, corner details and optional rivets produce a
reusable interface component. Minimum size is 16×16. The inset plus border must
fit: `2 * (inset + border) < min(width, height)`. Corner radius cannot exceed
half the smaller dimension. The panel is a raster, not a nine-patch resource.

| Parameter | Default | Allowed |
|---|---|---|
| `border` | `2` | Integer 1–8; border thickness |
| `corner_radius` | `6` | Integer 0–32, also bounded by image dimensions |
| `inset` | `5` | Integer 1–32, also bounded by available interior |
| `rivets` | `true` | Boolean; corner fasteners |

```python
from indie_asset_kit import generate

panel = generate("ui_panel", width=96, height=64, seed=5772, palette="ember", border=2, inset=5)
panel.save("panel.png")
```

Recipe: `examples/recipes/ui_panel.yaml`. Filtering, scaling and nine-slice
layout are controlled by your game engine.
