import { describe, expect, it } from "vitest";
import { ALL } from "../data";
import { clip, sketchDescription, sketchMetadata } from "../meta";
import type { Sketch } from "../types";

const base = {
  id: "abcdefghijk", videoId: "abcdefghijk", seq: 1, title: "Kargin Haghordum sketch 1", url: "", thumbnail: "",
  text: "", textCommon: "", actors: [], actorsRaw: "", rolesNames: "", location: "Այլ", languages: [], lighting: "",
  durationSec: null, viewCount: null, uploadDate: "",
} as Sketch;

describe("sketch metadata", () => {
  it("leads with the famous line, then the dialogue, then only facts", () => {
    expect(sketchDescription({ ...base, textCommon: "ոչ-ոք չի լսի", text: "-Ա։ -Բ։" })).toContain("«ոչ-ոք չի լսի»");
    expect(sketchDescription({ ...base, text: "-Օգնեցե՜ք։ -Ո՞վ ես։" })).toContain("«-Օգնեցե՜ք։ -Ո՞վ ես։»");
    expect(sketchDescription({ ...base, actors: ["Հայկո"], durationSec: 188 })).toBe("Կարգին սքեթչ · Դերասաններ՝ Հայկո · տևողությունը՝ 3:08");
    expect(sketchDescription(base)).toBe("Կարգին սքեթչ");
  });

  it("never uses the machine transcript, which needs its warning label", () => {
    const s = { ...base, transcript: { text: "սխալ բառեր", source: "batch_reupload", events: 1, armenianChars: 9, novelty: 1 } } as Sketch;
    expect(sketchDescription(s)).not.toContain("սխալ");
  });

  it("cuts on a word boundary", () => {
    expect(clip("մեկ երկու երեք չորս", 14)).toBe("մեկ երկու…");
    expect(clip("կարճ", 14)).toBe("կարճ");
  });

  it("gives every real sketch its own title, picture and a short description", () => {
    const all = ALL.map(sketchMetadata);
    expect(all.every((m) => String(m.description).length <= 200)).toBe(true);
    expect(new Set(ALL.map((s, i) => `${s.id} ${JSON.stringify(all[i].openGraph)}`)).size).toBe(ALL.length);
    expect(JSON.stringify(all[0].openGraph)).toContain(`/vi/${ALL[0].videoId}/hqdefault.jpg`);
  });
});
