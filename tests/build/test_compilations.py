"""Archive videos that hold several sketches."""

import pytest

from scripts.kargin_build.compilations import add_contents


def _s(id, dur, **over):
    return {"id": id, "durationSec": dur, **over}


def test_lists_each_sketch_once_in_playing_order():
    tape, a, a2, b = _s("tape", 600), _s("a", 100), _s("a2", 100, dupOf="a"), _s("b", 200)
    song = _s("song", 150)
    add_contents([tape, a, a2, b, song], {"tape": [
        (250, 300, "b"), (301, 440, "b"),          # one sketch in two spans
        (5, 100, "a"), (6, 100, "a2"),             # one recording, two uploads
        (120, 145, "song"),                        # 25 of 150 s: shared music, not the sketch
    ]})
    assert tape["contains"] == [{"id": "a", "start": 5}, {"id": "b", "start": 250}]
    assert "contains" not in a


def test_one_sketch_is_no_compilation_and_unknown_ids_fail():
    tape, a = _s("tape", 600), _s("a", 100)
    add_contents([tape, a], {"tape": [(0, 100, "a")]})
    assert "contains" not in tape
    with pytest.raises(ValueError, match="not sketches"):
        add_contents([tape, a], {"tape": [(0, 100, "gone")]})
