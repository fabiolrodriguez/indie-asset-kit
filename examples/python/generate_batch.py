"""Generate a sprite batch and export its frame coordinates."""

from indie_asset_kit import generate_batch

ships = generate_batch("spaceship", count=16, width=32, height=32, seed=4281)
ships.save("output/ships", spritesheet=True, columns=4, metadata=True)
