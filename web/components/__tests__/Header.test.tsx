import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

let path = "/";
vi.mock("next/navigation", () => ({ usePathname: () => path }));
import Header from "../Header";

describe("Header", () => {
  it("marks where the visitor is, also one level down", () => {
    path = "/collections/tv/";
    render(<Header />);
    expect(screen.getByRole("link", { name: "Հավաքածուներ" })).toHaveAttribute("aria-current", "page");
    expect(screen.getByRole("link", { name: "Որոնել" })).not.toHaveAttribute("aria-current");
  });

  it("closes the menu on Escape and on a click elsewhere", () => {
    path = "/";
    const { container } = render(<Header />);
    const more = container.querySelector("details")!;
    more.open = true;
    fireEvent.keyDown(document, { key: "Escape" });
    expect(more.open).toBe(false);
    more.open = true;
    fireEvent.click(more.querySelector("summary")!);        // its own click is the browser's to handle
    fireEvent.click(document.body);
    expect(more.open).toBe(false);
  });
});
