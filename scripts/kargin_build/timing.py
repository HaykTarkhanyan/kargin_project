"""When is each line of dialogue said? Lines for the sketch page, with their second.

The hand-typed dialogue has no times, but 242 sketches also have an Armenian machine
transcript that does. The two are independent wordings of the same speech, so each typed
line is placed at the transcript moment it shares most words with, keeping the order.

Measured 2026-12-24 on the 142 sketches that have both: 792 of 1,190 usable lines get a
time (67%). The same lines against ANOTHER sketch's transcript: 10 (0.8%). So a time that
is shown is almost always right, and a line that can't be placed simply has none.

Written to web/public/data/lines.json, apart from sketches.json, because only the sketch
pages need it and the search download shouldn't grow (DECISIONS #25).
"""
import re

_TURN = re.compile(r"\s+(?=-\s?[^\W\d_])")
_LINE = re.compile(r"[;։\n]")
_MARKS = re.compile(r"[՛՜՞՝]")
_WORD = re.compile(r"[^\W\d_]+")
MIN_SHARE = 0.6      # share of the line's words the transcript moment must contain
MIN_WORDS = 2        # ...and never on a single word
SPAN = 3             # a line may run over this many caption events


def dialogue_lines(text):
    """Same rule as dialogueLines() in web/lib/segments.ts; a web test compares the two."""
    turns = [re.sub(r";\s*$", "", t).strip() for t in _TURN.split(text)]
    turns = [t for t in turns if t]
    return turns if len(turns) > 1 else [t.strip() for t in _LINE.split(text) if t.strip()]


def _stems(text):
    """First five letters of each word: the transcriber and the typist inflect differently."""
    clean = _MARKS.sub("", text.lower()).replace("և", "եւ")
    return {w[:5] for w in _WORD.findall(clean) if len(w) > 1}


def align(lines, events):
    """{line index: start second} for the lines that can be placed, in spoken order.

    events: [(start, text)]. Best-scoring monotone path (each match scores its shared
    words, less a little per extra event it needs)."""
    n, m = len(lines), len(events)
    want = [_stems(x) for x in lines]
    said = [_stems(t) for _, t in events]
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best, step = score[i - 1][j], (False, i - 1, j)
            if score[i][j - 1] > best:
                best, step = score[i][j - 1], (False, i, j - 1)
            if len(want[i - 1]) >= MIN_WORDS:
                window = set()
                for k in range(j, max(0, j - SPAN), -1):
                    window |= said[k - 1]
                    shared = len(want[i - 1] & window)
                    if shared >= MIN_WORDS and shared >= MIN_SHARE * len(want[i - 1]):
                        value = score[i - 1][k] + shared - 0.3 * (j - k)
                        if value > best:
                            best, step = value, (True, i - 1, k)
            score[i][j], back[i][j] = best, step
    out, i, j = {}, n, m
    while i > 0 and j > 0:
        matched, pi, pj = back[i][j]
        if matched:
            first = next(k for k in range(pj, j + 1) if said[k - 1] & want[i - 1])
            out[i - 1] = int(events[first - 1][0])
        i, j = pi, pj
    return out


def transcript_lines(text, events):
    """The transcript's own lines with their start, or None if the two don't correspond."""
    lines = [x for x in text.split("\n") if x]
    timed = [(int(s), part) for s, t in events for part in t.split("\n") if part.strip()]
    if len(lines) != len(timed) or any(a.strip() != b.strip() for a, (_, b) in zip(lines, timed)):
        return None
    return [[s, line] for (s, _), line in zip(timed, lines)]


def build_lines(sketches, transcripts):
    """{sketch id: {"text": [[second or None, line]], "transcript": [[second, line]]}}.

    transcripts: load_transcripts(dir, with_events=True). A key is left out when nothing in
    it could be timed; the page then shows the plain lines it already has."""
    out = {}
    for s in sketches:
        tr = transcripts.get(s["id"])
        if not tr:
            continue
        entry = {}
        if s["text"]:
            lines = dialogue_lines(s["text"])
            when = align(lines, tr["timeline"])
            if when:
                entry["text"] = [[when.get(i), line] for i, line in enumerate(lines)]
        if s.get("transcript"):
            timed = transcript_lines(s["transcript"]["text"], tr["timeline"])
            if timed:
                entry["transcript"] = timed
        if entry:
            out[s["id"]] = entry
    return out
