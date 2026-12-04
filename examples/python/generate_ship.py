"""Generate one deterministic transparent sprite (run from any directory)."""

from indie_asset_kit import generate

ship = generate("spaceship", width=32, height=32, seed=42, palette="retro_space")
ship.save("spaceship.png")
