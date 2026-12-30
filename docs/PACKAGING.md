# Packaging & distribution

GraphMatrix 0.0.4 ships the native Rust GPUI desktop UI (`graphmatrix-gpui`) with a
frozen Python sidecar (`graphmatrix-bridge`) that owns the Qt-free scientific core.
The legacy Python Qt and `gpui-toolkit` frontends are no longer shipped.

## Release artifacts

Pushing a `v*` tag runs `.github/workflows/release.yml`, which produces and uploads:

- **Linux x86_64**: `GraphMatrix-linux-x86_64.tar.gz` and
  `GraphMatrix-linux-x86_64.AppImage`.
- **Windows x64**: portable `GraphMatrix-windows-x64.zip` and Inno Setup
  installer `GraphMatrix-windows-x64-setup.exe`.
- **macOS**: `GraphMatrix-macos-x86_64.dmg` (also runs on Apple Silicon via Rosetta).
- `install.sh` (Linux/macOS curl installer), `install.ps1` (Windows PowerShell
  installer), and `SHA256SUMS`.

Quick install:

```bash
# Linux / macOS
curl -fsSL https://github.com/hitaishi2222/GraphMatrix/releases/latest/download/install.sh | sh

# Windows PowerShell
irm https://github.com/hitaishi2222/GraphMatrix/releases/latest/download/install.ps1 | iex
```

## Build locally

```bash
cargo build --release -p graphmatrix-gpui
python -m pip install -e ".[dev]"
python -m PyInstaller packaging/bridge.spec --noconfirm --clean
```

`packaging/build.sh` performs all three steps. The resulting UI binary is
`target/release/graphmatrix-gpui` and the sidecar bundle is under
`dist/graphmatrix-bridge/`.

## How the sidecar is found

`gm-bridge` checks `GRAPHMATRIX_BRIDGE`, then executable-relative locations
(same folder, `resources/`, `resources/bin/`, `bridge/`, macOS
`../Resources/`, and `../lib/graphmatrix/`), before falling back to a local
Python interpreter during development. Source checkouts still work with
`python -m graphmatrix.bridge`.

## Platform notes

### Linux

- The AppImage/tarball contains the Rust UI, the frozen Python sidecar and
  `rsvg-convert` when available for PDF/EPS export.
- Runtime system libraries are EGL/XKB/GLib/DBus. The AppImage is the
  recommended install; `install.sh` installs the tarball to
  `~/.local/lib/graphmatrix` and symlinks `~/.local/bin/graphmatrix-gpui`.

### Windows

- The portable zip and Inno Setup installer include `graphmatrix-gpui.exe`,
  `graphmatrix-bridge.exe` and its `_internal/` runtime.
- Code-sign the binaries with Authenticode to avoid SmartScreen warnings.

### macOS

- The app bundle places both binaries in `GraphMatrix.app/Contents/MacOS/`.
- CI builds ad-hoc signed DMGs; for public distribution, sign with a Developer
  ID and notarize the DMG.
