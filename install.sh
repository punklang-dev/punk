#!/usr/bin/env sh
# punk 0.7.0 one-line installer (Linux x86-64, 0 dependencies, 0 libc)
# Usage: curl -fsSL https://raw.githubusercontent.com/punklang-dev/punk/main/install.sh | sh
set -eu

REPO="punklang-dev/punk"
INSTALL_DIR="${PUNK_INSTALL_DIR:-$HOME/.local/bin}"
ARCH="$(uname -m)"
OS="$(uname -s)"

if [ "$OS" != "Linux" ] || [ "$ARCH" != "x86_64" ]; then
    echo "punk prebuilt binaries currently target Linux x86_64 (detected: $OS $ARCH)."
    echo "See https://github.com/$REPO for ARM64 cross-compilation and source builds."
    exit 1
fi

mkdir -p "$INSTALL_DIR"
TMP_BIN="$(mktemp /tmp/punk_install.XXXXXX)"
trap 'rm -f "$TMP_BIN"' EXIT

URL="https://github.com/$REPO/raw/main/punk"
echo "Downloading punk from $URL ..."
if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$URL" -o "$TMP_BIN"
elif command -v wget >/dev/null 2>&1; then
    wget -qO "$TMP_BIN" "$URL"
else
    echo "Error: curl or wget is required."
    exit 1
fi

chmod +x "$TMP_BIN"
cp "$TMP_BIN" "$INSTALL_DIR/punk"
cp "$TMP_BIN" "$INSTALL_DIR/punkc"

echo "Installed: $("$INSTALL_DIR/punk" --version)"
case ":$PATH:" in
    *":$INSTALL_DIR:"*)
        echo "Ready! Try: punk --help"
        ;;
    *)
        echo "Add $INSTALL_DIR to your PATH:"
        echo "  export PATH=\"$INSTALL_DIR:\$PATH\""
        ;;
esac
