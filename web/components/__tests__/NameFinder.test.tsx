import { act, fireEvent, render, screen } from "@testing-library/react";
import { renderToString } from "react-dom/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import NameFinder from "../NameFinder";

let params: string | null = "";
const never = new Promise<never>(() => {});
vi.mock("next/navigation", () => ({
  useSearchParams: () => {
    if (params === null) throw never;   // at build time the address is not known yet
    return new URLSearchParams(params);
  },
}));
vi.mock("@/lib/useSketches", () => ({ useSketches: () => ({ sketches: null, failed: false, retry: () => {} }) }));

describe("NameFinder", () => {
  beforeEach(() => { params = ""; });

  it("has its heading, its explanation and the names in the HTML, before any script runs", () => {
    params = null;
    const html = renderToString(<NameFinder />);
    expect(html.match(/<h1/g)).toHaveLength(1);
    expect(html).toContain("քո անունը");
    expect(html).toContain("Որ սքեթչներում է հնչում քո անունը");
    expect(html).toContain(">Հայկո</button>");
    expect(html).not.toContain("Բեռնում…");
  });

  it("starts with the name from the address", async () => {
    params = "name=Գագ";
    await act(async () => { render(<NameFinder />); });
    expect(screen.getByLabelText("Անուն")).toHaveValue("Գագ");
  });

  it("keeps what is typed, and a chip replaces it", async () => {
    await act(async () => { render(<NameFinder />); });
    fireEvent.change(screen.getByLabelText("Անուն"), { target: { value: "Վար" } });
    expect(screen.getByLabelText("Անուն")).toHaveValue("Վար");
    fireEvent.click(screen.getByRole("button", { name: "Մկո" }));
    expect(screen.getByLabelText("Անուն")).toHaveValue("Մկո");
  });
});
