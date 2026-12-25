import type { Sketch } from "./types";

/** The name to lead with: what fans call it, else an AI's title for a mere number, else the official one. */
export const displayName = (s: Sketch): string => s.fanName ?? s.aiTitle ?? s.title;

/**
 * The official title when something else leads, to print small beside it. For a sketch only
 * fans have uploaded, "Կարգին Կասետ 3 - NAME", that is the programme: NAME already leads.
 */
export const officialTitle = (s: Sketch): string | undefined =>
  displayName(s) === s.title ? undefined
    : s.title.endsWith(` - ${displayName(s)}`) ? s.title.slice(0, -displayName(s).length - 3)
    : s.title;

/** Who came up with the name shown, for the one place with room to say it. */
export const nameSource = (s: Sketch): string | undefined =>
  s.series === "multer" ? undefined           // the cartoons' own titles, in Armenian letters
    : s.fanName ? "երկրպագուների տված անունը" : s.aiTitle ? "AI-ի տված վերնագիրը" : undefined;
