"use client";
import { useEffect, useRef, useState } from "react";

/** Fired by SeekButton with the second to play from. */
export const SEEK = "kargin:seek";

/**
 * The YouTube player, which a line of dialogue can send to its moment. Reloading the
 * embed with ?start= needs no YouTube script on the page, and it works before the visitor
 * has pressed play, where the player's own API would still be waiting.
 */
export default function SketchPlayer({ videoId, title }: { videoId: string; title: string }) {
  const [start, setStart] = useState<{ at: number; n: number } | null>(null);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const seek = (e: Event) => {
      const at = (e as CustomEvent<number>).detail;
      setStart((s) => ({ at, n: (s?.n ?? 0) + 1 }));
      const r = box.current?.getBoundingClientRect();
      if (r && (r.top < 0 || r.bottom > window.innerHeight)) {
        const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        box.current?.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "center" });
      }
      // or the next Tab carries on far down in the dialogue, away from what now plays
      box.current?.focus({ preventScroll: true });
    };
    window.addEventListener(SEEK, seek);
    return () => window.removeEventListener(SEEK, seek);
  }, []);
  const query = start ? `?start=${start.at}&autoplay=1` : "";
  return (
    <div ref={box} tabIndex={-1} className="aspect-video overflow-hidden rounded-lg k-border k-shadow">
      {/* key: the same line clicked twice must play again */}
      <iframe key={start?.n ?? 0} className="h-full w-full" src={`https://www.youtube.com/embed/${videoId}${query}`}
        title={title} allowFullScreen
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" />
    </div>
  );
}
