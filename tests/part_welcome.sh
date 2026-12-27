# The welcome for a new student was heard to the end. Then the course welcome, and welcome back.
for w in "Charlotte: Hello, Tester! Welcome to Training" "James: Welcome to the course, Tester" "James: When your answer is right" "James: When it is not quite right" "Charlotte: Mistakes are fine"; do
  grep -q "$w" "$SAID" || { echo "not in the welcome: $w"; fail=1; }; done
pick "Spelling lessons"; heard "Charlotte: Welcome to the spelling course, Tester"; heard "Spelling lessons\. One thousand" 20; sleep 0.3; k Escape
heard "Main menu"; pick "Spelling lessons"; heard "Spelling lessons\. One thousand"; k Escape
[ "$(grep -c "Welcome to the spelling course" "$SAID")" = 1 ] || { echo "the course welcome was said twice"; fail=1; }
heard "Main menu"; pick "Sign in and save progress: signed"; heard "Charlotte: Save my progress"; pick "Charlotte: Sign out"; heard "Sign in. Choose your name"; pick "Tester"
heard "Hello, Tester! Welcome back"; heard "Main menu" 15
[ "$(grep -c "I am so glad you are here" "$SAID")" = 1 ] || { echo "the long welcome was said twice"; fail=1; }
