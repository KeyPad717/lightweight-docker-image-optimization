"""CLI entrypoint for the Lightweight Docker Image Optimisation Framework."""

import argparse
import sys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="p13-opt",
        description="Lightweight Docker Image Optimisation Framework",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_analyze = subparsers.add_parser("analyze", help="Analyze an image or Dockerfile")
    p_analyze.add_argument("target", help="Docker image name/tag or path to Dockerfile")

    p_optimize = subparsers.add_parser("optimize", help="Optimize a Dockerfile or image")
    p_optimize.add_argument("target", help="Path to Dockerfile or Docker image name/tag")

    p_bench = subparsers.add_parser("bench", help="Run benchmark suite")
    p_bench.add_argument("--samples-dir", default="samples", help="Directory of sample apps")

    p_report = subparsers.add_parser("report", help="Generate per-image reports")
    p_report.add_argument("--results-dir", default="results", help="Directory with benchmark results")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    print(f"[p13-opt] command={args.command} (not yet implemented)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
