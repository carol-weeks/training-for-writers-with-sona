# Progress from before there were more poems stays with the right poem, and a newer poem and song can be heard.
P1=$D/learners/Tester/progress.txt
pick "Sign in and save progress: signed"; heard "Charlotte: Save my progress"; pick "Charlotte: Sign out"; heard "Sign in. Choose"
printf 'poem.6=6\nlast.poem=6\n' >> "$P1"; pick "Tester"; heard "Main menu" 15
pick "Poems, famous"; heard "Charlotte: Easy, poems about play and dreams. 1 of 7 finished" 15; k Return; heard "Charlotte: 1\. Bed in Summer.*inished" 15; k Escape
heard "Easy, poems about play" 15; k Up; heard "Very easy, short and merry. 0 of 7"; k Return; heard "1\. Rain" 15; pick "Charlotte: 7\. The City Mouse"
heard "Very easy poem 7. The City Mouse and the Garden Mouse. Christina Rossetti, 1872"; heard "Space pauses" 15; k Return; heard "The city mouse lives in a house"; shot newer; k Escape
heard "7\. The City Mouse" 15; k Escape; heard "Poems. 35"; k Escape; heard "Main menu"
grep -q "^last.poem=27" "$P1" && grep -q "^poem.6=6" "$P1" || { echo "the progress is not with the right poem"; fail=1; }
pick "Song lyrics"; heard "Very easy, nursery" 15; k Down; heard "Easy, songs to sing"; k Return; heard "Charlotte: 1\. " 15; pick "Charlotte: 5\. Daisy Bell"; heard "Easy song 5. Daisy Bell. Harry Dacre, 1892"; k Return; heard "Daisy, Daisy, give me your answer" 15
