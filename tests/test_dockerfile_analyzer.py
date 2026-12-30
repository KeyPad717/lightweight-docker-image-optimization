"""Unit tests for Dockerfile anti-pattern detection."""

from pathlib import Path
import tempfile
import unittest

from p13_opt.dockerfile_analyzer import analyze_dockerfile


class TestDockerfileAnalyzer(unittest.TestCase):
    def test_detects_common_antipatterns(self):
        content = """FROM nginx:latest
RUN apt-get update
RUN apt-get install -y curl
COPY . .
"""
        with tempfile.TemporaryDirectory() as tmp:
            df = Path(tmp) / "Dockerfile"
            df.write_text(content, encoding="utf-8")
            rules = {f.rule for f in analyze_dockerfile(df)}

        self.assertIn("latest-tag", rules)
        self.assertIn("separate-apt-update", rules)
        self.assertIn("no-cache-cleanup", rules)
        self.assertIn("copy-without-dockerignore", rules)
        self.assertIn("no-multistage-build", rules)


if __name__ == "__main__":
    unittest.main()
