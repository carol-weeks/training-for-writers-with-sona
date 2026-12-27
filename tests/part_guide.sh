# Story Shelf's training guide opens one part, signed in with the name from there.
heard "Welcome to the course on compound sentences, Tester"; sleep 0.3; k Return; heard "Compound sentences\. A compound"; k Escape; heard "Main menu"; heard "Charlotte: Sentence lessons"
grep -q "Type your name" "$SAID" && { echo "it asked for the name"; fail=1; }
grep -q "^Tester" "$D/learners.txt" || { echo "the name was not kept"; fail=1; }
# Somebody whose name in Story Shelf is longer chooses their sign-in once, and is known after that.
kill $G; sleep 1; "$APP" --open poems --learner "Tester Ann Smith" > "$T/app.log" 2>&1 & G=$!
sleep 1.2; heard "Sign in. Choose your name" 25; heard "I am new here: sign in as Tester Ann Smith, my name in Story Shelf"; sleep 0.3; k Home; heard "Charlotte: Tester"; k Return; heard "Hello, Tester! Welcome back"; heard "Poems. 35" 15
kill $G; sleep 1; "$APP" --open progress --learner "Tester Ann Smith" > "$T/app.log" 2>&1 & G=$!
sleep 1.2; heard "Hello, Tester! Welcome back" 25; heard "My progress. You finished" 15
[ "$(wc -l < "$D/learners.txt")" -le 1 ] || { echo "there are two sign-ins now"; cat "$D/learners.txt"; fail=1; }
