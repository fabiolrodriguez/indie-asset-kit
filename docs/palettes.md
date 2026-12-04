# Palettes

IAK includes three original palettes: `retro_space` (blue metal with amber
accents), `verdant` (greens) and `ember` (warm red/orange). These are project-authored
color selections, not copied third-party palette packs.

```python
from indie_asset_kit import Palette, generate, get_palette, list_palettes

print([palette.name for palette in list_palettes()])
print(get_palette("retro_space").to_dict())
custom = Palette(
    "warm_metal",
    ["#15121f", "#734f63", "#bf826d", "#edc28c", "#fff0c2"],
    roles={"outline": "#15121f", "primary": "#bf826d", "accent": "#fff0c2"},
)
generate("spaceship", width=32, height=32, seed=42, palette=custom).save("warm.png")
```

`Palette(name, colors, roles=None)` is immutable. Names contain 1–64 characters;
there must be 1–256 colors. Each color is `#RRGGBB`, `#RRGGBBAA`, or a list/tuple
of three/four integer channels in 0–255. RGB implies full opacity. Shorthand hex,
CSS names, floats, out-of-range channels and boolean channels are rejected.

Optional roles map semantic names to colors. Built-ins use `background`,
`outline`, `primary`, `secondary`, `accent`, `highlight` and `shadow`; a custom
palette need not supply them all. `palette.color(role, fallback=0)` uses the role
or a wrapped index into colors. Roles may define colors outside the indexed list.
There are at most 64 roles, with role names of 1–64 characters.

`get_palette` accepts a built-in name, Palette instance or inline mapping with
`name`, `colors` and `roles`. `.to_dict()` serializes complete RGBA values.
`indie_asset_kit.palettes.load_palette(path)` reads a bounded JSON/YAML mapping
with the same safe parser as recipes. Recipes use inline data rather than paths.

Palettes guide output, but shading and glow can create intermediate colors.
Texture mapping uses indexed palette colors directly. Alpha depends on both the
palette and generator. See [licensing](licensing.md) for custom-input obligations.
