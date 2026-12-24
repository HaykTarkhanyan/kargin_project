"use client";
import { useCallback, useEffect, useState } from "react";
import type { Sketch } from "./types";

/**
 * The whole archive, fetched after the page is on screen.
 *
 * It used to be imported, which put 2.6 MB of JavaScript in front of the first paint: the
 * home page's HTML said only "loading" until it had arrived and run (DECISIONS.md #25).
 * One request per visit: every page that needs it shares the promise.
 */
let _loaded: Sketch[] | null = null;
let _pending: Promise<Sketch[]> | null = null;

export function loadSketches(): Promise<Sketch[]> {
  _pending ??= fetch("/data/sketches.json")
    .then((r) => {
      if (!r.ok) throw new Error(`sketches.json: HTTP ${r.status}`);
      return r.json() as Promise<Sketch[]>;
    })
    .then((all) => (_loaded = all))
    .catch((e) => {
      _pending = null;            // let the next call try again
      throw e;
    });
  return _pending;
}

export function useSketches(): { sketches: Sketch[] | null; failed: boolean; retry: () => void } {
  const [sketches, setSketches] = useState<Sketch[] | null>(_loaded);
  const [failed, setFailed] = useState(false);
  const load = useCallback(() => {
    loadSketches().then((all) => { setSketches(all); setFailed(false); }, (e) => {
      console.error("kargin: could not load the archive", e);
      setFailed(true);
    });
  }, []);
  useEffect(load, [load]);
  return { sketches, failed, retry: load };
}
