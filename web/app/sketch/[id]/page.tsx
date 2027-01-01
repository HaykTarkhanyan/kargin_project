import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { ALL, byId } from "@/lib/data";
import { sketchMetadata } from "@/lib/meta";
import { videoData } from "@/lib/video";
import WatchView from "@/components/WatchView";
import LogView from "@/components/LogView";

export function generateStaticParams() {
  return ALL.map((s) => ({ id: s.id }));
}

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const s = byId((await params).id);
  return s ? sketchMetadata(s) : {};
}

export default async function SketchPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const s = byId(id);
  if (!s) notFound();
  return (
    <>
      {/* a second upload points to the main one with its canonical link, so it says nothing here */}
      {!s.dupOf && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(videoData(s)).replace(/</g, "\\u003c") }} />}
      <LogView sketchId={s.id} />
      <WatchView s={s} />
    </>
  );
}
