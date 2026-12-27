# The Story Shelf menu, and opening Story Shelf.
heard "The Kite, by Tess Tester" 15; heard "The yellow kite" 25; k Escape
heard "Main menu" 15; heard "Charlotte: Story Shelf, hear" 15; k Return; heard "Story Shelf. Hear what was written"; heard "The Kite, poem by Tess Tester" 15; shot shelf
k Down; heard "Two Doors, novel by Tess Tester, draft, 2 chapters"; k Down; heard "Open Story Shelf"; k Return; heard "Opening Story Shelf in its own window"
for i in $(seq 30); do [ -s "$T/opened" ] && break; sleep 0.1; done
[ "$(cat "$T/opened")" = clean ] || { echo "Story Shelf was not opened cleanly"; fail=1; }
[ "$(cat "$W"/*.json | sha256sum)" = "$SUM" ] || { echo "a work was changed"; fail=1; }
