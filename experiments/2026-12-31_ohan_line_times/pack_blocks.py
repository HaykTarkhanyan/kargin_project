"""The one-block dialogues without Ohan word times, in parts for stream.sh."""
import glob, json, re, sys, zipfile
from pathlib import Path
sys.path.insert(0, "scripts")
from kargin_build.timing import dialogue_lines
out, N = Path(sys.argv[1]), 4
S = json.load(open("web/public/data/sketches.json", encoding="utf-8"))
block = [x["id"] for x in S if not x.get("dupOf") and len(dialogue_lines(x["text"])) <= 2 and max((len(l.split()) for l in dialogue_lines(x["text"])), default=0) >= 40]
have = {n[:-5] for z in glob.glob("experiments/2026-12-31_ohan_line_times/words*.zip") for n in zipfile.ZipFile(z).namelist()}
audio = {m[1]: p for p in Path("data/audio").iterdir() if (m := re.search(r"_([A-Za-z0-9_-]{11})\.[^.]+$", p.name))}
todo = sorted((v for v in block if v not in have), key=lambda v: -audio[v].stat().st_size); parts = [[] for _ in range(N)]
for v in todo: min(parts, key=lambda p: sum(audio[x].stat().st_size for x in p)).append(v)
json.dump(block, open(out / "block.json", "w"))
for k, p in enumerate(parts):
    d = out / f"part{k}"; d.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(d / "clips.zip", "w", zipfile.ZIP_STORED) as z: [z.write(audio[v], v + audio[v].suffix) for v in p]
    print(f"part{k}: {len(p)} clips, {(d / 'clips.zip').stat().st_size / 1e6:.0f} MB")
print(len(block), "blocks,", len(todo), "to transcribe")
