"""The triage queue: what gets shown, and that an answer survives a re-run of the matcher."""

import csv

import pytest

pytest.importorskip("flask")
from scripts.non_essential import triage_ui  # noqa: E402

COLS = ["video_id", "cluster_id", "verdict", "role", "status", "source"]


@pytest.fixture
def cand(tmp_path, monkeypatch):
    monkeypatch.setattr(triage_ui, "CAND", tmp_path)
    monkeypatch.setattr(triage_ui, "DECISIONS", tmp_path / "decisions.csv")
    monkeypatch.setattr(triage_ui, "_CACHE", {"mtime": None, "items": []})

    def write(rows):
        with open(tmp_path / "matches.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(COLS)
            w.writerows(rows)
        triage_ui._CACHE["mtime"] = None
    return write


def test_a_cluster_with_no_living_copy_is_not_shown(cand):
    cand([["a", "a", "new", "canonical", "gone", "fan"],
          ["b", "b", "new", "canonical", "gone", "fan"], ["c", "b", "new", "alternate", "ok", "fan"],
          ["d", "d", "have", "canonical", "gone", "fan"]])
    assert [x["cluster_id"] for x in triage_ui.queue()] == ["b"]     # one copy of b still plays


def test_a_decision_survives_a_renamed_cluster(cand, tmp_path):
    cand([["m", "m", "new", "canonical", "ok", "fan"]])
    c = triage_ui.app.test_client()
    ok = c.post("/api/decide/m", json={"canonical_video_id": "m", "scope": "kaset", "shape": "one_sketch"})
    assert ok.status_code == 200
    # an older copy joins, so the cluster now goes by its new smallest id
    cand([["b", "b", "new", "canonical", "ok", "fan"], ["m", "b", "new", "alternate", "ok", "fan"]])
    (item,) = triage_ui.queue()
    assert item["cluster_id"] == "b" and item["decided"] and item["decision"]["scope"] == "kaset"


def test_the_newest_of_two_merged_answers_wins():
    done = {"a": {"decided_at": "2026-12-24T10:00:00+00:00", "scope": "kaset"},
            "b": {"decided_at": "2026-12-24T11:00:00+00:00", "scope": "haghordum"}}
    assert triage_ui.decision_for([{"video_id": "a"}, {"video_id": "b"}], done)["scope"] == "haghordum"
    assert triage_ui.decision_for([{"video_id": "z"}], done) is None
