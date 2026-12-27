# A guest takes a name, keeps the progress, and the program opens signed in.
mkdir -p "$D/learners/Guest"; echo "place.poem.1=1" > "$D/learners/Guest/progress.txt"
pick "Sign in and save progress: signed"; heard "Charlotte: Save my progress"; pick "Charlotte: Sign out"; heard "Sign in. Choose"; pick "Play as a guest"; heard "Hello! Welcome"; sleep 0.4; k Return; heard "Main menu"
pick "Sign in and save progress: you are a guest"; heard "You are a guest"
heard "Sign in with a new name" 20; k Return; heard "Type your name"; sleep 0.3; type_it "Pat"; k Return; heard "Would you like a password"; k Return; heard "saved with your name"
grep -q "^place.poem.1=1" "$D/learners/Pat/progress.txt" || { echo "the guest's progress was lost"; fail=1; }
grep -q "^place.poem.1=1" "$D/learners/Guest/progress.txt" && { echo "the guest still has it"; fail=1; }
echo Pat > "$D/stay.txt"; kill $G; sleep 1
"$APP" > "$T/app.log" 2>&1 & G=$!
heard "Hello, Pat" 25
