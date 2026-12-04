# Roadmap

## Bootstrap milestones

The initial MVP is implemented and locally validated on macOS arm64 with Python
3.11.2. See [delivery report](docs/bootstrap-report.md) for evidence and limits.
Configured cross-platform CI has not been executed remotely during bootstrap.

| Milestone | Scope | Status |
|---|---|---|
| 0 | Packaging, architecture, agent guidance, tooling and CI | Complete; remote CI awaits authorized push |
| 1 | Canvas, seeds, palettes, drawing, composition and effects | Complete |
| 2 | Generator descriptors and five procedural generators | Complete |
| 3 | Safe recipes, discovery and CLI | Complete |
| 4 | PNG, batches, sheets, metadata and reproducible gallery | Complete; gallery visually inspected |
| 5 | Integration, independent review, wheel smoke and hardening | Complete for local MVP gates |

## Next development work

- Review real game-import workflows and asset quality with developers.
- Establish supported dependency-version combinations and visual regression policy.
- Add selected generator improvements from concrete use cases.
- Consider a Godot-specific adapter only when PNG import proves insufficient.

## Deferred

Audio synthesis, 3D meshes, animation generators, advanced composition graphs,
GUI, MCP adapter, third-party plugin distribution and additional export formats
are outside the initial MVP. Dynamic code loading and a plugin marketplace are
not planned for the bootstrap. Publishing to PyPI requires a separate release
decision and authorization.
