# The last chapter of a novel is its end.
pick "Short novels"; heard "Charlotte: Dot Comes Home" 15; k Return; heard "Charlotte: Chapter 1. The Open Gate" 15; pick "Chapter 5. Home"; heard "Dot Comes Home. Chapter 5. Home"; heard "The cart came up" 15; k Return
heard "What would you like"; for i in 1 2 3; do k Down; sleep 0.7; done; tail -n 1 "$SAID" | grep -q "Go back" || { echo "a novel should end with its last chapter"; fail=1; }
