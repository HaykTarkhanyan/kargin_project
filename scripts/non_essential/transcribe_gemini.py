"""
Transcribe sketches with Gemini, with times, for videos YouTube has no Armenian captions for.

Reads data/audio/NNN_*, asks Gemini for the Armenian speech as timed lines, and writes
data/transcripts/NNN_<title>_<id>.hy.json in the same shape convert_transcripts.py does, with
"source": "gemini". The site shows it as machine-made, like the others.

Paid (Vertex AI): ~$0.01 per sketch. Every call goes to data/gemini_spend_ledger.jsonl. A
sketch that already has an .hy.json is skipped unless --force; --out writes elsewhere (the
2026-12-24 check compared one sketch's times with its YouTube captions that way).

Usage (~15-40 s per sketch):
  uv run python scripts/non_essential/transcribe_gemini.py 703 704
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
AUDIO, OUT = ROOT / "data" / "audio", ROOT / "data" / "transcripts"
LEDGER = ROOT / "data" / "gemini_spend_ledger.jsonl"
MODEL = "gemini-3-flash-preview"
AUDIO_IN, TEXT_IN, TEXT_OUT = 1.00, 0.50, 3.00      # USD per million tokens
PROMPT = """This is the audio of an Armenian comedy sketch (Kargin Haghordum / Kargin Multer, by Hayko and Mko).
Transcribe the SPEECH ONLY, in Armenian script, exactly as spoken: colloquial Eastern Armenian, with Russian words
written the way they are said, in Armenian letters. Ignore music, song lyrics, laughter and sound effects.
Return short lines in spoken order, a new line for each change of speaker or sentence. For each give `start`: when
it begins, as MM:SS from the beginning of the audio (for example "02:07"). Never invent speech: when you can't make
something out, leave it out. If there is no speech, return an empty list."""

log = logging.getLogger("transcribe_gemini")


class Answer(BaseModel):
    start: str
    text: str


@dataclass
class Line:
    start: float
    text: str


def seconds(stamp: str) -> int:
    """"02:07" -> 127. Asked for plain seconds, the model wrote 4:08 as 408 in 4 of 12 sketches
    (2026-12-24), which is silently wrong whenever the audio is long enough; MM:SS can't be."""
    m = re.fullmatch(r"\s*(?:(\d+):)?(\d{1,2}):(\d{2})(?:\.\d+)?\s*", stamp)
    if not m or int(m.group(3)) > 59:
        raise ValueError(f"not a MM:SS time: {stamp!r}")
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3))


def audio_mp3(src: Path) -> bytes:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", "16000", "-b:a", "48k", "-f", "mp3", "-"],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {src.name}: {r.stderr.decode(errors='replace')[:200]}")
    return r.stdout


def duration(src: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def clean(lines: list[Line], length: float) -> list[Line]:
    """Times must run forward and stay inside the audio; anything else means a bad answer."""
    out = [x for x in lines if x.text.strip()]
    if any(b.start < a.start - 0.5 for a, b in zip(out, out[1:])):
        raise ValueError("line times go backwards")
    if out and out[-1].start > length + 1:
        raise ValueError(f"last line at {out[-1].start:.0f} s, but the audio is {length:.0f} s")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="+", help="three-digit ids, e.g. 703")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "transcribe_gemini.log", encoding="utf-8")])
    for noisy in ("httpx", "google_genai"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    load_dotenv(ROOT / ".env")
    from google import genai
    from google.genai import types

    client = genai.Client()
    args.out.mkdir(parents=True, exist_ok=True)
    spent, failed = 0.0, []
    for i in args.ids:
        found = sorted(p for p in AUDIO.glob(f"{i}_*") if p.suffix in (".webm", ".m4a", ".opus", ".mp3"))
        if len(found) != 1:
            raise FileNotFoundError(f"{len(found)} audio files for id {i}")
        src = found[0]
        dest = args.out / f"{src.stem}.hy.json"
        if dest.exists() and not args.force:
            log.info(f"{i}: {dest.name} exists, skipped")
            continue
        t0, length = time.time(), duration(src)
        r = client.models.generate_content(
            model=MODEL,
            contents=[types.Part.from_bytes(data=audio_mp3(src), mime_type="audio/mp3"), PROMPT],
            config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json",
                                               response_schema=list[Answer],
                                               thinking_config=types.ThinkingConfig(thinking_budget=0)))
        u = r.usage_metadata
        n_audio = sum(d.token_count or 0 for d in u.prompt_tokens_details or [] if "AUDIO" in str(d.modality).upper())
        n_out = (u.candidates_token_count or 0) + (u.thoughts_token_count or 0)
        cost = (n_audio * AUDIO_IN + ((u.prompt_token_count or 0) - n_audio) * TEXT_IN + n_out * TEXT_OUT) / 1e6
        spent += cost
        with open(LEDGER, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": datetime.now().astimezone().isoformat(timespec="seconds"), "script": "transcribe_gemini",
                                 "model": MODEL, "id": i, "audio_tokens": n_audio, "output_tokens": n_out,
                                 "cost_usd": round(cost, 6)}) + "\n")
        try:
            if r.parsed is None:
                raise ValueError(f"no usable answer (finish reason {r.candidates[0].finish_reason if r.candidates else 'none'})")
            lines = clean([Line(seconds(x.start), x.text) for x in r.parsed], length)
        except ValueError as e:
            log.error(f"{i}: rejected: {e} (${cost:.4f})")
            failed.append(i)
            continue
        events = [{"start": round(x.start, 2), "end": round(lines[n + 1].start if n + 1 < len(lines) else length, 2),
                   "text": x.text.strip()} for n, x in enumerate(lines)]
        vid = re.search(r"([A-Za-z0-9_-]{11})$", src.stem).group(1)
        dest.write_text(json.dumps({"video_id": vid, "seq": int(i), "title": src.stem, "source_lang": "hy",
                                    "n_events": len(events), "duration_sec": round(length, 3),
                                    "full_text": "\n".join(e["text"] for e in events), "events": events,
                                    "source": "gemini", "model": MODEL}, ensure_ascii=False, indent=1), encoding="utf-8")
        log.info(f"{i}: {len(events)} lines, {length:.0f} s of audio, ${cost:.4f}, {time.time() - t0:.0f}s -> {dest.name}")
    log.info(f"spent ${spent:.4f}; failed: {failed or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
