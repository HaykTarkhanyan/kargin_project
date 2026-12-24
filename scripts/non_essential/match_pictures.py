"""
Which video does a candidate's PICTURE come from? For copies whose sound was changed (dubbed,
re-pitched, new music), which the audio engine can't recognise.

Slides eight small gray frames of each candidate over 40 frames of every archive sketch (from
data/contact_sheets/) and the key frames of the other saved candidates. A phone-shaped crop is
a piece of the wide frame, so sliding finds it. Real copies: 6-8 of 8 frames over 0.8, mean
0.94-0.98; unrelated videos: 0-2 frames, 0.55-0.80. In between, look at the pairs.

Writes data/candidates/matches_pictures.jsonl (resume-safe). It decides nothing: confirm a match with
--pairs and add it to data/candidates/links.csv, which match_candidates.py reads.

Usage (frames once ~8 min, then ~8 s per candidate):
  uv run --group pictures python scripts/non_essential/match_pictures.py             # the whole queue
  uv run --group pictures python scripts/non_essential/match_pictures.py --pairs out.jpg ID=REF ID=REF
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CAND, SHEETS = ROOT / "data" / "candidates", ROOT / "data" / "contact_sheets"
FRAMES, OUT = CAND / "frames", CAND / "matches_pictures.jsonl"
COARSE, FINE, ZOOMS = 12, 40, (40, 46, 53)      # picture heights in pixels
GOOD = 0.8
log = logging.getLogger("match_pictures")


def fit(x: np.ndarray, h: int) -> np.ndarray:
    return cv2.resize(x, (max(4, round(x.shape[1] * h / x.shape[0])), h), interpolation=cv2.INTER_AREA)


def trim(frames: np.ndarray, row_share: float) -> np.ndarray:
    """Cut black bars: what is never bright in any frame is not picture."""
    lit = np.percentile(frames, 90, axis=0) > 26
    rows, cols = np.where(lit.mean(1) > row_share)[0], np.where(lit.mean(0) > 0.3)[0]
    if len(rows) <= 20 or len(cols) <= 20:
        return frames
    return frames[:, rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]


def score(frame: np.ndarray, source: np.ndarray) -> float:
    """Best match of one frame anywhere in the source's frames, at three zooms."""
    t = fit(frame, FINE)
    best = -1.0
    for h in ZOOMS:
        for y in source:
            z = fit(y, h)
            if z.shape[1] >= t.shape[1]:
                best = max(best, float(cv2.matchTemplate(z, t[2:-2, 1:-1], cv2.TM_CCOEFF_NORMED).max()))
    return best


def build_frames() -> None:
    FRAMES.mkdir(exist_ok=True)
    for p in sorted(SHEETS.glob("*.jpg")):
        dest = FRAMES / f"A{p.stem[-11:]}.npy"
        if dest.exists():
            continue
        im = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_REDUCED_GRAYSCALE_2)
        h, w = im.shape[0] // 5, im.shape[1] // 8                   # build_contact_sheets.py: 8 x 5
        tiles = np.stack([im[r * h:(r + 1) * h, c * w:(c + 1) * w] for r in range(5) for c in range(8)])
        np.save(dest, trim(tiles, 0.45))                            # the time label alone lights a third of a row
    for p in sorted((CAND / "video").glob("*.mp4")):
        dest = FRAMES / f"C{p.stem}.npy"
        if dest.exists():
            continue
        size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                               "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout
        w, h = map(int, size.strip().rstrip(",").split(",")[:2])
        W, H = (160, max(2, round(80 * h / w) * 2)) if w >= h else (max(2, round(80 * w / h) * 2), 160)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-threads", "1", "-skip_frame", "nokey", "-i", str(p), "-an",
                              "-vsync", "0", "-vf", f"scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"],
                             capture_output=True, check=True).stdout
        f = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
        np.save(dest, trim(f[:: max(1, len(f) // 80)], 0.3))


def pick(frames: np.ndarray, n: int) -> list[np.ndarray]:
    """n evenly spaced frames with something on them, very wide ones cut to their middle."""
    some = [x for x in frames[np.linspace(0, len(frames) - 1, min(len(frames), n + 2)).astype(int)] if x.std() > 12][:n]
    return [x[:, x.shape[1] // 2 - x.shape[0] * 3 // 4: x.shape[1] // 2 + x.shape[0] * 3 // 4]
            if x.shape[1] > 1.6 * x.shape[0] else x for x in some]


def look_up(ids: list[str]) -> None:
    src = {p.stem: np.load(p) for p in sorted(FRAMES.glob("*.npy"))}
    src = {k: f for k, f in src.items() if k[0] == "A" or f.shape[2] >= f.shape[1]}     # a crop is nobody's source
    keys = list(src)
    joined = [np.concatenate([fit(x, COARSE) for x in f[:: (1 if k[0] == "A" else 2)]], 1) for k, f in src.items()]
    strip, edges = np.concatenate(joined, 1), np.cumsum([0] + [j.shape[1] for j in joined])
    done = {json.loads(x)["video_id"] for x in OUT.read_text(encoding="utf-8").splitlines()} if OUT.exists() else set()
    todo = [v for v in ids if v not in done]
    log.info(f"{len(todo)} to look up among {len(src)} videos")
    t0 = time.time()
    with open(OUT, "a", encoding="utf-8") as fh:
        for n, v in enumerate(todo, 1):
            frames, votes = pick(np.load(FRAMES / f"C{v}.npy"), 8), {}
            for x in frames:
                m = cv2.matchTemplate(strip, fit(x, COARSE)[1:-1], cv2.TM_CCOEFF_NORMED).max(0)
                best = np.array([m[a:b].max() if a < len(m) else -1 for a, b in zip(edges[:-1], edges[1:])])
                for i in np.argsort(-best)[:12]:
                    votes[i] = votes.get(i, 0) + best[i]
            top = []
            for i in sorted(votes, key=lambda i: -votes[i])[:10]:
                if keys[i] == f"C{v}":
                    continue
                s = sorted(score(x, src[keys[i]]) for x in frames)
                top.append({"ref": keys[i][1:], "where": "archive" if keys[i][0] == "A" else "candidate",
                            "good_frames": sum(z >= GOOD for z in s), "best3": round(float(np.mean(s[-3:])), 3)})
            top.sort(key=lambda t: (-t["good_frames"], -t["best3"]))
            fh.write(json.dumps({"video_id": v, "frames": len(frames), "top": top[:4]}) + "\n")
            fh.flush()
            if n % 10 == 0 or n == len(todo):
                el = time.time() - t0
                log.info(f"[{n}/{len(todo)}] ({el:.0f}s elapsed, ~{el / n * (len(todo) - n):.0f}s left)")


def draw_pairs(dest: str, pairs: list[str]) -> None:
    """One row per ID=REF: four frames of the candidate, each beside the frame it matched."""
    rows = []
    for pair in pairs:
        v, ref = pair[:11], pair[12:]
        g = np.load(next(p for p in (FRAMES / f"A{ref}.npy", FRAMES / f"C{ref}.npy") if p.exists()))
        got = []
        for x in pick(np.load(FRAMES / f"C{v}.npy"), 12):
            s = [score(x, g[n:n + 1]) for n in range(len(g))]
            got.append((max(s), x, g[int(np.argmax(s))]))
        cells = []
        for s, x, y in sorted(got, key=lambda z: -z[0])[:4]:
            c = np.pad(np.concatenate([fit(x, 84), np.full((84, 3), 255, np.uint8), fit(y, 84)], 1), ((14, 2), (0, 8)), constant_values=255)
            cv2.putText(c, f"{s:.2f} {v}", (2, 11), 0, 0.4, 0, 1)
            cells.append(c)
        row = np.concatenate(cells, 1)[:, :1300]
        rows.append(np.pad(row, ((0, 0), (0, 1300 - row.shape[1])), constant_values=255))
    cv2.imencode(".jpg", np.concatenate(rows))[1].tofile(dest)
    log.info(f"wrote {dest}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pairs", nargs="+", metavar="OUT.jpg ID=REF", help="draw these pairs side by side instead")
    args = ap.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "match_pictures.log", encoding="utf-8")])
    cv2.setNumThreads(3)
    build_frames()
    if args.pairs:
        draw_pairs(args.pairs[0], args.pairs[1:])
        return 0
    new, seen = [], set()
    for r in csv.DictReader(open(CAND / "matches.csv", encoding="utf-8")):
        if r["verdict"] in ("new", "new*") and r["cluster_id"] not in seen and (CAND / "video" / f"{r['video_id']}.mp4").exists():
            seen.add(r["cluster_id"])
            new.append(r["video_id"])
    look_up(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
