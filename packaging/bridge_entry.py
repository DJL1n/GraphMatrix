"""PyInstaller entry point for the GraphMatrix Python bridge sidecar."""

from graphmatrix.bridge.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())
