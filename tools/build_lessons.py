#!/usr/bin/env python3
"""Training For Writers With Sona-Story Shelf: turns the lesson texts in lessons/ into src/lesson_data.nvgt.

For every sentence it finds each punctuation mark, says where it is, and says
what it does. It stops with an error if a mark cannot be explained, if a
lesson has the wrong size, or if a sentence is used twice.

Run: python3 tools/build_lessons.py          (writes src/lesson_data.nvgt)
     python3 tools/build_lessons.py --show   (also prints every comma and why)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = [("simple", "1simple"), ("compound", "2compound"), ("complex", "3complex"),
         ("compcomplex", "4compcomplex"), ("purpose", "5purpose"), ("special", "6special")]
FANBOYS = {"for", "and", "nor", "but", "or", "yet", "so"}
SUBORD = ("when whenever while because since if unless until after before as although though once "
          "wherever even now").split()
PREP = ("in on at after before during with without under near by across from through for beside "
        "throughout along early over of late last little because second").split()
TRANS = ["however", "therefore", "still", "as a result", "moreover", "finally", "then", "meanwhile",
         "otherwise", "nevertheless", "consequently", "instead", "fortunately", "now", "of course",
         "in fact", "for example", "by the way", "on the other hand", "to be honest", "first"]
OPENERS = {"yes", "no", "well", "oh", "wow", "hey", "so", "oh no"}
STATES = set("""Texas Oregon Florida Nevada Idaho Montana Colorado Massachusetts Georgia Tennessee
 France Washington Alabama Italy Greece Peru Ecuador Bolivia Oklahoma Kansas Pennsylvania Maine Utah
 Illinois""".split())
CITIES = set("""Denver Boston Atlanta Portland Nashville Paris Mobile Seattle Rome Athens Austin Salem Miami
 Reno Boise Helena Lima Quito Paz Dallas Tulsa Wichita Erie Bath Provo Chicago""".split())
MONTHS = set("January February March April May June July August September October November December".split())
DAYS = set("Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split())
NAMES = set("""Sam Mom Dad Grandpa Anna Lucy Biscuit Marcus Rosa Rex Emma Ben Peter Children Doctor Tom
 everyone friend""".split())
ADJ = set("""warm tall dark soft rough long happy cold short sleek heavy slow sweet deep clever sad small
 loud""".split())
SHORT = {"n't": "not", "'re": "are", "'ll": "will", "'ve": "have", "'m": "am"}
IS_S = set("it that there he she who what where let".split())
ABBR = {"Mr", "Mrs", "Ms", "Dr"}

WHY = {
    "end": "It ends the sentence.",
    "abbr": "It shows that the word has been shortened.",
    "quest": "It shows that the sentence asks something.",
    "excl": "It shows strong feeling.",
    "join": "It joins two complete thoughts, together with the word {n}.",
    "intro": "It comes after an opening group of words, before the main part of the sentence.",
    "list": "It separates things in a list.",
    "extra": "It sets off extra information from the rest of the sentence.",
    "trans": "It comes after a linking word or phrase.",
    "transin": "It sets off a linking phrase from the rest of the sentence.",
    "name": "It sets off the name or title of the one being spoken to.",
    "open": "It comes after an opening word, like yes, no, well, or oh.",
    "adj": "It separates two describing words.",
    "date": "It separates the parts of a date.",
    "place": "It separates the parts of a place name.",
    "say": "It separates the spoken words from the words that tell who is speaking.",
    "please": "It sets off a polite word or a short question from the rest of the sentence.",
    "clauses": "It separates complete thoughts that are lined up in a series.",
    "after": "It separates the last part of the sentence from the main part.",
    "title": "It joins two complete thoughts. In American writing it goes inside the quotation marks.",
    "repeat": "It separates a word from the same word said again.",
    "letter": "It comes after the greeting or closing of a letter.",
    "semi": "It joins two complete thoughts without a joining word such as and or but.",
    "semilist": "It separates the big parts of a list whose parts already have commas.",
    "colon": "It tells the reader that a list or an explanation is coming.",
    "colonq": "It tells the reader that someone's exact words are coming.",
    "time": "It separates the hour from the minutes.",
    "short": "It takes the place of missing letters. The word is short for {n}.",
    "own": "It shows that something belongs to someone or something.",
    "hyph": "It joins words that work together as one.",
    "qopen": "It opens the exact words that someone said or wrote.",
    "qclose": "It closes the exact words that someone said or wrote.",
    "topen": "It opens a title or a special word.",
    "tclose": "It closes a title or a special word.",
    "popen": "It opens a note that gives extra information.",
    "pclose": "It closes the note that gives extra information.",
}
NAME = {".": "period", ",": "comma", "?": "question mark", "!": "exclamation point", ";": "semicolon",
        ":": "colon", "'": "apostrophe", "-": "hyphen", '"': "quotation mark", "(": "left parenthesis",
        ")": "right parenthesis"}

# Commas the rules below cannot judge: the start of the sentence, then one code for each comma.
OVERRIDE = {}
for line in open(os.path.join(HERE, "lessons", "commas.txt"), encoding="ascii"):
    line = line.rstrip("\n")
    if line and not line.startswith("#"):
        start, codes = line.split("|")
        OVERRIDE[start] = codes.split()


def word_before(s, i):
    m = re.search(r"([A-Za-z0-9'$-]+(?:\.[A-Za-z]\.)?)[^A-Za-z0-9]*$", s[:i])
    return m.group(1) if m else ""


def word_after(s, i):
    m = re.search(r"[A-Za-z0-9][A-Za-z0-9'-]*", s[i + 1:])
    return m.group(0) if m else ""


CLAUSE_START = set("""i you he she it we they the a my our your his her their mom dad grandpa no nobody
 everyone people there one its even all nothing""".split())


def commas(s, kind):
    """A code for each comma of the sentence, in order. "?" when unsure."""
    at = [i for i, c in enumerate(s) if c == ","]
    for start, codes in OVERRIDE.items():
        if s.startswith(start):
            assert len(codes) == len(at), (s, codes)
            return codes
    out = {}
    # who, which, whose ... up to the next comma
    for k, i in enumerate(at):
        if re.match(r", (who|which|whose)\b", s[i:]):
            out[i] = "extra"
            if k + 1 < len(at):
                out[at[k + 1]] = "extra"
    # dates and places
    for i in at:
        b, a = word_before(s, i), word_after(s, i)
        if (b.isdigit() and re.fullmatch(r"\d{4}", a) and re.search(r"[A-Z][a-z]+ \d+$", s[:i])) or (b in DAYS and a in MONTHS):
            out[i] = "date"
        elif re.fullmatch(r"\d{4}", b) and re.search(r"\d, \d{4}$", s[:i]):
            out[i] = "date"
        elif b in CITIES and a in STATES or (b in STATES and any(word_before(s, j) in CITIES and word_after(s, j) == b for j in at if j < i)):
            out[i] = "place"
        elif re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December) \d+$", s[:i]) and a in ("at",):
            out[i] = "date"
        # next to quotation marks
        elif s[i + 1:i + 2] == '"' or s[i + 1:i + 3] == ' "':
            out[i] = "say"
    # the first comma of a part that opens with a word like when, if, or after
    # belongs to the opening words, not to a list
    for k, i in enumerate(at):
        start = max(s.rfind("; ", 0, i), s.rfind(": ", 0, i)) + 1
        part = s[start:i].strip().lower()
        if i not in out and "," not in part and part.split()[0].strip('"') in SUBORD + PREP and part not in TRANS and part not in OPENERS:
            out[i] = "intro"
    # lists: a, b, and c
    for k in range(len(at)):
        if at[k] in out:
            continue
        run = [at[k]]
        for j in at[k + 1:]:
            if j in out:
                break
            seg = s[run[-1] + 1:j].split()
            if len(seg) > 4 or not seg or seg[0].lower() in FANBOYS or (seg[0].lower() in CLAUSE_START and len(seg) > 1 and not ITEM.search(" ".join(seg))):
                break
            run.append(j)
            if re.match(r", (and|or)\b", s[j:]):
                break
        if len(run) >= 2 and re.match(r", (and|or)\b", s[run[-1]:]):
            for j in run:
                out[j] = "list"
    first = re.match(r'"?([A-Za-z]+)', s).group(1).lower()
    for k, i in enumerate(at):
        if i in out:
            continue
        b, a = word_before(s, i), word_after(s, i)
        left = s[:i].lower().lstrip('"')
        part = re.split(r"[;:] ", left)[-1]
        if part in OPENERS:
            out[i] = "open"
        elif part in TRANS:
            out[i] = "trans"
        elif a in FANBOYS and not (a == "for" and kind in ("simple",)):
            out[i] = "join"
        elif kind in ("purpose", "special") and (b in NAMES or a in NAMES):
            out[i] = "name"
        elif a == "please" or b.lower() == "please":
            out[i] = "please"
        elif b.lower() in ADJ and kind != "special" and not (first in SUBORD and k == 0):
            out[i] = "adj"
        elif part.split()[0] in SUBORD + PREP and "," not in part:
            out[i] = "intro"
        elif a in ("although", "laughing"):
            out[i] = "after"
        else:
            out[i] = "?"
    return [out[i] for i in at]


ITEM = re.compile(r"^(the|a|my|her|his|your|its|their|our) [a-z-]+$|^a [a-z]+ [a-z]+$")


def expand(word):
    w = word.lower()
    special = {"can't": "can not", "won't": "will not", "let's": "let us", "i'm": "I am"}
    if w in special:
        return special[w]
    if w.endswith("n't"):
        return w[:-3] + " not"
    for end, full in SHORT.items():
        if w.endswith(end):
            return ("I" if w[:-len(end)] == "i" else w[:-len(end)]) + " " + full
    if w.endswith("'d"):
        return ("I" if w[:-2] == "i" else w[:-2]) + " " + ("had" if w not in ("we'd",) else "would or had")
    if w.endswith("'s"):
        base = w[:-2]
        if base in ("it", "she", "he", "that", "there", "who", "what", "where", "everyone", "nobody", "baby", "dog", "phone"):
            return base + " is"
    return ""


HAS = {"who's got": "who has", "it's been": "it has been"}
HAD_WOULD = {"I'd love": "I would", "you'd": "you had"}
# 's words that are short for "is" only in these sentences; everywhere else they show owning.
IS_HERE = {"everyone's": ["everyone's talking"], "nobody's": ["nobody's sad"], "baby's": ["baby's asleep"],
           "dog's": ["dog's still"], "phone's": ["phone's turned"]}


def marks(s, kind):
    out = []
    comma_codes = commas(s, kind)
    c = 0
    open_q = False
    semi_list = s.count(";") >= 2 and kind == "special"
    for i, ch in enumerate(s):
        if ch.isalnum() or ch in " $":
            continue
        assert ch in NAME, (ch, s)
        b, a = word_before(s, i), word_after(s, i)
        code, extra, name = "", "", NAME[ch]
        where = "after the word " + b
        if a and ch in ",;:":
            where += " and before the word " + a
        last = i == len(s) - 1 or s[i + 1:] in ('"', ')')
        if ch == ".":
            if b in ABBR:
                code = "abbr"
                where = "after " + {"Mr": "Mister, written M R", "Mrs": "Missus, written M R S", "Ms": "Miz, written M S", "Dr": "Doctor, written D R"}[b]
            elif s[i - 1:i + 2] == "U.S" or s[i - 3:i + 1] == "U.S.":
                code = "abbr"
                where = "after the letter " + s[i - 1]
            else:
                code = "end"
                if last:
                    where = "at the end, " + where
        elif ch == "?":
            code = "quest"
            if last:
                where = "at the end, " + where
        elif ch == "!":
            code = "excl"
            if last:
                where = "at the end, " + where
        elif ch == ",":
            code = comma_codes[c]
            c += 1
            if code == "join":
                extra = a
        elif ch == ";":
            code = "semilist" if semi_list else "semi"
        elif ch == ":":
            if s[i - 1].isdigit() and s[i + 1:i + 2].isdigit():
                code = "time"
                t = re.search(r"\d+$", s[:i]).group(0)
                where = "between the %s and the %s" % (t, re.match(r"\d+", s[i + 1:]).group(0))
            else:
                code = "colonq" if s[i + 1:i + 3] == ' "' else "colon"
        elif ch == "'":
            st = i
            while st > 0 and (s[st - 1].isalnum() or s[st - 1] in "'-"):
                st -= 1
            en = i + 1
            while en < len(s) and (s[en].isalnum() or (s[en] in "'-")):
                en += 1
            word = s[st:en]
            low = word.lower()
            if low == "o'clock":
                code, extra = "short", "of the clock"
            elif low.endswith("'s") and low in IS_HERE and not any(p in s for p in IS_HERE[low]):
                code = "own"
            elif low == "who's" and "who's got" in s.lower():
                code, extra = "short", "who has"
            else:
                full = expand(word)
                code, extra = ("short", full) if full else ("own", "")
            if low == "we'd" and code == "short":
                extra = "we had" if "we'd cleaned" in s else "we would"
            tail = s[i + 1:en]
            where = "in the word " + word + (", at the end" if not tail else ", before the letter" + ("s " if len(tail) > 1 else " ") + " ".join(tail.upper()))
        elif ch == "-":
            m = re.search(r"[A-Za-z0-9'-]+$", s[:i]).group(0)
            n = re.match(r"[A-Za-z0-9'-]+", s[i + 1:]).group(0)
            code = "hyph"
            where = "between the words %s and %s" % (m.split("-")[-1], n.split("-")[0].split("'")[0])
        elif ch == '"':
            open_q = not open_q
            is_title = any(('"' + t) in s[i:] if open_q else (t in s[:i + 1][s[:i].rfind('"'):]) for t in TITLES)
            code = ("topen" if is_title else "qopen") if open_q else ("tclose" if is_title else "qclose")
            name = "opening quotation mark" if open_q else "closing quotation mark"
            where = ("before the word " + a) if open_q else ("after the word " + b)
            if open_q and is_title:
                is_title = any(s[i + 1:].startswith(t.strip('."!,')) for t in TITLES)
                code = "topen" if is_title else "qopen"
        elif ch == "(":
            code, where = "popen", "before the word " + a
        elif ch == ")":
            code, where = "pclose", "after the word " + b
        if ch != '"' and i > 0 and s[i - 1] == '"' and ch in ".,":
            raise SystemExit("mark after a closing quotation mark: " + s)
        where = re.sub(r"the word (\d)", r"the number \1", where)
        if code != "?":
            out.append((i, ch, code, name, where, WHY[code].format(n=extra)))
        else:
            out.append((i, ch, code, name, where, ""))
    assert not open_q, s
    return out


TITLES = ["The Road Not Taken", "America the Beautiful", "Amazing Grace", "The Gift of the Magi", "typewriter",
          "Fragile", "Silent Night", "Happy Birthday\"", "Trees"]


def caps(s):
    return s


def nv(text):
    """The text as an NVGT string constant."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t") + '"'


def spelling():
    lessons = []
    seen = set()
    for f in ("spelling1.txt", "spelling2.txt"):
        for line in open(os.path.join(HERE, "lessons", f), encoding="ascii"):
            line = line.rstrip("\n")
            if line.startswith("# "):
                title, tip = line[2:].split("|")
                lessons.append((title, tip, []))
            elif line:
                w, sent = line.split("|")
                assert w not in seen, "spelling word used twice: " + w
                seen.add(w)
                assert re.search(r"\b" + re.escape(w) + r"\b", sent, re.I), (w, sent)
                lessons[-1][2].append((w, sent))
    assert len(lessons) == 100, len(lessons)
    for t, _, ws in lessons:
        assert len(ws) == 10, (t, len(ws))
    return lessons


def split_story(text):
    """The story cut into pieces to read, one sentence or so each."""
    text = re.sub(r"\b(Mr|Mrs|Ms|Dr)\. ", r"\1.~", text)
    out, open_q = [], False
    for part in re.findall(r'.+?(?:[.?!]"?(?= |$)|$)', text):
        part = part.strip()
        # A spoken line stays whole.
        if out and (open_q or re.match(r"(said|asked|cried|whispered) ", part) or len(out[-1]) < 12):
            out[-1] += " " + part
        else:
            out.append(part)
        if part.count('"') % 2:
            open_q = not open_q
    out = [p.replace("~", " ") for p in out]
    assert " ".join(out) == text.replace("~", " "), text
    assert not open_q, text
    return out


def stories():
    out, titles = [], set()
    for f in ("stories_1_very_easy.txt", "stories_2_easy.txt", "stories_3_medium.txt", "stories_4_hard.txt", "stories_5_extremely_hard.txt"):
        before = len(out)
        for block in open(os.path.join(HERE, "lessons", f), encoding="ascii").read().split("# ")[1:]:
            lines = block.strip().split("\n")
            title, text, questions = lines[0], lines[1], lines[2:]
            assert title not in titles and "\t" not in block, title
            titles.add(title)
            assert [q[0] for q in questions] == ["?"] * 4 + ["!"], title
            for q in questions[:4]:
                part = q[2:].split("|")
                assert len(part) == 4 and len({p.lower() for p in part}) == 4, (title, q)
            answer = questions[4][2:].split("|")
            assert len(answer) == 2 and re.search(r"\b" + answer[1] + r"\b", text, re.I), (title, answer)
            out.append("\t".join([title, "^".join(split_story(text))] + [q[2:] for q in questions]))
        assert len(out) - before == 20, (f, len(out) - before)
    return out


def novel_list(*files):
    """The novels: name, level, what it is about, and how many chapters."""
    rows = []
    for f in files:
        for book in re.split(r"^## ", open(os.path.join(HERE, "lessons", f), encoding="ascii").read(), flags=re.M)[1:]:
            name, level, about = book.split("\n")[0].split("|")
            assert level in LEVELS, name
            rows.append("\t".join([name, level, about, str(len(re.findall(r"^# ", book, flags=re.M)))]))
    for level in LEVELS:
        assert sum(r.split("\t")[1] == level for r in rows) >= 2, level
    return rows


NOVELS = ["novels.txt", "novels2.txt", "novels3.txt"]
LEVELS = ["Very easy", "Easy", "Medium", "Hard", "Extremely hard"]


def readings(f, size, poem):
    """Poems, songs and novel chapters. Rows look like those of the stories.
    A poem has two printed lines in each spoken piece, joined by " / "."""
    out = []
    text = open(os.path.join(HERE, "lessons", f), encoding="ascii").read()
    assert "\t" not in text and "^" not in text and " / " not in text
    for block in re.split(r"^# ", text, flags=re.M)[1:]:
        lines = re.sub(r"^## .*", "", block, flags=re.M).strip().split("\n")
        title, body, questions = lines[0], [l for l in lines[1:] if l[:2] not in ("? ", "! ")], [l for l in lines[1:] if l[:2] in ("? ", "! ")]
        assert [q[0] for q in questions] == ["?"] * 4 + ["!"], title
        for q in questions[:4]:
            part = q[2:].split("|")
            assert len(part) == 4 and len({p.lower() for p in part}) == 4, (title, q)
        said, word = questions[4][2:].split("|")
        words = " ".join(body)
        assert re.search(r"\b" + word + r"\b", words, re.I) or word in ("19", "22", "23") or ", ".join(word.upper()) in words, (title, word)
        pieces = []
        if poem:
            for stanza in "\n".join(body).split("\n\n"):
                rows = stanza.strip().split("\n")
                if rows[0][0] == "[":
                    pieces.append(rows.pop(0))
                pieces += [" / ".join(rows[i:i + 2]) for i in range(0, len(rows), 2)]
        else:
            for paragraph in body:
                pieces += split_story(paragraph)
        out.append("\t".join([title, "^".join(pieces)] + [q[2:] for q in questions]))
    assert size == 0 or len(out) % size == 0, (f, len(out))
    return out


def by_level(*parts):
    """Puts the files together, level by level. Every row keeps its own number
    (the order in which it came into the program) after the title and the
    writer, so the progress of the students stays with the right one."""
    out, n = [[] for _ in LEVELS], 0
    for rows in parts:
        each = len(rows) // len(LEVELS)
        assert len(rows) == each * len(LEVELS), len(rows)
        for i, r in enumerate(rows):
            n += 1
            title, rest = r.split("\t", 1)
            assert title.count("|") == 1, title
            out[i // each].append("%s|%d\t%s" % (title, n, rest))
    rows = [r for level in out for r in level]
    titles = [r.split("|")[0] for r in rows]
    assert len(set(titles)) == len(titles)
    return rows


def main():
    sys.path.insert(0, os.path.join(HERE, "tools"))
    from keyboard_lessons import keyboard
    out = ["// Made by tools/build_lessons.py from the texts in lessons/. Do not change it by hand.", ""]
    # Pieces stay small, so the compiler is happy.
    def table(name, rows):
        out.append("string[] %s = {" % name)
        out.append(",\n".join("\t" + nv(r) for r in rows))
        out.append("};")
    sp = spelling()
    table("SPELLING_DATA", ["\t".join([t, tip] + [w + "|" + s for w, s in ws]) for t, tip, ws in sp])
    words = [w for _, _, ws in sp for w, _ in ws]
    kb = keyboard(words)
    assert len(kb) == 100, len(kb)
    table("KEYBOARD_DATA", ["\t".join([t, intro, keys or "*", "k" if t.startswith(("Meet", "Mix")) or t.endswith("at a time") else "w"] + drills) for t, intro, keys, drills in kb])
    table("STORY_DATA", stories())
    poems = by_level(readings("poems.txt", 5, True), readings("poems2.txt", 2, True))
    songs = by_level(readings("songs.txt", 3, True), readings("songs2.txt", 2, True))
    novels = [r for f in NOVELS for r in readings(f, 0, False)]
    table("POEM_DATA", poems)
    table("SONG_DATA", songs)
    table("NOVEL_DATA", novels)
    table("NOVEL_LIST", novel_list(*NOVELS))
    shorts = readings("short_stories.txt", 2, False)
    assert len(shorts) == 10
    table("SHORT_DATA", shorts)
    seen, unsure = set(), 0
    for kind, f in KINDS:
        rows = []
        lines = open(os.path.join(HERE, "lessons", f + ".txt"), encoding="ascii").read().splitlines()
        assert len(lines) == 300, (f, len(lines))
        for s in lines:
            assert s not in seen, "used twice: " + s
            seen.add(s)
            assert re.search(r'[.?!]["]?$', s) and "  " not in s and "\t" not in s and "|" not in s, s
            ms = marks(s, kind)
            if any(m[2] == "?" for m in ms):
                unsure += 1
                print("UNSURE", kind, s)
            if "--show" in sys.argv and "," in s:
                print(kind[:6], " ".join(m[2] for m in ms if m[1] == ","), "|", s)
            rows.append(s + "\t" + "\t".join("%d|%s|%s|%s|%s" % (i, code, name, where, why) for i, ch, code, name, where, why in ms))
        table(kind.upper() + "_DATA", rows)
    if unsure:
        raise SystemExit("%d sentences have a comma that needs a line in lessons/commas.txt" % unsure)
    with open(os.path.join(HERE, "src", "lesson_data.nvgt"), "w") as fh:
        fh.write("\n".join(out) + "\n")
    print("lessons: %d keyboard, %d spelling, %d sentence; %d sentences" % (len(kb), len(sp), len(seen) // 2, len(seen)) + ", 100 stories, %d poems, %d songs, %d novel chapters, %d short stories" % (len(poems), len(songs), len(novels), len(shorts)))


if __name__ == "__main__":
    main()
