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


def _parse_from_instruction(instr: str) -> tuple[str, str | None]:
    """Return (image_ref, stage_name) from a FROM instruction, skipping flags like --platform=..."""
    tokens = instr.split()[1:]
    idx = 0
    while idx < len(tokens) and tokens[idx].startswith("--"):
        idx += 1
    image_ref = tokens[idx] if idx < len(tokens) else ""
    stage_name: str | None = None
    if idx + 2 < len(tokens) and tokens[idx + 1].upper() == "AS":
        stage_name = tokens[idx + 2]
    return image_ref, stage_name


def _is_untagged_or_latest(image_ref: str) -> bool:
    """Return True if image_ref uses :latest or has no tag (handling registry ports and @digest)."""
    without_digest = image_ref.split("@", 1)[0]
    last_segment = without_digest.rsplit("/", 1)[-1]
    if ":" not in last_segment:
        return True
    return last_segment.endswith(":latest")


def analyze_dockerfile(dockerfile_path: Path) -> list[Finding]:
    """Parse a Dockerfile and return a list of anti-pattern findings."""
    text = dockerfile_path.read_text(encoding="utf-8")
    instructions = _strip_comments_and_join_continuations(text)
    findings: list[Finding] = []

    stage_names: set[str] = set()
    stages: list[list[tuple[int, str]]] = []

    build_tool_patterns = (
        r"(?<!\w)gcc(?!\w)",
        r"(?<!\w)g\+\+(?!\w)",
        r"(?<!\w)make(?!\w)",
        r"(?<!\w)cmake(?!\w)",
        r"(?<!\w)build-essential(?!\w)",
        r"(?<!\w)rustc(?!\w)",
        r"(?<!\w)cargo(?!\w)",
    )
    pkg_install_re = re.compile(
        r"\b(?:(?:apt-get|apt)\s+(?:-{1,2}\S+\s+)*install|apk\s+add|pip3?\s+install|npm\s+install)\b"
    )
    cache_clean_markers = (
        "/var/lib/apt/lists",
        "apt-get clean",
        "apt clean",
        "--no-cache",
        "rm -rf /var/cache/apk",
        "--no-cache-dir",
        "npm cache clean",
    )

    for line_no, instr in instructions:
        upper = instr.upper()

        if upper.startswith("FROM "):
            stages.append([])
            image_ref, stage_name = _parse_from_instruction(instr)
            if image_ref and image_ref.lower() not in stage_names and image_ref.lower() != "scratch":
                if _is_untagged_or_latest(image_ref):
                    findings.append(
                        Finding(
                            rule="latest-tag",
                            severity="medium",
                            line=line_no,
                            message=f"Base image '{image_ref}' uses implicit or explicit :latest tag.",
                            recommendation="Pin a specific version or slim/alpine tag (and digest for reproducibility).",
                        )
                    )
            if stage_name:
                stage_names.add(stage_name.lower())
        elif stages:
            stages[-1].append((line_no, instr))

        if upper.startswith("RUN "):
            cmd = instr[4:].strip()
            lower_cmd = cmd.lower()

            if re.search(r"\b(?:apt-get|apt)\s+update\b", lower_cmd) and "install" not in lower_cmd:
                findings.append(
                    Finding(
                        rule="separate-apt-update",
                        severity="medium",
                        line=line_no,
                        message="Standalone 'apt-get update' creates an extra layer and risks stale package lists.",
                        recommendation="Combine 'apt-get update && apt-get install -y ...' in a single RUN.",
                    )
                )

            if pkg_install_re.search(lower_cmd):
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

        elif upper.startswith("COPY "):
            parts = [p for p in instr.split()[1:] if not p.startswith("--")]
            if len(parts) >= 2 and parts[0] in (".", "./"):
                dockerignore = dockerfile_path.parent / ".dockerignore"
                if not dockerignore.exists():
                    findings.append(
                        Finding(
                            rule="copy-without-dockerignore",
                            severity="medium",
                            line=line_no,
                            message=f"'COPY {parts[0]} ...' used without a .dockerignore file in the build context.",
                            recommendation="Add a .dockerignore file to exclude .git, build artifacts, and temporary files.",
                        )
                    )

    # Flag build tools only in the final stage.
    if stages:
        for line_no, instr in stages[-1]:
            if instr.upper().startswith("RUN "):
                lower_cmd = instr[4:].strip().lower()
                if any(re.search(pat, lower_cmd) for pat in build_tool_patterns):
                    findings.append(
                        Finding(
                            rule="build-tools-in-image",
                            severity="medium",
                            line=line_no,
                            message="Build tools referenced in final stage RUN; they bloat the runtime image.",
                            recommendation="Use a multi-stage build so compilers/build tools stay in the builder stage.",
                        )
                    )

    if len(stages) <= 1 and instructions:
        first_from_line = next((ln for ln, ins in instructions if ins.upper().startswith("FROM ")), 1)
        findings.append(
            Finding(
                rule="no-multistage-build",
                severity="low",
                line=first_from_line,
                message="Single-stage Dockerfile detected.",
                recommendation="Consider a multi-stage build if build dependencies are not needed at runtime.",
            )
        )

    return findings
