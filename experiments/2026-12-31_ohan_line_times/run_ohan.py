"""On a Colab CPU machine: OhanASR-v1-mini over /content/clips.zip, one Node process per core.
Same engine, model and loudness step as the armenian-transcribe skill. Word times go to /content/words/<id>.json."""
import hashlib, json, os, subprocess, tarfile, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
C = Path("/content"); W = C / "words"; W.mkdir(exist_ok=True); A = C / "clips"; A.mkdir(exist_ok=True)
FILES = {"tinyasr.wasm": ("https://raw.githubusercontent.com/dkaraush/tinyasr/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/web/tinyasr-relaxed.wasm", "02f5b68c069a71596817992adfdfeb1657e979b39fdb9463c48ecbef7acf1e1d"),
         "silero_vad.onnx.gz": ("https://huggingface.co/TelegramMessenger/TinyASR/resolve/0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239/models/silero_vad.onnx.gz", "4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13"),
         "ohan.tzf": ("https://huggingface.co/Metric-AI/OhanASR-v1-mini/resolve/04454d0f83985a0843bda6b6bdaa312558b080a6/model-int4.tzf", "fb2639a5188a1e5906c513679db8ff279322ee60991c0a4e9e0089e2f36cb5d9")}
def get(url, to):
    if not to.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r: to.write_bytes(r.read())
for n, (url, sha) in FILES.items():
    get(url, C / n); assert hashlib.sha256((C / n).read_bytes()).hexdigest() == sha, n
NODE = C / "node-v26.13.0-linux-x64/bin/node"
if not NODE.exists():
    get("https://nodejs.org/dist/v26.13.0/node-v26.13.0-linux-x64.tar.xz", C / "node.tar.xz"); tarfile.open(C / "node.tar.xz").extractall(C, filter="data")
zipfile.ZipFile(C / "clips.zip").extractall(A)
def one(p):
    out = W / f"{p.stem}.json"
    if out.exists(): return p.stem, 0, 0, None
    pcm = C / f"{p.stem}.f32"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(p), "-vn", "-af", "loudnorm=I=-16:TP=-1.5", "-ac", "1", "-ar", "16000", "-f", "f32le", str(pcm)], check=True)
    r = subprocess.run([str(NODE), str(C / "tinyasr.mjs"), str(C / "tinyasr.wasm"), str(C / "ohan.tzf"), str(C / "silero_vad.onnx.gz"), str(pcm), "hy", ""], capture_output=True, text=True, encoding="utf-8")
    sec = pcm.stat().st_size / 64000; pcm.unlink()
    if r.returncode: raise RuntimeError(f"{p.name}: {r.stderr[-600:]}")
    j = json.loads(r.stdout); part = out.with_suffix(".part"); part.write_text(json.dumps({"video_id": p.stem, "duration": sec, **j}, ensure_ascii=False), encoding="utf-8"); part.replace(out)
    return p.stem, sec, j["seconds"], len(j["words"])
todo, t0, done = sorted(A.iterdir()), time.time(), 0.0
print(f"{len(todo)} clips on {os.cpu_count()} cores", flush=True)
with ThreadPoolExecutor(os.cpu_count()) as ex:
    for k, f in enumerate(as_completed([ex.submit(one, p) for p in todo]), 1):
        v, sec, took, n = f.result(); done += sec
        print(f"[{k}/{len(todo)}] {v}: {sec:.0f} s of sound in {took:.0f} s, {n} words | {time.time() - t0:.0f} s elapsed, {done / (time.time() - t0):.1f}x real time", flush=True)
with zipfile.ZipFile(C / "words.zip", "w", zipfile.ZIP_DEFLATED) as z: [z.write(p, p.name) for p in sorted(W.glob("*.json"))]
print("DONE", len(list(W.glob("*.json"))), f"{time.time() - t0:.0f} s", flush=True)
