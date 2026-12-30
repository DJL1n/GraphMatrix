#!/usr/bin/env sh
# GraphMatrix curl installer for Linux and macOS.
set -eu

REPO="${GRAPHMATRIX_REPO:-hitaishi2222/GraphMatrix}"
VERSION="${GRAPHMATRIX_VERSION:-latest}"
OS="$(uname -s)"
ARCH="$(uname -m)"

if [ "$VERSION" = "latest" ]; then
  BASE="https://github.com/${REPO}/releases/latest/download"
else
  case "$VERSION" in v*) TAG="$VERSION" ;; *) TAG="v$VERSION" ;; esac
  BASE="https://github.com/${REPO}/releases/download/${TAG}"
fi

case "$OS" in
  Linux)
    case "$ARCH" in
      x86_64|amd64) ASSET="GraphMatrix-linux-x86_64.tar.gz" ;;
      aarch64|arm64) ASSET="GraphMatrix-linux-aarch64.tar.gz" ;;
      *) echo "Unsupported Linux architecture: $ARCH" >&2; exit 1 ;;
    esac
    ;;
  Darwin)
    case "$ARCH" in
      x86_64) ASSET="GraphMatrix-macos-x86_64.dmg" ;;
      arm64) ASSET="GraphMatrix-macos-aarch64.dmg" ;;
      *) echo "Unsupported macOS architecture: $ARCH" >&2; exit 1 ;;
    esac
    ;;
  *) echo "Unsupported OS: $OS" >&2; exit 1 ;;
esac

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "Downloading ${BASE}/${ASSET}"
curl -fsSL "$BASE/$ASSET" -o "$TMP/$ASSET"
if curl -fsSL "$BASE/SHA256SUMS" -o "$TMP/SHA256SUMS" 2>/dev/null; then
  if command -v sha256sum >/dev/null 2>&1; then
    (cd "$TMP" && grep " $ASSET\$" SHA256SUMS | sha256sum -c -)
  elif command -v shasum >/dev/null 2>&1; then
    (cd "$TMP" && grep " $ASSET\$" SHA256SUMS | shasum -a 256 -c -)
  fi
fi

if [ "$OS" = "Darwin" ]; then
  MOUNT="$TMP/mnt"
  mkdir -p "$MOUNT"
  hdiutil attach -nobrowse -quiet -mountpoint "$MOUNT" "$TMP/$ASSET"
  mkdir -p "$HOME/Applications"
  rm -rf "$HOME/Applications/GraphMatrix.app"
  cp -R "$MOUNT/GraphMatrix.app" "$HOME/Applications/GraphMatrix.app"
  hdiutil detach -quiet "$MOUNT"
  echo "Installed to $HOME/Applications/GraphMatrix.app"
  exit 0
fi

APP_DIR="${GRAPHMATRIX_HOME:-$HOME/.local/lib/graphmatrix}"
BIN_DIR="${GRAPHMATRIX_BIN_DIR:-$HOME/.local/bin}"
mkdir -p "$APP_DIR" "$BIN_DIR"
rm -rf "$APP_DIR.new"
mkdir -p "$APP_DIR.new"
tar -xzf "$TMP/$ASSET" -C "$APP_DIR.new"
rm -rf "$APP_DIR"
mv "$APP_DIR.new" "$APP_DIR"
ln -sf "$APP_DIR/graphmatrix-gpui" "$BIN_DIR/graphmatrix-gpui"
ln -sf "$APP_DIR/graphmatrix-gpui" "$BIN_DIR/graphmatrix"
if [ -f "$APP_DIR/graphmatrix.desktop" ] && [ -d "$HOME/.local/share/applications" ]; then
  cp "$APP_DIR/graphmatrix.desktop" "$HOME/.local/share/applications/graphmatrix.desktop"
fi
echo "Installed GraphMatrix to $APP_DIR (symlink: $BIN_DIR/graphmatrix-gpui)"
case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo "Add $BIN_DIR to PATH, or run $BIN_DIR/graphmatrix-gpui" ;;
esac
