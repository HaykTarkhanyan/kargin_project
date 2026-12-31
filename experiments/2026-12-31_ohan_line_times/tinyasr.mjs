// TinyASR (Telegram, WebAssembly build, one thread) on one recording. Started by transcribe.py --model tinyasr.
// node tinyasr.mjs <tinyasr.wasm> <model.tzf or .tzf.gz> <silero_vad.onnx.gz> <audio: raw f32le, mono, 16 kHz> <language> <hint words>
// stdout: JSON {"words": [{text, start, end}], "seconds"}. stderr: "PROGRESS <seconds done>" about every 20 s.
// No network, no file writes. The WebAssembly module gets one import, a clock.
import { closeSync, fstatSync, openSync, readFileSync, readSync } from "node:fs";
import { gunzipSync } from "node:zlib";

const [wasmPath, modelPath, vadPath, audioPath, lang, hints] = process.argv.slice(2);
const BEAM = 4; // the library's default for whole recordings
const CHUNK = 16000 * 4 * 10; // 10 s of audio

const x = new WebAssembly.Instance(new WebAssembly.Module(readFileSync(wasmPath)), { env: { now: () => performance.now() / 1000 } }).exports;
const memory = () => new Uint8Array(x.memory.buffer);
const put = bytes => { const p = x.tinyasr_alloc(bytes.length); memory().set(bytes, p); return p; };
const cstr = s => put(Buffer.from(s + "\0", "utf8"));
const str = p => { const m = memory(); return Buffer.from(m.subarray(p, m.indexOf(0, p))).toString("utf8"); };
function checked(what, call) {
  const err = put(Buffer.alloc(512)), result = call(err, 512);
  if (!result) throw new Error(`${what}: ${str(err)}`);
  return result;
}

const load = path => { const b = readFileSync(path); return b[0] === 0x1f && b[1] === 0x8b ? gunzipSync(b) : b; }; // OhanASR isn't gzipped
const start = performance.now();
const model = load(modelPath), vad = load(vadPath);
const models = checked("model", (e, n) => x.tinyasr_load(put(model), model.length, put(vad), vad.length, e, n));
const file = checked("language", (e, n) => x.tinyasr_file_new(models, cstr(lang), BEAM, e, n));
if (hints) x.tinyasr_file_set_context(file, cstr(hints), 0, 0, 0);

const words = [];
const drain = () => { for (let p; (p = x.tinyasr_file_next(file)); ) words.push(...JSON.parse(str(p))); };
const fd = openSync(audioPath), size = fstatSync(fd).size, buffer = Buffer.alloc(CHUNK);
let done = 0, lastReport = performance.now();
while (done < size) {
  const n = readSync(fd, buffer, 0, CHUNK, done);
  const p = put(buffer.subarray(0, n));
  x.tinyasr_file_push(file, p, n >> 2);
  x.tinyasr_dealloc(p, n);
  drain();
  done += n;
  if (performance.now() - lastReport > 20000) {
    lastReport = performance.now();
    process.stderr.write(`PROGRESS ${x.tinyasr_file_position(file).toFixed(0)}\n`);
  }
}
closeSync(fd);
x.tinyasr_file_finish(file);
drain();
process.stdout.write(JSON.stringify({ words, seconds: (performance.now() - start) / 1000 }));
