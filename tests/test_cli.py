"""Unit tests for CLI behavior."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from p13_opt.cli import main


class TestCli(unittest.TestCase):
    def test_analyze_writes_dockerfile_findings_when_dive_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            df = Path(tmp) / "Dockerfile"
            df.write_text("FROM nginx:latest\n", encoding="utf-8")
            out_json = Path(tmp) / "report.json"

            with patch("p13_opt.cli.run_dive_analysis", side_effect=RuntimeError("dive missing")):
                rc = main(["analyze", "myimg:latest", "--dockerfile", str(df), "--json-out", str(out_json)])

            self.assertEqual(rc, 1)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["dive_error"], "dive missing")
            self.assertTrue(len(data["findings"]) > 0)


if __name__ == "__main__":
    unittest.main()
