"""Times from the model are checked, not trusted."""

import pytest

from scripts.non_essential.transcribe_gemini import Line, clean, seconds


def test_minutes_and_seconds():
    assert seconds("02:07") == 127 and seconds("4:08") == 248 and seconds("1:00:05") == 3605
    for bad in ("408", "2:75", "abc"):
        with pytest.raises(ValueError):
            seconds(bad)


def test_an_answer_that_cannot_be_right_is_refused():
    ok = [Line(1, "ա"), Line(5, " "), Line(9, "բ")]
    assert [x.text for x in clean(ok, 10)] == ["ա", "բ"]
    with pytest.raises(ValueError, match="audio is 10 s"):
        clean([Line(1, "ա"), Line(40, "բ")], 10)
    with pytest.raises(ValueError, match="backwards"):
        clean([Line(9, "ա"), Line(1, "բ")], 10)
