"""Append new sketches to kargin_eng.csv (plan step B1, docs/superpowers/plans/2026-11-03-extend-archive.md).

Takes video ids from data/candidates/candidates.csv, gives each the next free `id` (which
becomes the NNN_ prefix of all its files), and leaves the hand-curated fields empty. The
actors are filled in only when the title names them: "(Hayko Mko)" (DECISIONS #19, Q11).

Adds the `series` column on first use: haghordum for every existing row.

Dry run by default. --write backs the file up first, and refuses if any existing cell
would change, an id is taken, or a video is already in the archive. Afterwards, in order:
fetch_youtube_metadata_api.py, download_audio.py, audit_audio.py, download_video.py,
fetch_transcripts.py, convert_transcripts.py, build_contact_sheets.py, then the annotation,
embedding and song steps B7-B10. Once files exist for a row, never delete the row.

Usage:
    uv run python scripts/add_sketch_rows.py --series multer 3ODAcgd8nUU FrC2pJTfAWg
    uv run python scripts/add_sketch_rows.py --series multer 3ODAcgd8nUU FrC2pJTfAWg --write
"""
from __future__ import annotations

import argparse
import logging
import re
import sys
from pathlib import Path

import pandas as pd

from kargin_review.store import backup

SERIES = ("haghordum", "multer", "kaset")
HAYKO_MKO = re.compile(r"\(\s*hayko\W*mko\s*\)", re.I)
MAX_ID = 999          # ids are three digits everywhere (plan, section 2)

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler(LOG_DIR / "add_sketch_rows.log", encoding="utf-8"), logging.StreamHandler()],
)


def with_new_rows(k: pd.DataFrame, new: list[dict], series: str) -> pd.DataFrame:
    """k plus one row per {video_id, title}; every existing cell unchanged."""
    taken = [n["video_id"] for n in new if n["video_id"] in set(k["video_id"])]
    if taken:
        raise ValueError(f"already in the archive: {taken}")
    if len({n["video_id"] for n in new}) != len(new):
        raise ValueError("the same video is listed twice")
    out = k.copy()
    if "series" not in out.columns:
        out["series"] = "haghordum"
    start = out["id"].astype(int).max() + 1
    if start + len(new) - 1 > MAX_ID:
        raise ValueError(f"ids would pass {MAX_ID}")
    rows = [{**dict.fromkeys(out.columns, ""), "id": f"{start + i:03d}", "titles": n["title"], "video_id": n["video_id"],
             "links": f"https://www.youtube.com/watch?v={n['video_id']}", "status_final": "false", "done": "0.0",
             "series": series, "main_actors": "Հայկո, Մկո" if HAYKO_MKO.search(n["title"]) else ""}
            for i, n in enumerate(new)]
    out = pd.concat([out, pd.DataFrame(rows, columns=out.columns)], ignore_index=True)
    if not out.loc[: len(k) - 1, list(k.columns)].equals(k):
        raise RuntimeError("an existing cell would change")
    return out


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video_ids", nargs="+")
    p.add_argument("--series", choices=SERIES, required=True)
    p.add_argument("--source", default=Path("kargin_eng.csv"), type=Path)
    p.add_argument("--candidates", default=Path("data/candidates/candidates.csv"), type=Path)
    p.add_argument("--backups", default=Path("data/backups"), type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()

    titles = pd.read_csv(a.candidates, dtype=str, keep_default_na=False).set_index("video_id")["title"]
    unknown = [v for v in a.video_ids if v not in titles.index]
    if unknown:
        raise ValueError(f"not in {a.candidates}: {unknown}")
    k = pd.read_csv(a.source, dtype=str, keep_default_na=False)
    out = with_new_rows(k, [{"video_id": v, "title": titles[v]} for v in a.video_ids], a.series)
    for r in out.iloc[len(k):].itertuples():
        logging.info(f"  + {r.id} {r.video_id} {r.titles} [{r.series}] actors: {r.main_actors or '-'}")
    if not a.write:
        logging.info("dry run: nothing written. Re-run with --write.")
        return 0
    logging.info(f"backed up {a.source} -> {backup(a.source, a.backups)}")
    tmp = a.source.with_name(a.source.name + ".tmp")
    out.to_csv(tmp, index=False, encoding="utf-8", lineterminator="\r\n")   # CRLF, as the file is
    tmp.replace(a.source)
    logging.info(f"wrote {a.source}: {len(k)} -> {len(out)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
