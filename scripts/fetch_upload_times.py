"""When every video was published, to the second: data/upload_times.csv (video_id, published_at in UTC).

youtube_metadata.csv keeps only the day. Google wants the moment, with its time zone, in the video data
of a sketch page (web/lib/video.ts). Asks only for videos that are missing, so run it after new sketches
come in; until then their page names the day alone.

Reads YOUTUBE_DATA_API_KEY from .env. Free: one unit of 10,000 a day per 50 videos.

Usage (~10 s for all 902):
    uv run --no-sync python scripts/fetch_upload_times.py
"""
from __future__ import annotations

import csv
import logging
import os
import re
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "upload_times.csv"
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler(LOG_DIR / "fetch_upload_times.log", encoding="utf-8")])
log = logging.getLogger(__name__)


def main() -> None:
    t0 = time.time()
    load_dotenv(ROOT / ".env")
    key = os.getenv("YOUTUBE_DATA_API_KEY")
    if not key:
        raise SystemExit("YOUTUBE_DATA_API_KEY not set. Add it to .env at the project root.")
    with open(ROOT / "data" / "youtube_metadata.csv", encoding="utf-8", newline="") as fh:
        days = {r["video_id"]: r["upload_date"] for r in csv.DictReader(fh)}
    known: dict[str, str] = {}
    if OUT.exists():
        with open(OUT, encoding="utf-8", newline="") as fh:
            known = {r["video_id"]: r["published_at"] for r in csv.DictReader(fh)}
    missing = [v for v in days if v not in known]
    for i in range(0, len(missing), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30,
                         params={"part": "snippet", "id": ",".join(missing[i:i + 50]), "fields": "items(id,snippet/publishedAt)", "key": key})
        if not r.ok:  # never raise_for_status: its message carries the key
            raise SystemExit(f"YouTube answered {r.status_code}")
        known.update({x["id"]: x["snippet"]["publishedAt"] for x in r.json()["items"]})
        log.info(f"{min(i + 50, len(missing))}/{len(missing)} asked, {time.time() - t0:.0f} s")
    odd = [v for v, at in known.items() if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", at) or at[:10].replace("-", "") != days.get(v)]
    if odd:
        log.warning(f"{len(odd)} times do not fit the day we have, left out: {[(v, known[v], days.get(v)) for v in odd[:5]]}")
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["video_id", "published_at"])
        w.writerows((v, known[v]) for v in days if v in known and v not in odd)
    log.info(f"{len(known) - len(odd)} of {len(days)} videos have a time; {len(days) - len(known)} are gone from YouTube; {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
