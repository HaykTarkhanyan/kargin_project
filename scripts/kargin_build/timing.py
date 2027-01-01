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
BLOCK_WORDS = 40     # a "line" this long is a dialogue typed without line breaks
PAUSE = 0.6          # seconds of silence between two words that end a line in such a block
LONG, SHORT_PAUSE = 14, 0.25      # a line longer than this many words also ends at a shorter pause
MIN_TIMED = 3        # fewer timed lines than this: the text is probably another video's, leave it whole
NEAR = 3             # words the model missed or heard differently between two it recognised
STRAY = 6            # seconds: a matched word this far before the rest of its line is chance
_PIECE = re.compile(r"[^\s:։;?!…]+[:։;?!…)»\"]*|[:։;?!…)»\"]+")
_ENDS = re.compile(r"[:։;?!…][)»\"]*$")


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


def is_block(text):
    """Typed as one long run, without lines to give a time to (88 sketches on 2027-01-01)."""
    lines = dialogue_lines(text)
    return len(lines) <= 2 and max((len(x.split()) for x in lines), default=0) >= BLOCK_WORDS


def split_block(text, words):
    """[[second or None, line]] for a one-block dialogue. words: [(word, start, end)] as heard.

    A line ends where the typist ended a sentence or a speaker's turn begins, and, where nothing was
    typed, at a pause between two words that were recognised. Every typed word stays, in its order:
    only line breaks are added (and ";", the typist's own line mark, is dropped, as in dialogue_lines)."""
    pieces = [(m.start(), m.end()) for m in _PIECE.finditer(text)]
    typed = [(k, w) for k, (a, b) in enumerate(pieces) for w in _stems(text[a:b])]
    said = [(j, w) for j, (word, _, _) in enumerate(words) for w in _stems(word)]
    heard = {}                                               # piece -> index of the heard word
    for a, b in _word_path([w for _, w in typed], [w for _, w in said]):
        heard.setdefault(typed[a][0], said[b][0])

    quiet = {}                                               # piece -> silence after it
    known = sorted(heard)
    for a, b in zip(known, known[1:]):
        if b - a > NEAR + 1 or not 0 < heard[b] - heard[a] <= NEAR + 2:
            continue                                         # too much unrecognised between them, or one heard word
        gap, j = max((words[j + 1][1] - words[j][2], -j) for j in range(heard[a], heard[b]))
        j = -j                                               # the longest silence is after heard word j
        at = a if j == heard[a] else b - 1 if j + 1 == heard[b] else a + round((j - heard[a]) * (b - a) / (heard[b] - heard[a]))
        quiet[min(max(at, a), b - 1)] = gap

    lines, first = [], 0
    for k in range(len(pieces)):
        last = k == len(pieces) - 1
        piece = text[pieces[k][0]:pieces[k][1]]
        after = "" if last else text[pieces[k][1]:pieces[k + 1][1]]
        ends = bool(_ENDS.search(piece)) and not (piece[:-1].isdigit() and after[:1].isdigit())       # not 10:30
        turn = bool(re.match(r"\s+-\s?[^\W\d_]", after))
        if last or ends or turn or quiet.get(k, 0) >= PAUSE:
            lines.append((first, k))
            first = k + 1

    def shorter(a, b):
        """A line that is still long, cut at its longest pause, again and again."""
        cuts = [(quiet[k], k) for k in range(a + 1, b - 1) if quiet.get(k, 0) >= SHORT_PAUSE]
        if b - a < LONG or not cuts:
            return [(a, b)]
        k = max(cuts)[1]
        return shorter(a, k) + shorter(k + 1, b)

    lines = [part for a, b in lines for part in shorter(a, b)]

    out = []
    for a, b in lines:
        line = re.sub(r"\s*;+$", "", text[pieces[a][0]:pieces[b][1]]).strip()
        hits = [(words[heard[k]][1], w) for k, w in typed if a <= k <= b and k in heard]
        while len(hits) > 1 and hits[1][0] - hits[0][0] >= STRAY:
            hits = hits[1:]
        found, all_ = {w for _, w in hits}, {w for k, w in typed if a <= k <= b}
        sure = len(found) >= MIN_WORDS and len(found) >= MIN_SHARE * len(all_)
        if line:
            out.append([int(hits[0][0]) if sure else None, line])
    return out


def transcript_lines(text, events):
    """The transcript's own lines with their start, or None if the two don't correspond."""
    lines = [x for x in text.split("\n") if x]
    timed = [(int(s), part) for s, t in events for part in t.split("\n") if part.strip()]
    if len(lines) != len(timed) or any(a.strip() != b.strip() for a, (_, b) in zip(lines, timed)):
        return None
    return [[s, line] for (s, _), line in zip(timed, lines)]


def build_lines(sketches, transcripts, word_times=None):
    """{sketch id: {"text": [[second or None, line]], "transcript": [[second, line]]}}.

    transcripts: load_transcripts(dir, with_events=True). word_times: {id: [[word, start, end]]},
    data/word_times.json, for dialogues typed as one block. A key is left out when nothing in it could
    be timed; the page then shows the plain lines it already has."""
    out = {}
    for s in sketches:
        tr, words = transcripts.get(s["id"]), (word_times or {}).get(s["id"])
        entry = {}
        if words and is_block(s["text"]):
            split = split_block(s["text"], words)
            if sum(at is not None for at, _ in split) >= MIN_TIMED:
                entry["text"] = split
        if not tr:
            if entry:
                out[s["id"]] = entry
            continue
        if s["text"] and "text" not in entry:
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
