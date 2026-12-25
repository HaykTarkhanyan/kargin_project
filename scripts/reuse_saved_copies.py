"""Fill data/video and data/audio for new rows from the copies already saved in the triage.

data/candidates/video/<id>.mp4 is the same 360p file download_video.py would fetch. It is
hard-linked to data/video/NNN_Title_<id>.mp4 (no extra disk space; the saved copy stays), and
its sound is copied out, not re-encoded, to data/audio/NNN_Title_<id>.m4a. Rows without a saved
copy are left for download_audio.py and download_video.py, which skip what is there.

ingest_new.py runs this before the downloads.

Usage (~1 s per sketch): uv run python scripts/reuse_saved_copies.py
"""
from __future__ import annotations

import logging
import os
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SAVED, VIDEO, AUDIO = (ROOT / "data" / p for p in ("candidates/video", "video", "audio"))
log = logging.getLogger("reuse_saved_copies")


def stem_of(row_id: str, title: str, video_id: str) -> str:
    """The file name yt-dlp would give it (restrictfilenames)."""
    from yt_dlp.utils import sanitize_filename
    return f"{int(row_id):03d}_{sanitize_filename(title, restricted=True)}_{video_id}"


def reuse(row_id: str, title: str, video_id: str, saved: Path, video: Path, audio: Path) -> bool:
    """True when something was added. Raises if the sound can't be copied out."""
    src, stem, added = saved / f"{video_id}.mp4", stem_of(row_id, title, video_id), False
    if not src.exists():
        return False
    if not any(video.glob(f"*{video_id}.*")):
        os.link(src, video / f"{stem}.mp4")
        added = True
    if not any(audio.glob(f"*{video_id}.*")):
        part = audio / f"{stem}.part.m4a"
        r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(src), "-vn", "-c:a", "copy", str(part)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            part.unlink(missing_ok=True)
            raise RuntimeError(f"no sound from {src.name}: {r.stderr.strip()[:200]}")
        part.replace(audio / f"{stem}.m4a")
        added = True
    return added


def main() -> int:
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "reuse_saved_copies.log", encoding="utf-8")])
    ids = pd.read_csv(ROOT / "kargin_eng.csv", dtype=str, keep_default_na=False).set_index("video_id")["id"]
    titles = pd.read_csv(ROOT / "data" / "youtube_metadata.csv", dtype=str, keep_default_na=False).set_index("video_id")["title"]
    todo = [v for v in ids.index if (SAVED / f"{v}.mp4").exists()]
    t0, added = time.time(), 0
    for n, v in enumerate(todo, 1):
        added += reuse(ids[v], titles[v], v, SAVED, VIDEO, AUDIO)
        if n % 50 == 0 or n == len(todo):
            log.info(f"[{n}/{len(todo)}] {added} added ({time.time() - t0:.0f}s)")
    log.info(f"done: {added} of {len(todo)} saved copies newly in use, {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
