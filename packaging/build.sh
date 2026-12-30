#!/usr/bin/env bash
# Build the native GPUI frontend and its bundled Python sidecar for this OS.
set -euo pipefail

cd "$(dirname "$0")/.."

echo "Building native UI…"
cargo build --release -p graphmatrix-gpui

echo "Installing Python dependencies…"
python -m pip install --upgrade pip >/dev/null
python -m pip install -e ".[dev]" >/dev/null

echo "Building Python bridge sidecar…"
python -m PyInstaller packaging/bridge.spec --noconfirm --clean

echo
echo "Done. Binaries: target/release/graphmatrix-gpui and dist/graphmatrix-bridge/"
