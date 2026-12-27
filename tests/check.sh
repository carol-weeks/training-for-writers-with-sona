#!/usr/bin/env bash
# Tries Training For Writers like a learner would, in a private setup: its own
# runtime folder, home, D-Bus session, hidden display, silent sound server and
# stand-ins for the screen reader and speech-dispatcher. Nothing reaches your
# screen, your speakers, or the screen reader you are using.
#
# Run nix-build first, then:
#   nix-shell -p 'python3.withPackages(p:[p.pygobject3])' dbus xvfb pulseaudio xdotool imagemagick --run 'tests/check.sh'
# The parts do not depend on each other, so they run side by side.
# One part only: tests/check.sh sentence   (keyboard spelling sentence quiz story levels hardest poems novel shorts ending shelf works signin guest place backup restore leave more welcome timed newer guide)
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd)
export APP=${APP:-$HERE/result/bin/training-for-writers-with-sona} HERE
SHOTS=$HERE/tests/shots; mkdir -p "$SHOTS"
if [ $# = 0 ]; then
  pids=(); parts=(keyboard spelling sentence quiz story levels hardest poems novel shorts ending shelf works signin guest place backup restore leave more welcome timed newer guide)
  for p in "${parts[@]}"; do "$0" "$p" > "$SHOTS/$p.log" 2>&1 & pids+=($!); done
  bad=0; SECONDS=0
  for i in "${!parts[@]}"; do
    if wait "${pids[$i]}"; then echo "good: ${parts[$i]} ($SECONDS seconds)"; else echo "BAD: ${parts[$i]}"; cat "$SHOTS/${parts[$i]}.log"; bad=1; fi
  done
  exit $bad
fi
PART=$1
if [ -z "${TT_PRIVATE:-}" ]; then
  T=$(mktemp -d /tmp/ttest.XXXX); mkdir -p "$T/run" "$T/home"; chmod 700 "$T/run"
  unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS PULSE_SERVER
  TT_PRIVATE=1 T="$T" XDG_RUNTIME_DIR="$T/run" HOME="$T/home" XDG_CONFIG_HOME="$T/home/.config" XDG_DATA_HOME="$T/home/.local/share" \
    dbus-run-session -- "$0" "$PART"; rc=$?
  rm -rf "$T"; exit $rc
fi
case "$XDG_RUNTIME_DIR" in /tmp/ttest.*) ;; *) echo "Not in the private setup, stopping."; exit 1;; esac
printf 'pcm.!default { type null }\n' > "$T/asound.conf"; export ALSA_CONFIG_PATH=$T/asound.conf
G=""; REC=""; P=()
# Stops only the process numbers this test started.
cleanup() { kill $G $REC "${P[@]}" 2>/dev/null; sleep 0.5; kill -9 $G 2>/dev/null; }
trap cleanup EXIT
pulseaudio -n --daemonize=no --exit-idle-time=-1 -L module-null-sink -L module-native-protocol-unix >/dev/null 2>&1 & P+=($!)
python3 "$HERE/tests/fake_linda.py" "$T/reader.txt" & P+=($!)
mkdir -p "$T/bin"
for b in speech-dispatcher spd-say; do printf '#!/bin/sh\nexit 0\n' > "$T/bin/$b"; chmod +x "$T/bin/$b"; done
python3 "$HERE/tests/fake_speechd.py" "$T/run/speechd.sock" "$T/reader.txt" & P+=($!)
export PATH="$T/bin:$PATH" SPEECHD_ADDRESS="unix_socket:$T/run/speechd.sock"
[ "$(command -v speech-dispatcher)" = "$T/bin/speech-dispatcher" ] || { echo "Stand-in not found first, stopping."; exit 1; }
# Xvfb picks a free display number itself.
Xvfb -displayfd 3 -screen 0 1100x820x24 -nolisten tcp 3> "$T/display" >/dev/null 2>&1 & P+=($!)
for i in $(seq 50); do [ -s "$T/display" ] && break; sleep 0.1; done
export DISPLAY=:$(cat "$T/display")
[ "$DISPLAY" != ":0" ] && [ "$DISPLAY" != ":" ] || { echo "Wrong display, stopping."; exit 1; }
D=$XDG_DATA_HOME/SonaGroop/TrainingForWritersWithSona; mkdir -p "$D"; : > "$D/test_log"
SAID=$D/spoken.txt; : > "$SAID"
sleep 0.5
if [ "$PART" = sentence ] || [ -n "${KEEP_SOUND:-}" ]; then parec -d null.monitor --file-format=wav "$T/heard.wav" & REC=$!; fi
OPEN=()
if [ "$PART" = shelf ] || [ "$PART" = works ]; then
  # A made-up Story Shelf, and a stand-in for its program.
  W=$XDG_DATA_HOME/storyshelf/works; mkdir -p "$W"
  printf '%s' '{"id":"aaa111","title":"The Kite","kind":"poem","author":"Tess Tester","published":true,"chapters":[{"title":"","text":"The yellow kite went climbing high,\nIt tugged against the morning sky.\nI held the string with all my might,\nAnd watched it dance into the light.\nThe river sparkled far below,\nThe wind said \u201cHurry, let it go.\u201d"}]}' > "$W/aaa111.json"
  printf '%s' '{"id":"bbb222","title":"Two Doors","kind":"novel","author":"Tess Tester","published":false,"chapters":[{"title":"The Green Door","text":"A door stood open. Nobody had opened it."},{"title":"","text":"The second door was locked."}]}' > "$W/bbb222.json"
  printf '#!/bin/sh\necho "${LD_LIBRARY_PATH:-clean}" > "%s/opened"\n' "$T" > "$T/bin/storyshelf"; chmod +x "$T/bin/storyshelf"
  SUM=$(cat "$W"/*.json | sha256sum); OPEN=(--work aaa111)
fi
[ "$PART" = guide ] && OPEN=(--open compound --learner "Tester")
"$APP" "${OPEN[@]}" > "$T/app.log" 2>&1 & G=$!

fail=0
# Waits until a line is said, after the last line that was found; at most N seconds.
now() { FROM=$(wc -l < "$SAID"); }
heard() {
  for i in $(seq $((${2:-10} * 10))); do
    at=$(tail -n +$((FROM + 1)) "$SAID" | grep -nE -m1 -- "$1" | cut -d: -f1)
    [ -n "$at" ] && { FROM=$((FROM + at)); [ -n "${TIMES:-}" ] && echo "$SECONDS s: $1"; return 0; }
    sleep 0.1
  done
  echo "NOT SAID: $1"; tail -5 "$SAID"; exit 1
}
k() { for key in "$@"; do xdotool keydown "$key"; sleep 0.05; xdotool keyup "$key"; sleep 0.15; done; }
type_it() { xdotool type --delay 45 -- "$1"; }
shot() { import -window root "$SHOTS/$1.png"; }
# Picks a menu item by listening: Down until it is said. The first item is waited for.
pick() {
  sleep 0.5
  for i in $(seq 25); do
    tail -n 1 "$SAID" | grep -qE -- "$1" && { now; k Return; return 0; }
    n=$(wc -l < "$SAID"); k Down
    for j in $(seq 20); do [ "$(wc -l < "$SAID")" -gt "$n" ] && break; sleep 0.1; done
  done
  echo "NO ITEM: $1"; exit 1
}
FROM=0; SECONDS=0
[ "$PART" = guide ] || { heard "Sign in. When you sign in" 25; heard "Make a new sign-in"
sleep 0.5; k Return; heard "Type your name"; type_it "Tester"; k Return; heard "Would you like a password"; k Return; }
heard "Charlotte: Hello, Tester! Welcome to Training" 25; [ "$PART" = welcome ] || { sleep 0.4; k Return; }
[ ${#OPEN[@]} -gt 0 ] || { heard "Main menu" 60; heard "Start: Keyboard"; }
# Answers the questions of a quiz. $1: a function that prints what to type or press.
. "$HERE/tests/part_$PART.sh"
kill -0 $G 2>/dev/null || { echo "THE PROGRAM STOPPED"; tail -5 "$T/app.log"; fail=1; }
grep -q "Reader: \|Note: " "$SAID" && { echo "NOT IN THE VOICES:"; grep "Reader: \|Note: " "$SAID"; fail=1; }
cp "$SAID" "$SHOTS/said_$PART.txt"
[ -z "${KEEP_SOUND:-}" ] || { kill $REC; wait $REC; cp "$T/heard.wav" "$KEEP_SOUND/heard_$PART.wav"; }   # to listen to what was played
exit $fail
