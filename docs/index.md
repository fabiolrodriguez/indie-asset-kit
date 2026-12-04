# Indie Asset Kit

**Create game assets through algorithms, not generative AI.**

IAK is a Python framework for offline procedural game-asset generation. Version
0.1.0 provides deterministic images, reusable drawing operations, original
palettes, recipes and the `iak` CLI. The package is engine agnostic and has no
AI, telemetry, account or network dependency during generation.

Start with [installation](getting-started.md), then use the
[Python API](python-api.md) or [CLI](cli.md). Artists and build pipelines can use
[YAML/JSON recipes](recipes.md) without writing Python.

The current [generators](generators.md) produce spaceships, tileable textures,
circuit backgrounds, starfields and UI panels. Output formats are PNG and JSON;
spritesheets and contact sheets support batch workflows. API and output changes
remain possible during 0.x; record complete inputs and versions for reproducibility.

Audio, 3D, GUI, MCP, dynamic plugins and animation synthesis are future work.
Read the [architecture](architecture.md) and [decisions](decisions.md) to extend
the current implementation, and [licensing](licensing.md) before distributing
software or custom-input assets.
