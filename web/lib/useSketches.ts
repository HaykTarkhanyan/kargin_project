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
// The version (a hash set in next.config.ts) keeps a page from pairing up with the browser's
// cached copy of an older archive, whose fields and counts would not match it.
const URL = `/data/sketches.json?v=${process.env.NEXT_PUBLIC_DATA_VERSION ?? ""}`;
/** Long enough for ~0.8 MB on a poor connection; without a limit a stalled one hangs for good. */
const TIMEOUT_MS = 60_000;

let _loaded: Sketch[] | null = null;
let _pending: Promise<Sketch[]> | null = null;

export function loadSketches(): Promise<Sketch[]> {
  _pending ??= fetch(URL, { signal: AbortSignal.timeout(TIMEOUT_MS) })
    .then((r) => {
      if (!r.ok) throw new Error(`sketches.json: HTTP ${r.status}`);
      return r.json() as Promise<Sketch[]>;
    })
    .then((all) => {
      if (!Array.isArray(all) || !all.length) throw new Error("sketches.json: not a list of sketches");
      return (_loaded = all);
    })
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
  return { sketches, failed, retry: () => { setFailed(false); load(); } };
}
