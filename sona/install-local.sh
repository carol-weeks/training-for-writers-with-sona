#!/usr/bin/env bash
# Install Sona Typing Teacher for just you on Sona.
# Run: sona/install-local.sh        It appears in the menu under Education.
# To remove it: sona/install-local.sh remove
# Your learners and progress stay in ~/.local/share/SonaGroop/TypingTeacher.
set -euo pipefail
cd "$(dirname "$0")/.."
SHARE=${XDG_DATA_HOME:-$HOME/.local/share}
LINK=$SHARE/sona-typing-teacher/app
if [ "${1:-}" = remove ]; then
  rm -f "$LINK" "$SHARE/applications/sona-typing-teacher.desktop"
  echo "Sona Typing Teacher removed from the menu. Your progress is kept."
  exit 0
fi
mkdir -p "$SHARE/sona-typing-teacher" "$SHARE/applications"
echo "Building Sona Typing Teacher..."
nix-build default.nix -o "$LINK" >/dev/null
sed "s|^Exec=.*|Exec=$LINK/bin/sona-typing-teacher|" sona/sona-typing-teacher.desktop > "$SHARE/applications/sona-typing-teacher.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$SHARE/applications" 2>/dev/null || true
echo "Sona Typing Teacher installed. Find it in the menu under Education."
