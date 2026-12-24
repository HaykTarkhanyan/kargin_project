import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import type { NextConfig } from "next";

const archive = createHash("sha256").update(readFileSync("public/data/sketches.json")).digest("hex").slice(0, 12);

const nextConfig: NextConfig = {
  output: "export",
  images: { unoptimized: true },     // no Image Optimization server on static hosts
  trailingSlash: true,                // friendlier static routing on GitHub Pages
  env: { NEXT_PUBLIC_DATA_VERSION: archive },   // see lib/useSketches.ts
};

export default nextConfig;
