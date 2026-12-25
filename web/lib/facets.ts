import type { Sketch } from "./types";

export interface Facets { location: Record<string, number>; actors: Record<string, number>; language: Record<string, number>; topics: Record<string, number>; series: Record<string, number>; }

function tally(map: Record<string, number>, key: string) { if (key) map[key] = (map[key] ?? 0) + 1; }
/** "Other": what half the archive has for a location. Worth neither a badge nor a filter. */
export const OTHER_LOCATION = "Այլ";

export function facetCounts(data: Sketch[]): Facets {
  const f: Facets = { location: {}, actors: {}, language: {}, topics: {}, series: {} };
  for (const s of data) {
    if (s.location !== OTHER_LOCATION) tally(f.location, s.location);
    s.actors.forEach((a) => tally(f.actors, a));
    s.languages.forEach((l) => tally(f.language, l));
    s.topics?.forEach((t) => tally(f.topics, t));
    tally(f.series, s.series ?? "haghordum");
  }
  return f;
}

export const sortedEntries = (m: Record<string, number>) =>
  Object.entries(m).sort((a, b) => b[1] - a[1]);