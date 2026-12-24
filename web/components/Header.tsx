"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import ThemeToggle from "./ThemeToggle";

type Item = readonly [href: string, label: string];
/** Things to do with the archive. Always in the bar on a wide screen. */
const MAIN: Item[] = [
  ["/", "Որոնել"], ["/collections", "Հավաքածուներ"], ["/random", "Պատահական"],
  ["/find-my-name", "Իմ անունը"], ["/quizzes", "Քուիզ"], ["/songs", "Երաժշտություն"],
];
/** Things to read about it. */
const MORE: Item[] = [
  ["/soundboard", "Ֆրազներ"], ["/stats", "Վիճակագրություն"], ["/data", "Տվյալներ"],
  ["/changelog", "Նորություններ"], ["/about", "Մասին"],
];

/** The page itself or one below it: a collection is under "Հավաքածուներ". */
const isHere = (path: string, href: string) =>
  href === "/" ? path === "/" : path === href || path.startsWith(`${href}/`);

function More({ path }: { path: string }) {
  const box = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const close = (e: Event) => {
      if (!box.current?.open) return;
      if (e instanceof KeyboardEvent ? e.key === "Escape" : !box.current.contains(e.target as Node)) box.current.open = false;
    };
    document.addEventListener("click", close);
    document.addEventListener("keydown", close);
    return () => { document.removeEventListener("click", close); document.removeEventListener("keydown", close); };
  }, []);
  const here = MORE.some(([href]) => isHere(path, href));
  return (
    <details ref={box} className="group relative">
      <summary className={`cursor-pointer select-none list-none whitespace-nowrap hover:opacity-100 [&::-webkit-details-marker]:hidden ${here ? "font-extrabold" : "opacity-70"}`}>
        Ավելին <span aria-hidden className="inline-block text-[10px] transition-transform group-open:rotate-180">▾</span>
      </summary>
      <div className="k-border k-shadow absolute right-0 top-full mt-3 flex min-w-48 flex-col overflow-hidden rounded-lg bg-surface">
        {MORE.map(([href, label]) => (
          <Link key={href} href={href} aria-current={isHere(path, href) ? "page" : undefined}
            onClick={() => { if (box.current) box.current.open = false; }}
            className="px-4 py-2.5 hover:bg-paper2 aria-[current]:font-extrabold aria-[current]:text-kred">{label}</Link>
        ))}
      </div>
    </details>
  );
}

export default function Header() {
  const [open, setOpen] = useState(false);
  const path = usePathname() ?? "/";
  return (
    <header className="sticky top-0 z-10 border-b-2 border-ink bg-paper">
      <div className="flex items-center justify-between px-4 py-4 sm:px-8">
        {/* -my-2 keeps the bar the same height while the padding grows the tap area */}
        <Link href="/" className="-my-2 flex items-baseline gap-2 py-2 text-xl font-extrabold tracking-wide">
          ԿԱՐԳԻՆ<span className="rounded bg-kred px-2 py-0.5 text-[9px] font-extrabold tracking-[0.26em] text-white">ARCHIVE</span>
        </Link>
        <div className="flex items-center gap-3">
          {/* Six labels and "more" need ~640px; eleven needed 1052 and only fitted from xl up. */}
          <nav className="mr-2 hidden items-baseline gap-5 text-sm font-semibold lg:flex">
            {MAIN.map(([href, label]) => (
              <Link key={href} href={href} aria-current={isHere(path, href) ? "page" : undefined}
                className="whitespace-nowrap opacity-70 hover:opacity-100 aria-[current]:font-extrabold aria-[current]:opacity-100 aria-[current]:underline aria-[current]:decoration-kred aria-[current]:decoration-[3px] aria-[current]:underline-offset-[6px]">{label}</Link>
            ))}
            <More path={path} />
          </nav>
          <ThemeToggle />
          <button
            className="flex h-11 w-11 flex-col items-center justify-center gap-1.5 lg:hidden"
            onClick={() => setOpen((o) => !o)}
            aria-label="Ցանկ"
            aria-expanded={open}
          >
            <span className={`block h-0.5 w-6 bg-ink transition-transform ${open ? "translate-y-2 rotate-45" : ""}`} />
            <span className={`block h-0.5 w-6 bg-ink transition-opacity ${open ? "opacity-0" : ""}`} />
            <span className={`block h-0.5 w-6 bg-ink transition-transform ${open ? "-translate-y-2 -rotate-45" : ""}`} />
          </button>
        </div>
      </div>
      {open && (
        <nav className="grid grid-cols-2 border-t-2 border-ink bg-paper lg:hidden">
          {[...MAIN, ...MORE].map(([href, label]) => (
            <Link
              key={href}
              href={href}
              aria-current={isHere(path, href) ? "page" : undefined}
              onClick={() => setOpen(false)}
              className="flex min-h-12 items-center border-b border-ink/20 px-4 text-sm font-semibold odd:border-r hover:bg-paper2 aria-[current]:font-extrabold aria-[current]:text-kred"
            >
              {label}
            </Link>
          ))}
        </nav>
      )}
    </header>
  );
}
