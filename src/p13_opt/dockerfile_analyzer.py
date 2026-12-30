"""Dockerfile parser and anti-pattern detector."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import re


@dataclass
class Finding:
    rule: str
    severity: str
    line: int
    message: str
    recommendation: str

    def to_dict(self) -> dict:
        return asdict(self)


def _strip_comments_and_join_continuations(text: str) -> list[tuple[int, str]]:
    """Return (start_line, joined_instruction) pairs from Dockerfile text."""
    instructions: list[tuple[int, str]] = []
    buf = ""
    start_line = 0

    for idx, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not buf and (not stripped or stripped.startswith("#")):
            continue
        if not buf:
            start_line = idx
        if stripped.endswith("\\"):
            buf += stripped[:-1].rstrip() + " "
        else:
            buf += stripped
            instructions.append((start_line, buf.strip()))
            buf = ""

    if buf:
        instructions.append((start_line, buf.strip()))
    return instructions


def analyze_dockerfile(dockerfile_path: Path) -> list[Finding]:
    """Parse a Dockerfile and return a list of anti-pattern findings."""
    text = dockerfile_path.read_text(encoding="utf-8")
    instructions = _strip_comments_and_join_continuations(text)
    findings: list[Finding] = []

    from_count = 0
    last_from_line = 0
    has_apt_update_alone = False

    build_tool_pkgs = ("gcc", "g++", "make", "cmake", "build-essential", "rustc", "cargo")
    cache_clean_markers = (
        "/var/lib/apt/lists",
        "apt-get clean",
        "--no-cache",
        "rm -rf /var/cache/apk",
        "--no-cache-dir",
        "npm cache clean",
    )

    for line_no, instr in instructions:
        upper = instr.upper()

        if upper.startswith("FROM "):
            from_count += 1
            last_from_line = line_no
            image_ref = instr.split()[1]
            if ":" not in image_ref or image_ref.endswith(":latest"):
                findings.append(
                    Finding(
                        rule="latest-tag",
                        severity="medium",
                        line=line_no,
                        message=f"Base image '{image_ref}' uses implicit or explicit :latest tag.",
                        recommendation="Pin a specific version or slim/alpine tag (and digest for reproducibility).",
                    )
                )

        elif upper.startswith("RUN "):
            cmd = instr[4:].strip()
            lower_cmd = cmd.lower()

            if re.search(r"\bapt-get\s+update\b", lower_cmd) and "install" not in lower_cmd:
                has_apt_update_alone = True
                findings.append(
                    Finding(
                        rule="separate-apt-update",
                        severity="medium",
                        line=line_no,
                        message="Standalone 'apt-get update' creates an extra layer and risks stale package lists.",
                        recommendation="Combine 'apt-get update && apt-get install -y ...' in a single RUN.",
                    )
                )

            if any(pkg_cmd in lower_cmd for pkg_cmd in ("apt-get install", "apk add", "pip install", "npm install")):
                if not any(marker in lower_cmd for marker in cache_clean_markers):
                    findings.append(
                        Finding(
                            rule="no-cache-cleanup",
                            severity="high",
                            line=line_no,
                            message="Package installation without cache cleanup leaves package-manager caches in the layer.",
                            recommendation="Clean caches in the same RUN (e.g., 'rm -rf /var/lib/apt/lists/*' or '--no-cache').",
                        )
                    )

            if any(re.search(rf"\b{re.escape(tool)}\b", lower_cmd) for tool in build_tool_pkgs):
                findings.append(
                    Finding(
                        rule="build-tools-in-image",
                        severity="medium",
                        line=line_no,
                        message="Build tools referenced in RUN; if in final stage, they bloat the runtime image.",
                        recommendation="Use a multi-stage build so compilers/build tools stay in the builder stage.",
                    )
                )

        elif upper.startswith("COPY "):
            parts = instr.split()
            if len(parts) >= 3 and parts[1] == ".":
                dockerignore = dockerfile_path.parent / ".dockerignore"
                if not dockerignore.exists():
                    findings.append(
                        Finding(
                            rule="copy-without-dockerignore",
                            severity="medium",
                            line=line_no,
                            message="'COPY . .' used without a .dockerignore file in the build context.",
                            recommendation="Add a .dockerignore file to exclude .git, build artifacts, and temporary files.",
                        )
                    )

    if from_count <= 1 and last_from_line > 0:
        findings.append(
            Finding(
                rule="no-multistage-build",
                severity="low",
                line=last_from_line,
                message="Single-stage Dockerfile detected.",
                recommendation="Consider a multi-stage build if build dependencies are not needed at runtime.",
            )
        )

    return findings
