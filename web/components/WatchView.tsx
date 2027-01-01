import Link from "next/link";
import type { Sketch } from "@/lib/types";
import { formatViews, formatDuration } from "@/lib/format";
import { curatedLines, transcriptLines, type TimedLine } from "@/lib/lines";
import { displayName, nameSource, officialTitle } from "@/lib/title";
import { topicLabel } from "@/lib/topics";
import { OTHER_LOCATION } from "@/lib/facets";
import { related } from "@/lib/related";
import { ALL, byId } from "@/lib/data";
import CopyButton from "./CopyButton";
import ShareButton from "./ShareButton";
import RelatedList from "./RelatedList";
import FeedbackBox from "./FeedbackBox";
import HeartButton from "./HeartButton";
import { SITE_ORIGIN } from "@/lib/site";
import { collectionsForSketch } from "@/lib/collections";
import SongList from "./SongList";
import SketchPlayer from "./SketchPlayer";
import SeekButton from "./SeekButton";

export default function WatchView({ s }: { s: Sketch }) {
  return (
    <div className="mx-auto grid max-w-5xl grid-cols-1 gap-0 p-4 sm:p-6 md:grid-cols-[1.35fr_1fr]">
      <div className="pb-6 md:border-r-2 md:border-ink md:pb-0 md:pr-6">
        <SketchPlayer key={s.id} videoId={s.videoId} title={s.title} />
        <h1 className="mt-5 text-2xl font-extrabold leading-tight">{displayName(s)}</h1>
        {s.nameDetail && <p className="mt-0.5 text-base font-semibold first-letter:uppercase">{s.nameDetail}</p>}
        {officialTitle(s) && (
          <p className="mt-1 text-xs font-semibold text-muted">
            {nameSource(s) && `${nameSource(s)} · `}{officialTitle(s)}
          </p>
        )}
        <div className="mt-4 flex flex-wrap gap-2.5">
          <a className="k-border rounded-lg bg-korange px-4 py-2.5 text-sm font-bold" href={s.url} target="_blank" rel="noreferrer">▶ Դիտել YouTube-ում</a>
          <ShareButton url={`${SITE_ORIGIN}/sketch/${s.id}/`} title={displayName(s)} />
          <HeartButton sketchId={s.dupOf ?? s.id} source="watch" size="lg" />
        </div>
        <dl className="mt-5 grid grid-cols-2 gap-4 border-t-2 border-ink pt-5 text-sm">
          {s.location !== OTHER_LOCATION &&
            <Meta k="Վայր" v={<span className="rounded-full bg-kblue px-2.5 py-0.5 font-bold text-white">{s.location}</span>} />}
          <Meta k="Տևողություն" v={formatDuration(s.durationSec)} />
          <Meta k="Դիտումներ" v={formatViews(s.viewCount)} />
          <Meta k="Վերբեռնված" v={s.uploadDate || "—"} />
          {s.uploader && <Meta k="Ալիք" v={s.uploader} />}
          {s.actors.length > 0 && <div className="col-span-2"><Meta k="Դերասաններ" v={s.actors.join(", ")} /></div>}
        </dl>
      </div>
      <div className="bg-paper2 px-5 py-5">
        {s.textCommon && (
          <div className="mb-3 rounded-md border-2 border-ink border-l-[5px] border-l-korange bg-surface px-3 py-2.5">
            <div className="mb-1 flex items-center justify-between gap-2">
              <div className="text-[10px] font-extrabold uppercase tracking-wider text-kred">★ Հանրահայտ տողը</div>
              <CopyButton label="Պատճենել տողը" value={s.textCommon} compact />
            </div>
            <div className="text-sm font-semibold leading-snug">«{s.textCommon}»</div>
          </div>
        )}
        <div className="mb-4 flex flex-wrap gap-2">
          {s.actors.map((a) => (
            <Link key={a} href={`/actor/${encodeURIComponent(a)}`} className="inline-flex min-h-9 items-center rounded-full border-2 border-ink bg-surface px-3 text-xs font-bold hover:bg-ink hover:text-paper">{a}</Link>
          ))}
          {s.location !== OTHER_LOCATION && (
            <Link href={`/?location=${encodeURIComponent(s.location)}`} className="inline-flex min-h-9 items-center rounded-full border-2 border-kblue bg-kblue px-3 text-xs font-bold text-white">📍 {s.location}</Link>
          )}
          {s.topics?.map((t) => (
            <Link key={t} href={`/?topic=${t}`} className="inline-flex min-h-9 items-center rounded-full border-2 border-ink bg-surface px-3 text-xs font-bold hover:bg-ink hover:text-paper">{topicLabel(t)}</Link>
          ))}
          {collectionsForSketch(s.id).map((c) => (
            <Link key={c.slug} href={`/collections/${c.slug}`} className="inline-flex min-h-9 items-center rounded-full border-2 border-ink bg-korange px-3 text-xs font-bold hover:bg-ink hover:text-paper">{c.name}</Link>
          ))}
        </div>
        {s.contains && (
          <div className="mb-4 border-t-2 border-ink pt-3">
            <div className="mb-2 font-display text-base tracking-wide">🎞 ԱՅՍ ՏԵՍԱՆՅՈՒԹՈՒՄ {s.contains.length} ՍՔԵԹՉ ԿԱ</div>
            <ol className="k-border space-y-1 rounded-lg bg-surface px-3 py-2.5 text-sm">
              {s.contains.map((c) => (
                <li key={c.id} className="flex items-baseline justify-between gap-3">
                  <Link href={`/sketch/${c.id}`} className="font-semibold underline-offset-2 hover:underline">{displayName(byId(c.id)!)}</Link>
                  <SeekButton at={c.start} />
                </li>
              ))}
            </ol>
          </div>
        )}
        {/* The person's transcription comes before the machine's (types.ts keeps them apart). */}
        {s.text && (
          <div className="mb-4">
            <div className="mb-2 flex items-baseline gap-2 border-t-2 border-ink pt-3">
              <span className="whitespace-nowrap font-display text-base tracking-wide">💬 ԵՐԿԽՈՍՈՒԹՅՈՒՆ</span>
              <span className="text-[11px] font-semibold text-muted">ձեռքով համադրված</span>
            </div>
            <LineList lines={curatedLines(s)} all="Ամբողջ երկխոսությունը" />
          </div>
        )}
        {s.transcript && (
          <div className="mb-4">
            <div className="mb-2 flex items-baseline gap-2 border-t-2 border-ink pt-3">
              <span className="whitespace-nowrap font-display text-base tracking-wide">🤖 ՎԵՐԾԱՆՈՒՄ</span>
              <span className="text-[11px] font-semibold text-muted">
                ավտոմատ ձայնաճանաչում — հնարավոր են սխալներ
              </span>
            </div>
            <LineList lines={transcriptLines(s)} all="Ամբողջ վերծանումը" />
          </div>
        )}
        {s.visual && (
          <details className="group mb-4 border-t-2 border-ink pt-3">
            {/* Folded: it is in English on an Armenian page, there mainly for the search. */}
            <summary className="flex min-h-8 cursor-pointer list-none items-baseline gap-2 [&::-webkit-details-marker]:hidden">
              <span className="whitespace-nowrap font-display text-base tracking-wide">🎬 ՏԵՍԱՐԱՆԸ</span>
              <span className="text-[11px] font-semibold text-muted">
                AI-ի նկարագրությունը կադրերից, անգլերեն
              </span>
              <span aria-hidden className="ml-auto text-sm transition-transform group-open:rotate-180">▾</span>
            </summary>
            <div className="mt-2 rounded-md border-2 border-ink/25 bg-surface px-3 py-2.5 text-sm leading-relaxed">
              <p>{s.visual.synopsis}</p>
              <div className="mt-2 flex flex-wrap gap-1.5">
                <span className="rounded-full border border-ink/40 px-2 py-0.5 text-[11px] font-semibold">📍 {s.visual.locationFine}</span>
                {(s.visual.animals ?? []).map((a) => (
                  <span key={a} className="rounded-full border border-ink/40 px-2 py-0.5 text-[11px] font-semibold">🐾 {a}</span>
                ))}
                {(s.visual.keyProps ?? []).map((p) => (
                  <span key={p} className="rounded-full border border-ink/40 px-2 py-0.5 text-[11px] font-semibold">{p}</span>
                ))}
              </div>
            </div>
          </details>
        )}
        {s.songs && s.songs.length > 0 && (
          <div className="mb-4">
            <div className="mb-2 border-t-2 border-ink pt-3 font-display text-base tracking-wide">🎵 ԵՐԱԺՇՏՈՒԹՅՈՒՆ</div>
            <SongList songs={s.songs} watchUrl={s.url} />
          </div>
        )}
        <div className="mb-2 border-t-2 border-ink pt-3 font-display text-base tracking-wide">ՆՄԱՆԱՏԻՊ</div>
        <RelatedList items={related(s, ALL, 6)} />
        {/* Much of this page is machine-written — the transcript, the scene
            description — so the people who spot the errors are the visitors. */}
        <div className="mt-5 border-t-2 border-ink/15 pt-4">
          <FeedbackBox kind="wrong" sketchId={s.id} source="watch"
            prompt="Սխա՞լ ես նկատել այս էջում։" label="Հաղորդիր սխալը" />
        </div>
      </div>
    </div>
  );
}
/** Lines shown before the "show everything" disclosure. */
const HEAD_LINES = 8;

/**
 * Dialogue, curated or transcribed. Some transcripts run past 4,000 characters. This used to cap them in a
 * scrollable box, but on a phone that box sits right under the video and eats
 * the swipe meant to scroll the page. A native <details> caps the height the
 * same way with no nested scroller and no JavaScript.
 */
function LineList({ lines, all }: { lines: TimedLine[]; all: string }) {
  const rest = lines.slice(HEAD_LINES);
  return (
    <div className="space-y-1 rounded-md border-2 border-ink/25 bg-surface px-3 py-2.5 text-sm leading-relaxed">
      {lines.slice(0, HEAD_LINES).map((line, i) => <Line key={i} line={line} />)}
      {rest.length > 0 && (
        <details className="group">
          <summary className="flex min-h-11 cursor-pointer list-none items-center text-[11px] font-extrabold uppercase tracking-wider text-kred [&::-webkit-details-marker]:hidden">
            <span className="group-open:hidden">▾ {all} ({lines.length} տող)</span>
            <span className="hidden group-open:inline">▴ Կրճատել</span>
          </summary>
          <div className="space-y-1">{rest.map((line, i) => <Line key={i} line={line} />)}</div>
        </details>
      )}
    </div>
  );
}
function Line({ line }: { line: TimedLine }) {
  return (
    <p className="flex items-start justify-between gap-2">
      <span>{line.text}</span>
      {line.at !== undefined && <SeekButton at={line.at} />}
    </p>
  );
}
function Meta({ k, v }: { k: string; v: React.ReactNode }) {
  return <div><dt className="mb-1 text-[10px] font-bold uppercase tracking-widest text-muted">{k}</dt><dd className="font-semibold">{v}</dd></div>;
}
