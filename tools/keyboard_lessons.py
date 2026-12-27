"""The 100 keyboard lessons of Training For Writers With Sona-Story Shelf, made step by step.

Each new pair of keys gets three lessons: meet the keys, mix them with the
keys you know, and use them in real words. Then come capital letters, numbers,
punctuation keys, common words, and phrases. The same drills are made every
time (the random numbers start from a fixed place).
"""
import random

FINGER = {}
for keys, finger in [("qaz1", "left little finger"), ("wsx2", "left ring finger"), ("edc3", "left middle finger"),
                     ("rfvtgb45", "left first finger"), ("yhnujm67", "right first finger"),
                     ("ik,8", "right middle finger"), ("ol.9", "right ring finger"), ("p;/0-'", "right little finger")]:
    for k in keys:
        FINGER[k] = finger
PLACE = {
    "f": "F is on the home row and has a small bump. Your left first finger rests there.",
    "j": "J is on the home row and has a small bump. Your right first finger rests there.",
    "d": "D is on the home row, just left of F.", "k": "K is on the home row, just right of J.",
    "s": "S is on the home row, just left of D.", "l": "L is on the home row, just right of K.",
    "a": "A is the last letter on the left end of the home row.", ";": "Semicolon is on the home row, just right of L.",
    "g": "G is on the home row, just right of F. Slide your left first finger over.",
    "h": "H is on the home row, just left of J. Slide your right first finger over.",
    "e": "E is above D and a little to the left.", "i": "I is above K and a little to the left.",
    "r": "R is above F and a little to the left.", "u": "U is above J and a little to the left.",
    "t": "T is above F and a little to the right.", "y": "Y is above J, a long reach to the left.",
    "w": "W is above S and a little to the left.", "o": "O is above L and a little to the left.",
    "q": "Q is above A and a little to the left.", "p": "P is above semicolon and a little to the left.",
    "v": "V is below F and a little to the right.", "m": "M is below J and a little to the right.",
    "b": "B is below F, a long reach to the right.", "n": "N is below J and a little to the left.",
    "c": "C is below D and a little to the right.", ",": "Comma is below K and a little to the right.",
    "x": "X is below S and a little to the right.", ".": "Period is below L and a little to the right.",
    "z": "Z is below A and a little to the right.", "/": "Slash is below semicolon and a little to the right.",
}
SAY = {";": "semicolon", ",": "comma", ".": "period", "/": "slash", "'": "apostrophe", "-": "hyphen", " ": "space"}
PAIRS = ["fj", "dk", "sl", "a;", "gh", "ei", "ru", "ty", "wo", "qp", "vm", "bn", "c,", "x.", "z/"]
COMMON = """the of and a to in is you that it he was for on are as with his they I at be this have from or one had by
word but not what all were we when your can said there use an each which she do how their if will up other about out many
then them these so some her would make like him into time has look two more write go see number no way could people my than
first water been call who oil its now find long down day did get come made may part over new sound take only little work know
place year live me back give most very after thing our just name good sentence man think say great where help through much
before line right too mean old any same tell boy follow came want show also around form three small set put end does another
well large must big even such because turn here why ask went men read need land different home us move try kind hand picture
again change off play spell air away animal house point page letter mother answer found study still learn should world""".split()
EXTRA = """ask lad fall flask salad alas dad sad lass shall half glad gash hash slash flag hall gala lash dash sash gas had
lake jade sake side like life hide slide kids desk field ideal rug fur sure rude fresh fruit guard drift
jest just yard trust sturdy duty silly tray third width world swell grow show follow yellow
quilt quake quip pepper apple paper happy equip move very vim mild marvel volume favor
number nibble banana bubble bacon cabin comic crisp cactus exact fix box wax taxi extra maze zebra zip
fuzzy dizzy prize puzzle lazy""".split()
PHRASES = ["the red barn", "a cup of tea", "down by the river", "up the hill", "in the morning", "a good friend",
           "the long way home", "once upon a time", "under the old tree", "ready to go", "a piece of cake",
           "over the bridge", "the sound of rain", "a walk in the park", "time to rest", "the smell of bread",
           "across the street", "a kind word", "the last page", "at the end of the day", "a quiet night",
           "the first star", "all of a sudden", "a warm blanket", "out of the blue", "one step at a time",
           "a job well done", "the front door", "some hot soup", "the best of all", "as quick as a fox",
           "a box of letters", "on top of the world", "the back of the bus", "bread and butter", "salt and pepper",
           "stop and listen", "try and try again", "now and then", "safe and sound", "near the window",
           "a song to sing", "the open road", "by the light of the moon", "a cat in the window",
           "the sun and the stars", "a long time ago", "the key to the house", "far from home", "a new day"]


def say(k):
    return SAY.get(k, k.upper())


def fill(rng, pool, size):
    """Joins words from the pool, none twice in a row, to about this many letters."""
    out = []
    while len(" ".join(out)) < size:
        w = rng.choice(pool)
        if len(pool) > 1 and out and out[-1] == w:
            continue
        out.append(w)
    return " ".join(out)


def keyboard(spelling_words):
    rng = random.Random(1976)
    pool = sorted({w for w in COMMON + EXTRA + spelling_words if w.isalpha() and w.islower() and 2 <= len(w) <= 7})
    lessons = []
    known = ""
    for n, pair in enumerate(PAIRS):
        a, b = pair
        # 1. Meet the keys.
        intro = "%s Use your %s. %s Use your %s." % (PLACE[a], FINGER[a], PLACE[b], FINGER[b])
        if n == 0:
            intro = PLACE[a] + " " + PLACE[b]
            intro = "Find the two keys with small bumps and rest your first fingers there. Let your other fingers rest beside them, and your thumbs on the space bar. " + intro
        lessons.append(("Meet %s and %s" % (say(a), say(b)), intro, pair,
                        [a * 3, b * 3, a + b + a + b, b + a + b + a, a + a + b + b, "%s %s %s %s" % (a, b, a, b),
                         "%s%s %s%s" % (a, b, b, a), "%s %s%s %s" % (a * 2, a, b, b * 2)]))
        known += pair
        # 2. Mix them with the keys you know.
        old = known[:-2] or pair
        drills = []
        for i in range(8):
            chunk = []
            for _ in range(3 if n else 2):
                chunk.append("".join(rng.choice(pair if j % 2 == i % 2 else old) for j in range(3 if i < 4 else 4)))
            drills.append(" ".join(chunk))
        lessons.append(("Mix %s and %s with the keys you know" % (say(a), say(b)),
                        "Now %s and %s join the other keys. Go slowly, and bring your fingers back to the home row after each key." % (say(a), say(b)), pair, drills))
        # 3. Real words, when there are some.
        letters = {k for k in known if k.isalpha()}
        words = [w for w in pool if set(w) <= letters]
        new = [w for w in words if a in w or (b.isalpha() and b in w)]
        if len(new) >= 6:
            drills = [fill(rng, new, 8) for _ in range(5)] + [fill(rng, words, 14) for _ in range(3)]
            if not b.isalpha():
                end = {";": ";", ",": ",", ".": ".", "/": "/"}[b]
                drills[1::2] = [d.replace(" ", end + " " if end != "/" else "/") + (end if end in ";." else "") for d in drills[1::2]]
            lessons.append(("Words with %s and %s" % (say(a), say(b)), "These are real words. They use only the keys you have learned.", pair, drills))
        else:
            drills = [" ".join(p) for p in (rng.sample(sorted(known), min(4, len(known))) for _ in range(8))]
            lessons.append(("%s and %s one at a time" % (say(a), say(b)), "Single keys now, with a space after each one. Press the space bar with your thumb.", pair, drills))
    lower = [w for w in pool if 3 <= len(w) <= 6]
    # Capital letters.
    cap = "Hold the shift key with the little finger of one hand, and press the letter with the other hand. "
    names = ["Ann", "Tom", "Rosa", "Ben", "Kim", "Lucy", "Mark", "Emma", "Paul", "Grace", "Hank", "Violet", "Zoe", "Quinn", "Jack", "Wendy"]
    lessons += [
        ("Capital letters with the left shift", cap + "Letters on the right side use the left shift.", "JKLHUIOPNMY", ["J K L", "H U I", "O P N M Y", "Jam Kite Lake", "Hat Under Ink", "Oak Pie Nut", "Moon Yes Jet", "Look Up Now"]),
        ("Capital letters with the right shift", cap + "Letters on the left side use the right shift.", "FDSAGERTWQVBCXZ", ["F D S A", "G E R T", "W Q V B", "C X Z", "Fox Dog Sun", "Ant Goat Egg", "Red Tea Wind", "Van Bee Cat"]),
        ("Capital letters with both hands", cap + "Now both sides are mixed.", "AJSKDL", ["Aj Ka", "Red Hat", "Big Lake", "Old Mill", "New York", "Blue Moon", "High Street", "Green Park"]),
        ("Names of people", "The name of a person begins with a capital letter.", "ARTB", [" ".join(names[i:i + 2]) for i in range(0, 16, 2)]),
        ("Names of places", "The name of a place begins with a capital letter.", "OTMC", ["Ohio", "Texas", "Maine", "Canada", "Mexico City", "Lake Erie", "New Mexico", "San Diego"]),
        ("Days and months", "Days and months begin with capital letters.", "MJSF", ["Monday", "Friday", "Sunday", "June", "March", "August", "Wednesday", "January"]),
        ("Capital letters in short sentences", "A sentence begins with a capital letter and ends with a period.", "TIHW", ["I am here.", "He is late.", "We sat down.", "Tim ran home.", "The sun is up.", "You did well.", "My dog is old.", "She has a map."]),
    ]
    # Numbers.
    num = "The numbers are on the row above Q. "
    for a, b, where in [("4", "7", "4 is above R and a little to the left. 7 is above U and a little to the left."), ("5", "6", "5 is above T and a little to the left. 6 is above Y and a little to the left, a long reach."), ("3", "8", "3 is above E and a little to the left. 8 is above I and a little to the left."), ("2", "9", "2 is above W and a little to the left. 9 is above O and a little to the left."), ("1", "0", "1 is above Q and a little to the left. 0 is above P and a little to the left.")]:
        lessons.append(("Meet %s and %s" % (a, b), num + where + " Use your %s for %s, and your %s for %s." % (FINGER[a], a, FINGER[b], b), a + b,
                        [a * 3, b * 3, a + b + a, b + a + b, a * 2 + b * 2, a + " " + b, b + b + " " + a + a, a + b + " " + b + a]))
        nouns = ["cats", "days", "eggs", "miles", "stars", "hats", "books", "ducks"]
        lessons.append(("%s and %s in phrases" % (a, b), "Numbers and words together.", a + b, ["%s %s" % (("%s%s" % (rng.choice(a + b), rng.choice(a + b))).lstrip("0") or a, w) for w in nouns]))
    lessons.append(("All the numbers", num + "Now all ten numbers are mixed.", "1234567890", ["12 34", "56 78", "90 12", "135 790", "246 808", "1976", "2026", "365 days"]))
    # Punctuation keys.
    for title, intro, key, drills in [
        ("The period", "Period is on the bottom row. Use your right ring finger. A period ends a statement. Press space once after it.", ".", ["a. b. c.", "Yes.", "Go home.", "I see.", "We won.", "It is hot.", "Sit. Stay.", "The end."]),
        ("The comma", "Comma is on the bottom row. Use your right middle finger. Press space once after it.", ",", ["a, b, c", "red, blue", "one, two", "cats, dogs", "Yes, I do.", "Well, hello.", "salt, oil, tea", "Tom, sit down."]),
        ("The question mark", "The question mark shares a key with slash. Hold the left shift and use your right little finger.", "?", ["? ? ?", "Who?", "Why not?", "Is it?", "Can I go?", "Are you up?", "Where is it?", "What time is it?"]),
        ("The exclamation point", "The exclamation point shares a key with the number 1. Hold the right shift and use your left little finger.", "!", ["! ! !", "Wow!", "Stop!", "We won!", "I did it!", "Look out!", "Oh no!", "What a day!"]),
        ("The apostrophe", "Apostrophe is on the home row, just right of semicolon. Use your right little finger.", "'", ["' ' '", "it's", "don't", "I'm", "we're here", "the cat's hat", "she'll come", "Dad's car"]),
        ("Quotation marks", "The quotation mark shares a key with apostrophe. Hold the left shift and use your right little finger.", '"', ['" " "', '"Hi"', '"Yes"', '"No," he said.', '"Go!" I said.', '"Who?" she said.', '"Sit," said Mom.', '"I see," said Ben.']),
        ("The semicolon", "Semicolon is on the home row under your right little finger. It joins two complete thoughts.", ";", ["; ; ;", "a; b; c", "I ran; he sat.", "It is late; go home.", "We ate; we slept.", "The sun set; it got cold."]),
        ("The colon", "Colon shares a key with semicolon. Hold the left shift.", ":", [": : :", "a: b: c:", "7:30", "12:15", "Note: go slow.", "I see two: a cat and a dog."]),
        ("The hyphen", "Hyphen is on the number row, just right of 0. Reach up with your right little finger.", "-", ["- - -", "a-b-c", "two-day", "well-known", "twenty-one", "a six-foot rope", "my sister-in-law"]),
        ("Parentheses", "Left parenthesis is shift and 9. Right parenthesis is shift and 0. Hold the left shift.", "()", ["( ( (", ") ) )", "( ) ( )", "(a) (b)", "(yes)", "my dog (Rex)", "six (or more)"]),
    ]:
        lessons.append((title, intro, key, drills))
    # Common words, then phrases.
    small = [w for w in COMMON if len(w) > 1]
    for i in range(10):
        lessons.append(("Common words, part %d" % (i + 1), "These words are used more than any others. Let each word flow as one movement.", "", [" ".join(small[(i * 21 + j * 3 + k) % len(small)] for k in range(3)) for j in range(7)]))
    for i in range(10):
        lessons.append(("Phrases, part %d" % (i + 1), "Short phrases build a steady rhythm. Do not rush.", "", PHRASES[i * 5:i * 5 + 5]))
    speeds = ["Speed and rhythm, part %d" % (i + 1) for i in range(100 - len(lessons))]
    for t in speeds:
        lessons.append((t, "Type each line smoothly. An even rhythm matters more than speed.", "", [fill(rng, lower, 22) for _ in range(6)]))
    return lessons
