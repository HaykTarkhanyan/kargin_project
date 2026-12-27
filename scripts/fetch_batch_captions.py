"""Wait for YouTube's captions on the uploaded batch videos and download them.

Reads the video ids from data/transcription_batch/work/uploads.csv (columns video_id and, once it
is known, batch: a batch whose captions are saved is skipped). That folder is not in git: the videos
are unlisted and this repo is public. Every video is matched to its batch
by the number in its title and by its exact length, never by the order of the list. The captions
land in data/transcription_batch/batchNN/captions.hy.json3; split_batch_transcript.py takes it from
there.

Captions in another language than Armenian are an error: YouTube guessed, so the text is nonsense.

Usage (one round takes ~20 s; YouTube needs hours for a 1.8 h video):
    uv run python scripts/fetch_batch_captions.py              # one look
    uv run python scripts/fetch_batch_captions.py --wait any   # until something new arrives
    uv run python scripts/fetch_batch_captions.py --wait all   # until every batch has its captions
"""
from __future__ import annotations

import argparse
import csv
import logging
import re
import sys
import time
from pathlib import Path

import yt_dlp

from yt_download import error_line, options

ROOT = Path(__file__).resolve().parents[1]
BATCHES = ROOT / "data" / "transcription_batch"
CAPTIONS = "captions.hy.json3"
NOT_YET = ("processing this video", "check back later")
OFFLINE = ("failed to resolve", "getaddrinfo", "timed out", "connection reset", "connection aborted", "network is unreachable")
log = logging.getLogger("fetch_batch_captions")


def lengths() -> dict[int, float]:
    """Batch number -> length in seconds, from the manifests."""
    out = {}
    for m in sorted(BATCHES.glob("batch[0-9][0-9]/manifest.csv")):
        with open(m, encoding="utf-8") as f:
            out[int(m.parent.name[5:])] = float(list(csv.DictReader(f))[-1]["end_sec"])
    return out


def batch_of(title: str, duration: float, known: dict[int, float]) -> int:
    """The batch a video holds. Raises when title and length disagree: a wrong match would put
    every line under the wrong sketch."""
    same = [n for n, sec in known.items() if abs(sec - duration) <= 2]
    m = re.search(r"batch[ _]*(\d+)", title, re.IGNORECASE)
    if m and int(m[1]) in same:
        return int(m[1])
    if not m and len(same) == 1:
        return same[0]
    raise ValueError(f"can't match {title!r} ({duration:.0f} s) to a batch; same length: {same}")


def spoken_language(info: dict) -> str | None:
    """Language of YouTube's own captions, or None while there are none. The plain codes are
    translations of it, so only the "-orig" one counts."""
    tracks = info.get("automatic_captions") or {}
    orig = [k.removesuffix("-orig") for k in tracks if k.endswith("-orig")]
    if tracks and not orig:
        raise RuntimeError(f"captions without a spoken language: {sorted(tracks)[:10]}")
    return orig[0] if orig else None


def look(video_id: str, known: dict[int, float]) -> str:
    """One video: "saved", "have", "waiting" or "wrong". Unexpected errors are raised."""
    url = f"https://www.youtube.com/watch?v={video_id}"
    quiet = logging.getLogger("yt-dlp")
    try:
        with yt_dlp.YoutubeDL(options(quiet, skip_download=True)) as ydl:
            info = ydl.extract_info(url, download=False, process=False)
    except yt_dlp.utils.DownloadError as e:
        if any(s in str(e).lower() for s in NOT_YET):
            log.info(f"{video_id}: YouTube is still processing the video")
            return "waiting"
        if any(s in str(e).lower() for s in OFFLINE):       # a laptop loses its wifi; the next round tries again
            log.warning(f"{video_id}: no connection ({error_line(e)[:120]})")
            return "waiting"
        raise RuntimeError(f"{video_id}: {error_line(e)}") from e
    if not info.get("duration"):
        log.info(f"{video_id}: no length yet")
        return "waiting"
    n = batch_of(info["title"], info["duration"], known)
    dest, lang = BATCHES / f"batch{n:02d}" / CAPTIONS, spoken_language(info)
    if dest.exists():
        return "have"
    if lang is None:
        log.info(f"batch{n:02d} ({video_id}): video ready, no captions yet")
        return "waiting"
    if lang != "hy":
        log.error(f"batch{n:02d} ({video_id}): captions are in {lang!r}, not Armenian. Set the video "
                  "language to Armenian in YouTube Studio, or upload it again with it set.")
        return "wrong"
    track = next(f for f in info["automatic_captions"]["hy-orig"] if f["ext"] == "json3")
    with yt_dlp.YoutubeDL(options(quiet)) as ydl:
        data = ydl.urlopen(track["url"]).read()
    if b'"events"' not in data:
        raise RuntimeError(f"batch{n:02d}: the caption file has no events ({len(data)} bytes)")
    part = dest.with_suffix(".part")
    part.write_bytes(data)
    part.replace(dest)
    log.info(f"batch{n:02d} ({video_id}): saved {len(data) / 1024:.0f} KB of captions")
    return "saved"


def main(wait: str, every_min: float, max_hours: float) -> int:
    with open(BATCHES / "work" / "uploads.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ids, known, t0 = [r["video_id"] for r in rows], lengths(), time.time()
    state = {r["video_id"]: "have" for r in rows
             if r.get("batch") and (BATCHES / f"batch{int(r['batch']):02d}" / CAPTIONS).exists()}
    while True:
        state = {v: "have" if state.get(v) in ("saved", "have") else look(v, known) for v in ids}
        count = {s: list(state.values()).count(s) for s in ("saved", "have", "waiting", "wrong")}
        log.info(f"{count['saved'] + count['have']}/{len(ids)} have captions, {count['waiting']} waiting, "
                 f"{count['wrong']} in a wrong language ({(time.time() - t0) / 3600:.1f} h so far)")
        if count["wrong"]:
            return 1
        if wait == "no" or not count["waiting"] or (wait == "any" and count["saved"]):
            return 0
        if time.time() - t0 > max_hours * 3600:
            log.error(f"gave up after {max_hours} h; run it again to go on")
            return 2
        time.sleep(every_min * 60)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--wait", choices=("no", "any", "all"), default="no")
    p.add_argument("--every-min", type=float, default=10)
    p.add_argument("--max-hours", type=float, default=14)
    a = p.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "fetch_batch_captions.log", encoding="utf-8")])
    logging.getLogger("yt-dlp").setLevel(logging.CRITICAL)   # its errors are raised and logged here
    sys.exit(main(a.wait, a.every_min, a.max_hours))
