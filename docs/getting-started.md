# Installation and quick start

## Install a checkout

Requires Python 3.11+. Linux, Windows and macOS are CI targets. Actual local
bootstrap verification is reported separately; CI configuration alone does not
establish compatibility.

```sh
git clone https://github.com/fabiolrodriguez/indie-asset-kit.git
cd indie-asset-kit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
iak --version
iak doctor
```

On Windows use `py -3.12 -m venv .venv` and
`.venv\Scripts\Activate.ps1`. If activation is unavailable, replace `python`
and `iak` with the full paths inside the virtual environment. An unpublished
checkout is the documented installation source; no PyPI availability is claimed.

Installation may download dependencies. Once installed, generation needs no
network connection. To move to an offline machine, prepare compatible wheels for
the target OS/Python on a connected machine, then install with pip's
`--no-index --find-links` options.

## First image

```python
from indie_asset_kit import generate

result = generate("spaceship", width=32, height=32, seed=42)
result.save("spaceship.png")
```

Or generate from a committed recipe at the repository root:

```sh
iak generate examples/recipes/spaceship.yaml --output output/ships
iak generate examples/recipes/custom_palette.json --output output/warm-ship
```

Existing files are protected. Choose a new directory or explicitly use
`--overwrite` when replacing your own output. Output paths are relative to the
process working directory, not to the recipe file.

## Explore

```sh
iak generators list
iak generators info texture --json
iak palettes list
iak palettes info retro_space --json
iak recipe init spaceship
iak recipe validate examples/recipes/spaceship.yaml
```

See the [CLI reference](cli.md) for options and exit behavior. For a full local
development setup, follow the [contributor guide](contributing.md).
