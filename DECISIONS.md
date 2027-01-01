# Decisions

Significant design choices, newest first. Each records what was decided, why,
what was rejected, and what observation should trigger a revisit. Superseded
entries are never deleted — that we changed our mind, and why, is the point.

---

## #36 - Video data for Google, and titles that differ where fans gave one name to several sketches

**Date:** 2027-01-01 · **Status:** active. Asked for by the owner (Q48 of the mathematics session: "for titles
figure out on your own"), who has not read the additions yet.

**Decision.**
1. Every sketch page carries a schema.org `VideoObject` (`web/lib/video.ts`): name, description, thumbnail,
   moment of publication, length, the player on the page, channel, actors. A second upload carries none.
2. 46 sketches shared 20 names («Բժշկի մոտ» eight times, and a collection). The name stays as the fans gave it.
   28 get a short addition of ours, `data/name_details.csv`, shown under the name and in the page title
   («Դպրոցում. Պյութագորասի թեորեմը»). The others get their programme («Ձկնորսություն (Կարգին Կասետ 5)»),
   and so does any later sketch with a name that is taken.
3. `data/upload_times.csv` holds the moment of each upload (`scripts/fetch_upload_times.py`, free).

**Why.** Google asks for a name of its own per video and for the moment with its time zone. Until now the
metadata had the day only. 25 pages shared a title or a description with another.

**The additions** come from the typed dialogue or the described scene; for four
sketches with nothing but a machine transcript (NgQdTuqtzNM, YZ_VyKqTmxY, p1s2uZ0WV4o, qPJcFFr-h-c) from the plain
course of it. Where only noise was
there, the programme's number was preferred to a guess.

**Alternatives rejected.** Renaming the sketches (the page says "name given by fans"). View counts in the video
data (ours are as old as the last fetch). The dialogue as `transcript` (machine text has errors).

**What would change this.** Search Console, report "Videos": if Google shows only YouTube's own page, which it may,
the data does no harm but brings nothing.

---

## #35 - Share pictures for the pages that are not sketches, drawn once and kept in the repo

**Date:** 2027-01-01 · **Status:** active. The owner asked for it (Q47 of the mathematics session).

**Decision.** The main page, its nine sections, five collections and 13 actors each have a picture for shared
links: title, three scenes, a sign. `scripts/build_share_cards.py` picks the scenes and writes the page with all
cards and `web/lib/cards.json`; Claude photographs them into `web/public/og/` (28 files, 2.3 MB). A page without
one shows the card of the archive. `/find-my-name/` now has its words in the HTML (the address is read on
its own, as in `SearchExperience`).

**Why.** 28 of 906 pages had no `og:image`, among them the main page, so a shared link was bare text. Google saw
18 words and no heading on `/find-my-name/`, because `useSearchParams` held back the whole page.

**Alternatives rejected.** The thumbnail of the most viewed sketch (the data knows who plays in a sketch, not who
is on its thumbnail: the card of Hayko showed schoolchildren; his and Mko's scenes are chosen by eye). Next's
`opengraph-image` (drawn in every build, and its renderer needs Armenian fonts brought along). Cartoons on
the cards of the sections: a caricature would stand for the whole site.

**What would change this.** Actors or collections that are added often; then draw the cards in the build.

---

## #34 - Four typed dialogues moved off the wrong sketch

**Date:** 2027-01-01 · **Status:** active. The owner said yes (Q43). The only change to the typed columns
since the transcripts began.

**Decision.** Text, catchphrase and role names of row 366 went to row 705, text and catchphrase of row 449
to row 767. Rows 446 and 447 held second typings of rows 159 and 227 and were cleared. 14 cells,
through `apply_corrections.py`; 600 typed dialogues remain of 602.

**Why.** Every typed dialogue was compared with every transcript (word stems, weighted by rarity). A
dialogue fits its own video with 0.63 in the median; these four had 0.01 or less, and 0.43-0.72 with the
other video. Reading both confirmed it word for word. 11 more pairs turned up that are right: second
uploads and parts of longer videos. Row 696 fits no transcript because a song covers the speech.

**What would change this.** Nothing expected. The old values are in git before this commit.

---

## #33 - Dialogues typed as one block are broken into lines, on the page only

**Date:** 2027-01-01 · **Status:** active. The owner said yes (Q42).

**Decision.** 88 dialogues were typed as one run of 40 words or more, so there was no line to give a time
to. `timing.split_block` adds line breaks where the typist ended a sentence or a speaker's turn begins,
and, where nothing was typed, at a pause of 0.6 s between recognised words (0.25 s inside a line of more
than 14 words). The words and their order stay; `kargin_eng.csv` is not touched. The word times come from
OhanASR and live in `data/word_times.json`.

**Why pauses from OhanASR.** YouTube's captions wrap by width, not by speech. Ohan gives every word its
start and end.

**Safety.** Tests compare the words before and after. A block with fewer than 3 timed lines stays whole:
its text is probably another video's. Tried against a wrong sketch, no line matched (34 blocks).

**Result (2027-01-01).** 82 of the 86 blocks that remain after #34 are split. 837 of 878 sketches have
clickable lines. Four blocks stay whole: too few of their words were recognised.

**Alternatives rejected.** Editing the typed text (the owner's rule: it stays as typed). Cutting every N
words (breaks sentences).

**What would change this.** Breaks that read badly on the page: raise `PAUSE`. 166 more dialogues have one
very long line among several; they are left as they are.

---

## #32 - OhanASR gives the times YouTube never made

**Date:** 2026-12-31 · **Status:** active. The owner asked for this model and said yes to all 171 (Q41).

**Decision.** The 171 older sketches in batches 24, 26, 27, 29, 30, 31, 33, 34 and 35 are transcribed with
OhanASR-v1-mini (Metric AI Lab, 43 MB, runs on a CPU) on free Colab. `import_ohan_words.py` writes the
words as transcripts, source "ohanasr", and the site build uses them like YouTube's captions. The
hand-typed text stays the main text.

**Why.** YouTube captioned 14 of 29 uploads and then stopped. In a test on ten sketches Ohan timed 101
of 158 typed lines against YouTube's 103; on the 89 lines both placed, 97% are within 2 s. No line
matched a wrong sketch (`experiments/2026-12-31_ohan_line_times/`).

**Alternatives rejected.** A third upload (halving rescued 3 of 12). Gemini (about $1.30). A forced
aligner (Armenian support not confirmed; it also expects the full text, and ours has gaps).

**Result (2026-12-31).** All 171 transcribed. 148 have timed lines now, 791 sketches on the whole site;
1,712 of their 2,887 typed lines got a time (59%), and 7 matched when tried against a wrong sketch
(0.4%). Most of the rest were typed as one block without line breaks (Q42).

**What would change this.** A visitor or the owner finding lines that play from the wrong place.

---

## #31 - Transcripts come from the YouTube re-upload, not from Gemini

**Date:** 2026-12-25 · **Status:** active. The owner's call; confirms #1 for the new sketches and
replaces the paid Gemini run proposed on 2026-12-24 (D6).

**Decision.** Sketches without dialogue go into black videos of about 1.8 h
(`build_transcription_batch.py`, `render_transcription_batch.py`). The owner uploads them with the
language set to Armenian and downloads the captions, and `split_batch_transcript.py` cuts them back
into sketches by time. The 188 new sketches are batches 07-12 (10.45 h).

**Why.** It is free, and it has worked: 178 of our 256 Armenian transcripts came this way.

**Left out.** 11 older sketches the script also picked: nine were in an earlier upload and came back
almost empty, two already have a Gemini transcript that a new one would overwrite.

**Alternatives rejected.** Gemini: about $2.80 for the 188 with titles and topics. YouTube's own
captions on the fan uploads: fetched anyway, but its language guess is often wrong (#1).

**Result (2026-12-26).** All six came back in Armenian, five within 36 minutes and batch 08 after
4.5 hours. 179 of the 188 new sketches show dialogue; the other nine have almost no speech in the
captions. Three sketches also have YouTube captions of their own: 65-84% of the words are the same.
`fetch_batch_captions.py` waits for the captions and downloads them.

**Extended (2026-12-26, the owner's yes to Q34).** Batches 13-23 hold the 416 older sketches (19.3 h)
that have typed text but no times. Left out: 35 second uploads, 14 that came back nearly empty from an
earlier batch, 4 with an Armenian transcript.

**Result for the older sketches (2026-12-31).** 5 of the 11 long videos got captions, and 3 of the 12
halves of the other six. 245 of the 416 sketches are covered, 171 are not (batches 24, 26, 27, 29, 30,
31, 33, 34, 35), and nothing new came after 28 December. The owner parked it (Q40, HANDOFF.md).

**What would change this.** YouTube refusing or muting the uploads, or captions in a wrong language.

---

## #30 - 188 sketches from fan channels join the archive, before their media

**Date:** 2026-12-25 · **Status:** active. The owner approved it ("queue this for tomorrow",
"proceed"). Free steps only: no Gemini text yet.

**Decision.** Rows 715-902: 36 Haghordum and 152 Kaset sketches (tapes 1-9), listed in
`data/candidates/to_add.csv`. They went online as soon as their YouTube details were in; audio,
sheets, captions and music follow. Titles are ours ("Կարգին Կասետ 3 - NAME"), the name comes
from the fans' titles with typos fixed, other spellings are searchable, and the page names the
channel (Q17). `series` is a filter now.

**Changed from the triage (#29).** "Longest copy" had picked seven videos that hold more than
the sketch; a copy of the right length replaced each. One of the seven had joined two sketches,
"Հարցեր" and "Մանյակ", so 187 became 188. 13 names were already on the site; the pictures of
every look-alike name were compared, and all are different sketches.

**Known gaps.** 155 of the 188 have no actors, because no title names them (Q11), and none has
dialogue, topics or a scene record. They are found by name, programme and channel only.

**What would change this.** A visitor reporting a double, or an upload disappearing: then the
next copy in its cluster replaces the video id.

---

## #29 - Claude did the triage; pictures decide where the sound can't

**Date:** 2026-12-24 · **Status:** active. The owner asked for it ("should I do the triage? can
you do it please?"), so it replaces his own pass (plan step A6).

**Decision.** All 273 open clusters are decided in `data/candidates/decisions.csv`, each with the
reason and "sure" or "NOT sure" in its notes. 187 are sketches to add (151 Kaset, 36
Haghordum). Out: 35 not Kargin, 15 other Kargin shows (mostly Kargin Serial), 12 fragments with
no full copy, 16 longer copies whose extra is only adverts or the opening chat. Eight videos
hold several sketches and are mined only (Q15). The 30 spot checks of the engine stay open.

**How.** Titles (Ando Arakelian's say which programme a sketch is from), eight frames per video,
the audio engine, and `match_pictures.py`, which compares frames with 40 frames of every
archive sketch. `links.csv` holds what was confirmed side by side.

**Why pictures.** 28 phone-cropped shorts were cuts of sketches we have or of full copies in the
same pile, with the sound changed so that no audio match was possible. The other way round, six
uploads of two sketches were filed as `have` on 27 s of theme music. One of those had given
sketch 285 a wrong fan name on the site.

**Known limit.** The picture check misses some true copies: of 21 longer copies known to match,
it named the right sketch for about 16. So a few of the 187 may still be sketches we have, if
their sound was changed as well.

**What would change this.** The owner overruling a decision on the triage page: the latest row wins.

---

## #28 - The triage judges whole videos: compared in full, longer copies included, guesses marked

**Date:** 2026-12-24 · **Status:** active. Extends #21 and #24.

**Decision.** Now that every new cluster has a saved copy, the copies are compared in full
length with the archive (`matches_full.jsonl`) and with each other (`matches_full_self.jsonl`).
Re-cut copies count as one recording (`same_recording`). An upload that holds an archive sketch
plus 40 s or more goes to the triage as `longer`, and is saved. A whole copy is preferred to an
excerpt, which adds one step to the owner's Q8 order (after "official first", before HD).
`data/candidates/hints.csv` holds guesses made from frames and titles; the page preselects
them and the owner still confirms each one. For 13 of the 23 longer copies the guess is that
only the duo's opening or closing chat is extra; in 6 there is another scene.

**Why.** The queue went from 305 to 278 clusters: 9 were archive sketches, the rest joined
another cluster. 23 archive sketches turned out to have a longer copy, none of it saved. 33
guesses cover what frames alone settle (film dubs, app puppets, news memes).

**Alternatives rejected.** A lower density threshold for the clips: only 3 of ~580 were affected.
Dropping the guessed ones without asking: a guess from eight frames can be wrong. Guessing who
is in a video: ruled out by Q11.

**What would change this.** The owner overruling more than a few of the 33 guesses.

---

## #27 - Six archive videos are marked as several sketches, and stay in the lists

**Date:** 2026-12-24 · **Status:** active. Implements Q14 ("keep them and mark them").

**Decision.** KarginTV's sketches 227, 228 and 230, Annasun Erkir, Brnabarum hetenq berum and
Gomikavan are whole episodes of 3-6 sketches. `kargin_build/compilations.py` reads the audio
engine's timeline and gives each a `contains` list. Their page shows what is inside with a
button that plays from there, their card says how many, and /random and "similar" leave them
out. A sketch counts as inside when at least half of it plays there.

**Why.** 28 sketches play inside them. Below half, what matched was shared music: the sketches
wrongly suggested covered 6-18% of themselves (4 of them), the right ones 96% or more.

**Against the plan.** It wanted a `kind` column, and the six left out of counts and statistics.
The timeline file already says it, so a column could only disagree with it. And a search that
finds 690 on a site that says 684 raises a question nobody asked.

**What would change this.** Phase C, when a sketch inside a video gets an entry of its own.

---

## #26 - Official KarginTV uploads that match nothing are added without triage

**Date:** 2026-12-24 · **Status:** active. Made while the owner was away; reversible from
`data/backups/` until more rows are added after them.

**Decision.** The 12 official KarginTV videos the audio match filed as `new` go straight into
the archive as rows 703-714: Haghordum sketches 176, 177, 194 and 195, and all eight Kargin
Multer cartoons. `kargin_eng.csv` gets its `series` column (Q7) with them. Fan uploads still
wait for the owner's triage.

**Why.** The triage asks "is this Kargin, and do we have it?". For KarginTV's own uploads with
a series in the title, the first is given, and the match answers the second: best density
0.0-0.9 hashes/s against a threshold of 2.0. Multer has been in scope since #19. "Napy" alone
has 11 million views and was missing.

**Alternatives rejected.** Waiting for the triage: nothing in it could change these twelve.
Adding the fan clusters too: 1 in 8 may still be a sped-up copy, some aren't Kargin.

**What would change this.** One of the twelve turning out to be a sketch we already had.

---

## #25 - The site leads with fan names, times its dialogue, and loads the archive after the page

**Date:** 2026-12-24 · **Status:** active. Made by Claude while the owner was away ("I won't
be reviewing ... do good work"), so any of it may be reopened.

**Decision.**
1. **Names.** `data/fan_names.csv` gives 336 sketches the name fans use, taken
   from the titles of re-uploads the audio match recognised. The site shows it first, with
   the official title small beneath and labelled as a fan name. Other spellings are only
   searchable. One name per sketch was picked by reading all of them; upload noise, slurs and
   jokes about assault were left out, mild insults that quote the sketch stayed. The numbered sketches no fan named get the Armenian
   title the September annotation sweep had already written (`data/text_annotations/`),
   labelled as AI-made. All were read; corrections live in `data/ai_title_fixes.csv`. The
   same sweep's topics became a filter ("Թեմա").
2. **Seconds.** `kargin_build/timing.py` places the hand-typed lines on the timed machine
   transcript of the same sketch. A placed line gets a button that plays from there.
3. **One recording, one entry.** 24 second uploads carry `dupOf` (the most viewed upload)
   and are left out of lists, search and counts. Their pages stay, with a canonical link.
   The listed upload takes over what was curated only on the other, and `otherUploads` holds
   the other's differing words for search: "sketch 107" is a hidden upload's title.
4. **Loading.** The home page's first 48 cards are in its HTML, and `sketches.json` is
   fetched afterwards. What only sketch pages need goes to `lines.json`, which no list loads.
5. **The search is in the address bar**, and is logged once typing rests for 1.5 s. Only a
   visitor's action writes the address, and before a link is followed, never after: a write
   during a navigation makes the Next router drop it.
6. **The search index is built in ~10 ms steps** before the first search runs, so the page
   never freezes: Armenian first (0.3 s on this laptop), Latin and Cyrillic after it (0.75 s
   for all, 2.0 s when all three were built together). The archive's address carries a hash of its content (`next.config.ts`), so
   a page can't pair up with an older cached archive.

**Why.**
- 598 of 702 titles say nothing, and a visitor who typed "gna fr" for sketch 657 got nothing.
  For 248 of the 331 names, a word of the name is in the sketch's own dialogue.
- Timing was tested against a control: 732 of 1,163 usable lines found their moment (63%),
  against 12 (1.0%) in another sketch's transcript.
- Points 3, 5 and 6 are as they are because of an independent Codex review of the first
  version (31 findings, 24 Dec): it reproduced lost results, an overwritten address and
  seconds of freezing.
- The home page said only "loading" until 793 KB of JavaScript (2.6 MB unpacked) had
  arrived, and the archive is about to grow.
- 228 of 896 logged searches were one or two letters on the way to a word.

**Alternatives rejected.** Replacing the official titles: they are how KarginTV and YouTube
name the videos. Showing a time only on the machine transcript: 142 sketches have better,
hand-typed lines. YouTube's player API for seeking: a script on every page, and it can't
start a video the visitor hasn't played. Deleting the duplicate rows: their URLs are shared.
A web worker for the search (Codex's proposal): steps of 10 ms solve the freeze without a
second copy of the archive in the phone's RAM.

**What would change this.** Reports of wrong names or times through the site's own "report a
mistake" box. An archive so large that the fetched file itself is slow: then split search
text from card data.

---

## #24 - Candidates are saved locally before triage, and dead ones leave the queue

**Date:** 2026-12-24 · **Status:** active

**Decision.** `backup_candidates.py` keeps a 360p copy of one upload per `new` cluster in
`data/candidates/video/` (gitignored) before the owner has judged it (owner, Q28).
`triage_ui.py` leaves out clusters whose every copy is gone from YouTube, and counts them in
its log. A `new` cluster that matches the archive only after slowing it to tempo 0.90 or
0.95 becomes `have`, with the tempo recorded (`speed_pass.py`, owner Q29, reversing Q26).

**Why.** 258 of 1,936 videos died in 51 days, the whole Kargin Club channel (223) among
them, and 92 of 418 `new` clusters lost their last copy
(`_learnings/2026-12-24-1340_fan-uploads-vanish-by-the-channel.md`). For the speed pass: 6 of
the 9 Kargin Tube uploads that name an archive sketch number had been filed as `new`.

**Alternatives rejected.** Downloading after triage only: smaller, but it loses whatever
dies in between. The full 28-speed grid: 10 of its 12 hits in November sat at 0.90, so it
costs 14 times as much for the last one or two.

**What would change this.** Free disk under 5 GB (the script stops there). A numbered fan
upload found as `new` at some other speed (then add that tempo).

---

## #23 - The "No Comment" stage show is out of scope

**Date:** 2026-11-04 · **Status:** active

**Decision.** KarginTV's "No Comment" uploads (10 parts of 8-17 min from 2013, plus a
31 s and a 62 s promo from 2012) are skipped as `out of scope: no_comment_stage_show`
in `triage_candidates.py`. They are not mapped as compilations or mined for sketches.
The owner decided this (Q21).

**Why.** It is a recorded stage show with Hayko and Mko, not a Kargin Haghordum, Multer
or Kaset episode, so it falls outside the scope set in #19. The 11 pool rows it occupied
are now in `skipped.csv`. Their audio was already downloaded, so `map_compilations.py
--set pool` now maps only the videos in `pool_download_ids.txt` and ignores other audio
on disk.

**Alternatives rejected.** Mining the parts like compilations: a sketch performed on stage
is a different recording from the TV version, so the audio match can't link the two, and
the parts would only add long `unknown` spans to the triage. Showing the owner one part
first: the owner decided without needing to.

**What would change this.** A wish to archive Hayko and Mko's work beyond the TV shows.
Then the stage show needs its own series value and its own review, not the sketch triage.

---

## #22 — Fan titles with no Kargin marker are gated per channel on match evidence

**Date:** 2026-11-03 · **Status:** active, **revisited 2026-11-03** (final numbers under the
per-sketch rule of #21 are at the end of the "How it came out" part; Kargin Club is now kept)
and **2026-11-04** (the Kaset premise below was wrong; see "Correction" at the end)

**Decision.** In the candidate triage (`triage_candidates.py`), a title with no Kargin
series marker is dropped if it names another show (season/episode numbering, Bolola,
Vitamin Club, Women's Club, Eleni, Banakum, Bazar Blot and similar). The drop is
recorded in `skipped.csv` with its reason. The unmarked titles that are left are not
downloaded or triaged wholesale. Each channel's are kept only if that channel's
unmarked uploads already on disk match the archive often enough to show the channel
posts Kargin. Marked titles (Haghordum, Multer, Kaset) are always screened.

**Why.** The owner asked whether the download included non-Kargin material, and it
did. 927 of 1,917 candidates (48%) had no marker in the title, 558 of them from two
channels (Կարգին Shorts, Kargin Club) that hashtag other shows `#Կարգին` for reach.
Only 4 of the first 32 unmarked clips matched the archive. The title filter removed
266. The remaining 661 can't be told apart from titles alone ("Ծնող եմ կանչելու"
could be a sketch's name or another show's clip). Unmatched, they would have put up
to ~900 non-Kargin clusters into the owner's triage.

**How it came out (2026-11-03).** `gate_unclear.py` sampled up to 8 unmarked uploads
per channel (seed 509): 187 sampled, 176 matchable, 11 gone, private or sign-in only.
A channel is kept when at least 2 of its samples match the archive:

- **keep: 9 channels, 222 titles.** Կարգին Shorts 3/8, ՀայTV 5/7, Hayastan Armenia1991
  7/8, Kargin Tube 5/8 and others.
- **skip: 42 channels, 428 titles.** Kargin Club 1/8 with 212 titles,
  "KARGIN “KARGIN HAXORDUM” ЮМОР" 0/8 with 50, Armenian Style 0/8, HAYKO MKO TV 0/8.
- **triage: 3 Kaset-heavy channels, 11 titles.** Their material can't match a
  Haghordum-only archive, so the owner sees their samples.

The two big hashtag channels split, which is the point of judging per channel:
Կարգին Shorts really posts Kargin under bare titles, Kargin Club mostly doesn't.

**Re-sampled the same day, after a review note.** Eight samples were weak evidence for
the big skips. A channel truly matching at Կարգին Shorts' rate (37%) shows 0-1 of 8
about 1 time in 7. So samples now grow with the channel: 24 for ≥ 100 unmarked titles,
16 for ≥ 20, 8 otherwise. Keeping also needs a 20% match rate, not just 2 matches.

| Channel | Unmarked titles | First sample | Re-sample | Decision |
|---|---|---|---|---|
| Կարգին Shorts | 158 | 3/8 | 11/24 (46%) | keep |
| ՀայTV | 26 | 5/7 | 8/16 | keep |
| "KARGIN “KARGIN HAXORDUM” ЮМОР" | 50 | | 0/14 | skip |
| Armenian Style | 28 | | 0/16 | skip |
| **Kargin Club** | 212 | 1/8 | **4/21 (19%)** | skip under the rule, **but borderline** |

Kargin Club is referred to the owner with an estimate: about a third of its unmarked
titles may be Kargin, perhaps 30-40 of them new, among ~170 unmatched clusters to triage.

**Final, under the per-sketch rule (#21 revisited, decided the same night).** Scoring every
stretch on one archive sketch together, instead of the single best stretch, changed the
big channels' rates. Montage shorts cut one sketch into pieces that each scored under 2.0.
Same sample, same thresholds (`data/candidates/unclear_gate.csv`):

| Channel | Unmarked titles | Sample matched | Decision |
|---|---|---|---|
| Kargin Club | 212 | 14/24 (58%) | **keep** (was skip at 4/21) |
| Կարգին Shorts | 158 | 31/31 | keep |
| ՀայTV | 26 | 15/17 | keep |
| M A R C | 20 | 4/16 (25%) | keep (just over 20%) |
| "KARGIN “KARGIN HAXORDUM” ЮМОР" | 50 | 0/16 | skip |
| Armenian Style | 28 | 0/16 | skip |

Totals: **keep 11 channels, 452 titles** (93 of 123 samples matched); **skip 38 channels,
192 titles** (8 of 131); **triage 8 channels, 19 titles** (Kaset-heavy, or no sample
could be fetched). The kept channels' remaining unmarked titles were downloaded and
matched in the same chain.

**Known limit.** A channel with a single unmarked upload can never reach 2 matches. Its
one clip is either already in the archive (`have`) or skipped. That applies to 26
channels, one title each.

**Alternatives rejected.** Keeping every unmarked title (the earlier rule): it costs
the owner's time, and the extra YouTube requests raise the bot-check risk. Dropping
every unmarked title: that loses real sketches fan channels title by name only, which
was the reason they were kept in the first place.

**What would change this.** A channel whose unmarked uploads match the archive at a
high rate (then its unmatched unmarked uploads are worth triage). Or a missing sketch
later found to have been filtered out by the other-show list (then narrow the pattern).

**Correction (2026-11-04).** The triage rule for Kaset-heavy channels rested on "their
material can't match a Haghordum-only archive". The fan-pool map disproves it: 32 of 54
Kaset tapes contain archive sketches (79 distinct sketches, 499 of 2,350 min, 21%;
`data/compilations/timeline_pool.csv`). The rule's outcome stands, because sending those
channels to the owner's triage loses nothing. But Kaset uploads can be judged by match
evidence like any other channel. The next gate run should drop the Kaset exception.

---

## #21 — audfprint2 finds audio anywhere; matched hashes per query second decide

**Date:** 2026-11-03 · **Status:** active, **revisited 2026-11-03** (the threshold now scores
per archive sketch, and the speed claim was withdrawn), **2026-11-04** (hit caps; the
speed sweep found speed-shifted fan copies, 12 of 100) and **2026-12-24** (checked against
titles and dialogue; duplicates no longer add up)

**Checked independently, 2026-12-24.** Two tests that don't use audio:
- **Numbered titles:** 25 matched uploads name a sketch number. 21 matched exactly that
  sketch; the other 4 carry a fan's or KarginTV's own wrong number (score 7.5-12.4/s).
- **Dialogue:** a word of the upload's Armenian title occurs in the matched sketch's own
  dialogue for 342 of 444 matches (77%), against 5% for a random sketch. The 36 weakest
  matches, built from many small stretches, still reach 58% against 3%, so the lenient
  per-sketch sum stays: a stricter rule tried that day would have dropped them.

One fix: two uploads of one sketch are now scored separately and the better one counts.
Summing them counted the same audio twice (45 rows) and mixed two timelines. One verdict
moved (`kJP-4EiRnlQ`, a "best moments" cut: `have` → `new`).

**Revisited the same evening, after an independent methodology review.** Two claims
below did not hold on real fan data.

1. **"A clean gap at 2.0".** It came from a probe whose positives were all cut from the
   archive's own audio. Over 1,390 real screening clips, 244 (18%) score 1.0-3.0. The
   middle is montage shorts that cut one sketch into pieces, each piece under 2.0.
   - **Fix:** score per archive sketch (duplicates merged). Sum the hashes of every
     stretch on that sketch, divide by clip seconds (≥ 2.0), and require ≥ 30% of the
     clip in distinct seconds of the sketch, measured on the sketch's timeline so a
     repeated jingle doesn't count twice (`match_candidates.sketch_evidence`).
   - The gate uses the same rule.
2. **"No speed-shifted fan copies".** That test used the single-stretch rule and an
   unmeasured grid. The engine's tolerance is now measured on 10 archive clips
   (`data/audio_index/probe_2026-11-03/speed_tolerance.json`):
   - **tape-speed changes (pitch moves too):** survives only ±0.5% (10/10), half lost at
     ±1%, all lost at ±2%;
   - **tempo-only changes:** survives ±3% (10/10).
   - The old ±1.5/3/5% grid therefore left gaps. A 1%-step sweep on leftover `new` clips
     replaces it.
   - **The sweep's result (2026-11-04): speed-shifted fan copies exist.** 12 of 100 leftover
     `new` canonicals (Haghordum, unclear, Multer; seed 509) match an archive sketch once
     corrected: 10 at tempo x0.90 (uploads sped up ~11% with pitch kept), 1 at tempo x0.95,
     1 at tape speed x0.98. 6 of the 12 are Kargin Club. Three of the uploads name the
     sketch number in the title (424, 415, 402), and the engine matched each one to exactly
     that sketch. This meets the "What would change this" condition below: a speed pass over
     the `new` clusters is needed before the owner's triage, or ~1 in 8 of them are sketches
     the archive already has (`data/audio_index/probe_2026-11-03/speed_sweep.json`).
3. **Hit caps (2026-11-04).** audfprint computes every hit and its cap only slices the
   list, so `match()` now keeps every hit with >= 20 matched hashes plus the strongest
   up to the cap. No consumer accepts a hit under 30. The old "weakest kept >= 10% of the
   best" test both raised false alarms and called real copies noise. The rows it may have
   cut were re-matched: no verdict, cluster or timeline span moved
   (`_learnings/2026-11-04-0012_capped-match-lists-drop-real-hits-errors-get-ignored.md`).
   Query analyses are cached (`--hash-cache`) because they are ~85% of a match and the
   same for every index (`_learnings/2026-11-04-0040_audfprint-match-time-is-query-analysis.md`).

The adoption itself stands: on unmodified audio the engine still found everything at the
right offset.

**Decision.** `scripts/audio_index.py` wraps audfprint2 0.1.2 (landmark fingerprints,
Python, `match` dependency group). It indexes recordings and reports, for any query,
which recording holds it and at what offset. A hit is a match when its aligned hashes
per second of query reach **2.0**. The old first-60-seconds fingerprint
(`fingerprint_audio.py` + `detect_duplicates.py`) stays as it is for its own report.

**Why.** It was probed on 128 ground-truth queries (`data/audio_index/probe_2026-11-03/`,
scripts in `scripts/archive/`):
- **Every unmodified positive was found:** 23/23 known duplicates, 4/4 known contains,
  20/20 clips cut from mid-sketch, 20/20 behind a 20 s noise intro.
- **The density threshold sits in a clear gap.** The weakest true match scored 3.24/s;
  the strongest spurious one scored 1.14/s, across 102 spurious hits (shared intro
  stings of ~2.8 s, shared background songs, reversed speech, noise).
- **Offsets are exact:** the worst error across the 27 known pairs was 0.02 s against
  the August cross-correlation lags.
- **It finds sketches deep inside compilations**, which the old method could not. For
  example, `uObBR5ju488` sits at 9:31 inside `E0apclx3wqU`.
- **Indexing and matching are cheap:** all 702 archive files (34 h of audio) index in
  556 s on one core, and a 90 s query matches in about 2 s.

**The known gap: speed changes.** Clips sped up 4% failed completely (0/20 with pitch,
0/20 tempo only), and the same holds for our own fingerprint, so option (b) would not
have fixed it. It is accepted on evidence: of 187 real fan clips, 78 matched; of the 109
that did not, **none** matched after a ±3% or ±5% speed correction (both kinds). A second
pass on 494 real clips (170 matched) re-queried all 324 unmatched at ±1.5%: **0** matched.
No speed-shifted fan copy was seen in any of it (`data/audio_index/probe_2026-11-03/real_speed_check.json`).

**Alternatives rejected.**
- (b) extending our own Haitsma-Kalker fingerprint with a full-length index: no better
  on speed, and new code where a package already passes.
- (c) Olaf (C, needs WSL) and Panako (Java): Panako claims speed robustness, but the
  measurement says we don't need it.
- The default 14-bit time field: it wraps at about 380 s, and archive files run to 1,177 s,
  so the index uses 16 bits (~1,520 s). The engine refuses longer references rather than
  wrapping silently.

**What would change this.**
- A fan channel found to speed-shift its uploads (matches that appear only after a speed
  correction). Then add a speed sweep for unmatched clips, or move to Panako.
- A ground-truth miss at density ≥ 2.0 in future probes.
- audfprint2 breaking on a numpy or scipy upgrade. It's a 2025 repackaging of 2014 code.

---

## #20 — The file-number prefix comes from the `id` column, not from row position

**Date:** 2026-11-03 · **Status:** active

**Decision.** `download_audio.py`, `download_video.py` and `fetch_transcripts.py`
take each video's `NNN_` file prefix from its `id` in `kargin_eng.csv`, through the
new `scripts/archive_ids.py`. A video with no row there is an error, never a
default. Before this they re-counted the PUBLIC rows of `data/youtube_metadata.csv`.

**Why.** Re-counting after a filter meant one archive video turning unlisted would
shift the prefix of every later download onto the wrong number. That risk grows once
fan uploads join the archive (#19, Q19), because they disappear more often. The switch
moves no existing number: measured before changing anything, `id` equals the file
prefix on all 702 audio files, 704 video files, 702 contact sheets and 484 transcripts,
and equals the metadata row position for all 702. A test pins that last fact
(`tests/test_archive_ids.py`), and all three scripts ran with `--limit 0` and numbered
the 702 exactly as before.

**Alternatives rejected.** Keeping the count and relying on `audit_audio.py` check 6
plus a probe before each fetch: it catches a shift only after the fact. Removing the
public filter instead: the scripts would then try to download dead videos every run.

**What would change this.** A future id scheme that isn't a number (Phase C's stable
archive id, #19). `load_seq_of` is the one place to change then.

---

## #19 — Scope and ground rules for growing the archive beyond the 702

**Date:** 2026-11-03 · **Status:** active (no code yet; the plan is
`docs/superpowers/plans/2026-11-03-extend-archive.md`, whose section 3 holds every
answer with its consequences)

**Decision.**
- **In scope:** Kargin Haghordum, Kargin Multer and Kargin Kaset. Kargin Sketch Show (100 uploads on KarginTV) is **out**.
- **Segments:** sketches that exist only inside a longer video are in scope, so the segment model (Phase C) will be built, with a stable archive id that is not the YouTube id, covering both segments and swapping a dead upload for an alternate.
- **Compilations:** the archive's own ~8 stay and get marked as compilations; new ones from fan channels are only mined for the sketches inside, never added.
- **Which copy:** the archive's copy of a sketch must be public, embeddable, unblocked in Armenia and Germany, and not age-restricted; then the best quality wins. Other copies are kept as alternates.
- **New fields:** a `series` column, and the uploading channel shown on non-KarginTV pages.
- **Actors** come from text cues only (titles, descriptions, transcripts); the rest ship untagged and get tagged later.
- **Transcripts:** the batch re-upload, with the owner uploading the video.
- **Numbering:** the downloaders are hardened to read the row number from `id`.
- **Disk:** work within the 16 GB free.
- **Scout data:** `data/channel_scout/videos.json` is committed.

**Why.** All 702 sketches come from one channel, and the scout found 232 more
channels. Each answer is the owner's (interview, 2026-11-03).

Three answers overrode the recommendation:

- **Actors before publishing.** The trade accepted is incomplete actor pages for
  speed. Only 10% of standalone candidates name the Hayko+Mko pair in the title, and
  15% name any main actor in the title or description, so most new sketches will
  ship untagged. Face-based identification was explicitly ruled out: it identifies
  real people from their faces, which the annotation skill also forbids.
- **A disk hunt first.** It was declined. Screening audio is deleted between
  phases instead.
- **Keeping `videos.json` out of git.** Declined too; it's committed (9.2 MB).

**Alternatives rejected.**
- Haghordum only: drops the Kaset tapes the owner's friends share.
- Phase C conditional on a count: the owner wants those sketches regardless.
- Removing the old compilations: breaks shared links and hearts.
- Tagging actors before publishing: too slow, about 2-4 min per sketch.
- Gemini STT for transcripts: it costs money and was rated lower in the April spike.

**What would change this.**
- B20's availability check measures fan uploads dying often. Then the stable id stops being optional polish and moves ahead of Phase C's other work.
- Untagged sketches visibly hurt the actor pages. Then revisit Q11.
- The home page payload grows by more than ~25% (B16 gate). Then the archive needs a split payload before more sketches ship.

---

## #18 — Channel scouting: metadata only, strict Kargin signal, keep-all for dedicated channels

**Date:** 2026-10-27 · **Status:** active

**Decision.** To find sketches missing from the archive, `scripts/non_essential/scout_channels.py`
maps the YouTube channels that upload Kargin material and stores their video metadata in
`data/channel_scout/` (no downloads). Seeds are hand-entered links (`seeds.json`) and a
Playwright scrape of YouTube search (`pw_search_hits.json`). For each channel it lists
every upload, counts the ones with a Kargin signal, and keeps ALL uploads when at least
half carry one or the channel's own name does (a dedicated fan channel, where some
titles are just the sketch name or emoji), otherwise only the signal ones. Channels with no signal go to `channels_rejected.json`
with their counts, never silently dropped.

**Why.** All 702 archive sketches come from one channel, KarginTV, so everything missing
lives on other people's channels. The Data API lists uploads at 1 quota unit per 50, so
a whole channel costs almost nothing; the search scrape only finds the channels. The
signal is strict because the loose one was measurably wrong: "kargin" alone matched the
dozens of Turkish/Russian people surnamed Kargın the channel search returns, and a lone
"Hayko" kept 75 songs by the singer HT Hayko. Counting Hayko/Mko only as a pair dropped
202 of 8,121 matching rows (2.5%) and two whole channels, and kept every real case tested.
The channel-name rule came from the second run, which rejected about a dozen Armenian
channels like "ԿԱՐԳԻՆ HUB" and "Կարգին Ալիք" only because their upload titles never
say Kargin.

**Alternatives rejected.** Scraping channel pages with Playwright for durations and views
(slower, breaks on layout changes; the API is free and exact). Keeping every upload of
every channel (tens of thousands of unrelated videos from the big general channels).
Keeping only signal uploads everywhere (loses sketches on fan channels titled by name only).

**What would change this.** A dedicated channel whose sketches carry no signal at all
(the 50% rule then misses it; lower the share or add the channel by hand), or a review
of the kept rows finding a false-positive rate well above a few percent.

---

## #17 — Collections live in their own file, membership in one CSV column

**Date:** 2026-09-12 · **Status:** active

**Decision.** Hand-curated collections of sketches by situation (Թուղթ խաղում են,
Հեռուստացույցի առաջ, Բժշկի մոտ, Ճանապարհային ոստիկանը). Membership is a
`collections` column in `kargin_eng.csv` holding `;`-separated ascii slugs, so a
sketch can be in several. The Armenian name, description and order live in
`data/collections.csv`, and `scripts/build_collections.py` turns the two into
`web/public/data/collections.json`. The site reads that from server components
only: `/collections`, `/collections/[slug]`, a three-tile strip on the home page
and a chip on each sketch page. Nothing is added to the `Sketch` type.
*Revisited 2026-09-12:* the home-page strip is gone at the owner's request; the
search page is for searching. Collections are reached from the navbar,
`/collections` and the chips on sketch pages. `CollectionStrip.tsx` and the
`strip` slot on `SearchExperience` were removed with it.

**Why.** Every field on a sketch ships inside the home page's JavaScript, because
`SearchExperience` is a client component that imports the whole payload, and the
bot image copies `web/lib` plus `sketches.json`. A separate file keeps collections
out of both, and leaves the Firestore mirror and the bot untouched. Membership
belongs in the CSV because that is the curation source of truth the review UI and
the corrections flow already operate on; the names and descriptions do not,
because they are site copy, one row per collection rather than per sketch. Slugs
rather than Armenian names in the URL means renaming a collection never breaks a
link, unlike the actor pages which carry raw Armenian in the path.

**Why hand-curated.** The text annotations already carry a 24-topic taxonomy, but
its counts are the wrong shape: `family` covers 328 of 702 sketches and `money`
136. That is a filter, and the site already has filters. A collection is narrow and
situational, so the tooling only proposes: `seed_collection_candidates.py` writes
each candidate with the phrase that matched it as evidence, and a human decides. Of
286 proposals, 80 memberships were kept. The first pass at "doctor" matched 109
sketches because a doctor gets mentioned in passing everywhere; requiring a medical
setting cut it to 44.

**Alternatives rejected.** A `collections?: string[]` field on each sketch (simpler
pipeline, but ships membership to every visitor, re-syncs Firestore, and would have
tangled this commit with three files other sessions were mid-edit in; still the way
to go if collections ever become a home page filter chip). Generating collections
from the annotation topics (free, but produces 300-sketch "collections" nobody
would browse). A hand-written list of ids in the website (fastest, but membership
stops living in `kargin_eng.csv`, out of reach of the review tooling). Capping
collection pages at 48 cards like the actor pages (a collection page is the
destination, not a taster for search, and collections are small by construction).

**What would change this.** A collection passing about 60 members, where one page
stops being browsable and the actor cap starts to make sense. Wanting to filter the
home page by collection, which is the one thing the separate file makes harder.
Enough collections that hand-editing `data/collections.csv` gets tedious, which
would mean an editing surface in the review UI.

---

## #16 — The site quiz is hand-written from the sketch dialogue, with stills cut from the videos

**Date:** 2026-09-11 · **Status:** active

**Decision.** The three placeholder trivia levels are replaced by 10-question
levels (four so far) in the style of the fan-made Google Forms quizzes captured under
`data/google_forms/`: a still from the sketch plus a question whose quoted line
is the funniest beat of the sketch, with wrong options that are jokes in their own
right ("who was in our house while I was away: Stalin, Vardan Mamikonyan,
Casanova, or neighbour Gegham"; "half of my goods is left, half is right: shoes,
gloves, earrings, or socks"; "who is the stinker: the driver, the auntie, the one
who said 'yes, I grabbed it too', or you"). Every answer, and most wrong options,
come from the sketch's own curated dialogue in `kargin_eng.csv`. The first draft
was straight trivia with literal distractors ("what colour was the solution");
the owner's review sent it back, and the rule above is what replaced it. Stills are cut by
`scripts/extract_quiz_stills.py` from `data/video/` at a hand-picked timestamp
listed in `data/quiz/stills.json`, 640 px wide, and committed under
`web/public/quiz/` with per-question file names. The runner gained three optional
fields: a question image, per-option images, and a sketch id that becomes a link
once the quiz is checked. The pass mark, stars and best-score memory stay, but
every level is open from the start: the owner wants people to browse any level,
not grind level 1 to see level 2 (2026-09-12).

**Why.** The old quiz asked how many sketches the archive has and how many hours
they run - facts about the website, not about Kargin, and nothing a fan would play
twice. The four forms show what fans actually make, and the fun is in the wrong
answers: the pig really was fed chocolate and used diapers as well, Vagharshak papi
really did offer ten, fifty and a thousand first. A template can pick a line; it
cannot pick a tempting distractor, so the questions are written by hand and the
Armenian is reviewed by the owner before it ships. Stills because three of the four
forms are picture quizzes. Per-question file names so the URL does not carry the
video id and give the answer away.

**Alternatives rejected.** Gemini-drafted questions (cents to run, but generic
humor and the same review effort; still the way to go if volume is ever wanted).
Template-only "which sketch is this still from" with the annotation titles as
options (the titles often contain the answer). YouTube thumbnails instead of cut
stills (no control over the frame, and the thumbnail is often the punchline). A
JSON question bank with a generator writing `quizzes.ts` (one level of ten
questions does not need a build step).

**What would change this.** More than about three levels, or a wish to rotate
questions - then the questions move under `data/quiz/` and `quizzes.ts` is
generated. Evidence that a sketch appearing twice in one level makes the
picture question trivial - then one sketch per level. Accounts or a leaderboard -
then answers stop living only in `localStorage`.

---

## #15 — Hearts are kept per device and every toggle is logged; no public count yet

**Date:** 2026-09-11 · **Status:** active

**Decision.** A heart button on every sketch card and on the watch page. The
visitor's own hearts live in `localStorage` (no account), each change is logged to
`events` as `heart` or `unheart` with the sketch and where it was tapped, and the
home page shows a "my hearts" filter once there is at least one. No public count
is shown anywhere. Cards changed from one big `<a>` to an `<article>` with a
stretched link, so the heart is a sibling of the link rather than a button inside it.

**Why.** There are no accounts and no Firebase web SDK on the site (#7), so the
device is the only place a heart can be remembered without a login. Logging reuses
the existing event pipeline: the rules only needed two more values in the `type`
allowlist. Both directions are logged because a ranking built from hearts alone
would credit a sketch for a tap somebody took straight back. The filter is there
because a heart you can never see again is a gesture into nothing. Counts are held
back because one device is one voice - a second phone, or clearing site data, is a
second vote - so small numbers would mean little and are cheap to inflate.

**Alternatives rejected.** A per-sketch counter the client increments (rules cannot
tell a tap from a script, so it is a public ballot box); Firebase anonymous auth
with a per-visitor document (pulls in the auth SDK that #7 avoided, and still has
the same one-device ceiling); a separate `hearts` collection (events already carry
sessionId, sketchId and source, and #14's reason for splitting - free text a human
reads - does not apply); keeping the card as one `<a>` and stopping the click
inside it (an interactive element inside `<a>` is invalid HTML).

**What would change this.** Accounts (hearts would move server-side and follow the
person). Enough heart events to rank on - then dedupe by sessionId, net out
unhearts, and decide whether a "most loved" list is worth showing. One sessionId
hearting hundreds of sketches would be the sign it is being gamed.

---

## #14 — Visitor reports go to their own Firestore collection, and the bot keeps no state

**Date:** 2026-09-11 · **Status:** active

**Decision.** "Couldn't find it? Tell us" on the site and in the bot, writing to a
new `feedback` collection — separate from `events`, create-only, unreadable by any
client, shape- and size-capped in `firestore.rules`. The send is awaited and its
failure is shown to the person who wrote it. In Telegram the prompt is sent with
`force_reply` and identified by its own first character, so the bot holds no
server-side "who is mid-report" state.

**Why.** Usage data (#13) showed people searching for lines the archive does not
have, and no way to say so. Reports are the only place a visitor types free text a
human will read, which makes them a different risk shape from telemetry: longer,
retained, and worth spam-capping separately, so they do not share `events`'
allowlist. Awaiting the write matters because unlike logging, somebody is waiting
to hear it landed — a silent failure would cost the report and the goodwill.
`force_reply` is what makes the bot work at all: it runs on Cloud Run scaled to
zero, so anything held in memory between two updates is gone.

**Alternatives rejected.** Reusing `events` (would loosen the telemetry contract
that is the site's whole abuse surface, and mixes 1 KB of prose into rows meant to
be counted); an in-memory conversation state in the bot (evaporates on scale-down,
which is the normal case, not an edge case); collecting the Telegram username as a
contact (the bot is pseudonymous by design — people who want a reply are asked to
put a contact in their own words instead); a mailto: link (no record, no
structure, and it exposes an address to scrapers).

**What would change this.** Spam. There is no rate limiting beyond the size caps —
if reports get abused, App Check on the web and a per-user cooldown in the bot are
the next steps, and both are additive. Also worth revisiting once anyone actually
triages these: there is no read path today, by design, so reading them means the
admin SDK (`scripts/non_essential/report_usage.py` is the natural place).

---

## #13 — Phrase search scores words by rarity, and misspellings by edit distance

**Date:** 2026-09-11 · **Status:** active

**Decision.** When the exact substring pass returns little and the query has two or
more words, match the words individually and score each sketch by the share of the
query's *information* it accounts for — inverse document frequency, so rare words
decide and filler does not. One word per phrase (the rarest, or one the archive
never says) is additionally expanded to near-spellings, ranked by Levenshtein
distance rather than Fuse's score. Highlighting follows the same rule, marking
each matched word so a card shows why it was returned.

**Why.** Usage data on 2026-09-11 showed 13 of ~56 distinct site queries returning
nothing, nearly all multi-word — people typing a line they remembered. Two causes,
both confirmed in code: exact matching is a contiguous substring test, so stored
punctuation breaks it; and the fuzzy fallback indexed single words but was handed
the whole phrase, so it could never match. Measured on the 702-sketch archive
(before → after):

| query | old | new |
|---|---|---|
| `լավ կառնեմ էտ` | 0 results, 1903 ms | 38, 187 ms |
| `պապա պտի ասես` | 0, 1897 ms | 28, 25 ms |
| `էտքանը որ անում եմ` | 0, 2584 ms | 15, 108 ms |
| `ասես էդ մեկը սովրել` | 0, 3543 ms | 16, 173 ms |
| `սարո` (misspelling of the role Սամո) | 507, 598 ms | 68, 61 ms |

Rarity weighting is load-bearing: counting words equally returned 538 of 702
sketches for `պապա պտի ասես`, matched entirely on "պտի" and "եմ".

**Alternatives rejected.** Plain AND-of-words (a wrong remembered word zeroes the
query; and stopwords satisfy it); a fixed count of words to match (no threshold
separates "matched two filler words" from "matched the one word that mattered");
keeping Fuse for near-spellings — measured at 481-1096 ms per lookup against
85-130 ms for a length-bucketed edit-distance scan, and far less precise: it
offered 195 candidates for "կառնեմ" where 8 are within one edit, and its Bitap
score saturates on short words, giving "սամո" and 457 unrelated words an identical
0.25. Fuse is no longer imported, and `fuse.js` was removed from `package.json`
on 2026-09-11 — the archive's only search dependency is now its own code.

**What would change this.** A corpus large enough that scanning every sketch per
word costs too much (it is ~25-190 ms at 702, and grows linearly), or a real
index/embedding search if the bot ever gains a server. The thresholds are
fractions of `log(corpus size)`, so they do not need retuning as the archive grows.

---

## #12 — Sketch similarity via gemini-embedding-2 over the English detailed summaries

**Date:** 2026-09-08 · **Status:** active

**Decision.** Embed `summary_detailed_en` for all 702 sketches with
`gemini-embedding-2` on Vertex (3072-dim, `task_type=SEMANTIC_SIMILARITY`),
L2-normalize, and keep the full vectors and the full 702×702 cosine matrix
locally as the artifacts of record; ship only each sketch's top-10 neighbour
ids and scores. Script: `scripts/embed_annotations.py`. One API request per
document — see below.

**Why.** User picked the model from a presented shortlist. It was already
enabled on the project (same credits, same ADC, same SDK as the annotation
sweep — no new dependency), is Matryoshka-truncatable to 768 dims if vectors
ever need shipping, and is natively multimodal, so the 702 contact sheets and
audio files could later share one vector space. Whole corpus cost **$0.027** in
27.7s. Validated three ways: (1) all **23/23** strict duplicate pairs found
independently by audio fingerprinting rank #1 by cosine (mean 0.896 vs 0.553
background) — the embedding never saw the audio; (2) top-1 neighbours share a
topic 93.9% of the time vs 43.9% for random pairs (Jaccard 0.456 vs 0.121,
3.8×); (3) visual `location_fine` word-overlap is 6.6× random. Only 5
non-duplicate pairs exceed cosine 0.85, so the top end is sparse rather than
collapsed.

**Alternatives rejected.** Self-hosted open-weight embedders (Qwen3-Embedding,
BGE) — free and comparable at this corpus size, but add torch plus a model
download to a repo that has neither; Armenian-specialised models
(`armenian-text-embeddings-2`, the ate3 soup) — the documents being embedded
are English, so Armenian cross-lingual strength is not the relevant axis;
shipping full vectors (8.6 MB float32) — the site's data bundle was
deliberately cut to 1.6 MB, and precomputed neighbours cost 182 KB.

**Batching trap (load-bearing).** `embed_content(contents=[a,b,c])` returns
**one** embedding on Vertex, silently dropping the rest — verified at batch
sizes 2, 4 and 8. Batching would have produced 44 vectors for 702 documents,
misaligned against their video ids, with no error anywhere. The script sends one
document per request, parallelises with `--workers`, and asserts the returned
count on every call.

**Boilerplate-stripping tested and rejected (2026-09-08).** The obvious next
experiment — strip the formulaic "The sketch takes place in…" opener that 467 of
702 summaries share — was run for $0.027 into side-by-side `*__stripped`
artifacts. It lowered the similarity floor exactly as predicted (0.553 → 0.458)
and improved relative separation (2.29 → 2.63 sd), but neighbour *quality* got
slightly worse: at matched percentiles `full` has higher topic agreement in every
band (top 0.1%: 0.494 vs 0.468; top 1%: 0.321 vs 0.297). The opener carries the
setting and acts as an alignment anchor rather than noise. `full` stays the
shipping variant; both artifact sets are kept and `--variant` selects. Full
numbers in `_learnings/`.

**Ship neighbours by score, not by rank.** Good matches are scarce: only 53 of
702 sketches have any neighbour above cosine 0.85, 292 above 0.75, and 256
sketches have no neighbour above 0.72 at all. Quality tracks the score, not the
rank (sampled pairs are excellent ≥0.80, mixed 0.70–0.75, noise below 0.70 —
"The Boss and the Seductive Secretary" pairs with "Nazi Interrogation" at 0.669).
A fixed top-10 would show most sketches eight or nine unrelated matches, so the
surface should threshold around 0.75 and display fewer, often none. The full
matrix is on disk, so the cutoff is a one-line change with no re-embedding.

**Known limitation — provenance clustering.** The 12 Claude-written summaries
cluster with each other more than content alone explains: mean pairwise cosine
0.647 vs 0.603 for a content-matched control of Gemini rows with the same dark
profile (p=0.004), against 0.553 uniform-random. About half the gap is genuine
shared content (they are the 12 sketches the filter blocked, all dark) and half
is writing style. It affects 12 rows of 702, 8 of the 12 still take a Gemini row
as top-1, and the pairings it does produce are mostly correct — accepted rather
than fixed.

**What would change this.** Query-time semantic search (needs a server; the
static site has none, the bot does); a future re-annotation pass that rewrites
the 12 Claude rows in the Gemini register, which would remove the style artifact.

---

## #10 — Sketch dialogue is a bounded preview on cards, never a scroll box

**Date:** 2026-09-08 · **Status:** active

**Decision.** Card dialogue renders at most 5 lines inside a 128px `overflow-hidden`
box (faded at the cut, remainder counted as "+N տող"). No nested scrollers anywhere
in the browse or watch UI: the watch-page transcript became a native `<details>`
instead of a 288px scroll area.

**Why.** On touch, a drag inside an `overflow-y-auto` box scrolls that box, not the
page. The home page shipped 48 of them — one per card, 144px tall holding up to
5,271px of transcript — so on a phone most swipes landed in a trap. Measured on
the live site 2026-09-08: 48 trap elements on `/`, 1 on a watch page. After: 0 on
every route. This is the bug Hayk reported as "scrolling scrolls the description
instead of the page". Card heights went from 478–2,536px to 478–550px.

**Alternatives rejected.** `touch-action`/`overscroll-behavior` tuning (arbitrates
the gesture, keeps a 144px window onto 36 screenfuls — nobody reads a transcript
that way); keeping scroll on desktop only (two behaviours to maintain, and a wheel
over a card traps there too); CSS `line-clamp` (unreliable across multiple block
children — the pixel cap is deterministic).

**What would change this.** Anyone wanting full dialogue in the grid — it belongs
on the detail page, which the card links to. If cards ever need to be read rather
than scanned, the cap is one constant (`PREVIEW_LINES`).

---

## #11 — Actor pages cap at 48 cards and hand off to search

**Date:** 2026-09-08 · **Status:** active

**Decision.** `/actor/[name]` renders its first 48 sketches server-side and links to
`/?actor=<name>` for the rest, rather than every sketch the actor appears in.

**Why.** Hayko is in 532 sketches: that page shipped 3.25 MB of HTML, 11,129 DOM
nodes and stood 486 phone-screens tall — a long cellular download for a page nobody
scrolls to the end of. Capped it is 295 KB / 1,128 nodes / 40 screens, a 91% cut.
Search already filters by actor, sorts, and pages.

**Alternatives rejected.** A client-side "load more" like the home grid — tried and
measured: making `SketchGrid` a client component serialised all 532 sketch objects
into the RSC payload, so the page only fell to 2.2 MB (2.1 MB of it inline
`<script>`). Passing a full array across a `"use client"` boundary costs the whole
array whether or not it is rendered.

**What would change this.** Actor pages needing to be crawlable in full, or the
grid gaining server-side pagination via route segments.

---

## #9 — Text annotations: gemini-3-flash-preview, thinking off, schema v2 with visual input

**Date:** 2026-09-07 · **Status:** active (sweep completed 2026-09-07: 690/702 by
Gemini for $2.00; the 12 rows Google's content filter refused were annotated by
Claude Opus 5 in-session from identical input and carry `model: claude-opus-5`
plus a `provenance_note`. All 702 validate against the schema.)

**Decision.** Extract per-sketch annotation columns (titles hy+en, short + detailed
English summaries, keyword triplets hy/en/translit, verbatim catchphrases, topics
from a fixed 24-value vocabulary, humor types) with `gemini-3-flash-preview` on
Vertex AI, `thinking_budget=0`, structured output via `response_schema`, input =
curated text + YouTube transcript + visual annotation. Script:
`scripts/extract_text_annotations.py` (idempotent: atomic writes, skip-existing,
corrupt-file regeneration; parallel via `--workers`; per-call cost ledger
`data/gemini_spend_ledger.jsonl`).

**Why.** ArmBench-LLM (live leaderboard, checked 2026-09-07) ranks Gemini 3 Flash
#1 for Armenian (0.635), beating every Pro model — including Gemini's own
(3-pro 0.595, 3.1-pro 0.522). A 10-row pilot vs `gemini-3.8-flash` (unbenchmarked
on Armenian) showed no quality edge for 3.8 at higher cost. Disabling thinking cut
per-row cost ~55% ($0.0044 → $0.0020 v1) with zero observed quality loss across 10
rows (sometimes better scene coverage). Adding visual annotations (schema v2)
resolved premise-level errors: exposed seq 273 as a compilation, fixed seq 66's
two-scene coverage. Claude comparison (Sonnet/Opus subagents + Fable inline, 2
rows): Opus/Fable summaries were best (punchline capture), but the gap is confined
to summary depth — search fields were equivalent — and Claude costs ~$65 (Opus
API) or a large session-quota bite vs ≈$2.20 total on GCP credits. Full pilot
evidence: `data/text_annotations_pilot*/report.html`; total pilot spend $0.174.

**Alternatives rejected.** `gemini-3.8-flash` (no Armenian benchmark data, +25%
cost, no observed quality gain); Gemini Pro models (score *worse* on Armenian, cost
more); Claude models for the bulk sweep (quality edge real but narrow; cost/quota
profile wrong for 702 rows — reserved as an option for a hand-picked subset);
model self-reported `confidence` field (30/32 pilot outputs said "high" — dropped
in favor of code-side input profile); free-form tags (fragment into one-off
values — fixed vocabulary enforced by enum instead).

**Topic vocabulary (24).** Built from data, not intuition: aggregated
`location_fine`, `character_types` and `visual_synopsis` across all 702 visual
annotations plus the curated `location` column. Evidence-driven additions on
2026-09-07: `restaurant_cafe` (19 restaurant + 5 cafe locations, 11 waiter/8
bartender roles), `crime` (14 gangster), `wedding_funeral` (23 — weddings,
banquet halls, funeral processions, 4 hearses, wakes), `party_guests` (~40 —
birthdays, house parties, hosting), `leisure_outing` (~30 — zoo, museum,
theater, beach, fishing); `media_tv` renamed `media_showbiz` (53 hits span
stage/singers/reporters, not just TV). Validated on 13 rows: `other` fell from
5/10 rows to 1/10, and the three new values were each picked on rows known to
contain them. Rejected for thin evidence: `repair_construction` (23, `work`
covers it), `games_gambling` (14), emigration/abroad (8), barber/salon (2).
Humor-type vocabulary left at 9 — `parody` and `innuendo` were proposed and
declined by the user.

**What would change this.** ArmBench adding 3.5–3.8 Flash results that show a
meaningfully stronger model; visible quality gaps in the swept summaries (a
Claude re-pass on affected rows is the fallback); Gemini 3 Flash preview being
deprecated (move to the then-current Flash after a 10-row re-pilot).

---

## #8 — Telegram bot in Node/TS importing the website's search, on Cloud Run

**Date:** 2026-09-07 · **Status:** active

**Decision.** The Telegram bot (`bot/`) is Node/TypeScript with grammY and
imports `web/lib/search.ts` (plus translit/normalize/format/types) directly by
relative path — one search implementation for both surfaces. Hosting target is
Cloud Run in webhook mode (scale to zero); long polling for local dev. Data is
the same `sketches.json` artifact the site bundles, baked into the image.
Usage events go to the same Firestore `events` collection (source `bot`,
sha256-hashed user ids).

**Why.** The old project's central defect was two surfaces with duplicated
fuzzywuzzy search that drifted (see project CLAUDE.md). Importing the web lib
makes drift structurally impossible — the bot's tests assert an Armenian query
and its Latin transliteration hit the same sketches via the identical code
path. grammY chosen over Telegraf as the most actively maintained TS-first
framework (verified 2026-09-07). User picked all four options 2026-09-07:
runtime, hosting, v1 features (search + inline + /random), result UX
(youtu.be link that plays in-chat + site button).

**Alternatives rejected.** Python bot (re-implements search, guaranteed
drift); reviving `old/telegram_bot.py` (built on the duplicated-search
pattern); Firestore as the bot's data source (702 reads per cold query for
data that fits in memory).

**What would change this.** If the site ever drops the static-bundle data
model, the bot's fs-read of `sketches.json` moves with it. If bot traffic ever
exceeds polling comfort locally, webhook mode is already the deploy default.

---

## #7 — Log events over Firestore REST + fetch(keepalive), not the web SDK

**Date:** 2026-09-06 · **Status:** active

**Decision.** The site's usage logging writes to Firestore's REST
`documents:commit` endpoint with `fetch(keepalive)`; the Firebase web SDK is not
loaded on the logging path. Fields are clamped client-side; security rules
enforce the same contract as a backstop.

**Why.** Independent design review showed that lazy-loading the SDK at flush
time loses *entire short sessions* (the SDK chunk can't fetch + init + write
while the tab is being killed), and the SDK gives no keepalive guarantee on
unload. Rules apply to every access path including raw HTTPS, so REST loses no
security. `fetch(keepalive)` is what the current `lib/log.ts` fallback already
uses — delivery semantics are preserved exactly.

**Alternatives rejected.** Full web SDK (heavy, unload-unreliable);
`firebase/firestore/lite` (smaller, still no keepalive); keeping the Cloudflare
Worker (a server we no longer need).

**What would change this.** If the site later loads the Firestore SDK anyway
for interactive features, the logging path can piggyback on it — reopen then.

---

## #6 — Blaze plan with a ~$10 budget alert, not Spark

**Date:** 2026-09-06 · **Status:** active

**Decision.** The Firebase project runs on the Blaze (pay-as-you-go) plan with
a ~$10/month budget alert, even though expected steady-state cost is ≈ $0.

**Why.** Spark's Hosting cap is 10 GB transfer/month and the failure mode is
the site being *disabled* until next month. The built export is ~103 MB and one
widely shared link could plausibly hit the cap. Blaze keeps every free
allowance and converts the outage into a small bill; the user approved "a few
$/month". It also unblocks the Firestore→BigQuery extension for analytics later.

**Alternatives rejected.** Spark (site-goes-dark failure mode); pre-emptive
paid capacity (nothing to buy — Blaze is usage-priced).

**What would change this.** A real bill above a few $/month → investigate
traffic, consider tighter caching or moving bulk assets.

---

## #5 — Migrate to Firebase: static Hosting + Firestore, no SSR

**Date:** 2026-09-06 · **Status:** active

**Decision.** Move hosting from GitHub Pages to classic Firebase Hosting,
keeping the Next.js static export exactly as is. Firestore holds anonymous
usage events (replacing the Cloudflare Worker + Neon Postgres) and a mirror of
the sketch catalog for future dynamic features. `kargin_eng.csv` + annotations
in git remain the source of truth; a CI script syncs them into Firestore after
each successful deploy. Search keeps the statically bundled JSON.

**Why.** The user wants the site on GCP with Firestore as the foundation for
dynamic features. Since data edits are git commits, every change already
triggers a CI rebuild — SSR's "fresh data without rebuild" buys nothing here.
Serving the search index from Firestore would cost ~702 doc reads per visitor
(free tier exhausted at ~70 visitors/day) and be slower than CDN-cached static
chunks. Full design: `docs/superpowers/specs/2026-09-06-firebase-migration-design.md`.

**Alternatives rejected.** Firebase App Hosting SSR (big code migration, per-view
compute + reads, benefit void given the git workflow); hybrid static-plus-client-
rehydrate (two data paths for the same content, permanent staleness trap);
staying on Pages + adding Firestore only (rejected by the user — the point is
consolidating on GCP).

**What would change this.** Data starts being edited outside git (admin UI,
crowdsourcing) → revisit SSR/App Hosting. Sustained traffic past ~70k
reads/day on dynamic features → revisit the read model.

---

## #4 — Build all four uploads now, without waiting for pilot results

**Date:** 2026-08-02 · **Status:** active · **Reopens #3**

**Decision.** Build the remaining 57 videos into three more uploads
(`batch02`–`batch04`, 1.42 / 1.40 / 1.36 h) immediately, rather than waiting to
see whether the 30-clip pilot returns usable Armenian.

**Why.** Requested directly. Rendering is cheap and entirely local — roughly 30
minutes of CPU — and having all four ready means the uploads can be queued back
to back instead of serialised behind an ASR turnaround measured in hours.

**What this gives up.** #3's whole point was learning from one upload before
committing to the rest. If ASR comes back poor, the render time is wasted. That
cost is small and recoverable; the manifests and offsets stay valid regardless,
since only the audio content would be in question, never the split.

**Alternatives rejected.** Wait for the pilot (slower, and the only thing saved
is CPU time already sunk). Build all 87 as one upload (rejected in #3 and still
wrong — 5.89 h is a slow, all-or-nothing ASR job).

**What would change this.** If the pilot returns unusable text, stop before
uploading 02–04 and run the Whisper comparison in #1 instead. The renders can sit
on disk indefinitely; nothing forces them to be uploaded.

**Outcome (2026-08-02, same day).** All four were uploaded and returned captions.
**87 videos, 111,266 Armenian characters; 80 of 87 carry more than 500.** Only 3
are weak, and one of those is a 40-second clip. The risk this entry took on did
not materialise, and building ahead saved a full ASR turnaround per batch.

**Balancing note.** Batches are contiguous by curation id but balanced by
runtime, not clip count — durations are too uneven for equal counts (batch02 is
6 clips averaging ~14 min; batch04 is 26 averaging ~3 min).

---

## #3 — Pilot the batch with 30 clips before committing all 87

**Date:** 2026-08-02 · **Status:** revisited 2026-08-02, see #4

**Decision.** Build the first upload from a 30-clip sample (1.72 h) rather than
all 87 candidates (5.89 h).

**Why.** The full set runs 5.89 h. YouTube accepts that length on a verified
account, but ASR processing on a video that long is slow and, if it fails, tells
us nothing about *which* part failed. The sample costs one upload to learn
whether the whole approach produces usable Armenian text.

Selection is "drop clips over 6 minutes, then take the first 30 by curation id".
Six outliers (up to 19.6 min) dominate the total; excluding them yields a sample
whose median clip is 3.4 min — identical to the full 87's median, so the sample
is representative rather than merely short. Taking the 30 shortest would have
given 1.15 h but a 2.9 min ceiling.

**Alternatives rejected.** All 87 in one 5.89 h upload (slow feedback, all-or-
nothing). First 30 by id with no cap (2.81 h — over the 2 h target because of a
single 19.6 min clip). 30 shortest (1.15 h but skewed).

**What would change this.** If the pilot returns clean Armenian for most clips,
run the remaining 57 — splitting the >6 min outliers into their own batch.

---

## #2 — Split the returned transcript by manifest offsets, not on-screen markers

**Date:** 2026-08-02 · **Status:** active

**Decision.** Map captions back to source videos purely by timestamp against
`manifest.csv`'s `start_sec`/`end_sec`. The on-screen ID card is for human
verification only and is never parsed.

**Why.** YouTube captions are generated from audio. Nothing rendered on screen
reaches the caption track, so a visual ID cannot identify anything. Spoken
markers would reach it, but would be mis-transcribed and would corrupt the text
around each boundary. Durations are probed from the actual audio files, so
offsets are exact by construction.

Events are assigned by their **midpoint**, because ASR routinely emits a caption
window overlapping a boundary; midpoint puts it with the clip holding most of
it. Verified against synthetic captions: a deliberately straddling event landed
in the correct clip, and an event past the end was reported rather than silently
absorbed into the last clip.

**Alternatives rejected.** Spoken audio markers (corrupt neighbouring text).
On-screen text plus OCR (needless, offsets are already exact). Uploading each
clip separately would remove the split entirely, but `videos.insert` costs 1600
units against a 10,000/day quota — roughly 6 uploads/day. **Unverified; confirm
before scaling.**

**What would change this.** If the split reports many unassigned events, the
rendered audio has drifted from the manifest and the offsets are suspect.

---

## #1 — Get Armenian transcripts by re-uploading audio, not by running Whisper

**Date:** 2026-08-02 · **Status:** active

**Decision.** Concatenate the audio of videos lacking dialogue and upload it with
`defaultAudioLanguage` set explicitly to `hy`, then harvest YouTube's ASR.

**Why.** 618 of 702 videos have no usable transcript. YouTube's Armenian ASR is
good — the 84 `hy` tracks we hold are clean — but its language *auto-detection*
fails often on this audio: 92 videos came back Turkish, 48 English, 24 Russian,
20 Romanian. Wrong-language output is either empty (`[Müzik]` markers only) or
phonetic hallucination ("Chi Omega myrtana imports a culture jamming"). Setting
the language at upload removes the guess, which is the actual failure mode.

**Alternatives rejected.** Whisper large-v3 on the audio we already hold — no
upload, no quota, no waiting, and a GPU is available via the Colab CLI. Rejected
by the user in favour of shipping the upload route first. Note this was *not*
settled on measured quality: Armenian is low-resource for Whisper and it may be
better or worse than YouTube here. A three-way comparison was proposed (human
text vs YouTube `hy` vs Whisper, on the 84 videos that have both) and not run.

**What would change this.** If the 30-clip pilot returns poor Armenian, run that
bake-off before uploading the remaining 57 — the test set already exists.
