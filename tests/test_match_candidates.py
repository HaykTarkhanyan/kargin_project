"""The A4 verdict rules: one stretch of audio is one sketch, however many recordings hold it."""

from scripts.non_essential.match_candidates import UnionFind, distinct_stretches, overlaps


def h(ref, start, end, dens=5.0):
    return {"ref": ref, "q_start": start, "q_end": end, "density": dens}


def test_a_sketch_and_the_compilation_containing_it_are_one_stretch():
    groups = distinct_stretches([h("SKETCH", 2, 84), h("COMPILATION", 5, 80, dens=4.0)])
    assert len(groups) == 1
    assert groups[0][0]["ref"] == "SKETCH"          # densest first


def test_two_sketches_back_to_back_are_two_stretches():
    groups = distinct_stretches([h("FIRST", 0, 40), h("SECOND", 45, 88)])
    assert sorted(g[0]["ref"] for g in groups) == ["FIRST", "SECOND"]


def test_a_short_shared_sting_does_not_merge_two_stretches():
    # A 3 s overlap against a 40 s span is under half the shorter span: still separate.
    assert not overlaps(h("A", 0, 40), h("B", 37, 80))
    assert overlaps(h("A", 0, 40), h("B", 10, 80))


def test_union_find_clusters_copies_transitively():
    uf = UnionFind()
    uf.union("c", "b")
    uf.union("b", "a")
    uf.find("z")
    assert uf.find("c") == uf.find("a") == "a"
    assert uf.find("z") == "z"


def test_compilation_timeline_marks_long_gaps_unknown():
    from scripts.non_essential.map_compilations import MIN_GAP_SEC, timeline
    spans = [{"start_sec": 40.0, "end_sec": 200.0, "match_kind": "archive"},
             {"start_sec": 210.0, "end_sec": 400.0, "match_kind": "archive"}]
    rows = timeline(600.0, spans)
    kinds = [(r["match_kind"], r["start_sec"], r["end_sec"]) for r in rows]
    assert kinds[0] == ("unknown", 0.0, 40.0)            # 40 s gap at the start
    assert ("unknown", 400.0, 600.0) in kinds             # 200 s left at the end
    assert len([k for k in kinds if k[0] == "unknown"]) == 2   # the 10 s gap stays a gap
    assert MIN_GAP_SEC == 30.0


def test_canonical_order_follows_q8():
    from scripts.non_essential.match_candidates import canonical_order
    base = {"status": "ok", "source": "fan", "definition": "sd", "channel_created": "20150101",
            "channel_videos": 10, "upload_date": "20200101"}
    members = [
        {**base, "video_id": "blocked_hd_", "status": "fails_hard_requirements", "definition": "hd"},
        {**base, "video_id": "fan_sd_____"},
        {**base, "video_id": "fan_hd_new_", "definition": "hd", "channel_created": "20220101"},
        {**base, "video_id": "fan_hd_old_", "definition": "hd", "channel_created": "20120101"},
        {**base, "video_id": "kargintv_sd", "source": "kargintv"},
    ]
    order = [m["video_id"] for m in canonical_order(members)]
    assert order == ["kargintv_sd", "fan_hd_old_", "fan_hd_new_", "fan_sd_____", "blocked_hd_"]


def test_window_corr_survives_clock_drift_that_breaks_a_whole_span_correlation():
    """The measured case: a copy ~0.002% off clock (lag -6 -> -2 ms over 200 s in Fyc5VWnAMog)."""
    import numpy as np
    from scripts.non_essential.map_compilations import SR, window_corr
    rng = np.random.default_rng(509)
    # Smoothed noise: short-range structure, like real audio at 8 kHz.
    x = np.convolve(rng.standard_normal(SR * 300), np.ones(8) / 8, mode="same")
    t = np.arange(len(x)) * 1.00002                 # 0.002% fast: 48 samples behind after 300 s
    y = np.interp(t, np.arange(len(x)), x)[: len(x) - 200]
    pad = SR // 2
    # One correlation over the whole 290 s span, searched +-0.5 s: drift smears it.
    whole = window_corr(y[: SR * 290], x[: SR * 290 + 2 * pad])
    # A 10 s window near the end, searched locally: lines up despite the drift.
    late = window_corr(y[SR * 270: SR * 280], x[SR * 270 - pad: SR * 280 + pad])
    assert late > 0.9
    assert whole < 0.6
    assert window_corr(rng.standard_normal(SR * 10), x[: SR * 11]) < 0.1   # unrelated audio


def test_a_shared_intro_is_not_a_copy_link():
    from scripts.non_essential.match_candidates import is_copy_link
    intro = {"density": 3.1, "q_start": 0.2, "q_end": 24.9}     # the uploader's ~25 s opener
    copy = {"density": 7.4, "q_start": 2.0, "q_end": 73.0}      # the real copy pair
    assert not is_copy_link(intro, 90.0)
    assert is_copy_link(copy, 90.0)
    assert not is_copy_link({**copy, "density": 1.0}, 90.0)     # long but too sparse


def test_a_jingle_is_not_a_have():
    from scripts.non_essential.match_candidates import is_have_hit
    jingle = {"density": 2.08, "q_start": 1.46, "q_end": 17.97}   # U39YRsOOw2E's 16.5 s opener
    body = {"density": 5.0, "q_start": 3.0, "q_end": 70.0}
    assert not is_have_hit(jingle, 90.0)
    assert is_have_hit(body, 90.0)
    assert is_have_hit({"density": 4.0, "q_start": 2.0, "q_end": 40.0}, 60.0)   # a 60 s short, 38 s matched


def test_only_permanent_failures_hide_a_candidate():
    from scripts.non_essential.match_candidates import is_permanent_failure
    assert is_permanent_failure("ERROR: [youtube] x: This video is not available")
    assert is_permanent_failure("ERROR: [youtube] x: Private video")
    assert is_permanent_failure("ERROR: [youtube] x: Please sign in. Use --cookies-from-browser")
    assert not is_permanent_failure("ERROR: ffmpeg exited with code 1")
    assert not is_permanent_failure("ERROR: unable to download video data: HTTP Error 403: Forbidden")


def test_archive_duplicates_collapse_to_one_sketch():
    import pandas as pd
    from scripts.non_essential.match_candidates import duplicate_canon
    k = pd.DataFrame({"id": ["010", "020", "030"],
                      "duplicate_of": ["https://youtu.be/BBBBBBBBBBB", "https://www.youtube.com/watch?v=AAAAAAAAAAA", ""]},
                     index=["AAAAAAAAAAA", "BBBBBBBBBBB", "CCCCCCCCCCC"])
    c = duplicate_canon(k)
    assert c["AAAAAAAAAAA"] == c["BBBBBBBBBBB"] == "AAAAAAAAAAA"   # lower id wins
    assert c["CCCCCCCCCCC"] == "CCCCCCCCCCC"


def test_gate_sample_only_grows():
    import pandas as pd
    from scripts.non_essential.gate_unclear import sample
    c = pd.DataFrame({"video_id": [f"v{i:010d}" for i in range(30)], "series": "unclear",
                      "channel_id": "UC1", "channel_title": "Big"})
    first = sample(c, [])
    assert len(first) == 16                                   # 30 unmarked titles -> 16 samples
    again = sample(c, first)
    assert again == first                                     # same sample, nothing re-picked
    more = sample(pd.concat([c, pd.DataFrame({"video_id": [f"w{i:010d}" for i in range(80)], "series": "unclear",
                                              "channel_id": "UC1", "channel_title": "Big"})]), first)
    assert more[:16] == first and len(more) == 24             # channel grew past 100 -> topped up to 24


def test_a_montage_of_one_sketch_matches_but_a_repeated_jingle_does_not():
    from scripts.non_essential.match_candidates import qualifies, sketch_evidence
    # Five 12 s pieces of the same sketch, each from a different part of it (a montage short).
    montage = [{"ref": "S", "aligned": 40, "q_start": 12.0 * i, "q_end": 12.0 * i + 12, "offset_sec": 30.0 * i}
               for i in range(5)]
    ev = sketch_evidence(montage, 60.0, {})["S"]
    assert ev["score"] >= 2.0 and qualifies(ev, 60.0)            # 200 hashes / 60 s, 60 s of the sketch
    # The same 16 s opener matched twice: lots of hashes, but only 16 s of the sketch.
    jingle = [{"ref": "J", "aligned": 100, "q_start": 1.0, "q_end": 17.0, "offset_sec": 0.0},
              {"ref": "J", "aligned": 90, "q_start": 59.0, "q_end": 75.0, "offset_sec": -58.0}]
    ev = sketch_evidence(jingle, 90.0, {})["J"]
    assert ev["score"] >= 2.0 and not qualifies(ev, 90.0)       # covers 16 s < 27 s
    # Duplicates in the archive pool their evidence under one id.
    split = [{"ref": "A", "aligned": 100, "q_start": 0.0, "q_end": 30.0, "offset_sec": 0.0},
             {"ref": "B", "aligned": 100, "q_start": 30.0, "q_end": 60.0, "offset_sec": 0.0}]
    assert set(sketch_evidence(split, 90.0, {"B": "A"})) == {"A"}


def test_two_uploads_of_one_sketch_are_not_counted_twice():
    """Sketches 107 and 430 are one recording 19.41 s apart: a clip matches both."""
    from scripts.non_essential.match_candidates import sketch_evidence
    hits = [{"ref": "s107", "aligned": 100, "q_start": 0.0, "q_end": 20.0, "offset_sec": 19.41},
            {"ref": "s430", "aligned": 120, "q_start": 0.0, "q_end": 20.0, "offset_sec": 0.0}]
    ev = sketch_evidence(hits, 90.0, {"s107": "s107", "s430": "s107"})
    assert list(ev) == ["s107"]                              # one sketch
    assert ev["s107"]["score"] == 120 / 90                   # the better upload, not 220 / 90
    assert ev["s107"]["sketch_cover"] == 20.0                # not 39.41 s of two mixed timelines
    assert ev["s107"]["ref"] == ev["s107"]["best"]["ref"] == "s430"   # the offset is on this upload's clock


def test_the_bot_check_is_recognised_with_either_apostrophe():
    import scripts.download_audio as da
    import scripts.download_video as dv
    import scripts.fetch_transcripts as ft
    from scripts.non_essential.screen_audio import reason_of
    for msg in ("ERROR: [youtube] x: Sign in to confirm you're not a bot. Use --cookies",
                "ERROR: [youtube] x: Sign in to confirm you\u2019re not a bot. Use --cookies"):
        assert reason_of(msg) == "bot_check"
        for mod in (da, dv, ft):
            assert any(k in msg for k in mod.BOT_DETECTION_MARKERS), mod.__name__


def test_a_whole_copy_is_shown_before_an_excerpt():
    from scripts.non_essential.match_candidates import canonical_order
    base = {"status": "ok", "source": "fan", "channel_created": "20100101", "channel_videos": 5, "upload_date": "20120101"}
    short = {**base, "video_id": "a", "definition": "hd", "duration_sec": "60"}
    whole = {**base, "video_id": "b", "definition": "sd", "duration_sec": "185"}
    trimmed = {**base, "video_id": "c", "definition": "hd", "duration_sec": "170"}      # no opening titles: still whole
    assert [m["video_id"] for m in canonical_order([short, whole, trimmed])] == ["c", "b", "a"]
    assert canonical_order([short, {**whole, "status": "gone"}])[0]["video_id"] == "a"   # it has to play
    tall = {**whole, "video_id": "0", "definition": "hd", "shape": "tall"}
    assert canonical_order([tall, whole])[0]["video_id"] == "b"                          # half the picture is gone


def test_a_recut_copy_is_the_same_recording_and_shared_music_is_not():
    from scripts.non_essential.match_candidates import is_copy_link, same_recording
    def hit(aligned, offset, a, b, dur):
        return {"aligned": aligned, "density": aligned / dur, "offset_sec": offset, "q_start": a, "q_end": b}
    # sketch "Trik" (138 s) against a fan cut of it (118 s): three stretches, 2-7 s apart
    recut = [hit(520, -10.9, 72, 108, 138), hit(378, -4.2, 6, 41, 138), hit(213, -6.4, 44, 64, 138)]
    assert not any(is_copy_link(h, 138) for h in recut) and same_recording(recut, 138)
    music = [hit(110, 40.0, 5, 30, 200)]                                     # one jingle
    spread = [hit(80, 0.0, 0, 40, 200), hit(75, 90.0, 60, 110, 200), hit(70, -60.0, 120, 180, 200)]
    assert not same_recording(music, 200) and not same_recording(spread, 200)
