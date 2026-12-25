import type { Filters, SortKey } from "./search";

/** What a search is, as it appears in the address bar, so it can be shared and gone back to. */
export interface SearchState { q: string; filters: Filters; sort: SortKey }

/** Longer than any line anybody remembers; a pasted page of text would only stall the search. */
export const MAX_QUERY = 200;

const LISTS = [["location", "location"], ["actor", "actors"], ["language", "language"], ["topic", "topics"], ["series", "series"]] as const;
const SORTS: SortKey[] = ["views", "newest", "random"];

export function toParams({ q, filters, sort }: SearchState): string {
  const p = new URLSearchParams();
  if (q.trim()) p.set("q", q.trim());
  for (const [param, key] of LISTS) for (const v of filters[key] ?? []) p.append(param, v);
  if (sort !== "views") p.set("sort", sort);
  return p.toString();
}

export function fromParams(raw: string): SearchState {
  const p = new URLSearchParams(raw);
  const filters: Filters = {};
  for (const [param, key] of LISTS) {
    const values = p.getAll(param).filter(Boolean);
    if (values.length) filters[key] = values;
  }
  const sort = p.get("sort") as SortKey;
  return { q: (p.get("q") ?? "").slice(0, MAX_QUERY), filters, sort: SORTS.includes(sort) ? sort : "views" };
}
