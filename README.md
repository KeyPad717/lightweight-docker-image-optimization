# Lightweight Docker Image Optimisation Framework (P13)

A Python CLI (`p13-opt`) that analyses Dockerfiles and Docker images for wasted space, redundant layers, package-manager caches, and anti-patterns, and (in later phases) applies rule-based optimizations verified by smoke tests.

## Setup
```bash
# 1. Check required tools (docker, dive, trivy, grype, python3)
./scripts/check_env.sh

# 2. (Optional) Install in editable mode
pip install -e .
```

## Usage
```bash
# Analyze a Dockerfile
PYTHONPATH=src python3 -m p13_opt.cli analyze samples/python/Dockerfile

# Analyze a built Docker image (requires dive) and its Dockerfile
PYTHONPATH=src python3 -m p13_opt.cli analyze my-image:latest --dockerfile samples/python/Dockerfile --json-out results/python.json
```

## Running Tests
```bash
make test
```
