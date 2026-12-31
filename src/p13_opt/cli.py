"""CLI entrypoint for the Lightweight Docker Image Optimisation Framework."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from p13_opt.dive_analyzer import DiveAnalysis, run_dive_analysis
from p13_opt.dockerfile_analyzer import analyze_dockerfile


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="p13-opt",
        description="Lightweight Docker Image Optimisation Framework",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_analyze = subparsers.add_parser("analyze", help="Analyze an image or Dockerfile")
    p_analyze.add_argument("target", help="Docker image name/tag or path to Dockerfile")
    p_analyze.add_argument("--dockerfile", help="Optional Dockerfile path when target is an image")
    p_analyze.add_argument("--json-out", help="Write JSON analysis report to this path")

    p_optimize = subparsers.add_parser("optimize", help="Optimize a Dockerfile or image")
    p_optimize.add_argument("target", help="Path to Dockerfile or Docker image name/tag")

    p_bench = subparsers.add_parser("bench", help="Run benchmark suite")
    p_bench.add_argument("--samples-dir", default="samples", help="Directory of sample apps")

    p_report = subparsers.add_parser("report", help="Generate per-image reports")
    p_report.add_argument("--results-dir", default="results", help="Directory with benchmark results")

    return parser


def _image_recommendations(dive_res: DiveAnalysis) -> list[str]:
    recs: list[str] = []
    if dive_res.package_cache_bytes > 0:
        recs.append(
            f"Clean package-manager caches in the same RUN layer ({dive_res.package_cache_bytes} bytes detected)."
        )
    if dive_res.inefficient_bytes > 0:
        recs.append(
            f"Remove or avoid overwriting/duplicating files across layers ({dive_res.inefficient_bytes} inefficient bytes)."
        )
    if dive_res.efficiency_score < 0.90:
        recs.append(
            f"Layer efficiency is {dive_res.efficiency_score:.2%}; consider multi-stage builds or merging RUN steps."
        )
    return recs


def _cmd_analyze(args: argparse.Namespace) -> int:
    target_path = Path(args.target)
    report: dict = {"target": args.target}

    dockerfile_path: Path | None = None
    target_is_dockerfile = False
    if target_path.is_file():
        dockerfile_path = target_path
        target_is_dockerfile = True
    elif target_path.is_dir() and (target_path / "Dockerfile").is_file():
        dockerfile_path = target_path / "Dockerfile"
        target_is_dockerfile = True
    elif args.dockerfile:
        dockerfile_path = Path(args.dockerfile)

    if dockerfile_path is not None:
        findings = analyze_dockerfile(dockerfile_path)
        report["dockerfile"] = str(dockerfile_path)
        report["findings"] = [f.to_dict() for f in findings]
        print(f"Dockerfile: {dockerfile_path} ({len(findings)} findings)")
        for f in findings:
            print(f"  [{f.severity.upper()}] L{f.line} ({f.rule}): {f.message}")
            print(f"    -> {f.recommendation}")

    exit_code = 0
    if not target_is_dockerfile:
        try:
            dive_res = run_dive_analysis(args.target)
            recs = _image_recommendations(dive_res)
            report["dive"] = dive_res.to_dict()
            report["image_recommendations"] = recs
            print(f"Image: {dive_res.image}")
            print(f"  Efficiency: {dive_res.efficiency_score:.2%}")
            print(f"  Size: {dive_res.size_bytes} bytes | Inefficient: {dive_res.inefficient_bytes} bytes")
            print(f"  Layers: {dive_res.layer_count} | Package cache: {dive_res.package_cache_bytes} bytes")
            for rec in recs:
                print(f"  -> {rec}")
        except RuntimeError as exc:
            report["dive_error"] = str(exc)
            print(f"Error: {exc}", file=sys.stderr)
            exit_code = 1

    if args.json_out:
        out_path = Path(args.json_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"JSON report written to {out_path}")

    return exit_code


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "analyze":
        return _cmd_analyze(args)
    print(f"[p13-opt] command={args.command}: not implemented", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
