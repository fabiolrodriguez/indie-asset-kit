# Import into Godot

IAK exports ordinary RGBA PNG images and requires no Godot dependency. This guide
describes an import workflow; engine execution and artistic suitability must be
validated in your own project. A dedicated adapter is deferred.

1. Generate PNGs or a spritesheet into a separate output directory.
2. Copy the intended files into your Godot project's asset directory and let the
   editor import them. Keep JSON metadata outside asset folders if it is only
   build documentation.
3. For pixel sprites, choose nearest-neighbor texture filtering on the relevant
   CanvasItem or project default. Check integer display scaling to avoid uneven
   pixels. Smooth backgrounds may benefit from linear filtering instead.
4. Preserve the transparent background and avoid lossy compression for pixel
   assets. Inspect the imported alpha edges at your intended display scale.
5. For a sheet, use metadata frame positions and dimensions to configure
   AtlasTexture regions or your own slicing workflow. If padding is nonzero,
   account for it explicitly rather than assuming adjacent cells.

Batch frames are variations; their order does not imply an animation timeline.
UI panels are regular textures, not automatic nine-patch definitions. Choose
stretch margins manually for your layout and test the corners at target sizes.

Filtering and import controls vary by engine version. Consult the official
[Godot importing-images documentation](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_images.html)
and [2D rendering documentation](https://docs.godotengine.org/en/stable/tutorials/2d/index.html)
for the version installed in your project.
