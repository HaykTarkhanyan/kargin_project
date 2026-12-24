"""When is each line of dialogue said? Lines for the sketch page, with their second.

The hand-typed dialogue has no times, but 242 sketches also have an Armenian machine
transcript that does. The two are independent wordings of the same speech, so each typed
line is placed where its words turn up in the transcript, keeping the order.

Measured 2026-12-24 on the sketches that have both: 732 of 1,163 usable lines get a time
(63%). The same lines against ANOTHER sketch's transcript: 12 (1.0%). So a time that is
shown is almost always right, and a line that can't be placed simply has none. A first
version placed 67% but let neighbouring lines share one caption's words, which put three
lines of a conversation on the same second.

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
    return [w[:5] for w in _WORD.findall(clean) if len(w) > 1]


def _word_path(typed, said):
    """Pairs (i, j) of equal words in the best common order. Runs of neighbouring words
    score extra, so a filler word is not picked out of some earlier sentence."""
    n, m = len(typed), len(said)
    best = [[0] * (m + 1) for _ in range(n + 1)]       # best path within the first i and j words
    run = [[0] * (m + 1) for _ in range(n + 1)]        # ...that ends by matching words i and j
    for i in range(1, n + 1):
        up, row, prev_run, this_run, w = best[i - 1], best[i], run[i - 1], run[i], typed[i - 1]
        for j in range(1, m + 1):
            value = up[j] if up[j] > row[j - 1] else row[j - 1]
            if w == said[j - 1]:
                joined = prev_run[j - 1] + 1 if prev_run[j - 1] else 0
                this_run[j] = 2 + max(joined, up[j - 1])
                if this_run[j] > value:
                    value = this_run[j]
            row[j] = value
    pairs, i, j, must = [], n, m, False
    while i > 0 and j > 0:
        if run[i][j] and (must or best[i][j] == run[i][j]):
            pairs.append((i - 1, j - 1))
            must = run[i][j] == 3 + run[i - 1][j - 1] and run[i - 1][j - 1] > 0
            i, j = i - 1, j - 1
        elif best[i][j] == best[i - 1][j]:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def align(lines, events):
    """{line index: start second} for the lines that can be placed, in spoken order.

    events: [(start, text)]. Every word of the transcript is used at most once, so two
    lines can only share a second when both really are in that caption event."""
    typed = [(i, w) for i, line in enumerate(lines) for w in _stems(line)]
    said = [(j, w) for j, (_, text) in enumerate(events) for w in _stems(text)]
    found = {}
    for a, b in _word_path([w for _, w in typed], [w for _, w in said]):
        found.setdefault(typed[a][0], []).append((said[b][0], typed[a][1]))
    out = {}
    for i, hits in found.items():
        while len(hits) > 1 and hits[1][0] - hits[0][0] >= SPAN:       # a stray word long before the rest
            hits = hits[1:]
        hits = [h for h in hits if h[0] - hits[0][0] < SPAN]
        words = {w for _, w in hits}
        if len(words) >= MIN_WORDS and len(words) >= MIN_SHARE * len(set(_stems(lines[i]))):
            out[i] = int(events[hits[0][0]][0])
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
