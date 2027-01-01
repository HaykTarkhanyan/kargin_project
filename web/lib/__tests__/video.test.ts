import { describe, expect, it } from "vitest";
import { ALL } from "../data";
import { videoData } from "../video";

describe("video data for search engines", () => {
  const all = ALL.filter((s) => !s.dupOf).map(videoData);

  it("has what Google requires: a name of its own, a picture, and the moment with its time zone", () => {
    expect(new Set(all.map((v) => v.name)).size).toBe(all.length);
    expect(all.every((v) => v.thumbnailUrl[0].startsWith("https://img.youtube.com/vi/"))).toBe(true);
    // a sketch added later may have the day alone until fetch_upload_times.py has run; never anything else
    expect(all.filter((v) => !/^\d{4}-\d\d-\d\d(T\d\d:\d\d:\d\dZ)?$/.test(v.uploadDate)).map((v) => v.url)).toEqual([]);
    expect(all.filter((v) => v.uploadDate.endsWith("Z")).length).toBeGreaterThan(all.length * 0.9);
  });

  it("writes lengths the ISO way and names the player that stands on the page", () => {
    const s = ALL.find((x) => x.id === "2311QdBFp4o")!;
    expect(videoData(s)).toMatchObject({ duration: "PT1M28S", embedUrl: "https://www.youtube.com/embed/2311QdBFp4o", creator: { name: "KarginTV" } });
  });
});
