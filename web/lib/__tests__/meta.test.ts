import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import sitemap from "@/app/sitemap";
import CARDS from "../cards.json";
import { ALL } from "../data";
import { clip, pageMetadata, pageName, shareCard, sketchDescription, sketchMetadata } from "../meta";
import { allCollections } from "../collections";
import { SITE_ORIGIN } from "../site";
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
    expect(sketchDescription({ ...base, actors: ["Հայկո"], durationSec: 188 })).toBe("Kargin Haghordum sketch 1. Կարգին սքեթչ · Դերասաններ՝ Հայկո · տևողությունը՝ 3:08");
    expect(sketchDescription(base)).toBe("Kargin Haghordum sketch 1. Կարգին սքեթչ");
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

describe("names where several sketches share one", () => {
  const main = ALL.filter((s) => !s.dupOf);
  it("gives every page its own title and description", () => {
    const titles = [...main.map(pageName), ...allCollections().map((c) => c.name)];
    expect(titles.filter((t, i) => titles.indexOf(t) !== i)).toEqual([]);
    const texts = main.map(sketchDescription);
    expect(texts.filter((t, i) => texts.indexOf(t) !== i)).toEqual([]);
  });

  it("keeps the fans' name and adds ours, or the programme", () => {
    const named = (id: string) => pageName(ALL.find((s) => s.id === id)!);
    expect(named("3vQB7zlYtco")).toBe("Դպրոցում. Պյութագորասի թեորեմը");
    expect(named("swVyNTGW6SY")).toBe("Ձկնորսություն (Կարգին Կասետ 5)");
    expect(pageName({ ...base, fanName: "Միայն մեկն է այսպես" })).toBe("Միայն մեկն է այսպես");
  });
});

describe("share pictures of the other pages", () => {
  it("has the file behind every card, and no file twice", () => {
    const files = Object.values(CARDS);
    expect(new Set(files).size).toBe(files.length);
    expect(files.filter((f) => !existsSync(`public/og/${f}`))).toEqual([]);
  });

  it("gives every page of the sitemap a picture, and actors, collections and sections their own", () => {
    const paths = sitemap().map((p) => p.url.slice(SITE_ORIGIN.length)).filter((p) => !p.startsWith("/sketch/"));
    const urls = paths.map((p) => shareCard(p).url);
    expect(urls.every((u) => existsSync(`public${u}`))).toBe(true);
    // a page added later may borrow the archive's picture until somebody runs build_share_cards.py
    expect(new Set(urls).size).toBeGreaterThanOrEqual(Object.keys(CARDS).length);
    expect(shareCard("/actor/Նոր/").url).toBe(shareCard("/").url);
    expect(JSON.stringify(pageMetadata("Մկո", "x", `/actor/${encodeURIComponent("Մկո")}/`))).toContain("/og/actor-mko.jpg");
  });
});
