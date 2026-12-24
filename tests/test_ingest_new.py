"""The one command for new rows: right order, no surprise spending, stops at a failure."""

import json
from types import SimpleNamespace

from scripts import convert_transcripts, ingest_new


def test_money_is_only_spent_when_asked():
    free = [n for n, _ in ingest_new.steps(False)]
    assert not ingest_new.PAID & set(free) and ingest_new.PAID < {n for n, _ in ingest_new.steps(True)}
    assert free.index("metadata") < free.index("audio") < free.index("index") < free.index("site")


def test_every_step_is_a_script_that_exists():
    for _, cmd in ingest_new.steps(True):
        assert (ingest_new.ROOT / cmd[0]).exists(), cmd[0]


def test_it_stops_at_the_first_failure():
    ran = []

    def call(cmd, cwd):
        ran.append(cmd[1])
        return SimpleNamespace(returncode=1 if "video" in cmd[1] else 0)
    assert ingest_new.run(ingest_new.steps(False), call) == "video"
    assert ran[-1] == "scripts/download_video.py" and len(ran) == 4


def test_page_captions_never_replace_a_better_transcript(tmp_path):
    raw, out = tmp_path / "raw", tmp_path / "out"
    raw.mkdir(), out.mkdir()
    cap = json.dumps({"events": [{"tStartMs": 0, "dDurationMs": 900, "segs": [{"utf8": "captions"}]}]})
    for n in ("001_A_aaaaaaaaaaa", "002_B_bbbbbbbbbbb"):
        (raw / f"{n}.hy-orig.json3").write_text(cap, encoding="utf-8")
    kept = out / "001_A_aaaaaaaaaaa.hy.json"
    kept.write_text(json.dumps({"source": "gemini", "full_text": "better"}), encoding="utf-8")
    assert convert_transcripts.main(raw, out, tmp_path / "none.csv") == 0
    assert json.loads(kept.read_text(encoding="utf-8"))["full_text"] == "better"
    assert (out / "002_B_bbbbbbbbbbb.hy.json").exists()
