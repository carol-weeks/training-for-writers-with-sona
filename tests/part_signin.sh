# Sign in: a password, save now, stay signed in, and starting again.
pick "Sign in and save progress: signed in as Tester"; heard "You are signed in as Tester"; pick "Save my progress now"; heard "Your progress is saved"
pick "Add a password"; heard "Type a password"; sleep 0.3; type_it "sona7"; k Return; heard "same password again"; sleep 0.3; type_it "sona7"; k Return; heard "Your password is saved"
grep -q "sona7" -r "$D" && { echo "the password was written down"; fail=1; }
k Home; pick "Sign out"; heard "Sign in. Choose your name"; heard "Tester, with a password"; k Return; heard "Type the password for Tester"; sleep 0.3; type_it "wrong"; k Return; heard "not right. Try again"; sleep 0.3; type_it "sona7"; k Return
heard "Hello, Tester"; heard "Main menu"; pick "Sign in and save progress: signed"; pick "Stay signed in when the program opens: off"; heard "Stay signed in\\?"; pick "Yes"; heard "program opens: on"; shot signin
[ "$(cat "$D/stay.txt")" = Tester ] || { echo "staying signed in was not saved"; fail=1; }
