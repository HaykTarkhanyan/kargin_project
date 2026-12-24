"""
Is each living candidate a wide video or a phone-shaped one? (for choosing the copy to keep)

youtube.com/shorts/<id> answers 200 for a tall video and redirects (303) for a wide one;
right for 12 of 12 files checked on 2026-12-24. oEmbed and the Data API don't tell: they call
every video wide. Free, no quota. Writes data/candidates/shape.csv, which match_candidates.py
uses to prefer a wide copy; asks only about videos it doesn't know yet.

Usage (~1 min for 540): uv run python scripts/non_essential/fetch_shape.py
"""

from __future__ import annotations

import csv
import logging
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CAND = Path(__file__).resolve().parents[2] / "data" / "candidates"
log = logging.getLogger("fetch_shape")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def shape_of(status: int) -> str:
    if status == 200:
        return "tall"
    if status in (301, 302, 303, 307, 308):
        return "wide"
    raise ValueError(f"unexpected answer {status}")


def ask(video_id: str) -> str:
    req = urllib.request.Request(f"https://www.youtube.com/shorts/{video_id}", method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    try:
        return shape_of(urllib.request.build_opener(_NoRedirect).open(req, timeout=20).status)
    except urllib.error.HTTPError as e:
        return shape_of(e.code)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    out = CAND / "shape.csv"
    known = {r["video_id"]: r["shape"] for r in csv.DictReader(open(out, encoding="utf-8"))} if out.exists() else {}
    clusters: dict[str, list[dict]] = {}
    for r in csv.DictReader(open(CAND / "matches.csv", encoding="utf-8")):
        clusters.setdefault(r["cluster_id"], []).append(r)
    ids = [m["video_id"] for ms in clusters.values() if any(m["verdict"] in ("new", "new*") or m["extra_sec"] for m in ms)
           for m in ms if m["status"] == "ok" and m["video_id"] not in known]
    t0 = time.time()
    with ThreadPoolExecutor(6) as pool:
        for n, (v, shape) in enumerate(zip(ids, pool.map(ask, ids)), 1):
            known[v] = shape
            if n % 100 == 0:
                log.info(f"[{n}/{len(ids)}] {time.time() - t0:.0f}s")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["video_id", "shape"])
        w.writerows(sorted(known.items()))
    log.info(f"{len(ids)} asked in {time.time() - t0:.0f}s; {sum(s == 'tall' for s in known.values())} of {len(known)} are tall")
    return 0


if __name__ == "__main__":
    sys.exit(main())
