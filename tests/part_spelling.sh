# The first spelling lesson and its quiz, with one wrong answer on purpose.
pick "Spelling lessons"; heard "Spelling lessons. One thousand"; pick "Start with lesson 1"
heard "Lesson 1. Short A words"; sleep 0.5; k Return
n=0; for w in cat hat map bag van jam fan tap sad wax; do n=$((n+1)); heard "Word $n\. $w"; sleep 0.2; [ $n = 1 ] && { k F5; heard "cat. C, A, T"; shot spelling; }; type_it "$w"; done
heard "time for the quiz"; k Return
for q in 1 2 3 4; do
  heard "Question $q of 5" || break; sleep 0.3
  w=$(sed -n ${FROM}p "$SAID" | sed 's/.*Spell the word \([a-z]*\)\..*/\1/')
  if [ $q = 1 ]; then type_it "${w}x"; k Return; heard "Almost.*extra at the end"; sleep 0.2; type_it "zz"; k BackSpace; heard "deleted"; k Return; heard "Not quite. The word $w is spelled"
  else type_it "$w"; k Return; heard "Correct|right!|Yes!|Great|got it|Exactly|Wonderful"; fi
  k Return
done
heard "Question 5 of 5. Which one spells"
w=$(sed -n ${FROM}p "$SAID" | sed 's/.*Which one spells \([a-z]*\)?.*/\1/'); s=$(echo "$w" | tr a-z A-Z | sed 's/./&, /g; s/, $//')
pick "[0-9]\. $s\.$"; heard "You got 4 of 5 right"
grep -q "quiz.spelling.1=5" "$D"/learners/Tester/progress.txt || { echo "progress not saved"; fail=1; }
