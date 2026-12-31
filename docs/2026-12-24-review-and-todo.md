# Review of the November work, and what to do next

24 December 2026. The review covers the archive-extension pipeline (3-4 November), the data it
produced, and the live site. Every number below was measured today unless it says "guess".

## Where it stands (24 December, evening)

Aik asked Claude to carry on alone, so most of the list below is done. The text of each item
is kept as it was written.

| | Items |
|---|---|
| **Done** | D1 (by Claude, at Aik's request, DECISIONS #29), D3 (188 sketches, DECISIONS #30), D2, D5, C1, C3, C2 (`scripts/ingest_new.py`), C5 (`scripts/yt_download.py`), U8, U11, C4 (letters on the way to a word), U1 (for sketches with timed text), U2, U3, U4, U5, U7, U9, U10 |
| **Partly** | D3 (the 12 official videos are in, rows 703-714; fan uploads wait for D1), C7 (scripts moved, Python pinned) |
| **Needs you** | D6 (171 sketches without times: how, or not at all, Q40), D8 (a second copy of the videos) |
| **Open, Claude can do** | D4 with C6, U6 (folded away for now; Armenian versions need Gemini) |
| **Can't be done as planned** | D7: of 99 sketches without an actor, text names one for a single sketch. 14 others had the actor typed in the wrong column, and that is fixed. The rest need someone who watches them |
| **New** | N1: put the bot live again. Its code now shows fan names and skips second uploads, but the running bot is the old version |

## If you only do five things

1. **D1** Triage the new sketches. Everything else about growing the archive waits for it.
2. **D2** Give the "sketch 107" titles real names. We already have names for 316 of them.
3. **U1** Let people click a line and land on that second. The home page already promises it.
4. **U2** Put the search in the page address, so a search can be shared and the back button works.
5. **C1** Load the sketch data separately, before the archive grows by hundreds of sketches.

## What the review found

**The matching itself is good.** I checked it two ways that don't use audio. Of 25 matched uploads
that name a sketch number, 21 matched exactly that sketch, and the other 4 were mislabelled by the
uploader. And a word from the upload's title turns up in the matched sketch's dialogue 77% of the
time, against 5% for a random sketch.

**Fixed today:**

| Problem | Effect |
|---|---|
| yt-dlp was installed without the part that solves YouTube's challenge, and its warnings were switched off | Random failed downloads since November, now gone |
| Sped-up fan copies were filed as new (6 of 9 numbered Kargin Tube uploads) | A small speed pass now catches the common speeds |
| The triage page would have shown 92 dead videos | Left out of the queue, counted in the log |
| Re-running the matcher could lose triage answers | Answers now follow the recording |
| A sketch uploaded twice counted twice in a match score | One wrong verdict corrected |
| The downloaders missed YouTube's bot check when it came with a curly apostrophe | They stop properly now |
| Sketch pages never showed the hand-typed dialogue | Shown again on 602 pages |
| All 702 sketch pages had the same title and no share picture; no sitemap | Each has its own; sitemap added |

**The surprise: fan uploads disappear.** 258 of 1,936 videos that were up on 3 November are gone,
including the whole Kargin Club channel (223 videos). 92 possible new sketches went with them. All
702 archive videos are still up. The living new ones are being saved to this laptop now.

## Database

**D1. Triage the new sketches.** *You, 2-3 hours at ~30 s each (guess). Needs nothing else.*
About 327 clusters, fewer once the speed pass is done. The 12 official KarginTV ones come first.
Start it with `uv run --group review python scripts/non_essential/triage_ui.py`.

**D2. Real names for numbered sketches.** *Me: a review page. You: ~40 minutes of picking (guess).*
598 of 702 titles are only a number. Fan copies give us a name for 316 of them, such as
«ՍԻՐԱՎԵՊ» for sketch 602 and «ՇՈՖԵՐԸ ՆԱԽԱՐԱՐԸ» for 650. It also fixes failed searches: a visitor
typed "gna fr" and got nothing, though sketch 657 is known as «ԳՆԱ ՖՐՖՐԱ».

**D3. Add what you approve (Phase B).** *Me, after D1.*
The plan has the 20 steps. Two scripts are still missing: one that adds rows safely and one that
suggests actors from the text.

**D4. Look into the unexplained footage.** *Me first, then you.*
In 254 long fan videos, 4,252 of 7,980 minutes match nothing we have. Kaset tapes are the best
place to look: 32 of 54 contain archive sketches. Before you review any of it, I should re-check it
for sped-up copies, because the same trick is surely in there.

**D5. A monthly check for dead videos.** *Me, small.*
All 702 archive videos, plus the candidates. Free, about 60 of 10,000 daily quota units.

**D6. Timed dialogue for the rest.** *You upload, I build and split (DECISIONS #31). Free.*
Done for the 188 new sketches (batches 07-12). Of the 416 older sketches with typed
text but no times, 245 are done and 171 are parked: YouTube never captioned them (Q40, HANDOFF.md).

**D7. Fill in missing actors.** *Me: suggestions. You: a glance.*
104 sketches have no actor, so they are missing from actor pages and filters.

**D8. A second copy of the videos.** *You.*
6.5 GB of archive video, and soon ~3 GB of rescued sketches, live only on this laptop. An external
disk or a cloud bucket would do.

## Code

**C1. Load sketch data separately.** *Me, medium.*
Every home page visit downloads one 793 KB script (2.6 MB unpacked) holding all 702 sketches. With
300 more it grows by about 40%.

**C2. One command for growing the archive.** *Me, medium.*
It takes ten scripts in the right order. In November a throwaway script ran them, and it is gone.

**C3. Bring CI up to date.** *Me, small.*
It runs Node 20, which is past its end of life; your laptop has Node 26. It also never runs the
audio engine's own test, because that package isn't installed there.

**C4. Cleaner usage statistics.** *Me, small.*
228 of 896 logged searches are one or two letters, typed on the way to a real word. Your own visits
are counted too.

**C5. One downloader module.** *Me, small.*
Five scripts each carry their own copy of the YouTube settings. Today's bug had to be fixed in four
places.

**C6. Fix the timeline's double-check.** *Me, small, together with D4.*
The 10-second comparison fails on re-encoded fan audio. It wrongly rejected matches covering up to
140 minutes.

**C7. Tidy up.** *Me, small.*
`PROGRESS.md` still says "Pre-rewrite", and about six finished one-off scripts sit among the ones
that run the project. Python should be pinned to 3.11: the project's environment had vanished and
your default is now 3.14.

## UI and UX

**U1. Click a line, land on that second.** *Me, medium.*
The home page says «անցիր ուղիղ YouTube-ի այդ վայրկյանին», but today only songs do that. It can
work now for the 242 sketches with timed transcripts, and for the rest after D6.

**U2. Search in the page address.** *Me, small.*
A search can't be shared or bookmarked, and opening a sketch then going back loses it.

**U3. Show each sketch once.** *Me, small. Your call on which copy.*
48 rows are second uploads of the same recording, and both appear in results and in "random".

**U4. Results higher on phones.** *Me, small.*
The first card starts 735 px down, below the counters, two buttons and the filter box. Once someone
types, those could fold away.

**U5. Drop the "Այլ" label.** *Me, tiny.*
363 of 702 cards carry a bright blue badge that says "Other". It tells nobody anything.

**U6. Armenian scene descriptions.** *Me, small. Costs a little, price check first.*
All 702 are in English on an Armenian site. Translate them, or fold them away.

**U7. A heart you can see.** *Me, tiny.* Before someone taps it, it is white on white. Open since September.

**U8. A shorter menu.** *Me, small. Your call on the groups.*
Eleven items. On a phone the open menu covers about two thirds of the screen.

**U9. Help when a search finds nothing.** *Me, small, after D2.*
84 of 668 different searches returned nothing. Offer the closest names and lines instead of an
empty page.

**U10. Titles for the other pages.** *Me, tiny.* Actor pages, statistics and songs still share the home page's title.

**U11. Mark the compilations.** *Me, small (Phase S).*
Eight archive videos are several sketches in one. Their page could list what is inside and when.
