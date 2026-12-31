"""10 random older sketches whose typed lines already have times from YouTube's captions."""
import csv, json, random, sys, zipfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
out = Path(sys.argv[1]); L = json.load(open("web/public/data/lines.json", encoding="utf-8"))
rows = [r for n in (13, 14, 16, 17, 22, 25, 28, 32) for r in csv.DictReader(open(f"data/transcription_batch/batch{n}/manifest.csv", encoding="utf-8"))]
ok = [r for r in rows if sum(t is not None for t, _ in L.get(r["video_id"], {}).get("text", [])) >= 6 and 60 <= float(r["duration_sec"]) <= 260]
pick = sorted(random.Random(509).sample(ok, 10), key=lambda r: int(r["id"]))
with zipfile.ZipFile(out / "clips.zip", "w", zipfile.ZIP_STORED) as z:
    for r in pick: p = Path(r["audio_path"].replace("\\", "/")); z.write(p, r["video_id"] + p.suffix)
json.dump([{k: r[k] for k in ("id", "video_id", "duration_sec")} for r in pick], open(out / "pick.json", "w"), indent=1)
print(len(ok), "candidates;", "picked:", [(r["id"], round(float(r["duration_sec"]))) for r in pick], f"= {sum(float(r['duration_sec']) for r in pick) / 60:.0f} min, {(out / 'clips.zip').stat().st_size / 1e6:.0f} MB")
