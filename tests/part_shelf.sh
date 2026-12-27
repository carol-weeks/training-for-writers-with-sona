# Story Shelf started the program with a poem: hear it, answer the made questions.
heard "The Kite, by Tess Tester" 15; heard "The yellow kite went climbing high" 25; k Return
pick "Answer the questions"
for i in 1 2 3 4; do heard "Question $i of 5. W" 15; heard "Charlotte: 1\\. " 15; [ $i = 1 ] && shot made; k 1; heard "Correct|right!|Yes!|Great|got it|Exactly|Wonderful|Not quite" 15; k Return; done
heard "Question 5 of 5. Which word is missing" 15; k Escape; heard "Leave the quiz"; pick "Charlotte: Yes"; heard "You left the questions"; heard "What would you like"; k Escape
grep -qs "^shelf.aaa111" "$D"/learners/Tester/progress.txt && { echo "a quiz that was left counts as finished"; fail=1; }
