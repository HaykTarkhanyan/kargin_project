"""Fold data/name_details.csv into the site payload.

Fans gave several sketches the same name ("Բժշկի մոտ" eight times). The name stays as they gave it;
`nameDetail` is a short addition of ours that says which one it is, shown under the name and in the page's
title (web/lib/meta.ts). Written by Claude from the typed dialogue or the described scene (DECISIONS #36).
"""
import csv


def load_name_details(csv_path):
    """{video_id: detail}"""
    if not csv_path.exists():
        raise FileNotFoundError(csv_path)
    out = {}
    with open(csv_path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["video_id"] in out:
                raise ValueError(f"{csv_path.name}: {r['video_id']} is listed twice")
            if not r["detail"].strip():
                raise ValueError(f"{csv_path.name}: {r['video_id']} has no detail")
            out[r["video_id"]] = r["detail"].strip()
    return out
