import type { Sketch } from "./types";

/** The name to lead with: what fans call it, else an AI's title for a mere number, else the official one. */
export const displayName = (s: Sketch): string => s.fanName ?? s.aiTitle ?? s.title;

/** The official title when something else leads, to print small beside it. */
export const officialTitle = (s: Sketch): string | undefined => (displayName(s) === s.title ? undefined : s.title);

/** Who came up with the name shown, for the one place with room to say it. */
export const nameSource = (s: Sketch): string | undefined =>
  s.series === "multer" ? undefined           // the cartoons' own titles, in Armenian letters
    : s.fanName ? "երկրպագուների տված անունը" : s.aiTitle ? "AI-ի տված վերնագիրը" : undefined;
