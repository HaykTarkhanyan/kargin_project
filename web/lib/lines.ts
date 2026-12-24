import type { Sketch } from "./types";
import { dialogueLines } from "./segments";
import raw from "@/public/data/lines.json";

/**
 * Dialogue lines with the second they are said, built by scripts/kargin_build/timing.py.
 *
 * Server components only, like lib/collections.ts: nothing the home page or the bot
 * loads may import this.
 */
export interface TimedLine {
  text: string;
  /** Undefined when the line could not be placed. */
  at?: number;
}

type Entry = { text?: [number | null, string][]; transcript?: [number, string][] };
const LINES = raw as unknown as Record<string, Entry>;
const toLines = (rows: [number | null, string][]): TimedLine[] =>
  rows.map(([at, text]) => (at === null ? { text } : { text, at }));

export const curatedLines = (s: Sketch): TimedLine[] =>
  LINES[s.id]?.text ? toLines(LINES[s.id].text!) : dialogueLines(s.text).map((text) => ({ text }));

export const transcriptLines = (s: Sketch): TimedLine[] =>
  LINES[s.id]?.transcript ? toLines(LINES[s.id].transcript!)
    : (s.transcript?.text ?? "").split("\n").filter(Boolean).map((text) => ({ text }));
