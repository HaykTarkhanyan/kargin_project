import SearchExperience from "@/components/SearchExperience";
import SketchCard from "@/components/SketchCard";
import { UNIQUE } from "@/lib/data";
import { facetCounts } from "@/lib/facets";
import { searchSketches } from "@/lib/search";

// Server component: all of this is worked out at build time, so the first cards are in the
// HTML and none of the archive has to arrive before they show (DECISIONS.md #25).
const first = searchSketches("", UNIQUE, {}, "views").slice(0, 48);
const sum = (f: (s: (typeof UNIQUE)[number]) => number | null) => UNIQUE.reduce((n, s) => n + (f(s) ?? 0), 0);
/** Short fan names of much-watched sketches: searches that are sure to find something. */
const suggestions = searchSketches("", UNIQUE, {}, "views")
  .flatMap((s) => (s.fanName && s.fanName.length <= 16 ? [s.fanName] : []))
  .slice(0, 6);

export default function Home() {
  return (
    <SearchExperience facets={facetCounts(UNIQUE)} total={UNIQUE.length} suggestions={suggestions}
      withDialogue={UNIQUE.filter((s) => s.text).length} totalViews={sum((s) => s.viewCount)}
      totalHours={Math.round(sum((s) => s.durationSec) / 3600)}>
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {first.map((s) => <SketchCard key={s.id} sketch={s} />)}
      </div>
    </SearchExperience>
  );
}
