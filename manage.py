#!/usr/bin/env python
"""Project CLI helper."""

import argparse
import subprocess
import sys


def run(cmd: list[str]) -> int:
    return subprocess.call(cmd)


def main() -> int:
    parser = argparse.ArgumentParser(description="Ciclovias CABA - management commands")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("etl_run", help="Run ETL: load_raw + transform_marts")

    args = parser.parse_args()

    if args.command == "etl_run":
        code = run([sys.executable, "-m", "etl.load_raw"])
        if code != 0:
            return code
        return run([sys.executable, "-m", "etl.transform_marts"])

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
