# Key Explorer, speed test, Word Catch, progress, settings, help, sign out.
pick "Key Explorer"; heard "Press any key"; k q; heard "Q. It is on the row above the home row. Use your left little finger"; k Tab; heard "Tab"; k Escape; heard "Escape. It is"; k Escape
heard "Main menu"; pick "One-minute"; heard "Press Enter to begin"; k Return
heard "^James: "; s=$(sed -n ${FROM}p "$SAID" | sed 's/^James: //'); sleep 0.3; type_it "$s"; heard "James: "; shot speed; k Escape
heard "Main menu"; pick "Word Catch"; heard "Word Catch!"; k Return
for i in 1 2; do heard "^James: "; w=$(sed -n ${FROM}p "$SAID" | sed 's/^James: \([^.]*\)\..*/\1/'); sleep 0.3; type_it "$w"; done; sleep 1.2; shot catch
k Escape; heard "Stop the game"; pick "Yes"; heard "You caught 2 words"; k Return
heard "Main menu"; pick "My progress"; heard "0 of 1100 lessons"; pick "Go back"
heard "Main menu"; pick "Settings"; heard "Press Enter to change"; pick "reads the menus and the keys: Charlotte"; heard "James: Who reads the menus and the keys: James"; shot settings; k Escape
heard "Main menu"; pick "Help"; heard "Help. Use"; sleep 0.3; k Down; heard "1100 lessons"; k Escape
grep -q "set.voice=1" "$D"/learners/Tester/progress.txt || { echo "settings not saved"; fail=1; }
