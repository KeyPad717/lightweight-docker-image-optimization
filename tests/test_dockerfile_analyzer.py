"""Unit tests for Dockerfile anti-pattern detection."""

from pathlib import Path
import tempfile
import unittest

from p13_opt.dockerfile_analyzer import analyze_dockerfile


class TestDockerfileAnalyzer(unittest.TestCase):
    def _analyze_text(self, content: str) -> list:
        with tempfile.TemporaryDirectory() as tmp:
            df = Path(tmp) / "Dockerfile"
            df.write_text(content, encoding="utf-8")
            return analyze_dockerfile(df)

    def test_detects_common_antipatterns(self):
        findings = self._analyze_text(
            "FROM nginx:latest\nRUN apt-get update\nRUN apt-get install -y curl\nCOPY . .\n"
        )
        rules = {f.rule for f in findings}
        self.assertIn("latest-tag", rules)
        self.assertIn("separate-apt-update", rules)
        self.assertIn("no-cache-cleanup", rules)
        self.assertIn("copy-without-dockerignore", rules)
        self.assertIn("no-multistage-build", rules)

    def test_detects_gpp_in_final_stage(self):
        findings = self._analyze_text("FROM ubuntu:24.04\nRUN apt-get install -y --no-install-recommends g++\n")
        self.assertIn("build-tools-in-image", {f.rule for f in findings})

    def test_stage_name_not_flagged_as_latest(self):
        findings = self._analyze_text(
            "FROM golang:1.22 AS build\nRUN go build\nFROM build\nCMD [\"/app\"]\n"
        )
        self.assertNotIn("latest-tag", {f.rule for f in findings})

    def test_from_platform_flag_handled(self):
        findings = self._analyze_text("FROM --platform=linux/amd64 python:3.12-slim\n")
        self.assertNotIn("latest-tag", {f.rule for f in findings})

    def test_registry_with_port_untagged_flagged(self):
        findings = self._analyze_text("FROM localhost:5000/app\n")
        self.assertIn("latest-tag", {f.rule for f in findings})

    def test_apt_variants_and_copy_dot_slash(self):
        findings = self._analyze_text(
            "FROM ubuntu:24.04\nRUN apt install curl\nRUN apt-get -y install wget\nCOPY ./ /app/\n"
        )
        rules = [f.rule for f in findings]
        self.assertEqual(rules.count("no-cache-cleanup"), 2)
        self.assertIn("copy-without-dockerignore", rules)

    def test_build_tools_ignored_in_builder_stage(self):
        findings = self._analyze_text(
            "FROM ubuntu:24.04 AS builder\nRUN apt-get update && apt-get install -y g++ && rm -rf /var/lib/apt/lists/*\n"
            "FROM ubuntu:24.04\nCOPY --from=builder /app /app\n"
        )
        self.assertNotIn("build-tools-in-image", {f.rule for f in findings})

    def test_long_options_in_apt_install(self):
        findings = self._analyze_text(
            "FROM ubuntu:24.04\nRUN apt-get --yes install curl\nRUN apt-get --no-install-recommends install wget\n"
        )
        self.assertEqual([f.rule for f in findings].count("no-cache-cleanup"), 2)

    def test_apt_clean_counts_as_cleanup(self):
        findings = self._analyze_text(
            "FROM ubuntu:24.04\nRUN apt update && apt install -y curl && apt clean\n"
        )
        self.assertNotIn("no-cache-cleanup", {f.rule for f in findings})


if __name__ == "__main__":
    unittest.main()
