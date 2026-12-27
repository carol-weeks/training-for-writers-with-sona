# Key Explorer, speed test, Word Catch, progress, settings, help, sign out.
pick "Key Explorer"; heard "Press any key"; k q; heard "Q. It is on the row above the home row. Use your left little finger"; k Tab; heard "Tab"; k Escape; heard "Escape. It is"; k Escape
heard "Main menu"; pick "One-minute"; heard "Press Enter to begin"; k Return
heard "^Marshall: "; s=$(sed -n ${FROM}p "$SAID" | sed 's/^Marshall: //'); sleep 0.3; type_it "$s"; heard "Marshall: "; shot speed; k Escape
heard "Main menu"; pick "Word Catch"; heard "Word Catch!"; k Return
for i in 1 2; do heard "^Marshall: "; w=$(sed -n ${FROM}p "$SAID" | sed 's/^Marshall: \([^.]*\)\..*/\1/'); sleep 0.3; type_it "$w"; done; sleep 1.2; shot catch
k Escape; heard "Stop the game"; pick "Yes"; heard "You caught 2 words"; k Return
heard "Main menu"; pick "My progress"; heard "0 of 1100 lessons"; pick "Go back"
heard "Main menu"; pick "Settings"; heard "Press Enter to change"; pick "reads the menus and the keys: Cristy"; heard "Marshall: Who reads the menus and the keys: Marshall"; shot settings; k Escape
heard "Main menu"; pick "Help"; heard "Help. Use"; sleep 0.3; k Down; heard "1100 lessons"; k Escape
heard "Main menu"; pick "Learner: Tester"; heard "0 lessons finished"; pick "Sign out"; heard "Who is typing today"; pick "Tester"; heard "Hello, Tester"
grep -q "set.voice=1" "$D"/learners/Tester/progress.txt || { echo "settings not saved"; fail=1; }
heard "Main menu"; sleep 0.3; k Escape; heard "Quit Training for Writers with Sona"; pick "Yes"; heard "Goodbye"
for i in $(seq 60); do kill -0 $G 2>/dev/null || break; sleep 0.1; done
kill -0 $G 2>/dev/null && { echo "it did not quit"; fail=1; }
sleep 1.2; ps -eo args | grep -v grep | grep -q "with-sona-voices $D" && { echo "the voice helper is still running"; fail=1; }
sleep 1000 & G=$!   # the check after this file expects a running program
