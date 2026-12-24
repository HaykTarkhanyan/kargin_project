"""Which videos get saved before they disappear."""

import csv

from scripts.non_essential import backup_candidates as bc


def test_new_ones_and_longer_copies_are_saved(tmp_path, monkeypatch):
    rows = [("a", "new", "canonical", "ok", ""), ("b", "new", "canonical", "gone", ""), ("c", "have", "canonical", "ok", ""),
            ("d", "have", "canonical", "ok", ""), ("e", "have", "alternate", "ok", "64")]
    cluster = {"e": "d"}                                   # e is a longer copy in d's cluster
    with open(tmp_path / "matches.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["video_id", "cluster_id", "verdict", "role", "status", "extra_sec", "source"])
        w.writerows([v, cluster.get(v, v), verdict, role, status, extra, "fan"] for v, verdict, role, status, extra in rows)
    monkeypatch.setattr(bc, "CAND", tmp_path)
    assert sorted(bc.clusters()) == [["a"], ["e"]]         # not b (gone), c (nothing new) or d (we hold it)
