#!/usr/bin/env bash
# Install Typing with Sona for just you on Sona.
# Run: sona/install-local.sh        It appears in the menu under Education.
# To remove it: sona/install-local.sh remove
# Your learners and progress stay in ~/.local/share/SonaGroop/TypingWithSona.
set -euo pipefail
cd "$(dirname "$0")/.."
SHARE=${XDG_DATA_HOME:-$HOME/.local/share}
LINK=$SHARE/typing-with-sona/app
if [ "${1:-}" = remove ]; then
  rm -f "$LINK" "$SHARE/applications/typing-with-sona.desktop"
  echo "Typing with Sona removed from the menu. Your progress is kept."
  exit 0
fi
mkdir -p "$SHARE/typing-with-sona" "$SHARE/applications"
echo "Building Typing with Sona..."
nix-build default.nix -o "$LINK" >/dev/null
sed "s|^Exec=.*|Exec=$LINK/bin/typing-with-sona|" sona/typing-with-sona.desktop > "$SHARE/applications/typing-with-sona.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$SHARE/applications" 2>/dev/null || true
echo "Typing with Sona installed. Find it in the menu under Education."
