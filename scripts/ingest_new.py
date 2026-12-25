"""Everything a new archive row needs, in order (plan Phase B), after add_sketch_rows.py --write.

Every step skips what is already there, so run it again after a failure. It stops at the
first step that fails and prints the command to continue from there.

The three steps that cost money are left out unless you add --paid (~$0.02 a sketch, from
the 2026-12-24 ledger: $0.0086 transcript, $0.0062 title and topics, plus ~$0.03 per run to
embed all sketches again).

What stays manual: the scene records (annotate-sheets skill, data/visual_annotations/), a fan
name (data/fan_names.csv), a collection, the decision log.

Usage (about 1.5 min per sketch, nearly all of it downloads):
    uv run --group match --group songs python scripts/ingest_new.py            # dry run: the plan
    uv run --group match --group songs python scripts/ingest_new.py --write
    uv run --group match --group songs python scripts/ingest_new.py --write --from songs --paid
"""
from __future__ import annotations

import argparse
import logging
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
log = logging.getLogger("ingest_new")


def without_armenian_transcript() -> list[str]:
    """Ids of the rows added since the first 702 that have no Armenian transcript."""
    import pandas as pd
    ids = pd.read_csv(ROOT / "kargin_eng.csv", dtype={"id": str})["id"]
    return [i for i in ids if int(i) > 702 and not list((ROOT / "data" / "transcripts").glob(f"{i}_*.hy.json"))]


def steps(paid: bool) -> list[tuple[str, list[str]]]:
    out = [
        ("metadata", ["scripts/fetch_youtube_metadata_api.py"]),
        ("reuse", ["scripts/reuse_saved_copies.py"]),
        ("audio", ["scripts/download_audio.py"]),
        ("audit", ["scripts/audit_audio.py"]),
        ("video", ["scripts/download_video.py", "--sleep", "3"]),
        ("captions", ["scripts/fetch_transcripts.py"]),
        ("convert", ["scripts/convert_transcripts.py"]),
        ("sheets", ["scripts/build_contact_sheets.py"]),
        ("index", ["scripts/audio_index.py", "add", "--index", "archive", "--inputs", "data/audio"]),
        ("songs", ["scripts/recognize_songs.py", "--concurrency", "1"]),
        ("transcribe", ["scripts/non_essential/transcribe_gemini.py"]),
        ("titles", ["scripts/extract_text_annotations.py", "--model", "flash3"]),
        ("similar", ["scripts/embed_annotations.py", "--force"]),
        ("site", ["scripts/build_site_data.py"]),
        ("collections", ["scripts/build_collections.py"]),
    ]
    return out if paid else [s for s in out if s[0] not in PAID]


PAID = {"transcribe", "titles", "similar"}


def run(plan: list[tuple[str, list[str]]], call=subprocess.run) -> str | None:
    """Run the steps; the name of the one that failed, or None."""
    for name, cmd in plan:
        if name == "transcribe":               # after the captions step: only what YouTube lacks
            missing = without_armenian_transcript()
            if not missing:
                log.info("transcribe: every new row has an Armenian transcript")
                continue
            cmd = [*cmd, *missing]
        t0 = time.time()
        log.info(f"== {name}: {' '.join(cmd)}")
        r = call([sys.executable, *cmd], cwd=ROOT)
        if r.returncode != 0:
            log.error(f"{name} failed (exit {r.returncode}) after {time.time() - t0:.0f}s")
            return name
        log.info(f"{name} done in {time.time() - t0:.0f}s")
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="run the steps; without it they are only listed")
    ap.add_argument("--paid", action="store_true", help="include the Gemini steps, which cost money")
    ap.add_argument("--from", dest="start", choices=[n for n, _ in steps(True)], help="continue from this step")
    args = ap.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "ingest_new.log", encoding="utf-8")])
    plan = steps(args.paid)
    if args.start:
        names = [n for n, _ in plan]
        if args.start not in names:
            ap.error(f"--from {args.start} needs --paid")
        plan = plan[names.index(args.start):]
    if not args.write:
        for name, cmd in plan:
            print(f"{name:12} {' '.join(cmd)}")
        print("dry run: add --write to run these" + ("" if args.paid else "; the paid steps need --paid as well"))
        return 0
    failed = run(plan)
    if failed:
        log.error(f"fix that, then: ingest_new.py --write --from {failed}{' --paid' if args.paid else ''}")
        return 1
    log.info("done. Left to do by hand: scene records (annotate-sheets), fan names, collections, DECISIONS.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
