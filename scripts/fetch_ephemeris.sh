#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${1:-$(pwd)/ephe}"
mkdir -p "$TARGET_DIR"

echo "Swiss Ephemeris data files are not bundled by default."
echo "Place the required ephemeris files into:"
echo "  $TARGET_DIR"
echo
echo "Then export:"
echo "  ASTRO_ENGINE_EPHE_DIR=$TARGET_DIR"
