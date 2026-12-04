"""Small repeatable CPU baseline, not a cross-machine performance guarantee."""

import argparse
import json
import platform
import statistics
from time import perf_counter

from indie_asset_kit import __version__, generate, list_generators


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, choices=range(16, 513), default=128, metavar="16..512")
    parser.add_argument("--repeat", type=int, choices=range(1, 21), default=3, metavar="1..20")
    args = parser.parse_args()
    timings = {}
    for definition in list_generators():
        samples = []
        for _ in range(args.repeat):
            start = perf_counter()
            generate(definition.id, width=args.size, height=args.size, seed=42)
            samples.append(perf_counter() - start)
        timings[definition.id] = {
            "median_seconds": statistics.median(samples),
            "samples_seconds": samples,
        }
    print(
        json.dumps(
            {
                "framework_version": __version__,
                "python": platform.python_version(),
                "system": platform.system(),
                "machine": platform.machine(),
                "size": args.size,
                "repeat": args.repeat,
                "seed": 42,
                "timings": timings,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
