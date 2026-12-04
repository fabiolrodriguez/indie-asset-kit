"""Allow ``python -m indie_asset_kit`` to run the CLI."""

from .cli import main

raise SystemExit(main())
