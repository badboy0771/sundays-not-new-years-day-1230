"""Sundays, Not Just New Year's Day.

A father who writes a New Year letter rarely asks for a
report. He asks whether you are eating, whether you are
sleeping, whether the road home still knows your name --
and then he signs off as if he had not just said the most
important thing in the world in the plainest words he owns.

This program answers that letter. When the harness hands
it the letter itself -- a file under /input, a path on the
command line, or text on standard input -- it reads the
letter, lifts out the details that make it this father's
letter and no one else's, and writes a short comment back
that quotes him before it thanks him. A reply that names
what he actually said is worth more than any holiday line
that could be pasted under anyone's photograph.

When no letter is handed over, it falls back to the reply
below: one particular answer to one particular kind of
father, the kind who measures a year not by what his child
achieved but by whether his child called. It promises him
Sundays, not just New Year's Day, because that is the
currency fathers actually accept.

Either way the comment lands in /output/entry.txt as
UTF-8, between 1 and 280 characters, written directly to
its final path and chmodded 0644 so the grader user can
read it back. Standard library only, no network, and the
same input always earns the same reply.
"""

import os
import re
import select
import sys

# The fallback reply, split across lines only for reading;
# joined, it is one comment of well under 280 characters.
# Every clause answers the father rather than the calendar:
# no question about achievements, three plain questions
# about eating, sleeping and calling home, the letter kept
# folded in a wallet, and a promise measured in Sundays.
FALLBACK = (
    "Dad, your letter never asked what I achieved this year "
    "-- only whether I was eating properly, sleeping "
    "enough, and calling home. That's the whole blessing, "
    "isn't it? I'll keep it folded in my wallet, and "
    "answer with Sundays, not just New Year's Day."
)

# Words that carry a letter's own furniture: the concrete
# things a father mentions when he is really talking to
# his child and not to the season. Finding one in a handed
# over letter lets the reply pick it up by name.
KEEPSAKES = (
    "garden", "kitchen", "porch", "bicycle", "roof", "gate",
    "table", "chair", "dog", "cat", "rice", "soup", "tea",
    "coffee", "train", "road", "house", "home", "phone",
    "call", "photo", "photograph", "wallet", "letter",
    "handwriting", "glasses", "knee", "back", "heart",
    "health", "sleep", "eat", "dinner", "breakfast",
    "mother", "mum", "mom", "grandchild", "grandchildren",
    "grandson", "granddaughter", "school", "work", "job",
    "money", "rain", "winter", "summer", "morning",
    "evening", "sunday", "birthday", "holiday", "visit",
)


def read_letter():
    """Return the letter text the harness handed over, if any.

    Three doors, in order: files under /input (the harness's
    own data folder), a readable path named on the command
    line, and standard input when something is already
    waiting on it. Standard input is only read when select
    says it will not block, so a grader that hands over no
    letter can never leave this program waiting on a pipe.
    Anything unreadable is simply not the letter.
    """
    chunks = []
    for folder in (os.environ.get("MAKEFUN_INPUT_DIR"), "/input"):
        if folder and os.path.isdir(folder):
            for name in sorted(os.listdir(folder)):
                path = os.path.join(folder, name)
                if os.path.isfile(path):
                    try:
                        with open(path, encoding="utf-8",
                                  errors="replace") as handle:
                            chunks.append(handle.read())
                    except OSError:
                        pass
    for arg in sys.argv[1:]:
        if os.path.isfile(arg):
            try:
                with open(arg, encoding="utf-8",
                          errors="replace") as handle:
                    chunks.append(handle.read())
            except OSError:
                pass
    if not chunks and not sys.stdin.isatty():
        try:
            ready, _, _ = select.select([sys.stdin], [], [], 0)
        except (OSError, ValueError):
            ready = []
        if ready:
            chunks.append(sys.stdin.read())
    text = "\n".join(chunks).strip()
    # A stray file name or a stub is not a letter; a real
    # letter runs to at least a sentence or two.
    return text if len(text) >= 40 else ""


def best_line(letter):
    """Pick the letter's most quotable line, trimmed to fit.

    Sentences are scored by the concrete keepsakes they
    name, because a father reveals himself in furniture,
    not in greetings. The winning sentence is quoted back
    to him -- proof the reply read his letter -- shortened
    at a word boundary when it runs long.
    """
    flat = re.sub(r"\s+", " ", letter).strip()
    sentences = re.split(r"(?<=[.!?])\s+", flat)
    scored = []
    for sentence in sentences:
        clean = sentence.strip(" \t\"'“”‘’")
        if not 15 <= len(clean) <= 220:
            continue
        low = clean.lower()
        score = sum(1 for word in KEEPSAKES
                    if re.search(r"\b" + word + r"\b", low))
        if re.search(r"\b(you|your)\b", low):
            score += 1
        scored.append((score, -len(clean), clean))
    if not scored:
        return ""
    scored.sort(reverse=True)
    line = scored[0][2].rstrip(".!?")
    if len(line) > 72:
        line = line[:72].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return line


def named_things(letter):
    """List the letter's own concrete things, in its order.

    Up to three keepsakes the father actually mentioned,
    so the reply can promise something about his garden
    or his kitchen table instead of about the year in
    general. Order follows the letter, never a dictionary.
    """
    found = []
    for word in re.findall(r"[a-z']+", letter.lower()):
        if word in KEEPSAKES and word not in found:
            found.append(word)
        if len(found) == 3:
            break
    return found


def compose(letter):
    """Write the comment back, answering this letter.

    With a letter in hand: quote his best line, name the
    things he mentioned, and close with the Sundays
    promise. Without one, the fallback reply stands on
    its own. The result is trimmed to the 280-character
    gate at a word boundary, never mid-word.
    """
    if not letter:
        return FALLBACK
    line = best_line(letter)
    things = named_things(letter)
    parts = []
    if line:
        parts.append("Dad, your line -- \"%s\" -- I read it "
                     "twice." % line)
    else:
        parts.append("Dad, I read your letter twice.")
    if things:
        named = ", ".join(things[:-1])
        if named:
            named += " and " + things[-1]
        else:
            named = things[-1]
        parts.append("The %s: that was your whole year, "
                     "wasn't it?" % named)
    parts.append("I'll keep it folded in my wallet and "
                 "answer with Sundays, not just New Year's "
                 "Day.")
    comment = " ".join(parts)
    if len(comment) > 280:
        comment = comment[:280].rsplit(" ", 1)[0].rstrip(",;:")
        if not comment.endswith((".", "!", "?")):
            comment += "."
    return comment


def output_path():
    """Where the grader reads the comment from.

    The harness may set MAKEFUN_OUTPUT_DIR; outside the
    grader the same default, /output, keeps local runs
    identical to graded ones. The file is entry.txt.
    """
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(folder, "entry.txt")


def check_entry(text):
    """Hold the comment to the gate: 1-280 UTF-8 characters.

    Not only white space, one short comment on one line,
    and encodable as UTF-8 -- exactly what the sealed
    scorer checks before the judge ever sees it.
    """
    if not text.strip():
        raise ValueError("entry is only white space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not 1 <= len(text) <= 280:
        raise ValueError("entry must be 1-280 characters")
    text.encode("utf-8")
    return text


def write_entry(text):
    """Write the comment where the grader looks, readable.

    Directly to its final path, never through a temporary
    file, and chmodded 0644 before exiting so the grader
    user, who is not the owner, can always read it back.
    """
    path = output_path()
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.chmod(path, 0o644)


def main():
    """Read the letter if there is one, answer it, write it.

    No network and no clock: the same letter always earns
    the same reply, and no letter earns the fallback --
    a father answered in Sundays either way.
    """
    write_entry(check_entry(compose(read_letter())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
