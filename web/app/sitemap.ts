import type { MetadataRoute } from "next";
import { UNIQUE } from "@/lib/data";
import { getActorNames } from "@/lib/actors";
import { allCollections } from "@/lib/collections";
import { SITE_ORIGIN } from "@/lib/site";

export const dynamic = "force-static"; // written once at build time: the site is a static export

const PAGES = ["", "collections", "stats", "songs", "soundboard", "quizzes", "find-my-name", "data", "changelog", "about"];

/** Every page worth finding. /random is left out: it has no content of its own. */
export default function sitemap(): MetadataRoute.Sitemap {
  const paths = [
    ...PAGES,
    ...allCollections().map((c) => `collections/${c.slug}`),
    ...getActorNames().map((n) => `actor/${encodeURIComponent(n)}`),
    ...UNIQUE.map((s) => `sketch/${s.id}`),
  ];
  // Trailing slash, as next.config.ts serves them: without it every entry is a redirect.
  return paths.map((p) => ({ url: p ? `${SITE_ORIGIN}/${p}/` : `${SITE_ORIGIN}/` }));
}
