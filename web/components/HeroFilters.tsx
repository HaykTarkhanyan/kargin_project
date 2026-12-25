"use client";
import type { Facets } from "@/lib/facets";
import { sortedEntries } from "@/lib/facets";
import type { Filters } from "@/lib/search";
import { seriesLabel, topicLabel } from "@/lib/topics";

type Key = "location" | "actors" | "language" | "topics" | "series";
const KEYS: Key[] = ["series", "topics", "location", "actors", "language"];

/** Every chosen value, so all of them can be shown and taken off, frequent or not. */
export const activeFilters = (f: Filters) =>
  KEYS.flatMap((key) => (f[key] ?? []).map((value) => ({ key, value, label: key === "topics" ? topicLabel(value) : key === "series" ? seriesLabel(value) : value })));

export const without = (f: Filters, key: Key, value: string): Filters => ({ ...f, [key]: f[key]?.filter((x) => x !== value) });

/** The most frequent values, plus any chosen one that is not among them. */
function choices(counts: Record<string, number>, chosen: string[] = [], n = Infinity): [string, number][] {
  const all = sortedEntries(counts);
  const top = all.slice(0, n);
  return [...top, ...all.slice(n).filter(([v]) => chosen.includes(v))];
}

export default function HeroFilters({ facets, filters, setFilters }:
  { facets: Facets; filters: Filters; setFilters: (f: Filters) => void }) {
  const toggle = (k: Key, v: string) => {
    const cur = filters[k] ?? [];
    setFilters(cur.includes(v) ? without(filters, k, v) : { ...filters, [k]: [...cur, v] });
  };
  const active = activeFilters(filters).length;
  return (
    // Collapsed by default on phones so the first result is not pushed a whole
    // screen down; always expanded from lg up, where it is the sidebar.
    // Checkbox-and-peer rather than state, so the closed panel is the server
    // markup too and there is no open-then-collapse flash on hydration.
    <div className="k-border k-shadow rounded-lg bg-paper2 px-4 py-1.5 lg:p-4">
      <input id="hero-filters" type="checkbox" className="peer sr-only" defaultChecked={active > 0} />
      <label htmlFor="hero-filters"
        className="flex min-h-11 cursor-pointer select-none items-center justify-between rounded font-display text-base tracking-wide peer-focus-visible:outline-[3px] peer-focus-visible:outline-offset-2 peer-focus-visible:outline-kblue peer-checked:[&_[data-chev]]:rotate-180 lg:pointer-events-none lg:min-h-0">
        <span>ԶՏԻՉՆԵՐ{active > 0 && <span className="ml-2 rounded-full bg-kblue px-2 py-0.5 text-xs text-white">{active}</span>}</span>
        <span data-chev className="text-sm transition-transform lg:hidden" aria-hidden>▾</span>
      </label>
      <div className="hidden peer-checked:block lg:block">
        <Group title="Շարք" entries={choices(facets.series)} sel={filters.series ?? []} on={(v) => toggle("series", v)} label={seriesLabel} />
        <Group title="Թեմա" entries={choices(facets.topics)} sel={filters.topics ?? []} on={(v) => toggle("topics", v)} label={topicLabel} />
        <Group title="Վայր" entries={choices(facets.location, filters.location, 6)} sel={filters.location ?? []} on={(v) => toggle("location", v)} />
        <Group title="Դերասան" entries={choices(facets.actors, filters.actors, 6)} sel={filters.actors ?? []} on={(v) => toggle("actors", v)} />
        <Group title="Լեզու" entries={choices(facets.language, filters.language, 4)} sel={filters.language ?? []} on={(v) => toggle("language", v)} />
      </div>
    </div>
  );
}
function Group({ title, entries, sel, on, label = (v) => v }:
  { title: string; entries: [string, number][]; sel: string[]; on: (v: string) => void; label?: (v: string) => string }) {
  return (
    <details className="border-t border-ink/15" open={sel.length > 0}>
      <summary className="flex min-h-11 cursor-pointer items-center text-[11px] font-extrabold uppercase tracking-widest">
        {title}{sel.length ? ` (${sel.length})` : ""}
      </summary>
      <div className="mb-2 flex flex-wrap gap-1.5">
        {entries.map(([name, count]) => (
          <button key={name} onClick={() => on(name)} aria-pressed={sel.includes(name)} className={`min-h-9 rounded-full border-2 border-ink px-3 py-1.5 text-xs font-semibold ${sel.includes(name) ? "bg-kblue text-white" : "bg-surface"}`}>
            {label(name)} <span className="opacity-60">{count}</span>
          </button>
        ))}
      </div>
    </details>
  );
}
