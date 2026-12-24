"use client";
import { formatDuration } from "@/lib/format";
import { SEEK } from "./SketchPlayer";

/** "0:42": plays the sketch from that second. */
export default function SeekButton({ at }: { at: number }) {
  const time = formatDuration(at) || "0:00";
  return (
    <button onClick={() => window.dispatchEvent(new CustomEvent(SEEK, { detail: at }))}
      aria-label={`Դիտել ${time}-ից`} title={`Դիտել ${time}-ից`}
      className="-my-1 inline-flex min-h-8 shrink-0 items-center rounded px-1.5 text-[11px] font-bold tabular-nums text-kblue underline-offset-2 hover:underline">
      ▶ {time}
    </button>
  );
}
