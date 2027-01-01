from pathlib import Path

import pytest

from scripts.kargin_build.name_details import load_name_details

ROOT = Path(__file__).resolve().parents[2]


def test_reads_the_details_and_refuses_doubles_and_gaps(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("video_id,detail\na, x \nb,y\n", encoding="utf-8")
    assert load_name_details(f) == {"a": "x", "b": "y"}
    f.write_text("video_id,detail\na,x\na,y\n", encoding="utf-8")
    with pytest.raises(ValueError, match="twice"):
        load_name_details(f)
    f.write_text("video_id,detail\na,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no detail"):
        load_name_details(f)


def test_the_real_file_is_readable():
    assert load_name_details(ROOT / "data" / "name_details.csv")["3vQB7zlYtco"] == "Պյութագորասի թեորեմը"
