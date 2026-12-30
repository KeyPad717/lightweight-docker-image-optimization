"""Dive integration and layer analysis."""

from __future__ import annotations

from dataclasses import dataclass, asdict
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


CACHE_PATH_MARKERS = (
    "/var/lib/apt/lists",
    "/var/cache/apt",
    "/var/cache/apk",
    "/root/.cache/pip",
    "/root/.npm",
)


@dataclass
class LayerSummary:
    index: int
    id: str
    size_bytes: int
    command: str


@dataclass
class DiveAnalysis:
    image: str
    efficiency_score: float
    size_bytes: int
    wasted_bytes: int
    layer_count: int
    largest_layers: list[LayerSummary]
    inefficient_files: list[dict]
    package_cache_bytes: int

    def to_dict(self) -> dict:
        data = asdict(self)
        data["largest_layers"] = [asdict(layer) for layer in self.largest_layers]
        return data


def parse_dive_json(image: str, data: dict, top_n_layers: int = 5) -> DiveAnalysis:
    """Parse Dive JSON output into a structured DiveAnalysis."""
    image_info = data.get("image", {})
    layers_raw = data.get("layer", [])
    inefficient_raw = image_info.get("inefficientFiles", [])

    layers = [
        LayerSummary(
            index=int(layer.get("index", idx)),
            id=str(layer.get("id", "")),
            size_bytes=int(layer.get("sizeBytes", 0)),
            command=str(layer.get("command", "")),
        )
        for idx, layer in enumerate(layers_raw)
    ]
    largest_layers = sorted(layers, key=lambda l: l.size_bytes, reverse=True)[:top_n_layers]

    inefficient_files = []
    package_cache_bytes = 0
    for item in inefficient_raw:
        path = str(item.get("path", ""))
        wasted = int(item.get("wastedBytes", item.get("sizeBytes", 0)))
        inefficient_files.append(
            {
                "path": path,
                "count": int(item.get("count", 1)),
                "wasted_bytes": wasted,
            }
        )
        if any(marker in path for marker in CACHE_PATH_MARKERS):
            package_cache_bytes += wasted

    return DiveAnalysis(
        image=image,
        efficiency_score=float(image_info.get("efficiencyScore", 0.0)),
        size_bytes=int(image_info.get("sizeBytes", 0)),
        wasted_bytes=int(image_info.get("wastedBytes", 0)),
        layer_count=len(layers),
        largest_layers=largest_layers,
        inefficient_files=inefficient_files,
        package_cache_bytes=package_cache_bytes,
    )


def run_dive_analysis(image: str) -> DiveAnalysis:
    """Run `dive --json` on a local Docker image and return DiveAnalysis."""
    if shutil.which("dive") is None:
        raise RuntimeError("dive is not installed or not on PATH. Run ./scripts/check_env.sh.")

    with tempfile.TemporaryDirectory() as tmp:
        out_json = Path(tmp) / "dive.json"
        cmd = ["dive", image, "--json", str(out_json)]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0 or not out_json.exists():
            raise RuntimeError(f"dive failed for '{image}': {proc.stderr.strip() or proc.stdout.strip()}")
        data = json.loads(out_json.read_text(encoding="utf-8"))

    return parse_dive_json(image, data)
