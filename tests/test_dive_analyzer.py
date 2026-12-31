"""Unit tests for Dive JSON parsing and layer analysis."""

import unittest

from p13_opt.dive_analyzer import parse_dive_json


class TestDiveAnalyzer(unittest.TestCase):
    def test_parse_dive_json_real_keys_and_cache_dedup(self):
        # Fixture using Dive's real JSON schema: image.inefficientBytes,
        # image.fileReference (file, sizeBytes, count), and layer[].fileList (no leading '/').
        sample = {
            "layer": [
                {
                    "index": 0,
                    "id": "sha256:aaa",
                    "sizeBytes": 600000,
                    "command": "FROM ubuntu:24.04",
                    "fileList": [
                        {"path": "var/lib/apt/lists/Packages", "sizeBytes": 120000},
                        {"path": "usr/bin/env", "sizeBytes": 50000},
                    ],
                },
                {
                    "index": 1,
                    "id": "sha256:bbb",
                    "sizeBytes": 400000,
                    "command": "RUN apt-get update && apt-get install -y curl",
                    "fileList": [
                        {"path": "var/lib/apt/lists/Packages", "sizeBytes": 120000},
                        {"path": "root/.cache/pip/http/pkg.whl", "sizeBytes": 80000},
                        {"path": "root/.npm/_cacache/index", "sizeBytes": 30000},
                        {"path": "var/cache/apk/APKINDEX.tar.gz", "sizeBytes": 20000},
                    ],
                },
            ],
            "image": {
                "sizeBytes": 1000000,
                "inefficientBytes": 250000,
                "efficiencyScore": 0.75,
                "fileReference": [
                    {"file": "/var/lib/apt/lists/Packages", "count": 2, "sizeBytes": 120000},
                    {"file": "/app/tmp.bin", "count": 2, "sizeBytes": 130000},
                ],
            },
        }

        result = parse_dive_json("test:latest", sample)
        self.assertEqual(result.efficiency_score, 0.75)
        self.assertEqual(result.inefficient_bytes, 250000)
        self.assertEqual(result.layer_count, 2)
        self.assertEqual(result.largest_layers[0].id, "sha256:aaa")
        self.assertEqual(result.inefficient_files[0]["file"], "/var/lib/apt/lists/Packages")
        self.assertEqual(result.inefficient_files[0]["size_bytes"], 120000)
        # 120000 (apt, counted once) + 80000 (pip) + 30000 (npm) + 20000 (apk) = 250000
        self.assertEqual(result.package_cache_bytes, 250000)


if __name__ == "__main__":
    unittest.main()
