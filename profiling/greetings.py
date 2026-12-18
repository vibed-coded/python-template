"""Profile the greetings service without HTTP or external profiling tools."""

import argparse
import cProfile
import logging
import pstats
from pathlib import Path

from app.domains.greetings.service import greet

NAMES = ("Ada", "Grace", "Linus", "Margaret")


def positive_int(value: str) -> int:
    try:
        number = int(value)
        if number > 0:
            return number
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("must be a positive integer")


def workload(iterations: int) -> None:
    """Run the same sequence of service calls for a given iteration count."""
    for index in range(iterations):
        greet(NAMES[index % len(NAMES)])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--iterations", type=positive_int, default=10_000, help="service calls (default: 10000)"
    )
    parser.add_argument(
        "--output", type=Path, default=Path("greetings.pstats"), help="raw pstats output path"
    )
    args = parser.parse_args()

    # Include structured log record creation, but exclude output and its I/O noise.
    logger = logging.getLogger("app.domains.greetings.service")
    logger.setLevel(logging.INFO)
    logger.handlers = [logging.NullHandler()]
    logger.propagate = False

    profiler = cProfile.Profile()
    profiler.runcall(workload, args.iterations)
    try:
        profiler.dump_stats(str(args.output))
    except OSError as exc:
        parser.exit(1, f"Could not write profile to {args.output}: {exc}\n")

    print(f"Profiled {args.iterations} greetings; raw profile: {args.output}")
    stats = pstats.Stats(profiler).strip_dirs()
    print("\nTop 20 by cumulative time:")
    stats.sort_stats(pstats.SortKey.CUMULATIVE, pstats.SortKey.NFL).print_stats(20)
    print("\nTop 20 by internal time:")
    stats.sort_stats(pstats.SortKey.TIME, pstats.SortKey.NFL).print_stats(20)


if __name__ == "__main__":
    main()
