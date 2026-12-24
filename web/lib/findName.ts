import type { Sketch } from "./types";
import { normalize } from "./normalize";
import { textLines } from "./segments";

export type NameMatch = { sketch: Sketch; kind: "actor" | "mention"; snippet?: string };

const SUFFIXES = new Set(["", "ին", "ի", "ից", "ով", "ում", "ը", "ն", "ներ", "ների", "ներին"]);
const WORD = /[Ա-և]+/gu;

function wordHit(name: string, text: string): boolean {
  const n = normalize(name);
  for (const w of normalize(text).match(WORD) ?? []) {
    if (w === n || (w.startsWith(n) && SUFFIXES.has(w.slice(n.length)))) return true;
  }
  return false;
}

function snippetOf(name: string, sketch: Sketch): string | undefined {
  const n = normalize(name);
  const lines = textLines(sketch.text);
  const source = lines.length ? lines : [sketch.text];
  for (const ln of source) {
    for (const w of normalize(ln).match(WORD) ?? []) {
      if (w === n || (w.startsWith(n) && SUFFIXES.has(w.slice(n.length)))) return ln;
    }
  }
  return sketch.textCommon || undefined;
}

export function findByName(name: string, all: Sketch[]): NameMatch[] {
  if (!normalize(name)) return [];
  const out: NameMatch[] = [];
  for (const s of all) {
    if (wordHit(name, s.actors.join(" ")) || wordHit(name, s.rolesNames)) {
      out.push({ sketch: s, kind: "actor" });
    } else if (wordHit(name, `${s.text} ${s.textCommon}`)) {
      out.push({ sketch: s, kind: "mention", snippet: snippetOf(name, s) });
    }
  }
  // One recording once, under the upload the site lists. A name may be typed only in the
  // text of the other upload, so that one is searched too.
  const listed = new Map(all.map((s) => [s.id, s]));
  const once = new Map<string, NameMatch>();
  for (const m of out) {
    const sketch = listed.get(m.sketch.dupOf ?? m.sketch.id) ?? m.sketch;
    const had = once.get(sketch.id);
    if (!had || (had.kind === "mention" && m.kind === "actor")) once.set(sketch.id, { ...m, sketch });
  }
  return [...once.values()].sort((a, b) => (b.sketch.viewCount ?? 0) - (a.sketch.viewCount ?? 0));
}
