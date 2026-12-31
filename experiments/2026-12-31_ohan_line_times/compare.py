"""Times of the typed lines from OhanASR against the times from YouTube's captions, same matcher."""
import csv, glob, json, statistics as st, sys, zipfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, "scripts")
from kargin_build.timing import align, dialogue_lines
D = Path(sys.argv[1]); T = {r["video_id"]: r for r in csv.DictReader(open("kargin_eng.csv", encoding="utf-8"))}
words = {j["video_id"]: j for j in (json.loads(z.read(n)) for z in [zipfile.ZipFile(D / "words.zip")] for n in z.namelist())}
yt = {}
for f in glob.glob("data/transcripts/*.hy.json"):
    j = json.load(open(f, encoding="utf-8"))
    if j["video_id"] in words: yt[j["video_id"]] = [(e["start"], e["text"]) for e in j["events"] if e["text"].strip()]
def events(ws, gap=0.7, most=6):
    """Words into caption-like events: a new one after a pause or six words."""
    out = []
    for w in ws:
        if out and w["start"] - out[-1][2] < gap and out[-1][3] < most: s, t, _, n = out[-1]; out[-1] = (s, t + " " + w["text"], w["end"], n + 1)
        else: out.append((w["start"], w["text"], w["end"], 1))
    return [(s, t.replace("եւ", "և").replace("Եւ", "Եվ")) for s, t, _, _ in out]
ev = {v: events(j["words"]) for v, j in words.items()}; diffs, tot, res = [], [0] * 5, []
for v in sorted(words, key=lambda v: int(T[v]["id"])):
    L = dialogue_lines(T[v]["text"]); a, b = align(L, yt[v]), align(L, ev[v]); both = a.keys() & b.keys(); d = [b[i] - a[i] for i in both]; diffs += d
    row = [len(L), len(a), len(b), len(both), len(a.keys() | b.keys())]; tot = [x + y for x, y in zip(tot, row)]
    res.append({"id": T[v]["id"], "video_id": v, "words": len(words[v]["words"]), "lines": row[0], "youtube": row[1], "ohan": row[2], "both": row[3], "either": row[4], "diff": d})
    print(f"row {T[v]['id']}: lines {row[0]:3d} | timed by YouTube {row[1]:3d}, Ohan {row[2]:3d}, either {row[4]:3d} | biggest difference {max(map(abs, d), default=0)} s")
ids = sorted(words); wrong = sum(len(align(dialogue_lines(T[v]["text"]), ev[ids[(k + 1) % len(ids)]])) for k, v in enumerate(ids))
print("TOTAL lines, YouTube, Ohan, both, either:", tot, "| false matches against another sketch:", wrong)
ab = sorted(map(abs, diffs)); print(f"difference in seconds on {len(ab)} lines: median {st.median(ab)}, within 1 s {sum(x <= 1 for x in ab) / len(ab):.0%}, within 2 s {sum(x <= 2 for x in ab) / len(ab):.0%}, more than 5 s {sum(x > 5 for x in ab)}, mean signed {st.mean(diffs):+.2f}")
json.dump(res, open(D / "compare.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
