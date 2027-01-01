"""Turn OhanASR's word times into transcripts in data/transcripts, one per sketch.

OhanASR-v1-mini (Metric AI Lab) returns every word with its start and end. The words become
caption-like lines, so the site build can use them exactly like YouTube's captions: to give the
hand-typed lines their second (kargin_build/timing.py) and to show what nobody typed. The typed text
itself is in kargin_eng.csv and is never touched here.

Input: zips of <video_id>.json, made on Colab by experiments/2026-12-31_ohan_line_times/run_ohan.py.
A sketch that already has an Armenian transcript is left alone.

--blocks instead writes data/word_times.json: every word with its times, only for the dialogues that
were typed as one block. The build breaks those into lines with it (timing.split_block).

Usage (~5 s): uv run python scripts/import_ohan_words.py FILE.zip [FILE.zip ...] [--dry-run | --blocks]
"""
from __future__ import annotations

import argparse
import csv
import json
import logging
import re
import sys
import zipfile
from pathlib import Path

from kargin_build.timing import is_block

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "ohanasr"
PAUSE = 0.7       # seconds without a word that start a new line
MAX_WORDS = 6     # about as long as YouTube's lines; a typed line may run over three of them
log = logging.getLogger("import_ohan_words")


def lines_of(words: list[dict]) -> list[dict]:
    """Words into [{start, end, text}]: a new line after a pause or six words."""
    out: list[dict] = []
    for w in words:
        text = w["text"].replace("եւ", "և").replace("Եւ", "Եվ").strip()      # the model writes the old spelling
        if not text:
            continue
        last = out[-1] if out else None
        if last and w["start"] - last["end"] < PAUSE and last["n"] < MAX_WORDS:
            last.update(end=w["end"], text=f"{last['text']} {text}", n=last["n"] + 1)
        else:
            out.append({"start": w["start"], "end": w["end"], "text": text, "n": 1})
    return [{"start": round(x["start"], 3), "end": round(x["end"], 3), "text": x["text"]} for x in out]


def record(video_id: str, words: list[dict], duration: float, title: str) -> dict:
    """The same shape as split_batch_transcript.py writes."""
    events = lines_of(words)
    return {"video_id": video_id, "title": title, "source_lang": "hy", "n_events": len(events), "duration_sec": round(duration, 3),
            "full_text": "\n".join(e["text"] for e in events), "events": events, "source": SOURCE}


def write_blocks(zips: list[Path]) -> int:
    """data/word_times.json for the one-block dialogues. Stops if one of them has no words."""
    with open(ROOT / "kargin_eng.csv", encoding="utf-8", newline="") as f:
        blocks = {r["video_id"] for r in csv.DictReader(f) if is_block(r["text"])}
    words = {}
    for z in zips:
        with zipfile.ZipFile(z) as archive:
            for name in archive.namelist():
                j = json.loads(archive.read(name))
                if j["video_id"] in blocks:
                    words[j["video_id"]] = [[w["text"], round(w["start"], 2), round(w["end"], 2)] for w in j["words"]]
    dest = ROOT / "data" / "word_times.json"
    dest.write_text("{\n" + ",\n".join(f"{json.dumps(v)}: {json.dumps(words[v], ensure_ascii=False)}" for v in sorted(words)) + "\n}\n",
                    encoding="utf-8", newline="\n")
    log.info(f"wrote the words of {len(words)} of {len(blocks)} one-block dialogues to {dest.name}")
    return 0


def main(zips: list[Path], dry_run: bool) -> int:
    out = ROOT / "data" / "transcripts"
    have = {json.loads(p.read_text(encoding="utf-8")).get("video_id") for p in out.glob("*.hy.json")}
    audio = {m[1]: p for p in (ROOT / "data" / "audio").iterdir() if (m := re.search(r"_([A-Za-z0-9_-]{11})\.[^.]+$", p.name))}
    with open(ROOT / "kargin_eng.csv", encoding="utf-8", newline="") as f:
        titles = {r["video_id"]: r["titles"] for r in csv.DictReader(f)}
    written = skipped = 0
    silent = []
    for z in zips:
        with zipfile.ZipFile(z) as archive:
            for name in archive.namelist():
                j = json.loads(archive.read(name))
                v = j["video_id"]
                if v in have:
                    skipped += 1
                    continue
                rec = record(v, j["words"], j["duration"], titles[v])
                if not rec["events"]:
                    silent.append(v)
                if not dry_run:
                    (out / f"{audio[v].stem}.hy.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
                written += 1
    log.info(f"{'would write' if dry_run else 'wrote'} {written} transcripts, {skipped} had one already")
    if silent:
        log.warning(f"no words at all in {len(silent)}: {silent}")
    return 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("zips", nargs="+", type=Path)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--blocks", action="store_true", help="write data/word_times.json instead")
    a = p.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(ROOT / "logs" / "import_ohan_words.log", encoding="utf-8")])
    sys.exit(write_blocks(a.zips) if a.blocks else main(a.zips, a.dry_run))
