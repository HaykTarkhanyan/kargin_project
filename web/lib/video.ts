import type { Sketch } from "./types";
import { pageName, sketchDescription } from "./meta";
import { SITE_ORIGIN } from "./site";
import raw from "@/public/data/uploads.json";

/**
 * When each video was published, in UTC (scripts/fetch_upload_times.py). Server components only, like
 * lib/lines.ts: nothing the home page or the bot loads may import this.
 */
const UPLOADS = raw as Record<string, string>;

/**
 * The sketch in the words of schema.org, so that Google knows the page is there to watch a video:
 * https://developers.google.com/search/docs/appearance/structured-data/video
 * embedUrl is the player that stands on the page (SketchPlayer). The file itself is YouTube's, so there is
 * no contentUrl. View counts are left out: ours are from the day of the last fetch.
 */
export function videoData(s: Sketch) {
  return {
    "@context": "https://schema.org",
    "@type": "VideoObject",
    name: pageName(s),
    description: sketchDescription(s),
    thumbnailUrl: [`https://img.youtube.com/vi/${s.videoId}/hqdefault.jpg`],
    uploadDate: UPLOADS[s.id] ?? s.uploadDate,   // the day alone until the script has run for a new sketch
    ...(s.durationSec ? { duration: `PT${Math.floor(s.durationSec / 60)}M${s.durationSec % 60}S` } : {}),
    embedUrl: `https://www.youtube.com/embed/${s.videoId}`,
    url: `${SITE_ORIGIN}/sketch/${s.id}/`,
    creator: { "@type": "Organization", name: s.uploader ?? "KarginTV" },
    ...(s.actors.length ? { actor: s.actors.map((name) => ({ "@type": "Person", name })) } : {}),
  };
}
