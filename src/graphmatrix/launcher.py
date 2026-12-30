"""Locate and launch the native Rust GPUI desktop frontend."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


def _candidates() -> list[Path]:
    exe = "graphmatrix-gpui.exe" if os.name == "nt" else "graphmatrix-gpui"
    out: list[Path] = []
    explicit = os.environ.get("GRAPHMATRIX_GPUI", "").strip()
    if explicit:
        out.append(Path(explicit).expanduser())
    found = shutil.which("graphmatrix-gpui")
    if found:
        out.append(Path(found))
    root = Path(__file__).resolve().parents[2]
    target_dir = Path(os.environ.get("CARGO_TARGET_DIR", root / "target"))
    out.extend(
        [
            target_dir / "release" / exe,
            target_dir / "debug" / exe,
            Path(sys.executable).resolve().parent / exe,
            Path(sys.executable).resolve().parent / "resources" / exe,
        ]
    )
    return out


def find_gpui_binary() -> str | None:
    for candidate in _candidates():
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def launch_gpui(paths: list[str] | None = None) -> int:
    binary = find_gpui_binary()
    if binary is None:
        print(
            "GraphMatrix native UI (`graphmatrix-gpui`) was not found.\n"
            "Install a release build or run: cargo build --release -p graphmatrix-gpui",
            file=sys.stderr,
        )
        return 1
    args = [binary, *(paths or [])]
    if os.name == "nt":
        return subprocess.call(args)  # noqa: S603
    os.execv(binary, args)  # noqa: S606
    return 0
