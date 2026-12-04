# CLI reference

The executable is `iak`; `python -m indie_asset_kit` is equivalent. Commands are
non-interactive and use the same API as Python callers.

```text
iak --help
iak --version
iak generators list [--json]
iak generators info GENERATOR [--json]
iak palettes list [--json]
iak palettes info PALETTE [--json]
iak generate RECIPE [--seed INTEGER] [--output DIRECTORY] [--overwrite]
iak recipe validate RECIPE [--json]
iak recipe init GENERATOR [--output FILE]
iak preview RECIPE [--seed INTEGER] [--output DIRECTORY] [--overwrite]
iak doctor [--json]
```

Use each command's `--help` for its complete current option set. Discovery JSON
is intended for build tools and agents; human-readable output is the default.

## Generation

```sh
iak generate examples/recipes/spaceship.yaml --output output/ships
iak generate examples/recipes/spaceship.yaml --seed 99 --output output/ships-99
iak generate examples/recipes/spaceship.yaml --output output/ships --overwrite
```

The default output directory is `output`. Recipes determine batch count and
export options. All frames use deterministic names; export refuses existing
targets unless `--overwrite` is explicit. Paths are relative to your current
working directory, and recipe files cannot set output paths.

`preview` produces a contact sheet PNG without opening a GUI. It does not
provide an interactive editor. `doctor` reports local runtime/version information
without network checks.

## Recipes and automation

`recipe init` emits a valid starter recipe for a registered generator. Without
an output path, its recipe can be captured from stdout. Output-file creation
protects existing files. `recipe validate` parses and checks the complete recipe,
including generator-specific parameters, without generating images.

```sh
iak generators info spaceship --json
iak recipe init spaceship --output spaceship.yaml
iak recipe validate spaceship.yaml
iak generate spaceship.yaml --output output/new-ships
```

A successful command exits with zero. Invalid data and argparse usage errors
use exit code 2; filesystem failures use exit code 1, with a concise diagnostic.
Do not parse human-readable errors as a stable machine API; use Python exceptions
and discovery JSON where needed. No publishing, package download or external
service calls occur during these commands.
