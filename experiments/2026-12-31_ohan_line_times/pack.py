import csv, json, sys, zipfile
from pathlib import Path
out = Path(sys.argv[1]); N = 10
rows = [r for n in (24, 26, 27, 29, 30, 31, 33, 34, 35) for r in csv.DictReader(open(f"data/transcription_batch/batch{n}/manifest.csv", encoding="utf-8"))]
L = json.load(open("web/public/data/lines.json", encoding="utf-8")); assert len({r["video_id"] for r in rows}) == 171 and not any(r["video_id"] in L for r in rows)
parts = [[] for _ in range(N)]
for r in sorted(rows, key=lambda r: -float(r["duration_sec"])): min(parts, key=lambda p: sum(float(x["duration_sec"]) for x in p)).append(r)
for k, p in enumerate(parts):
    d = out / f"part{k}"; d.mkdir(exist_ok=True)
    with zipfile.ZipFile(d / "clips.zip", "w", zipfile.ZIP_STORED) as z:
        for r in p: a = Path(r["audio_path"].replace("\\", "/")); z.write(a, r["video_id"] + a.suffix)
    print(f"part{k}: {len(p)} clips, {sum(float(r['duration_sec']) for r in p) / 60:.0f} min, {(d / 'clips.zip').stat().st_size / 1e6:.0f} MB")
