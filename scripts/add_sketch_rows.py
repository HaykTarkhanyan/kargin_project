"""Append new sketches to kargin_eng.csv (plan step B1, docs/superpowers/plans/2026-11-03-extend-archive.md).

Takes video ids from data/candidates/candidates.csv, gives each the next free `id` (which
becomes the NNN_ prefix of all its files), and leaves the hand-curated fields empty. The
actors are filled in only when the title names them: "(Hayko Mko)" (DECISIONS #19, Q11).

Adds the `series` column on first use: haghordum for every existing row.

From a triage, use --list data/candidates/to_add.csv instead of ids: one row per sketch with
video_id, series, tape, name, also_known_as and actors. Titles become "Կարգին Կասետ 3 - NAME",
and the names go into data/fan_names.csv.

Dry run by default. --write backs the file up first, and refuses if any existing cell
would change, an id is taken, or a video is already in the archive. Afterwards run
scripts/ingest_new.py, which does the rest in order. Once files exist for a row, never
delete the row.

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
             "series": n.get("series") or series,
             "main_actors": n["actors"] if "actors" in n else "Հայկո, Մկո" if HAYKO_MKO.search(n["title"]) else ""}
            for i, n in enumerate(new)]
    out = pd.concat([out, pd.DataFrame(rows, columns=out.columns)], ignore_index=True)
    if not out.loc[: len(k) - 1, list(k.columns)].equals(k):
        raise RuntimeError("an existing cell would change")
    return out


PROGRAMME = {"haghordum": "Կարգին Հաղորդում", "kaset": "Կարգին Կասետ", "multer": "Կարգին Մուլտեր"}


def from_list(rows: list[dict]) -> list[dict]:
    """to_add.csv rows as new archive rows: programme, tape number, name."""
    out = []
    for r in rows:
        head = f"{PROGRAMME[r['series']]} {r['tape']}".strip()
        out.append({"video_id": r["video_id"], "series": r["series"], "actors": r["actors"],
                    "title": f"{head} - {r['name']}" if r["name"] else head})
    return out


def add_names(path: Path, new_rows: pd.DataFrame, listed: list[dict]) -> None:
    names = pd.read_csv(path, dtype=str, keep_default_na=False)
    ids = dict(zip(new_rows["video_id"], new_rows["id"]))
    more = pd.DataFrame([{"id": ids[r["video_id"]], "video_id": r["video_id"], "fan_name": r["name"], "also_known_as": r["also_known_as"]}
                         for r in listed if r["name"] or r["also_known_as"]], columns=names.columns)
    pd.concat([names, more]).to_csv(path, index=False, encoding="utf-8", lineterminator="\r\n")
    logging.info(f"{len(more)} names -> {path}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video_ids", nargs="*")
    p.add_argument("--series", choices=SERIES)
    p.add_argument("--list", type=Path, help="a CSV of sketches instead of ids")
    p.add_argument("--fan-names", default=Path("data/fan_names.csv"), type=Path)
    p.add_argument("--source", default=Path("kargin_eng.csv"), type=Path)
    p.add_argument("--candidates", default=Path("data/candidates/candidates.csv"), type=Path)
    p.add_argument("--backups", default=Path("data/backups"), type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()

    if bool(a.list) == bool(a.video_ids) or (a.video_ids and not a.series):
        p.error("give either --list, or --series and video ids")
    titles = pd.read_csv(a.candidates, dtype=str, keep_default_na=False).set_index("video_id")["title"]
    listed = pd.read_csv(a.list, dtype=str, keep_default_na=False).to_dict("records") if a.list else []
    ids = [r["video_id"] for r in listed] or a.video_ids
    unknown = [v for v in ids if v not in titles.index]
    if unknown:
        raise ValueError(f"not in {a.candidates}: {unknown}")
    k = pd.read_csv(a.source, dtype=str, keep_default_na=False)
    out = with_new_rows(k, from_list(listed) or [{"video_id": v, "title": titles[v]} for v in ids], a.series or "haghordum")
    for r in out.iloc[len(k):].itertuples():
        logging.info(f"  + {r.id} {r.video_id} {r.titles} [{r.series}] actors: {r.main_actors or '-'}")
    if not a.write:
        logging.info("dry run: nothing written. Re-run with --write.")
        return 0
    logging.info(f"backed up {a.source} -> {backup(a.source, a.backups)}")
    tmp = a.source.with_name(a.source.name + ".tmp")
    out.to_csv(tmp, index=False, encoding="utf-8", lineterminator="\r\n")   # CRLF, as the file is
    tmp.replace(a.source)
    if listed:
        add_names(a.fan_names, out.iloc[len(k):], listed)
    logging.info(f"wrote {a.source}: {len(k)} -> {len(out)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
