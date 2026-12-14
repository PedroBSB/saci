#!/bin/sh
# SACI installer: macOS (Apple Silicon / Intel), Linux (x86_64 / arm64, incl. Raspberry Pi),
# Android (Termux). No administrator rights needed. Installs into ~/.saci.
#   curl -fsSL https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.sh | sh
set -e
REPO="${SACI_REPO:-PedroBSB/saci}"
VER="${SACI_VERSION:-latest}"
HOME_DIR="${SACI_HOME:-$HOME/.saci}"
MODEL="${SACI_MODEL:-}"
say() { printf '\033[38;2;255;90;95m●\033[0m %s\n' "$*"; }
os=$(uname -s); arch=$(uname -m)
case "$os-$arch" in
  Darwin-arm64)            target=aarch64-apple-darwin ;;          # Metal GPU
  Darwin-x86_64)           target=x86_64-apple-darwin ;;
  Linux-x86_64)            target=x86_64-unknown-linux-gnu ;;      # CPU (+ Vulkan GPU build: SACI_GPU=vulkan)
  Linux-aarch64|Linux-arm64)
    if [ -n "$PREFIX" ] && echo "$PREFIX" | grep -q com.termux; then target=aarch64-linux-android   # Android / Termux
    else target=aarch64-unknown-linux-gnu; fi ;;
  *) echo "unsupported platform $os-$arch (Windows: use install.ps1)"; exit 1 ;;
esac
[ -n "$SACI_GPU" ] && target="$target-$SACI_GPU"
if [ -n "$SACI_DOWNLOAD_BASE" ]; then base="$SACI_DOWNLOAD_BASE"           # mirrors / tests
elif [ "$VER" = latest ]; then base="https://github.com/$REPO/releases/latest/download"
else base="https://github.com/$REPO/releases/download/$VER"; fi
url="$base/saci-$target.tar.gz"
export SACI_REGISTRY="${SACI_REGISTRY:-$base}"
say "Installing SACI for $target into $HOME_DIR"
command -v curl >/dev/null || { echo "curl is required (Termux: pkg install curl)"; exit 1; }
mkdir -p "$HOME_DIR/bin"
tmp=$(mktemp -d)
curl -fsSL "$url" -o "$tmp/saci.tgz" || { echo "No SACI build is published for $target yet. See https://github.com/$REPO/releases"; exit 1; }
tar -xzf "$tmp/saci.tgz" -C "$HOME_DIR/bin"
chmod +x "$HOME_DIR/bin/saci"
rm -rf "$tmp"
# Add SACI to the PATH of new terminals. A start-up file that cannot be changed must not stop the install.
added=""
for rc in "$HOME/.zshrc" "$HOME/.bashrc" "$HOME/.profile"; do
  [ -f "$rc" ] || continue
  if grep -q '.saci/bin' "$rc" 2>/dev/null; then added=yes
  elif [ -w "$rc" ] && printf '\nexport PATH="$HOME/.saci/bin:$PATH"\n' 2>/dev/null >> "$rc"; then added=yes; fi
done
if [ -z "$added" ]; then
  # no start-up file could be changed: create the one this user's shell reads
  case "${SHELL:-}" in */zsh) rc="$HOME/.zprofile" ;; *) rc="$HOME/.profile" ;; esac
  if (printf '\nexport PATH="$HOME/.saci/bin:$PATH"\n' >> "$rc") 2>/dev/null; then added=yes; fi
fi
export PATH="$HOME_DIR/bin:$PATH"
if [ -z "$MODEL" ]; then
  case "$VER" in
    # These releases predate the model catalog.
    v0.1.0|v0.1.1) MODEL=saci-4b-base ;;
    v0.1.2) MODEL=saci-4b-rot64-qkv8 ;;
    *)
      packages=$("$HOME_DIR/bin/saci" pull)
      MODEL=$(printf '%s\n' "$packages" | awk '
        /^[[:alnum:]]/ && $NF == "(default)" { name=$1; count++ }
        END { if (count != 1) exit 1; print name }
      ') || { echo "The release catalog must mark one default model. Set SACI_MODEL to choose a package." >&2; exit 1; }
      ;;
  esac
fi
say "Downloading the model $MODEL (one time)"
"$HOME_DIR/bin/saci" pull "$MODEL"
# A script cannot change the terminal it was started from, so when a person is at the keyboard the
# installer ends by opening a fresh shell in this same window, where saci already works.
# Scripts and automated installs (or SACI_NO_SHELL=1) skip this.
if [ -z "${SACI_NO_SHELL:-}" ] && [ -t 1 ] && [ -n "${SHELL:-}" ] && (: < /dev/tty) 2>/dev/null; then
  say "Done. SACI is ready in this terminal. Type:  saci"
  exec "$SHELL" < /dev/tty
fi
if [ -n "$added" ]; then say "Done. Open a new terminal and run:  saci"
else say "Done. Run it with:  $HOME_DIR/bin/saci   (to type just saci, add $HOME_DIR/bin to your PATH)"; fi
