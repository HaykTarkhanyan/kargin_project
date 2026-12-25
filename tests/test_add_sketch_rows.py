"""New sketches get the next numbers, and nothing that exists moves."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))   # the script's own import root

from scripts.add_sketch_rows import with_new_rows  # noqa: E402

K = pd.DataFrame([{"id": "701", "titles": "a", "video_id": "aaaaaaaaaaa", "links": "", "main_actors": "x", "status_final": "false", "done": "1.0"},
                  {"id": "012", "titles": "b", "video_id": "bbbbbbbbbbb", "links": "", "main_actors": "", "status_final": "false", "done": ""}])


def test_new_rows_continue_the_numbering_and_touch_nothing_else():
    out = with_new_rows(K, [{"video_id": "ccccccccccc", "title": "Kargin Multer - Napy (Hayko Mko)"},
                            {"video_id": "ddddddddddd", "title": "something else"}], "multer")
    assert out.id.tolist() == ["701", "012", "702", "703"]
    assert out.main_actors.tolist() == ["x", "", "Հայկո, Մկո", ""]      # only when the title says so
    assert out.series.tolist() == ["haghordum", "haghordum", "multer", "multer"]
    assert out.iloc[:2][list(K.columns)].equals(K)


def test_a_video_already_in_the_archive_is_refused():
    with pytest.raises(ValueError, match="already in the archive"):
        with_new_rows(K, [{"video_id": "aaaaaaaaaaa", "title": "x"}], "kaset")


def test_three_digit_ids_are_the_limit():
    with pytest.raises(ValueError, match="pass 999"):
        with_new_rows(K.assign(id=["999", "012"]), [{"video_id": "ccccccccccc", "title": "x"}], "kaset")


def test_a_list_gives_each_its_programme_tape_and_name():
    from scripts.add_sketch_rows import from_list
    new = from_list([{"video_id": "ccccccccccc", "series": "kaset", "tape": "3", "name": "Փոսը", "actors": ""},
                     {"video_id": "ddddddddddd", "series": "haghordum", "tape": "", "name": "", "actors": "Հայկո, Մկո"}])
    out = with_new_rows(K, new, "haghordum")
    assert out.titles.tolist()[2:] == ["Կարգին Կասետ 3 - Փոսը", "Կարգին Հաղորդում"]
    assert out.series.tolist()[2:] == ["kaset", "haghordum"] and out.main_actors.tolist()[2:] == ["", "Հայկո, Մկո"]
