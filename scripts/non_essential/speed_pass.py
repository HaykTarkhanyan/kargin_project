"""
Re-match the `new` candidates at corrected speed (DECISIONS #21, Q29).

Fan channels speed sketches up by ~11% with the pitch kept, and the matcher only survives
+-3% of tempo, so those copies come out as `new` although the archive has the sketch. This
slows each clip back down (ffmpeg atempo) and matches it again. Only the tempos that
actually occur are tried: the 2026-11-04 sweep over 28 speeds found 10 of its 12 hits at
0.90 and one at 0.95.

One clip per cluster (its canonical copy; the other members are the same recording at the
same speed). Clips of videos that have since died count too: their audio is on disk.

Writes data/candidates/matches_speed.jsonl, one row per clip and tempo, resume-safe.
match_candidates.py then turns those clusters into `have`. Times in a row are in the
CORRECTED clip: clip second = q_start * tempo.

Usage (~2-3 s per clip and tempo, ~25-35 min for ~420 clusters, one process):
  uv run --group match python scripts/non_essential/speed_pass.py
  uv run python scripts/non_essential/match_candidates.py
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_index as ai  # noqa: E402

CAND = ROOT / "data" / "candidates"
OUT = CAND / "matches_speed.jsonl"
TEMPOS = (0.90, 0.95)

log = logging.getLogger("speed_pass")


def clips_to_check() -> list[str]:
    """The canonical copy of every cluster the normal-speed match left as new."""
    with open(CAND / "matches.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    new = {r["cluster_id"] for r in rows if r["verdict"] in ("new", "new*")}
    return sorted(r["video_id"] for r in rows if r["cluster_id"] in new and r["role"] == "canonical")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "speed_pass.log", encoding="utf-8")])
    import pandas as pd
    from audfprint2.core import hash_table
    from match_candidates import duplicate_canon, matches_archive

    k = pd.read_csv(ROOT / "kargin_eng.csv", dtype={"id": str, "video_id": str}).set_index("video_id")
    canon = duplicate_canon(k)
    audio = {ai.video_id_of(p): p for p in ai.audio_files([CAND / "audio"])}
    done: dict[tuple[str, float], bool] = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done[(r["video_id"], r["tempo"])] = matches_archive(r, canon)
    clips = clips_to_check()
    no_clip = [v for v in clips if v not in audio]
    if no_clip:
        log.warning(f"{len(no_clip)} clusters have no screening clip, skipped: {no_clip[:5]}")
    # stop at the first tempo that matches; anything tried before is not tried again
    todo = [v for v in clips if v in audio and not any(done.get((v, t)) for t in TEMPOS)
            and any((v, t) not in done for t in TEMPOS)][: args.limit]
    log.info(f"{len(clips)} new clusters, {len(todo)} to check at tempo {TEMPOS}")
    ht = hash_table.HashTable(str(ai.INDEX_DIR / "archive.pklz"))
    an, ma = ai._analyzer(is_match=True), ai._matcher(time_quantile=0.05)
    t0, found = time.time(), 0
    with tempfile.TemporaryDirectory(prefix="speed_pass_") as tmp, open(OUT, "a", encoding="utf-8") as fh:
        wav = Path(tmp) / "clip.wav"
        for i, v in enumerate(todo, 1):
            for tempo in TEMPOS:
                if (v, tempo) in done:
                    continue
                r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio[v]), "-ac", "1",
                                    "-ar", str(ai.SAMPLE_RATE), "-af", f"atempo={tempo}", str(wav)], capture_output=True)
                if r.returncode != 0:
                    raise RuntimeError(f"ffmpeg failed on {audio[v].name}: {r.stderr.decode(errors='replace')[:200]}")
                dur, nhash, hits = ai.lookup(ht, ma, an, an.wavfile2hashes(str(wav)), ai.MAX_HITS)
                row = {"query": ai.rel(audio[v]), "video_id": v, "tempo": tempo, "query_dur": round(dur, 2),
                       "query_hashes": nhash, "hits": hits}
                fh.write(json.dumps(row) + "\n")
                fh.flush()
                if matches_archive(row, canon):
                    found += 1
                    log.info(f"{v} matches the archive at tempo {tempo}: {hits[0]['ref']}")
                    break
            if i % 10 == 0 or i == len(todo):
                el = time.time() - t0
                log.info(f"[{i}/{len(todo)}] {found} matched ({el:.0f}s elapsed, ~{el / i * (len(todo) - i):.0f}s left)")
    log.info(f"done: {found} of {len(todo)} are archive sketches at another speed, {time.time() - t0:.0f}s -> {OUT}")


if __name__ == "__main__":
    main()
