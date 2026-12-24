import { describe, expect, it } from "vitest";
import { ALL, UNIQUE } from "../data";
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
    const plain = ALL.find((s) => !s.fanName)!;
    expect(displayName(plain)).toBe(plain.title);
    expect(officialTitle(plain)).toBeUndefined();
  });

  it("finds a sketch by the name a real visitor typed and got nothing for", () => {
    for (const q of ["gna frfra", "գնա ֆրֆրա"]) {
      expect(searchSketches(q, ALL, {})[0].fanName).toBe("Գնա ֆրֆրա");
    }
  }, 30_000);                          // the first search indexes the whole archive

  it("shows each recording once, in results and beside itself", () => {
    const ids = new Set(searchSketches("", ALL, {}).map((s) => s.id));
    expect(ids.size).toBe(UNIQUE.length);
    for (const s of ALL.filter((x) => x.dupOf)) {
      expect(ids.has(s.dupOf!)).toBe(true);        // the main upload is there, and is not itself marked
      expect(related(s, ALL).some((r) => r.id === s.dupOf || r.dupOf)).toBe(false);
    }
  });
});

describe("timed lines", () => {
  it("are the same lines the page would show without times", () => {
    for (const s of ALL) {
      if (s.text) expect(curatedLines(s).map((l) => l.text)).toEqual(dialogueLines(s.text));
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
