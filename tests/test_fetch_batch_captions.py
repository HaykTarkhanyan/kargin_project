"""Matching an uploaded video to its batch, and telling captions from translations."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fetch_batch_captions as fbc  # noqa: E402
from fetch_batch_captions import batch_of, lengths, spoken_language  # noqa: E402

KNOWN = {7: 6444.2, 8: 6620.7, 10: 6480.0, 11: 6481.0}


def test_title_and_length_must_agree():
    assert batch_of("kargin batch08", 6621, KNOWN) == 8
    assert batch_of("kargin_batch10", 6480, KNOWN) == 10        # 11 is as long, the title decides
    assert batch_of("anything", 6444, KNOWN) == 7
    for title, sec in (("kargin batch07", 6621), ("anything", 6480), ("kargin batch07", 100)):
        with pytest.raises(ValueError):
            batch_of(title, sec, KNOWN)


def test_a_translation_is_not_the_spoken_language():
    assert spoken_language({"automatic_captions": {"hy": [], "en": [], "tr-orig": []}}) == "tr"
    assert spoken_language({"automatic_captions": {"hy-orig": [], "hy": []}}) == "hy"
    assert spoken_language({"automatic_captions": {}}) is None
    assert spoken_language({}) is None
    with pytest.raises(RuntimeError):
        spoken_language({"automatic_captions": {"hy": []}})


def test_the_new_batches_are_known():
    assert set(range(7, 13)) <= set(lengths())


@pytest.mark.parametrize("message, waits", [("Failed to resolve 'www.youtube.com'", True), ("We're processing this video. Check back later.", True),
                                            ("Private video. Sign in", False)])
def test_a_lost_connection_waits_but_other_errors_stop(monkeypatch, message, waits):
    def fail(self, *a, **k):
        raise fbc.yt_dlp.utils.DownloadError(message)
    monkeypatch.setattr(fbc.yt_dlp.YoutubeDL, "extract_info", fail)
    if waits:
        assert fbc.look("aaaaaaaaaaa", KNOWN) == "waiting"
    else:
        with pytest.raises(RuntimeError):
            fbc.look("aaaaaaaaaaa", KNOWN)
