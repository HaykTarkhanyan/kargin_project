import { describe, expect, it } from "vitest";
import { ALL, UNIQUE } from "../data";
import { findByName } from "../findName";
import { curatedLines, transcriptLines } from "../lines";
import { related } from "../related";
import { searchSketches } from "../search";
import { dialogueLines } from "../segments";
import { displayName, officialTitle } from "../title";

describe("fan names and second uploads", () => {
  it("leads with the fan name and keeps the official title beside it", () => {
    const named = ALL.find((s) => s.fanName)!;
    expect(displayName(named)).toBe(named.fanName);
    expect(officialTitle(named)).toBe(named.title);
    const ai = ALL.find((s) => s.aiTitle)!;                          // only where no fan named it
    expect([ai.fanName, displayName(ai)]).toEqual([undefined, ai.aiTitle]);
    const plain = ALL.find((s) => !s.fanName && !s.aiTitle)!;
    expect(displayName(plain)).toBe(plain.title);
    expect(officialTitle(plain)).toBeUndefined();
  });

  it("finds a sketch by the name a real visitor typed and got nothing for", () => {
    for (const q of ["gna frfra", "գնա ֆրֆրա"]) {
      expect(searchSketches(q, ALL, {})[0].fanName).toBe("Գնա ֆրֆրա");
    }
  }, 30_000);                          // the first search indexes the whole archive

  it("finds a hidden upload's own title, through the upload that is listed", () => {
    const hidden = ALL.find((s) => s.title === "Kargin Haghordum sketch 107 (Hayko Mko)")!;
    expect(hidden.dupOf).toBeTruthy();
    expect(searchSketches(hidden.title, ALL, {})[0].id).toBe(hidden.dupOf);
  }, 30_000);

  it("finds a name typed only in a hidden upload's dialogue", () => {
    const ids = findByName("Այծեմնիկ", ALL).map((m) => m.sketch.id);
    expect(ids.length).toBeGreaterThan(0);
    expect(ids.every((id) => UNIQUE.some((s) => s.id === id))).toBe(true);
  });

  it("shows each recording once, in results and beside itself", () => {
    const ids = new Set(searchSketches("", ALL, {}).map((s) => s.id));
    expect(ids.size).toBe(UNIQUE.length);
    for (const s of ALL.filter((x) => x.dupOf)) {
      expect(ids.has(s.dupOf!)).toBe(true);        // the main upload is there, and is not itself marked
      expect(related(s, ALL).some((r) => r.id === s.dupOf || r.dupOf)).toBe(false);
    }
  });
});

describe("sketches from fan channels", () => {
  const whisky = ALL.find((s) => s.title === "Կարգին Կասետ 3 - Վիսկիի գինը")!;
  it("show their name, the programme and the channel", () => {
    expect([displayName(whisky), officialTitle(whisky), whisky.uploader]).toEqual(["Վիսկիի գինը", "Կարգին Կասետ 3", "Archi - V"]);
  });
  it("suggest others from the same tape", () => {
    expect(related(whisky, ALL).map(officialTitle)).toEqual(Array(6).fill("Կարգին Կասետ 3"));
  });
});

describe("videos that are several sketches", () => {
  const episodes = ALL.filter((s) => s.contains);
  it("list real, listed sketches, in order and inside the video", () => {
    expect(episodes.length).toBeGreaterThan(0);
    for (const e of episodes) {
      const at = e.contains!.map((c) => c.start);
      expect(at).toEqual([...at].sort((a, b) => a - b));
      expect(at[at.length - 1]).toBeLessThan(e.durationSec!);
      for (const c of e.contains!) expect(UNIQUE.some((s) => s.id === c.id && s.id !== e.id)).toBe(true);
    }
  });
  it("are not suggested as similar to a single sketch", () => {
    for (const s of UNIQUE.slice(0, 150)) expect(related(s, ALL).some((r) => r.contains)).toBe(false);
  });
});

describe("timed lines", () => {
  it("are the same lines the page would show without times", () => {
    for (const s of ALL) {
      const shown = curatedLines(s).map((l) => l.text), plain = dialogueLines(s.text);
      // A dialogue typed as one block is cut into lines (timing.py, split_block): more lines, the same words.
      const words = (lines: string[]) => lines.join("").replace(/[\s;։]/g, "");
      if (s.text && plain.length <= 2 && shown.length > plain.length) expect(words(shown)).toBe(words(plain));
      else if (s.text) expect(shown).toEqual(plain);
      if (s.transcript) expect(transcriptLines(s).map((l) => l.text)).toEqual(s.transcript.text.split("\n").filter(Boolean));
    }
  });
  it("run forward and stay inside the video", () => {
    for (const s of ALL) {
      const at = curatedLines(s).flatMap((l) => (l.at === undefined ? [] : [l.at]));
      expect(at).toEqual([...at].sort((a, b) => a - b));
      if (at.length && s.durationSec) expect(at[at.length - 1]).toBeLessThanOrEqual(s.durationSec);
    }
  });
});
