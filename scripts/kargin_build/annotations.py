"""Fold data/text_annotations/ into the site payload: a title for the nameless, and topics.

The September sweep (extract_text_annotations.py) wrote an episode-style Armenian title and
1-3 topics for 690 sketches. The title is used only where nothing better exists: the
official one is just a number and no fan named it (DECISIONS #25). It is machine-written, so
the page says so. data/ai_title_fixes.csv holds the ones a person corrected or took out.
"""
import csv
import json
import re
from collections import Counter

_NUMBER_ONLY = re.compile(r"sketch\s*#?\s*\d+", re.I)
_WORD = re.compile(r"[^\W\d_]+")


def sentence_case(title, common):
    """"Հեքիաթ Պատմող Հայրը" -> "Հեքիաթ պատմող հայրը": the model capitalised like English.

    A later word keeps its capital unless the dialogue also uses it in lower case, which
    names (Գագո, Փիրումյան) practically never are. common: word counts of all dialogue."""
    first = True

    def fix(m):
        nonlocal first
        w = m.group(0)
        if first:
            first = False
            return w
        low = w.lower()
        return low if w[0].isupper() and common[low] > common[w] else w
    return _WORD.sub(fix, title.strip().strip("«»\"").rstrip("։."))


def load_annotations(dir_path, fixes_csv, dialogue):
    """{video_id: {"aiTitle": str, "topics": [str]}}. dialogue: every curated text, for the casing."""
    if not dir_path.exists():
        raise FileNotFoundError(dir_path)
    common = Counter(w for t in dialogue for w in _WORD.findall(t))
    # words inside a title count as well: "դասը" may never open a line of dialogue
    raw = {}
    for p in sorted(dir_path.glob("*__flash3-nothink.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        raw[d["video_id"]] = d["annotation"]
    for a in raw.values():
        common.update(w for k in a["keywords_hy"] for w in _WORD.findall(k))
    fixes = {}
    if fixes_csv.exists():
        with open(fixes_csv, encoding="utf-8", newline="") as fh:
            fixes = {r["video_id"]: r["title"].strip() for r in csv.DictReader(fh)}
    out = {}
    for vid, a in raw.items():
        title = fixes[vid] if vid in fixes else sentence_case(a["title_hy"], common)
        out[vid] = {"aiTitle": title, "topics": [t for t in a["topics"] if t != "other"]}
    return out


def add_annotations(sketches, annotations):
    """Topics for everyone who has them; the title only where the sketch has no other name."""
    for s in sketches:
        a = annotations.get(s["id"])
        if not a:
            continue
        if a["topics"]:
            s["topics"] = a["topics"]
        if a["aiTitle"] and not s.get("fanName") and _NUMBER_ONLY.search(s["title"]):
            s["aiTitle"] = a["aiTitle"]
