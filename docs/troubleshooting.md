# Troubleshooting and FAQ

## `iak` is not found

Activate the environment containing IAK, or run its executable by absolute path.
`python -m indie_asset_kit --help` is an equivalent interface when `python`
points to the correct environment. Confirm installation with `python -m pip show
indie-asset-kit`.

## Recipe validation failed

Use `iak recipe validate FILE --json` to inspect resolved data after fixing the
reported field. Check the generator's JSON schema with `iak generators info ID
--json`. Field names are exact: schema v1 uses top-level `width` and `height`,
not a `size` block. Strings such as `"32"` and `"true"` are not integers/booleans.
Unsupported keys are errors rather than ignored options.

## The output already exists

Choose a new output directory, or use `--overwrite`/`overwrite=True` to replace
specific generated targets intentionally. Recipe initialization always protects
an existing recipe file. Avoid reusing a directory containing unrelated files.

## A batch works but a sheet fails

Large padding or column counts can exceed composite allocation limits. Use a
more compact layout, fewer frames or smaller dimensions. Individual PNG export
does not require a sheet.

## A changed seed produced the same image

Not all configurations have many possible outcomes. Zero star density, a
one-color palette, tiny dimensions and two-phase checker patterns can reduce
variation. Determinism means equal inputs reproduce outputs; it does not imply
every seed is unique.

## A software update changed pixels

Generator algorithms, default parameters and dependencies can change raster
output. Preserve resolved recipes and metadata, and pin the software environment
for long-lived production assets. No cross-version or cross-platform byte
identity is promised.

## Pixel art looks blurred in an engine

Use nearest-neighbor texture filtering and appropriate display scaling. See the
[Godot guide](godot.md). Preview enlargement also uses nearest-neighbor sampling.

## Does generation need internet, AI or a GPU?

No. Installation may download Python dependencies; asset generation uses local
procedural algorithms on the CPU. There is no model inference, account,
telemetry or network service. Audio/3D/GUI/MCP are deferred.

## Can I use the output commercially?

The project intends unrestricted use of its own generated imagery without a
source-attribution condition on the images. Custom inputs retain their own
obligations, and legal clearance of every possible output is not guaranteed.
See [licensing](licensing.md).

## How do I report a bug?

Provide a minimal recipe, exact command, expected/actual behavior and `iak doctor`
output. Remove private paths or data. Security-sensitive problems follow the
root SECURITY.md reporting guidance rather than a public issue.
