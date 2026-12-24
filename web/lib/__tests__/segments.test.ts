import { describe, it, expect } from "vitest";
import { textLines, dialogueLines, segmentsFor, matchedFirst } from "@/lib/segments";

describe("textLines", () => {
  it("splits on ';' and the Armenian full stop, trimming empties", () => {
    expect(textLines("բարև; ոնց ես։ լավ")).toEqual(["բարև", "ոնց ես", "լավ"]);
  });
  it("does not split on '-' (would mangle '1-2')", () => {
    expect(textLines("1-2 1-2")).toEqual(["1-2 1-2"]);
  });
  // Machine transcripts are newline-separated, and cards render them through
  // the same splitter as curated dialogue.
  it("splits transcript lines on newlines", () => {
    expect(textLines("ասաց գնանք տուն\nքույրս սպասում է")).toEqual(["ասաց գնանք տուն", "քույրս սպասում է"]);
  });
  it("returns [] for empty text", () => {
    expect(textLines("")).toEqual([]);
  });
});

describe("segmentsFor — multi-word", () => {
  it("marks each word when the whole phrase is not contiguous", () => {
    const [seg] = segmentsFor("ինչ պտի ասես", "պտի ինչ");
    expect(seg.matched).toBe(true);
    // sorted and non-overlapping, in text order, not query order
    expect(seg.hits).toEqual([[0, 3], [4, 7]]);
  });

  it("still prefers a contiguous match over the per-word fallback", () => {
    const [seg] = segmentsFor("ասես էդ մեկը", "ասես էդ");
    expect(seg.hits).toEqual([[0, 7]]);
  });

  it("marks a line carrying only some of the words", () => {
    const [seg] = segmentsFor("պտի գնամ", "պապա պտի ասես");
    expect(seg.matched).toBe(true);
    expect(seg.hits).toEqual([[0, 3]]);
  });

  it("leaves a line with none of the words unmarked", () => {
    const [seg] = segmentsFor("բոլորովին ուրիշ", "պապա պտի ասես");
    expect(seg.matched).toBe(false);
    expect(seg.hits).toEqual([]);
  });
});

describe("segmentsFor", () => {
  const text = "բարև ձեզ; ոնց ես ախպեր; վերջին տողը";

  it("marks nothing when there is no query", () => {
    const segs = segmentsFor(text, "");
    expect(segs).toHaveLength(3);
    expect(segs.every((s) => !s.matched && s.hits.length === 0)).toBe(true);
  });

  it("flags the matching line and gives offsets into the ORIGINAL text", () => {
    const segs = segmentsFor(text, "ախպեր");
    expect(segs.map((s) => s.matched)).toEqual([false, true, false]);
    const hit = segs[1];
    expect(hit.hits).toHaveLength(1);
    const [start, end] = hit.hits[0];
    expect(hit.text.slice(start, end)).toBe("ախպեր");
  });

  it("finds every occurrence in a line", () => {
    const segs = segmentsFor("բարև բարև բարև", "բարև");
    expect(segs[0].hits).toHaveLength(3);
  });

  it("is case-insensitive", () => {
    const segs = segmentsFor("Բարև ձեզ", "բարև");
    expect(segs[0].matched).toBe(true);
    const [start, end] = segs[0].hits[0];
    expect(segs[0].text.slice(start, end)).toBe("Բարև");
  });

  it("matches a Latin query against Armenian, without bogus offsets", () => {
    // romanize changes length, so an offset in the romanized string would not
    // map back — the line is flagged but carries no inner highlight.
    const segs = segmentsFor("բարև ձեզ", "barev");
    expect(segs[0].matched).toBe(true);
    expect(segs[0].hits).toEqual([]);
  });

  it("does not flag lines that do not match", () => {
    expect(segmentsFor(text, "ուզբեկ").every((s) => !s.matched)).toBe(true);
  });
});

describe("dialogueLines", () => {
  it("gives each marked speaker a line and keeps their punctuation", () => {
    expect(dialogueLines("-Օգնեցե՜ք, օգնեցե՜ք։ -Չքնաղ գեղեցկուհի։ Այծեմնի՞կ։ -Քաջ ասպետ")).toEqual(
      ["-Օգնեցե՜ք, օգնեցե՜ք։", "-Չքնաղ գեղեցկուհի։ Այծեմնի՞կ։", "-Քաջ ասպետ"]);
    expect(dialogueLines("-Ա; -Բ")).toEqual(["-Ա", "-Բ"]);
  });

  it("does not break on a hyphen inside a word or a range", () => {
    expect(dialogueLines("ոչ-ոք չի լսի 1-2 օր")).toEqual(["ոչ-ոք չի լսի 1-2 օր"]);
  });

  it("falls back to the search lines when nobody is marked", () => {
    expect(dialogueLines("ահա վերջ; էէհ; արա")).toEqual(["ահա վերջ", "էէհ", "արա"]);
  });
});

describe("matchedFirst", () => {
  it("floats matches up, preserving order within each group", () => {
    const segs = segmentsFor("ա; բարև; բ; բարև գ", "բարև");
    const ordered = matchedFirst(segs);
    expect(ordered.map((s) => s.text)).toEqual(["բարև", "բարև գ", "ա", "բ"]);
  });

  it("leaves order untouched when nothing matched", () => {
    const segs = segmentsFor("ա; բ; գ", "ուզբեկ");
    expect(matchedFirst(segs).map((s) => s.text)).toEqual(["ա", "բ", "գ"]);
  });
});
