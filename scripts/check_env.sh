#!/usr/bin/env bash
set -u

echo "=== Development Environment Check (P13) ==="

check_cmd() {
    local cmd="$1"
    local install_hint="$2"
    if command -v "$cmd" >/dev/null 2>&1; then
        echo "[OK] $cmd -> $(command -v "$cmd")"
    else
        echo "[MISSING] $cmd ($install_hint)"
    fi
}

check_cmd docker "Install Docker Engine"
check_cmd g++ "sudo apt-get install -y g++"
check_cmd cmake "sudo apt-get install -y cmake"
check_cmd make "sudo apt-get install -y make"
check_cmd dive "https://github.com/wagoodman/dive/releases"
check_cmd trivy "https://aquasecurity.github.io/trivy/latest/getting-started/installation/"
check_cmd grype "curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b ~/.local/bin"

if docker buildx version >/dev/null 2>&1; then
    echo "[OK] docker buildx -> $(docker buildx version)"
else
    echo "[INFO] docker buildx not found; use DOCKER_BUILDKIT=1 docker build or install docker-buildx"
fi
