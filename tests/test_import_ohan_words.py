"""OhanASR's words into the transcripts the site build reads."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from import_ohan_words import MAX_WORDS, lines_of, record  # noqa: E402
from kargin_build.timing import align  # noqa: E402


def words(*items):
    return [{"text": t, "start": s, "end": s + 0.3} for t, s in items]


def test_a_pause_or_six_words_start_a_new_line():
    ws = words(*[(f"բառ{k}", k * 0.4) for k in range(8)], ("հետո", 9.0))
    assert [len(e["text"].split()) for e in lines_of(ws)] == [MAX_WORDS, 2, 1]
    assert [e["start"] for e in lines_of(ws)] == [0.0, 2.4, 9.0]
    assert lines_of([]) == []


def test_the_old_spelling_becomes_the_new_one():
    assert lines_of(words(("եւ", 0), ("բարեւ", 0.4)))[0]["text"] == "և բարև"


def test_typed_lines_get_their_second_from_the_words():
    ws = words(("կովերին", 45.1), ("աղ", 45.5), ("տվել", 45.9), ("ես", 46.2), ("հա", 48.0), ("տվել", 48.4), ("եմ", 48.8))
    rec = record("aaaaaaaaaaa", ws, 60, "t")
    assert rec["source"] == "ohanasr" and rec["n_events"] == 2
    assert align(["Կովերին աղ տվե՞լ ես"], [(e["start"], e["text"]) for e in rec["events"]]) == {0: 45}


def test_the_record_has_the_fields_of_the_other_transcripts():
    other = json.loads(next(p for p in (ROOT / "data" / "transcripts").glob("*.hy.json") if '"batch_reupload"' in p.read_text(encoding="utf-8")).read_text(encoding="utf-8"))
    rec = record("aaaaaaaaaaa", words(("բարև", 1)), 60, "t")
    assert set(rec) <= set(other) and set(rec["events"][0]) == set(other["events"][0])
