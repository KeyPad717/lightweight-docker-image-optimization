"""Unit tests for Dive JSON parsing and layer analysis."""

import unittest

from p13_opt.dive_analyzer import parse_dive_json


class TestDiveAnalyzer(unittest.TestCase):
    def test_parse_dive_json(self):
        sample = {
            "image": {
                "sizeBytes": 1000000,
                "wastedBytes": 250000,
                "efficiencyScore": 0.75,
                "inefficientFiles": [
                    {"path": "/var/lib/apt/lists/Packages", "count": 2, "wastedBytes": 120000},
                    {"path": "/app/tmp.bin", "count": 2, "wastedBytes": 130000},
                ],
            },
            "layer": [
                {"index": 0, "id": "sha256:aaa", "sizeBytes": 600000, "command": "FROM ubuntu:24.04"},
                {"index": 1, "id": "sha256:bbb", "sizeBytes": 400000, "command": "RUN apt-get update"},
            ],
        }

        result = parse_dive_json("test:latest", sample)
        self.assertEqual(result.efficiency_score, 0.75)
        self.assertEqual(result.wasted_bytes, 250000)
        self.assertEqual(result.layer_count, 2)
        self.assertEqual(result.largest_layers[0].id, "sha256:aaa")
        self.assertEqual(result.package_cache_bytes, 120000)


if __name__ == "__main__":
    unittest.main()
