# A backup code used on the sign-in screen, for a person who is not on this computer.
pick "Sign in and save progress: signed"; heard "Charlotte: Save my progress"; pick "Copy a backup code"; heard "Your backup code is copied"
k Home; heard "Save my progress"; echo "Other	" > "$D/learners.txt"; rm -r "$D/learners/Tester"; mkdir "$D/learners/Tester"
pick "Charlotte: Sign out"; heard "Sign in. Choose"; pick "Bring back my progress from a backup code"; heard "The progress of Tester is back"; heard "Hello, Tester" 15
grep -q Tester "$D/learners.txt" && grep -q Other "$D/learners.txt" || { echo "the names are not right"; fail=1; }
