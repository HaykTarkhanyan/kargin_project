"""
Save a local copy of every candidate sketch the archive doesn't have, before YouTube loses it.

Fan uploads disappear: between 3 Nov and 24 Dec 2026, 258 of 1,936 candidate videos went,
a whole channel (Kargin Club, 223 videos) among them, and 92 of the 418 `new` clusters
lost their last copy. We only hold 90 s of audio for those (DECISIONS #24).

For each `new` / `new*` cluster in data/candidates/matches.csv, downloads one copy at 360p
into data/candidates/video/<video_id>.mp4 (gitignored): the canonical one, or the next
living copy if that fails. Clusters the owner already rejected in the triage are skipped.
Resume-safe: a cluster with any copy on disk is done. Stops on YouTube's bot check and
below 5 GB of free disk.

Usage (~2 h for ~330 clusters at the default pace, ~2.8 GB, both guesses):
  uv run python scripts/non_essential/backup_candidates.py --limit 3
  uv run python scripts/non_essential/backup_candidates.py
"""

from __future__ import annotations

import argparse
import csv
import logging
import random
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
CAND = ROOT / "data" / "candidates"
OUT = CAND / "video"
MIN_FREE_GB = 5
REJECTED = {"out_of_scope", "not_kargin"}

log = logging.getLogger("backup_candidates")


def clusters() -> list[list[str]]:
    """Living copies per new cluster, best copy first; official uploads first overall."""
    with open(CAND / "matches.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    dec_path = CAND / "decisions.csv"
    decisions = {}
    if dec_path.exists():
        with open(dec_path, encoding="utf-8") as fh:
            decisions = {r["cluster_id"]: r for r in csv.DictReader(fh)}
    by: dict[str, list[dict]] = {}
    for r in rows:
        by.setdefault(r["cluster_id"], []).append(r)
    out = []
    for members in by.values():
        if not any(m["verdict"] in ("new", "new*") or m.get("extra_sec") for m in members):
            continue
        d = [decisions[m["video_id"]] for m in members if m["video_id"] in decisions]
        if d and (d[-1]["scope"] in REJECTED or d[-1]["already_in_archive"] == "yes"):
            continue
        # a `have` member of a new* cluster is the copy we already hold
        # ...unless it runs longer than ours (extra_sec): then the rest exists only there
        alive = [m for m in members if m["status"] != "gone" and (m["verdict"] in ("new", "new*") or m.get("extra_sec"))]
        if alive:
            alive.sort(key=lambda m: (-float(m.get("extra_sec") or 0), m["role"] != "canonical", m["video_id"]))
            out.append((not any(m["source"] == "kargintv" for m in alive), [m["video_id"] for m in alive]))
    return [ids for _, ids in sorted(out)]


def fetch(video_id: str) -> tuple[bool, str]:
    import yt_dlp
    from yt_download import error_line, options

    # download_video.format_for caps the HEIGHT at 360, which gives a phone-shaped upload
    # 144x256. "res" is the shorter side, so 360 means 640x360 or 360x640.
    opts = options(log, format="b[ext=mp4][protocol=https]/bv*[vcodec^=avc1][protocol=https]+ba[ext=m4a]/b",
                   format_sort=["res:360"], merge_output_format="mp4", outtmpl=str(OUT / "%(id)s.%(ext)s"))
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=True)
        return True, f"{info.get('width', '?')}x{info.get('height', '?')} fmt {info.get('format_id')}"
    except yt_dlp.utils.DownloadError as e:
        return False, error_line(e)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--sleep", type=float, default=8.0, help="seconds between videos (+ up to 4 s jitter)")
    args = ap.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "backup_candidates.log", encoding="utf-8")])
    from screen_audio import on_disk, reason_of

    OUT.mkdir(parents=True, exist_ok=True)
    have = on_disk(OUT)
    todo_all = clusters()
    todo = [ids for ids in todo_all if not have & set(ids)][: args.limit]
    log.info(f"{len(todo_all)} new clusters with a living copy, {len(todo)} to save -> {OUT}")
    t0, ok, lost = time.time(), 0, []
    for i, ids in enumerate(todo, 1):
        if shutil.disk_usage(OUT).free < MIN_FREE_GB * 1024**3:
            log.error(f"under {MIN_FREE_GB} GB of free disk: stopping. Free space and re-run to resume.")
            return 1
        for vid in ids:
            good, msg = fetch(vid)
            if good:
                ok += 1
                break
            reason = reason_of(msg)
            log.error(f"{vid} FAILED ({reason}): {msg}")
            if reason == "bot_check":
                log.error("YouTube's bot check is up: stopping. Re-run later to resume.")
                return 1
        else:
            lost.append(ids[0])
        el = time.time() - t0
        log.info(f"[{i}/{len(todo)}] {ids[0]} {msg}  ({el:.0f}s elapsed, ~{el / i * (len(todo) - i) / 60:.0f} min left)")
        if i < len(todo):
            time.sleep(args.sleep + 4 * random.random())
    log.info(f"done: {ok} saved, {len(lost)} clusters with no downloadable copy {lost[:10]}, {time.time() - t0:.0f}s")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
