import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { Sketch } from "@/lib/types";

let params = "";
vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams(params) }));

const sketch = (id: string, over: Partial<Sketch>) => ({
  id, videoId: id, seq: null, title: `Kargin Haghordum sketch ${id}`, url: "", thumbnail: "", text: "", textCommon: "",
  actors: [], actorsRaw: "", rolesNames: "", location: "Այլ", languages: [], lighting: "", durationSec: 60, viewCount: 1,
  uploadDate: "2012-01-01", ...over,
}) as Sketch;
const DATA = [sketch("a", { text: "բարև ձեզ" }), sketch("b", { text: "ցտեսություն", actors: ["Մկո"] })];

async function mount(ok = true, total = 2) {
  vi.resetModules();
  vi.stubGlobal("fetch", vi.fn(async () => ({ ok, status: ok ? 200 : 503, json: async () => DATA })));
  const { default: SearchExperience } = await import("../SearchExperience");
  await act(async () => {
    render(
      <SearchExperience facets={{ location: {}, actors: { Մկո: 1 }, language: {}, topics: {}, series: {} }} total={total} withDialogue={2}
        totalViews={2} totalHours={1} suggestions={["Գնա ֆրֆրա"]}>
        <p>first cards</p>
      </SearchExperience>,
    );
  });
}

describe("SearchExperience", () => {
  beforeEach(() => {
    params = "";
    window.history.replaceState(null, "", "/");
    vi.stubGlobal("matchMedia", () => ({ matches: false }));      // jsdom has none
  });

  it("shows the build-time cards until something is asked, then the results", async () => {
    await mount();
    expect(screen.getByText("first cards")).toBeInTheDocument();
    fireEvent.change(screen.getByRole("searchbox"), { target: { value: "բարև" } });
    await waitFor(() => expect(screen.queryByText("first cards")).toBeNull());
    expect(screen.getByText("Kargin Haghordum sketch a")).toBeInTheDocument();
    expect(new URLSearchParams(window.location.search).get("q")).toBe("բարև");
  });

  it("opens a shared search", async () => {
    params = "q=ցտեսություն&actor=Մկո";
    await mount();
    await waitFor(() => expect(screen.getByText("Kargin Haghordum sketch b")).toBeInTheDocument());
    expect(screen.getByRole("searchbox")).toHaveValue("ցտեսություն");
  });

  it("never writes over the address it was opened with", async () => {
    params = "actor=Մկո";
    window.history.replaceState(null, "", "/?actor=Մկո");
    const write = vi.spyOn(window.history, "replaceState");
    await mount();
    await waitFor(() => expect(screen.getByText("Kargin Haghordum sketch b")).toBeInTheDocument());
    await act(() => new Promise((r) => setTimeout(r, 250)));
    expect(write).not.toHaveBeenCalled();
    write.mockRestore();
  });

  it("writes a pending search before a link is followed, not after", async () => {
    await mount();
    fireEvent.change(screen.getByRole("searchbox"), { target: { value: "բարև" } });
    expect(window.location.search).toBe("");
    const link = document.body.appendChild(Object.assign(document.createElement("a"), { href: "#x" }));
    fireEvent.click(link);
    expect(new URLSearchParams(window.location.search).get("q")).toBe("բարև");
    link.remove();
  });

  it("shows every active filter, frequent or not, and takes it off", async () => {
    params = "actor=Անհայտ&topic=doctor";
    await mount();
    fireEvent.click(await screen.findByRole("button", { name: /Հանել զտիչը՝ Անհայտ/ }));
    await waitFor(() => expect(new URLSearchParams(window.location.search).getAll("actor")).toEqual([]));
    expect(new URLSearchParams(window.location.search).get("topic")).toBe("doctor");
  });

  it("keeps the first cards when more is asked for before the archive arrives", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    await mount(false, 100);
    fireEvent.click(screen.getByRole("button", { name: /Բեռնել ևս/ }));
    expect(screen.getByText("first cards")).toBeInTheDocument();
    expect(screen.getByText("Նորից փորձել")).toBeInTheDocument();
  });

  it("offers names that work when nothing is found", async () => {
    params = "q=qqqzzzxyw";
    await mount();
    await waitFor(() => expect(screen.getByText("Գնա ֆրֆրա")).toBeInTheDocument());
  });

  it("says so and offers a retry when the archive does not load", async () => {
    params = "q=բարև";
    vi.spyOn(console, "error").mockImplementation(() => {});
    await mount(false);
    await waitFor(() => expect(screen.getByText("Նորից փորձել")).toBeInTheDocument());
  });
});
