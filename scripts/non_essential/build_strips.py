"""
One strip of eight frames per saved candidate, for the triage page (triage_ui.py).

data/candidates/video/<...id>.mp4 -> data/candidates/strips/<id>.jpg (gitignored, can be
rebuilt any time). Existing strips are kept, so re-run it after backup_candidates.py.

Usage (~1 s per video, one at a time):
  uv run python scripts/non_essential/build_strips.py
"""

from __future__ import annotations

import logging
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VIDEO, STRIPS = ROOT / "data" / "candidates" / "video", ROOT / "data" / "candidates" / "strips"
FRAMES, HEIGHT = 8, 150
log = logging.getLogger("build_strips")


def duration(src: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def strip(src: Path, dest: Path) -> None:
    """Eight evenly spaced frames side by side. One seek per frame: no full decode."""
    length = duration(src)
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y", "-threads", "1"]
    for i in range(FRAMES):
        cmd += ["-ss", f"{length * (i + 0.5) / FRAMES:.2f}", "-i", str(src)]
    scaled = ";".join(f"[{i}:v]trim=end_frame=1,scale=-2:{HEIGHT},setsar=1[f{i}]" for i in range(FRAMES))
    joined = "".join(f"[f{i}]" for i in range(FRAMES))
    part = dest.with_suffix(".part.jpg")
    cmd += ["-filter_complex", f"{scaled};{joined}hstack=inputs={FRAMES}", "-frames:v", "1", "-update", "1", "-q:v", "5", str(part)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not part.exists():
        raise RuntimeError(f"ffmpeg failed on {src.name}: {r.stderr.strip()[:200]}")
    part.replace(dest)


def main() -> int:
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "build_strips.log", encoding="utf-8")])
    STRIPS.mkdir(parents=True, exist_ok=True)
    todo = [p for p in sorted(VIDEO.glob("*.mp4")) if not (STRIPS / f"{p.stem[-11:]}.jpg").exists()]
    log.info(f"{len(todo)} strips to make")
    t0, failed = time.time(), []
    for n, p in enumerate(todo, 1):
        try:
            strip(p, STRIPS / f"{p.stem[-11:]}.jpg")
        except (RuntimeError, subprocess.CalledProcessError, ValueError) as e:
            log.error(f"{p.name}: {e}")
            failed.append(p.name)
        if n % 25 == 0 or n == len(todo):
            el = time.time() - t0
            log.info(f"[{n}/{len(todo)}] ({el:.0f}s elapsed, ~{el / n * (len(todo) - n):.0f}s left)")
    log.info(f"done in {time.time() - t0:.0f}s; failed: {failed or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
