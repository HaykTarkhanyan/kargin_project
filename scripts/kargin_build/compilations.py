"""Which archive videos are several sketches in one, and when each of them starts.

Reads data/compilations/timeline_archive.csv (scripts/non_essential/map_compilations.py: the
audio engine's confirmed spans). Six of KarginTV's "sketches" are whole episodes: 227, 228,
230, Annasun Erkir, Brnabarum hetenq berum and Gomikavan.
"""
import csv

MIN_COVER = 0.5      # of the sketch must play in it; below that they only share some music
MIN_SKETCHES = 2


def load_spans(path):
    """{compilation id: [(start, end, video id)]}, the engine's archive matches only."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["match_kind"] == "archive":
                out.setdefault(r["compilation_id"], []).append(
                    (float(r["start_sec"]), float(r["end_sec"]), r["match_video_id"]))
    return out


def _covered(spans):
    total, end = 0.0, float("-inf")
    for a, b in sorted(spans):
        total += max(0.0, b - max(a, end))
        end = max(end, b)
    return total


def add_contents(sketches, spans):
    """Give each compilation `contains`: [{id, start}], in playing order.

    A sketch with two uploads matches as both; it is listed once, as the upload the site shows."""
    by_id = {s["id"]: s for s in sketches}
    for vid, found in spans.items():
        unknown = {vid, *(v for _, _, v in found)} - set(by_id)
        if unknown:
            raise ValueError(f"compilation timeline names ids that are not sketches: {sorted(unknown)[:10]}")
        per = {}
        for a, b, v in found:
            per.setdefault(by_id[v].get("dupOf", v), []).append((a, b))
        inside = [{"id": v, "start": int(min(a for a, _ in sp))} for v, sp in per.items()
                  if _covered(sp) >= MIN_COVER * (by_id[v]["durationSec"] or float("inf"))]
        if len(inside) >= MIN_SKETCHES:
            by_id[vid]["contains"] = sorted(inside, key=lambda x: x["start"])
