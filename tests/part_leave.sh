# Sign out, sign in again, and quit.
pick "Sign in and save progress: signed in as Tester"; heard "0 lessons finished"; heard "Charlotte: Save my progress"; pick "Charlotte: Sign out"; heard "Sign in. Choose your name"; pick "Tester"; heard "Hello, Tester"
heard "Main menu"; sleep 0.6; shot name; k Escape; heard "Quit Training For Writers With Sona-Story Shelf"; pick "Yes"; heard "Goodbye"
for i in $(seq 60); do kill -0 $G 2>/dev/null || break; sleep 0.1; done
kill -0 $G 2>/dev/null && { echo "it did not quit"; fail=1; }
sleep 1.2; ps -eo args | grep -v grep | grep -q "with-sona-voices $D" && { echo "the voice helper is still running"; fail=1; }
sleep 1000 & G=$!   # the check after this file expects a running program
