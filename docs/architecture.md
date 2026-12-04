# Architecture

## Boundaries

The project uses a Python `src` layout. Core image data is a Pillow RGBA image,
wrapped by a small mutable Canvas. Runtime dependencies are Pillow for pixels,
Pydantic for strict schemas and PyYAML for safe recipe input. Standard-library
argparse provides the CLI. NumPy, game engines and external services are not
required.

| Module | Responsibility |
|---|---|
| `core/` | Canvas, local RNG creation, deterministic seed derivation and limits |
| `palettes.py` | Immutable colors/roles, original built-ins and palette loading |
| `primitives.py` | Reusable geometry, gradients, noise and masks |
| `effects.py` | Transformations returning independent canvases |
| `generators/` | Strict parameter models, explicit registry and rendering algorithms |
| `api.py` | Validation and single/batch generator orchestration |
| `results.py` | Image and batch results with reproduction metadata |
| `recipes.py`, `_data.py` | Bounded safe input and versioned schema validation |
| `exporters.py` | PNG, sheets, metadata, safe names and allocation checks |
| `cli.py` | Non-interactive interface over the same library behavior |

`__init__.py` exposes the documented package API. Undocumented helpers are
internal; 0.x public interfaces may change with a changelog entry. A future GUI
or MCP adapter should call the same API, without changing rendering algorithms.

## Generator lifecycle

1. Resolve an explicit registered descriptor by ID.
2. Validate dimensions, seed, palette and the generator-specific parameter model.
3. Construct a local RNG and call the renderer.
4. Return an RGBA result containing resolved inputs and generator version.
5. Export through independent image/sheet writers when the caller requests it.

Descriptors contain metadata, version, defaults, JSON schema, size validation
and renderer. New built-ins register explicitly; recipes never specify Python
modules. This offers a clear extension point without a dynamic plugin system.

## Seed propagation and reproducibility

RNGs are local `random.Random` objects. Sub-seeds are derived from a root integer
and a named namespace using a stable cryptographic digest, never Python's
process-randomized `hash()`. Batch frame zero uses the root seed; frame `i > 0`
uses `derive_seed(seed, f"frame:{i}")`. Increasing count preserves earlier frames.
Composite algorithms use named child seeds where separate procedural stages
benefit from independent random streams.

Tests compare pixels under identical inputs and dependency versions. They also
check that intended stochastic generators vary across seeds without assuming
every possible seed must produce a unique image. Cross-platform or cross-version
PNG byte identity is not guaranteed. Metadata records relevant versions; preserve
an environment lock or wheel set for production pipelines needing long-term replay.

## Recipe and export lifecycle

The bounded input loader accepts UTF-8 JSON/YAML mappings and rejects duplicates,
unsafe YAML constructs and oversized documents. Schema-v1 validation rejects
unknown fields and resolves palette data and parameter defaults before rendering.
Paths are supplied by API/CLI callers; recipes cannot import files or select
arbitrary output filenames. No eval, shell evaluation or user module imports occur.

The exporter calculates sizes and target paths before writing. Sheets use
row-major frames and explicit metadata coordinates. Overwrite is opt-in. Normal
filesystem failures remain visible; a multi-file export is not a general
transaction and can leave completed files if a later write fails.

## Testing and security

Tests cover validation, local-state isolation, determinism, composition, effects,
generator invariants, recipes, CLI and metadata. Integration checks exercise a
built wheel in a fresh virtual environment outside the checkout. CI targets a
small OS/Python matrix; actual executed results must be reported separately.

Input and image limits are proportional safeguards rather than a sandbox.
Untrusted callers should still run generation with appropriate filesystem and
process isolation. Dependency updates and visual changes require review; avoid
heavy dependencies until a demonstrated algorithm or measured workload needs them.

## Bootstrap inspection

The initial checkout was empty, with no prior commits, implementation or license.
No reusable generator was present in this repository; the implementation was
created cleanly. Unrelated game repositories were not modified or imported.
Private shared-memory conventions were available locally; public documentation,
installation and tests do not depend on them or contain private project content.
