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

    etl = sub.add_parser("etl_run", help="Run ETL: raw -> staging -> marts -> views")
    etl.add_argument("csv_path", nargs="?", default="data/ciclovias.csv")

    args = parser.parse_args()

    if args.command == "etl_run":
        return run([sys.executable, "-m", "etl.run_pipeline", args.csv_path])

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
