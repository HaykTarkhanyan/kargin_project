import { describe, expect, it } from "vitest";
import { prepareSearch, searchReady, searchSketches } from "../search";
import type { Sketch } from "../types";

const sketch = (id: string, text: string, textCommon = "") => ({
  id, videoId: id, seq: null, title: `sketch ${id}`, url: "", thumbnail: "", text, textCommon, actors: [], actorsRaw: "",
  rolesNames: "", location: "", languages: [], lighting: "", durationSec: 60, viewCount: 1, uploadDate: "2012-01-01",
}) as Sketch;

describe("preparing the search", () => {
  it("is ready for Armenian first, then for the other scripts", async () => {
    const data = Array.from({ length: 40 }, (_, i) => sketch(String(i), i === 7 ? "գնա ֆրֆրա" : "բարև ձեզ"));
    const seen: boolean[][] = [];
    await new Promise<void>((done) => {
      prepareSearch(data, () => {
        seen.push(["գնա", "gna", "гна", "gna գնա"].map((q) => searchReady(data, q)));
        if (seen.length === 3) done();
      }, 0);
    });
    expect(seen).toEqual([[true, false, false, false], [true, true, false, true], [true, true, true, true]]);
    for (const q of ["գնա ֆրֆրա", "gna frfra", "гна фрфра", "gna ֆրֆրա"]) expect(searchSketches(q, data, {})[0]?.id).toBe("7");
  });

  it("does not match a phrase across two fields", () => {
    const data = [sketch("a", "տուն գնանք", "արի"), sketch("b", "արի տուն")];
    expect(searchSketches("արի տուն", data, {}).map((s) => s.id)[0]).toBe("b");
  });
});
