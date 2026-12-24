import type { Sketch } from "./types";

/** The name to lead with: what fans call it, or the official title. */
export const displayName = (s: Sketch): string => s.fanName ?? s.title;

/** The official title when something else leads, to print small beside it. */
export const officialTitle = (s: Sketch): string | undefined => (s.fanName ? s.title : undefined);
