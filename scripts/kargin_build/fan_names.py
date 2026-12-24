"""Fold data/fan_names.csv into the site payload.

598 of the 702 official titles are only a number ("Kargin Haghordum sketch 107"). Fans who
re-uploaded a sketch gave it a real name, and the audio match says which sketch each upload
is (DECISIONS #25). `fan_name` is the one to show, `also_known_as` holds the other
spellings, which only search uses.
"""
import csv


def load_fan_names(csv_path):
    """{video_id: {"fanName": str, "alsoKnownAs": str}}, empty values left out."""
    if not csv_path.exists():
        raise FileNotFoundError(csv_path)
    out = {}
    with open(csv_path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            entry = {}
            if r["fan_name"].strip():
                entry["fanName"] = r["fan_name"].strip()
            if r["also_known_as"].strip():
                entry["alsoKnownAs"] = r["also_known_as"].strip()
            if r["video_id"] in out:
                raise ValueError(f"{csv_path.name}: {r['video_id']} is listed twice")
            out[r["video_id"]] = entry
    return out
