import type { Metadata } from "next";
import type { Sketch } from "./types";
import { dialogueLines } from "./segments";
import { formatDuration } from "./format";
import { displayName, officialTitle } from "./title";
import CARDS from "./cards.json";

const SITE_NAME = "Կարգին Արխիվ";
/** Search engines and chat previews cut descriptions at about this length. */
const MAX = 160;

/** Cut at a word boundary, so a preview never ends in half a word. */
export function clip(text: string, max = MAX): string {
  if (text.length <= max) return text;
  const cut = text.slice(0, max - 1);
  return `${cut.slice(0, cut.lastIndexOf(" ") > max / 2 ? cut.lastIndexOf(" ") : undefined).trimEnd()}…`;
}

/**
 * What a sketch looks like in a search result or a chat preview. 598 of the 702
 * titles are only a number ("Kargin Haghordum sketch 107"), so the description
 * leads with the line people remember, then the opening dialogue.
 *
 * The machine transcript is never used here: a preview has no room for the
 * "may contain errors" label it carries on the page.
 */
export function sketchDescription(s: Sketch): string {
  const facts = [
    officialTitle(s) ?? "",
    s.actors.length ? `Դերասաններ՝ ${s.actors.join(", ")}` : "",
    s.durationSec ? `տևողությունը՝ ${formatDuration(s.durationSec)}` : "",
  ].filter(Boolean).join(" · ");
  const quote = s.textCommon || dialogueLines(s.text).slice(0, 3).join(" ");
  if (!quote) return facts ? `Կարգին սքեթչ · ${facts}` : "Կարգին սքեթչ";
  const room = MAX - facts.length - 5;
  return [`«${clip(quote, Math.max(room, 60))}»`, facts].filter(Boolean).join(" · ");
}

export function sketchMetadata(s: Sketch): Metadata {
  const title = `${displayName(s)} — ${SITE_NAME}`;
  const description = sketchDescription(s);
  // hqdefault exists for every video; maxresdefault is missing on the old SD uploads.
  const image = { url: `https://img.youtube.com/vi/${s.videoId}/hqdefault.jpg`, width: 480, height: 360, alt: displayName(s) };
  return {
    title,
    description,
    openGraph: {
      type: "video.other", siteName: SITE_NAME, locale: "hy_AM",
      title: displayName(s), description, url: `/sketch/${s.dupOf ?? s.id}/`, images: [image],
    },
    twitter: { card: "summary_large_image", title: displayName(s), description, images: [image.url] },
    // two uploads of one recording: search engines should keep the main one
    ...(s.dupOf ? { alternates: { canonical: `/sketch/${s.dupOf}/` } } : {}),
  };
}

/**
 * The picture a shared link to an ordinary page shows (public/og, made by scripts/build_share_cards.py).
 * A page that has none yet, a new actor for example, shows the one of the archive.
 */
export function shareCard(path: string) {
  const file = (CARDS as Record<string, string>)[decodeURIComponent(path)] ?? CARDS["/"];
  return { url: `/og/${file}`, width: 1200, height: 630 };
}

/** Title, description and share preview for an ordinary page. */
export function pageMetadata(name: string, description: string, path: string): Metadata {
  const image = { ...shareCard(path), alt: name };
  return {
    title: `${name} — ${SITE_NAME}`,
    description,
    openGraph: { type: "website", siteName: SITE_NAME, locale: "hy_AM", title: name, description, url: path, images: [image] },
    twitter: { card: "summary_large_image", title: name, description, images: [image.url] },
  };
}
