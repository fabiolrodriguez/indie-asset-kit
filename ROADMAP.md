# Roadmap

## Bootstrap milestones

The bootstrap implementation is under integration. A milestone is complete only
after its code, documentation and relevant checks have been verified centrally.

| Milestone | Scope | Status |
|---|---|---|
| 0 | Packaging, architecture, agent guidance, tooling and CI | Implemented; validation pending |
| 1 | Canvas, seeds, palettes, drawing, composition and effects | In progress |
| 2 | Generator descriptors and five procedural generators | In progress |
| 3 | Safe recipes, discovery and CLI | In progress |
| 4 | PNG, batches, sheets, metadata and reproducible gallery | In progress |
| 5 | Integration, independent review, wheel smoke and hardening | Pending |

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
