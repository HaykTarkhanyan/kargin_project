"""Build web/public/data/sketches.json from the curation + metadata CSVs."""
import csv
import json
import logging
import os
from collections import Counter
from pathlib import Path

from kargin_build.assemble import build_all, ACTOR_ALLOWLIST
from kargin_build.stats import build_stats
from kargin_build.timing import build_lines
from kargin_build.transcripts import load_transcripts

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "web" / "public" / "data" / "sketches.json"


def _atomic_write(path: Path, text: str) -> None:
    """Write to a temp file then os.replace, so a crash mid-write can't corrupt the output."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _setup_logging():
    Path(ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(ROOT / "logs" / "build_site_data.log", encoding="utf-8")],
    )


def main():
    _setup_logging()
    log = logging.getLogger(__name__)
    sketches = build_all(
        ROOT / "kargin_eng.csv",
        ROOT / "data" / "youtube_metadata.csv",
        songs_csv=ROOT / "data" / "song_matches.csv",
        transcripts_dir=ROOT / "data" / "transcripts",
        visual_dir=ROOT / "data" / "visual_annotations",
        neighbors_json=ROOT / "data" / "embeddings" / "top_neighbors.json",
        fan_names_csv=ROOT / "data" / "fan_names.csv",
        annotations_dir=ROOT / "data" / "text_annotations",
        title_fixes_csv=ROOT / "data" / "ai_title_fixes.csv",
        compilations_csv=ROOT / "data" / "compilations" / "timeline_archive.csv",
        name_details_csv=ROOT / "data" / "name_details.csv",
    )

    n = len(sketches)
    with_text = sum(1 for s in sketches if s["text"])
    with_actors = sum(1 for s in sketches if s["actors"])
    with_songs = sum(1 for s in sketches if s.get("songs"))
    n_songs = sum(len(s.get("songs", [])) for s in sketches)
    log.info("built %d sketches | %d with dialogue | %d with actors", n, with_text, with_actors)
    log.info("songs: %d sketches carry %d identified track(s)", with_songs, n_songs)

    with_tr = [s for s in sketches if s.get("transcript")]
    # The number that matters: sketches whose ONLY dialogue is the transcript.
    # Those went from unsearchable to searchable.
    rescued = sum(1 for s in with_tr if not s["text"].strip())
    log.info("transcripts: %d sketches carry one (%d of them have no curated dialogue at all)",
             len(with_tr), rescued)
    log.info("transcript sources: %s",
             Counter(s["transcript"]["source"] for s in with_tr).most_common())

    with_vis = sum(1 for s in sketches if s.get("visual"))
    log.info("visual annotations: %d sketches carry one (drag on %d, %d confidence=low)",
             with_vis,
             sum(1 for s in sketches if s.get("visual", {}).get("drag")),
             sum(1 for s in sketches if s.get("visual", {}).get("confidence") == "low"))
    with_sim = [s for s in sketches if s.get("similar")]
    n_sim = sum(len(s["similar"]) for s in with_sim)
    log.info("semantic neighbours: %d sketches carry %d link(s) above the cosine floor "
             "(%d sketches have none and fall back to actor overlap)",
             len(with_sim), n_sim, n - len(with_sim))

    log.info("fan names: %d sketches show one; %d second uploads hidden behind their main one",
             sum(1 for s in sketches if s.get("fanName")), sum(1 for s in sketches if s.get("dupOf")))

    log.info("AI titles: %d sketches with no other name; topics: %d sketches",
             sum(1 for s in sketches if s.get("aiTitle")), sum(1 for s in sketches if s.get("topics")))

    log.info("compilations: %s", {s["title"]: len(s["contains"]) for s in sketches if s.get("contains")})

    # Surface unmapped actor tokens so the allowlist can be tightened (REQUIRED per spec 7.1).
    leftover = Counter(tok for s in sketches for tok in s["rolesNames"].split(", ") if tok and tok not in ACTOR_ALLOWLIST)
    log.info("top non-allowlist tokens in roles: %s", leftover.most_common(15))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write(OUT, json.dumps(sketches, ensure_ascii=False, indent=None))
    log.info("wrote %s (%.1f KB)", OUT, OUT.stat().st_size / 1024)

    word_times = json.loads((ROOT / "data" / "word_times.json").read_text(encoding="utf-8"))
    lines = build_lines(sketches, load_transcripts(ROOT / "data" / "transcripts", with_events=True), word_times)
    lines_out = OUT.parent / "lines.json"
    _atomic_write(lines_out, json.dumps(lines, ensure_ascii=False, separators=(",", ":")))
    typed = [x for v in lines.values() for x in v.get("text", [])]
    log.info("wrote %s (%.1f KB): %d sketches with timed lines; %d of %d typed lines have a time",
             lines_out, lines_out.stat().st_size / 1024, len(lines), sum(t is not None for t, _ in typed), len(typed))

    # apart from sketches.json for the same reason as the lines: only the sketch pages need it
    with open(ROOT / "data" / "upload_times.csv", encoding="utf-8", newline="") as fh:
        uploads = {r["video_id"]: r["published_at"] for r in csv.DictReader(fh)}
    late = [s["id"] for s in sketches if s["id"] not in uploads]
    if late:
        log.warning("%d sketches have only the day of their upload, run scripts/fetch_upload_times.py: %s", len(late), late[:5])
    uploads_out = OUT.parent / "uploads.json"
    _atomic_write(uploads_out, json.dumps(uploads, separators=(",", ":")))
    log.info("wrote %s (%.1f KB)", uploads_out, uploads_out.stat().st_size / 1024)

    # each recording once, or the counts disagree with the pages they link to
    stats = build_stats([s for s in sketches if not s.get("dupOf")])
    stats_out = OUT.parent / "stats.json"
    _atomic_write(stats_out, json.dumps(stats, ensure_ascii=False))
    log.info("wrote %s (%.1f KB)", stats_out, stats_out.stat().st_size / 1024)


if __name__ == "__main__":
    main()
