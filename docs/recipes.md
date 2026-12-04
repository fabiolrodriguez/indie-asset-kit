# YAML and JSON recipes

Recipes are declarative data, parsed safely and validated before generation.
There are no expressions, imports, shell commands or executable Python fields.

```yaml
schema_version: 1
generator: spaceship
seed: 4281
count: 16
width: 32
height: 32
palette: retro_space
parameters:
  complexity: 0.7
  outline: true
  engine_glow: true
export:
  spritesheet: true
  metadata: true
  columns: 4
  padding: 0
```

## Schema version 1

| Field | Default | Meaning |
|---|---|---|
| `schema_version` | `1` | Only version 1 is supported |
| `generator` | Required | Explicit built-in generator ID |
| `seed` | `0` | Integer in `[-2**63, 2**128)` |
| `count` | `1` | Number of independent variations, 1–128 |
| `width`, `height` | `64` each | Pixel dimensions, 1–2048, with generator-specific minimums |
| `palette` | `retro_space` | Built-in name or inline palette mapping |
| `parameters` | `{}` | Strict generator-specific options; missing options use defaults |
| `export.spritesheet` | `false` | Export a packed PNG sheet in addition to individual frames |
| `export.metadata` | `true` | Export metadata JSON |
| `export.columns` | `null` | Automatic sheet columns, or an integer 1–128 |
| `export.padding` | `0` | Transparent gap between sheet cells, integer 0–64 |

Unknown fields are errors. Types are validated without string-to-number or
string-to-boolean coercion. Nonfinite numbers are rejected. YAML/JSON files must
be UTF-8 and no larger than 1 MiB. Duplicate mapping fields and unsafe YAML
constructs are rejected. Files must use `.yaml`, `.yml` or `.json` extensions.
Configuration structure is also bounded to 16,384 nodes and 32 nesting levels;
YAML has a 16,384-token limit before construction.

Batch allocation is capped at 16,777,216 source pixels. Composite sheet limits
are checked separately; a valid batch can still exceed a sheet limit with large
padding or a wasteful column count. See [export](export.md).

## Custom palettes

```yaml
palette:
  name: warm_metal
  colors: ["#15121f", "#734f63", "#bf826d", "#edc28c", "#fff0c2"]
  roles:
    outline: "#15121f"
    primary: "#bf826d"
    secondary: "#edc28c"
    accent: "#edc28c"
    highlight: "#fff0c2"
```

Colors also accept RGB or RGBA integer arrays. See [palette rules](palettes.md).
Recipes accept inline palette data, not external palette paths, so their meaning
does not depend on a working directory or hidden include files.

## Inspect and reproduce

```sh
iak recipe validate examples/recipes/spaceship.yaml
iak generate examples/recipes/spaceship.yaml --seed 99 --output output/ships-99
```

Python's `load_recipe(path).to_dict()` returns a resolved, JSON-safe recipe with
default parameters and complete palette data. A batch export can save this as
`recipe.resolved.json`; it remains loadable as a recipe. Seed overrides do not
modify the source file. Explicitly choose a fresh output directory or authorize
overwrite when rerunning.

Recipe schema version controls input structure. Generator version and dependency
versions also affect pixels; schema compatibility alone does not promise identical
visual results across software updates.
