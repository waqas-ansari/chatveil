#!/usr/bin/env bash
# Build a Chrome Web Store–ready zip in dist/. Runs the privacy audit first.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 scripts/audit.py

version=$(python3 -c 'import json; print(json.load(open("manifest.json"))["version"])')
out="dist/chatveil-${version}.zip"
mkdir -p dist
rm -f "$out"
zip -r -X -q "$out" manifest.json icons src LICENSE -x '*.DS_Store'
echo "Built $out"
