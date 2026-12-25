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
    assert ran[-1] == "scripts/download_video.py" and len(ran) == 5


def test_a_saved_copy_is_used_and_kept(tmp_path):
    import subprocess
    from scripts.reuse_saved_copies import reuse
    saved, video, audio = (tmp_path / n for n in ("saved", "video", "audio"))
    for d in (saved, video, audio):
        d.mkdir()
    src = saved / "aaaaaaaaaaa.mp4"
    if subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=64x36:d=1", "-f", "lavfi", "-i", "sine=d=1", "-shortest", str(src)]).returncode:
        raise RuntimeError("ffmpeg could not make the sample")
    assert reuse("715", "ԿԱՐԳԻՆ ԿԱՍԵՏ 3-ՓՈՍԸ", "aaaaaaaaaaa", saved, video, audio)
    (v,), (a,) = list(video.iterdir()), list(audio.iterdir())
    assert v.name.startswith("715_") and v.name.endswith("_aaaaaaaaaaa.mp4") and v.name.isascii() and a.suffix == ".m4a"
    assert src.exists() and v.stat().st_size == src.stat().st_size and a.stat().st_size > 500
    assert not reuse("715", "x", "aaaaaaaaaaa", saved, video, audio)        # nothing to do twice
    assert not reuse("716", "x", "bbbbbbbbbbb", saved, video, audio)        # no saved copy: left to the downloaders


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
