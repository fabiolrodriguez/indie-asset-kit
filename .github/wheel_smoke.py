"""Install a built wheel into a clean venv and exercise it outside the checkout."""

import os
import subprocess
import tempfile
import venv
from pathlib import Path


def main() -> None:
    wheels = sorted(Path("dist").glob("*.whl"))
    if len(wheels) != 1:
        raise SystemExit("Expected exactly one wheel in dist/")
    wheel = wheels[0].resolve()
    with tempfile.TemporaryDirectory(prefix="iak-wheel-") as directory:
        root = Path(directory)
        environment = root / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        executable_dir = environment / ("Scripts" if os.name == "nt" else "bin")
        python = executable_dir / ("python.exe" if os.name == "nt" else "python")
        cli = executable_dir / ("iak.exe" if os.name == "nt" else "iak")
        subprocess.run([str(python), "-m", "pip", "install", str(wheel)], check=True)
        subprocess.run([str(cli), "--version"], check=True, cwd=root)
        subprocess.run(
            [
                str(python),
                "-c",
                "from indie_asset_kit import generate; "
                "r=generate('spaceship',width=32,height=32,seed=42); "
                "r.save('ship.png'); assert r.image.mode == 'RGBA'",
            ],
            check=True,
            cwd=root,
        )
        recipe = root / "recipe.json"
        recipe.write_text(
            '{"schema_version":1,"generator":"starfield","seed":42}', encoding="utf-8"
        )
        subprocess.run(
            [str(cli), "generate", str(recipe), "--output", str(root / "assets")],
            check=True,
            cwd=root,
        )
        assert (root / "ship.png").is_file()
        assert (root / "assets" / "frame_000.png").is_file()
        print("Clean-wheel API and CLI smoke passed")


if __name__ == "__main__":
    main()
