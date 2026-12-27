#!/usr/bin/env bash
# Install Training For Writers With Sona-Story Shelf for just you on Sona.
# Run: sona/install-local.sh        It appears in the menu under Education.
# To remove it: sona/install-local.sh remove
# Your learners and progress stay in ~/.local/share/SonaGroop/TrainingForWritersWithSona.
set -euo pipefail
cd "$(dirname "$0")/.."
SHARE=${XDG_DATA_HOME:-$HOME/.local/share}
LINK=$SHARE/training-for-writers-with-sona/app
if [ "${1:-}" = remove ]; then
  rm -f "$LINK" "$SHARE/applications/training-for-writers-with-sona.desktop"
  echo "Training For Writers With Sona-Story Shelf removed from the menu. Your progress is kept."
  exit 0
fi
mkdir -p "$SHARE/training-for-writers-with-sona" "$SHARE/applications"
echo "Building Training For Writers With Sona-Story Shelf..."
nix-build default.nix -o "$LINK" >/dev/null
sed "s|^Exec=.*|Exec=$LINK/bin/training-for-writers-with-sona|" sona/training-for-writers-with-sona.desktop > "$SHARE/applications/training-for-writers-with-sona.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$SHARE/applications" 2>/dev/null || true
echo "Training For Writers With Sona-Story Shelf installed. Find it in the menu under Education."
