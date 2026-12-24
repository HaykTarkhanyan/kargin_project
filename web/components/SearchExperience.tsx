"use client";
import { Suspense, useCallback, useEffect, useMemo, useReducer, useRef, useState, type ReactNode } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { prepareSearch, searchReady, searchSketches, type Filters, type SortKey } from "@/lib/search";
import type { Facets } from "@/lib/facets";
import { fromParams, toParams, type SearchState } from "@/lib/searchUrl";
import { useSketches } from "@/lib/useSketches";
import { logEvent } from "@/lib/log";
import { HEARTS_CHANGED, moveHearts, readHearts } from "@/lib/hearts";
import Hero from "./Hero";
import HeroFilters, { activeFilters as active, without } from "./HeroFilters";
import SketchCard from "./SketchCard";
import FeedbackBox from "./FeedbackBox";

const PAGE = 48;
/** A search is logged once typing has rested this long, not at every letter on the way. */
const LOG_AFTER_MS = 1500;

export interface HomeProps {
  /** The first screen of cards, rendered at build time: visible before any data arrives. */
  children: ReactNode;
  facets: Facets;
  total: number;
  withDialogue: number;
  totalViews: number;
  totalHours: number;
  /** Searches that are known to find something, for when one does not. */
  suggestions: string[];
}

/**
 * Reports the address bar. On its own because useSearchParams makes everything inside its
 * Suspense boundary wait for the browser, and the cards must be in the page's HTML.
 */
function UrlWatcher({ onChange }: { onChange: (raw: string) => void }) {
  const raw = useSearchParams().toString();
  useEffect(() => onChange(raw), [raw, onChange]);
  return null;
}

/** Where a search was when a link was followed, so "back" returns to the same place in it. */
let left: { params: string; limit: number; y: number } | null = null;
let backAt = 0;
if (typeof window !== "undefined") window.addEventListener("popstate", () => { backAt = Date.now(); });

export default function SearchExperience({ children, facets, total, withDialogue, totalViews, totalHours, suggestions }: HomeProps) {
  const { sketches, failed, retry } = useSketches();
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [filters, setFilters] = useState<Filters>({});
  const [sort, setSort] = useState<SortKey>("views");
  const [limit, setLimit] = useState(PAGE);
  const [, indexed] = useReducer((n: number) => n + 1, 0);
  useEffect(() => {
    if (!sketches) return;
    moveHearts(sketches);
    return prepareSearch(sketches, indexed);
  }, [sketches]);

  // The search lives in the address bar: it can be sent to someone, and "back" from a
  // sketch returns to it. Only something the visitor does writes it (`change`), a moment
  // later so typing doesn't write every letter; only the router moving reads it (`onUrl`).
  const wanted = useRef<SearchState>({ q: "", filters: {}, sort: "views" });
  const written = useRef<string | null>(null);       // the address as either side last left it
  const read = useRef(false);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const commit = useCallback(() => {
    if (timer.current === undefined) return;
    clearTimeout(timer.current);
    timer.current = undefined;
    setDebouncedQuery(wanted.current.q);
    const params = toParams(wanted.current);
    if (params === written.current) return;
    written.current = params;
    window.history.replaceState(null, "", params ? `/?${params}` : "/");
  }, []);
  const change = useCallback((next: Partial<SearchState>) => {
    wanted.current = { ...wanted.current, ...next };
    setQuery(wanted.current.q);
    setFilters(wanted.current.filters);
    setSort(wanted.current.sort);
    setLimit(PAGE);
    clearTimeout(timer.current);
    timer.current = setTimeout(commit, next.q === undefined ? 0 : 180);
  }, [commit]);
  const onUrl = useCallback((raw: string) => {
    document.documentElement.classList.remove("searching");
    const next = fromParams(raw);
    const params = toParams(next);
    const first = !read.current;
    read.current = true;
    if (params === written.current) return;            // our own update, coming back
    if (first && timer.current !== undefined) return;  // typed while the page was still loading
    clearTimeout(timer.current);
    timer.current = undefined;
    written.current = params;
    wanted.current = next;
    setQuery(next.q);
    setDebouncedQuery(next.q);
    setFilters(next.filters);
    setSort(next.sort);
    const back = left?.params === params && Date.now() - backAt < 3000 ? left : null;
    setLimit(back?.limit ?? PAGE);
    // two frames: the cards have to be there before the page is tall enough to scroll
    if (back) requestAnimationFrame(() => requestAnimationFrame(() => window.scrollTo(0, back.y)));
  }, []);
  const limitNow = useRef(limit);
  useEffect(() => { limitNow.current = limit; }, [limit]);
  useEffect(() => {
    // Before the router sees the click: a write after it would cancel the navigation.
    const leaving = (e: MouseEvent) => {
      if (!(e.target instanceof Element) || !e.target.closest("a[href]")) return;
      commit();
      left = { params: written.current ?? "", limit: limitNow.current, y: window.scrollY };
    };
    const moved = () => { clearTimeout(timer.current); timer.current = undefined; };
    document.addEventListener("click", leaving, true);
    window.addEventListener("popstate", moved);
    return () => {
      document.removeEventListener("click", leaving, true);
      window.removeEventListener("popstate", moved);
      moved();
    };
  }, [commit]);

  // The visitor's own hearts, so the button is worth pressing: without somewhere
  // to see them back, hearting is a gesture into the void. Read after mount —
  // localStorage does not exist while this page is being exported.
  const [hearts, setHearts] = useState<Set<string>>(new Set());
  const [onlyHearts, setOnlyHearts] = useState(false);
  useEffect(() => {
    const sync = () => setHearts(readHearts());
    sync();
    window.addEventListener(HEARTS_CHANGED, sync);
    return () => window.removeEventListener(HEARTS_CHANGED, sync);
  }, []);

  // a list without words needs no index
  const searchable = !!sketches && (!debouncedQuery.trim() || searchReady(sketches, debouncedQuery));
  const found = useMemo(
    () => (searchable ? searchSketches(debouncedQuery, sketches!, filters, sort) : null),
    [searchable, sketches, debouncedQuery, filters, sort],
  );
  const results = useMemo(
    () => (found && onlyHearts ? found.filter((s) => hearts.has(s.id)) : found),
    [found, onlyHearts, hearts],
  );
  const chips = active(filters);
  const activeFilters = chips.length;
  const searching = debouncedQuery.trim() !== "" || activeFilters > 0;
  /** Nothing asked for: the list the build-time cards are the start of. */
  const plain = !searching && sort === "views" && !onlyHearts;
  const untouched = plain && limit === PAGE;

  // Usage logging (a no-op unless the build names a Firebase project). A search is logged
  // when typing rests, or when the visitor leaves the page with it on screen.
  const pending = useRef<(() => void) | null>(null);
  const resultCount = results?.length;
  const countNow = useRef(resultCount);
  useEffect(() => { countNow.current = resultCount; }, [resultCount]);
  useEffect(() => {
    const q = debouncedQuery.trim();
    pending.current = null;
    if (!q || !searchable) return;
    const send = () => {
      pending.current = null;
      logEvent("search", { query: q, mode: "exact", resultCount: countNow.current, source: "home" });
    };
    pending.current = send;
    const t = setTimeout(send, LOG_AFTER_MS);
    return () => clearTimeout(t);
  }, [debouncedQuery, searchable]);
  useEffect(() => {
    // capture: ahead of the log's own listener, which sends what is queued by then
    const hidden = () => { if (document.visibilityState === "hidden") pending.current?.(); };
    document.addEventListener("visibilitychange", hidden, true);
    return () => {
      document.removeEventListener("visibilitychange", hidden, true);
      pending.current?.();
    };
  }, []);
  useEffect(() => {
    if (activeFilters > 0 && resultCount !== undefined) logEvent("filter", { filters, resultCount, source: "home" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters, sketches]);

  const type = (q: string) => change({ q });
  const count = plain ? total : results?.length;

  return (
    <>
      <Suspense fallback={null}><UrlWatcher onChange={onUrl} /></Suspense>
      <section className="grid grid-cols-1 gap-4 border-b-2 border-ink px-4 py-6 sm:gap-6 sm:px-8 sm:py-12 lg:grid-cols-[1fr_320px]">
        <Hero total={total} withDialogue={withDialogue} totalViews={totalViews} totalHours={totalHours}
          onSearch={type} query={query} busy={query.trim() !== ""} />
        <HeroFilters facets={facets} filters={filters} setFilters={(f) => change({ filters: f })} />
      </section>
      <main className="first-view px-4 py-6 sm:px-8">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3 sm:mb-6">
          <div className="whitespace-nowrap font-display text-xl sm:text-2xl" aria-live="polite">
            {count === undefined
              ? <span className="text-muted">Փնտրում ենք…</span>
              : <><span className="text-kred">{count}</span> ԱՐԴՅՈՒՆՔ</>}
          </div>
          {/* Only once there is something to filter to — an empty "my hearts"
              button advertises a list that does not exist yet. */}
          {hearts.size > 0 && (
            <button onClick={() => { setOnlyHearts((v) => !v); setLimit(PAGE); }}
              aria-pressed={onlyHearts}
              className={`min-h-11 rounded-full border-2 border-ink px-4 text-sm font-bold ${onlyHearts ? "bg-kred text-white" : "bg-surface"}`}>
              ❤️ Իմ սիրածները ({hearts.size})
            </button>
          )}
          <select value={sort} aria-label="Դասավորել" onChange={(e) => change({ sort: e.target.value as SortKey })}
            className="k-border min-h-11 min-w-0 rounded-lg bg-surface px-3 py-2 text-sm font-bold">
            <option value="views">Ըստ դիտումների</option><option value="newest">Ամենանորը</option><option value="random">Պատահական</option>
          </select>
        </div>
        {chips.length > 0 && (
          <div className="mb-5 flex flex-wrap gap-2">
            {chips.map(({ key, value, label }) => (
              <button key={key + value} onClick={() => change({ filters: without(filters, key, value) })} aria-label={`Հանել զտիչը՝ ${label}`}
                className="min-h-9 rounded-full border-2 border-ink bg-kblue px-3 text-xs font-bold text-white">{label} <span aria-hidden>✕</span></button>
            ))}
            <button onClick={() => change({ filters: {} })} className="min-h-9 px-2 text-xs font-bold underline">Մաքրել զտիչները</button>
          </div>
        )}
        {untouched
          ? <>
              {children}
              {total > PAGE && <More left={total - PAGE} onClick={() => setLimit(PAGE * 2)} />}
            </>
          : plain && !results
          ? <>{/* asked for more before the archive arrived: keep what is on screen */}
              {children}
              <Loading failed={failed} retry={retry} />
            </>
          : !results
          ? <Loading failed={failed} retry={retry} />
          : results.length === 0 && onlyHearts
          ? <div className="k-border mx-auto max-w-xl rounded-lg bg-card p-6 text-center sm:p-10">
              {/* Not a failed search — their hearts simply do not match this
                  query, and offering to report a missing sketch here is noise. */}
              <p className="text-muted">Այս որոնման մեջ սիրածներիցդ ոչ մեկը չկա։</p>
              <button onClick={() => setOnlyHearts(false)}
                className="k-border mt-4 min-h-11 rounded-lg bg-surface px-5 text-sm font-bold">
                Ցույց տալ բոլորը
              </button>
            </div>
          : results.length === 0
          ? <div className="k-border mx-auto max-w-xl rounded-lg bg-card p-6 text-center sm:p-10">
              <p className="text-muted">Արդյունք չկա։ Փորձիր ավելի քիչ բառ{activeFilters > 0 ? " կամ մաքրիր զտիչները" : ""}։</p>
              {activeFilters > 0 && (
                <button onClick={() => change({ filters: {} })} className="k-border mt-4 min-h-11 rounded-lg bg-surface px-5 text-sm font-bold">Մաքրել զտիչները</button>
              )}
              <div className="mt-5 text-xs font-bold uppercase tracking-widest text-muted">Կամ՝ սրանցից մեկը</div>
              <div className="mt-2 flex flex-wrap justify-center gap-2">
                {suggestions.map((s) => (
                  <button key={s} onClick={() => change({ q: s, filters: {} })}
                    className="min-h-9 rounded-full border-2 border-ink bg-surface px-3 text-xs font-bold hover:bg-ink hover:text-paper">{s}</button>
                ))}
                <Link href="/collections" className="inline-flex min-h-9 items-center rounded-full border-2 border-ink bg-korange px-3 text-xs font-bold">Հավաքածուներ</Link>
              </div>
              {/* The moment a report is worth most: they looked, and we failed. */}
              <div className="mt-6 border-t-2 border-ink/15 pt-4 text-left">
                <FeedbackBox kind="missing" query={debouncedQuery} source="home-empty"
                  prompt="Գիտե՞ս՝ որ սքեթչն է։ Նկարագրիր, ու կավելացնենք։" label="Գրիր մեզ" />
              </div>
            </div>
          : <>
              <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                {results.slice(0, limit).map((s) => <SketchCard key={s.id} sketch={s} query={debouncedQuery} />)}
              </div>
              {results.length > limit && <More left={results.length - limit} onClick={() => setLimit((l) => l + PAGE)} />}
            </>}
      </main>
    </>
  );
}

function Loading({ failed, retry }: { failed: boolean; retry: () => void }) {
  return (
    <div className="k-border mx-auto mt-8 max-w-xl rounded-lg bg-card p-6 text-center first:mt-0 sm:p-10" role="status">
      <p className="text-muted">{failed ? "Արխիվը չբեռնվեց։ Ստուգիր ինտերնետը և նորից փորձիր։" : "Բեռնում ենք արխիվը…"}</p>
      {failed && <button onClick={retry} className="k-border mt-4 min-h-11 rounded-lg bg-surface px-5 text-sm font-bold">Նորից փորձել</button>}
    </div>
  );
}

function More({ left, onClick }: { left: number; onClick: () => void }) {
  return (
    <div className="mt-8 flex justify-center">
      <button onClick={onClick} className="k-border k-shadow rounded-lg bg-korange px-6 py-3 font-bold">Բեռնել ևս ({left})</button>
    </div>
  );
}
