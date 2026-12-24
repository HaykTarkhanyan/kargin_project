"""
Are the archive's videos still playable on YouTube? (plan step B20, DECISIONS #24)

Asks the YouTube Data API about every video in kargin_eng.csv and reports the ones that are
gone, private, not embeddable, age-restricted, or blocked in Armenia or Germany: on the site
each of those is a dead player. Read-only: it writes its findings to
data/availability/<date>.csv and never touches data/youtube_metadata.csv.

Exit code 1 when anything is wrong, so a scheduled run can notice. Run it monthly; fan
uploads vanish by the channel, KarginTV's own have been stable (702 of 702 on 2026-12-24).

Usage (~15 s, 15 of the 10,000 daily quota units):
  uv run python scripts/non_essential/check_availability.py
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_candidate_status import row_for  # noqa: E402

OUT = ROOT / "data" / "availability"
log = logging.getLogger("check_availability")


def main() -> int:
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "check_availability.log", encoding="utf-8")])
    load_dotenv(ROOT / ".env")
    key = os.environ.get("YOUTUBE_DATA_API_KEY")
    if not key:
        raise RuntimeError("YOUTUBE_DATA_API_KEY missing from .env")
    k = pd.read_csv(ROOT / "kargin_eng.csv", dtype=str, keep_default_na=False)
    ids = k.video_id.tolist()
    items: dict[str, dict] = {}
    for i in range(0, len(ids), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30, params={
            "part": "status,contentDetails", "id": ",".join(ids[i:i + 50]), "key": key})
        if r.status_code != 200:
            raise RuntimeError(f"videos.list {r.status_code}: {r.text[:300]}")
        items.update({x["id"]: x for x in r.json().get("items", [])})
    df = pd.DataFrame([row_for(v, items.get(v)) for v in ids])
    df.insert(0, "id", k.id)
    df.insert(2, "title", k.titles)
    bad = df[df.status != "ok"]
    if bad.empty:
        log.info(f"all {len(df)} archive videos are public, embeddable and unblocked")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / f"{date.today():%Y-%m-%d}.csv"
    bad.to_csv(dest, index=False, encoding="utf-8")
    for r in bad.itertuples():
        log.error(f"{r.id} {r.video_id} {r.title}: {r.status}")
    log.error(f"{len(bad)} of {len(df)} archive videos won't play on the site -> {dest}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
