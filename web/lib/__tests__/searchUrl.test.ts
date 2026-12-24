import { describe, expect, it } from "vitest";
import { fromParams, toParams } from "../searchUrl";

describe("search in the address bar", () => {
  it("survives a round trip", () => {
    const s = { q: "ուր է, ապեր", filters: { location: ["Տուն"], actors: ["Հայկո", "Մկո"] }, sort: "newest" as const };
    expect(fromParams(toParams(s))).toEqual(s);
  });
  it("is empty when nothing was asked", () => {
    expect(toParams({ q: "  ", filters: {}, sort: "views" })).toBe("");
  });
  it("reads the links other pages already use and ignores nonsense", () => {
    expect(fromParams("actor=%D5%84%D5%AF%D5%B8").filters.actors).toEqual(["Մկո"]);
    expect(fromParams("sort=drop&location=").sort).toBe("views");
    expect(fromParams("sort=drop&location=").filters).toEqual({});
  });
});
