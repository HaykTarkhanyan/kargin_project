"""The video id in a transcript's file name, including the awkward names."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from convert_transcripts import extract_seq_and_id  # noqa: E402
from fetch_transcripts import existing_video_ids  # noqa: E402


def test_an_id_may_contain_underscores():
    assert extract_seq_and_id("052_Kargin_sketch_617_Hayko_Mko_nT_GlxMoTvQ") == (52, "nT_GlxMoTvQ")
    assert extract_seq_and_id("355_Kargin_sketch_454_Hayko_Mko__rD_6sDaJ7U") == (355, "_rD_6sDaJ7U")
    assert extract_seq_and_id("001_Title_abcdefghijk") == (1, "abcdefghijk")
    assert extract_seq_and_id("001_short") == (1, None)


def test_a_title_may_contain_a_dot(tmp_path):
    for name in ("804_Kargin_16_-_Hoviv_Hovik.flv_v5qwmwKnYRM.hy-orig.json3", "790_Sev_mec_pix.flv_AQKgXvjHJ4E.no_captions",
                 "052_Hayko_Mko_nT_GlxMoTvQ.hy-orig.json3"):
        (tmp_path / name).touch()
    assert existing_video_ids(tmp_path) == {"v5qwmwKnYRM", "AQKgXvjHJ4E", "nT_GlxMoTvQ"}


def test_every_transcript_belongs_to_a_sketch():
    ids = {r["video_id"] for r in csv.DictReader(open(ROOT / "kargin_eng.csv", encoding="utf-8"))}
    lost = [p.name for p in (ROOT / "data" / "transcripts").glob("*.json")
            if json.loads(p.read_text(encoding="utf-8")).get("video_id") not in ids]
    assert lost == []
