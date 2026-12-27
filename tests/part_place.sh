# Stopping in the middle of a poem keeps the place.
pick "Poems, famous"; heard "Very easy, short" 15; k Return; heard "1\\. Rain" 15; k Return; heard "Space pauses"; k Return; heard "The rain is raining" 25; k Right; heard "It rains on the umbrellas"; k Escape
heard "Very easy poems"; grep -q "^place.poem.1=1" "$D/learners/Tester/progress.txt" || { echo "the place was not saved"; fail=1; }
heard "1\\. Rain" 15; k Return; heard "Very easy poem 1"; k Return; heard "Going on where you stopped, at part 2 of 2"; k Return; heard "It rains on the umbrellas"; k Return; heard "What would you like"
sleep 0.5; grep -q "^place.poem.1=0" "$D/learners/Tester/progress.txt" || { echo "the place should be cleared at the end"; fail=1; }
