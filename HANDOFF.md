# Handoff

Pick-up note for the next session, overwritten at the end of each one. The history is in
`_work_sessions/`. Last written 2026-12-28 (`_work_sessions/2026-12-24-1256_review-and-fixes.toml`).

## State

- **Archive:** 902 videos of 878 recordings: 718 Haghordum, 152 Kaset, 8 Multer. 188 come from fan
  channels (rows 715-902, DECISIONS #30); those uploads can disappear, so our copies matter.
- **Growing it (plan: `docs/superpowers/plans/2026-11-03-extend-archive.md`):** candidates are found,
  matched, saved, triaged and added (DECISIONS #28-#30). To look for more: `scout_channels.py`.
- **Site:** live at karginhaghordum.am, deployed from `main`. Since 2026-12-24: fan names, lines
  that play from their second, topics, a search that lives in the address (DECISIONS #25).
- **Bot:** the running one is the old version. The code is ahead of it (`scripts/deploy_bot.py`).
- **What to do next:** `docs/2026-12-24-review-and-todo.md`, with ids (D = database, C = code, U = UI).

## Waiting on the owner

1. **Nothing for the captions.** On the site: batches 13, 14, 16, 17, 22 and, since 28 Dec, 25, 28, 32.
   The twelve batches 24-35 hold the 229 sketches of 15, 18, 19, 20, 21 and 23 again, half as long
   (24+25 = 15, 26+27 = 18, 28+29 = 19, 30+31 = 20, 32+33 = 21, 34+35 = 23). Missing on 28 Dec, 11:36:
   24, 26, 27, 29, 30, 31, 33, 34, 35, and all six long ones. Whichever comes first is used.
   Next: `fetch_batch_captions.py` (once), `split_batch_transcript.py` per batch, `build_site_data.py`,
   tests, push. **The hand-typed text wins** (the owner, 2026-12-27: it is usually more accurate).
   Transcripts only add times and what nobody typed. `kargin_eng.csv` must not change in this step:
   `git diff --stat kargin_eng.csv` stays empty (602 typed dialogues, 114,392 words), and
   `test_the_typed_dialogue_reaches_the_site_untouched` passes.
2. **Eight videos with a second scene** (`data/candidates/decisions.csv`, shape `compilation`): the
   part we don't have could become sketches of its own (plan Phase C).
3. **From September:** the Armenian names and descriptions in `data/collections.csv` and the 80
   collection memberships are drafts that nobody has reviewed.
4. **`domain-dialog.md`** is a leftover Playwright dump. Delete it if you agree.

## Gotchas

- A push to `main` deploys the site. Docs-only commits can use `[skip ci]`. Never push twice
  during a deploy.
- `data/candidates/video/` can't be downloaded again once an upload is gone. Never delete a file there
  before its sketch is in the archive or rejected.
- Environment: `uv sync --python 3.11 --group review --group firebase --group match`.
- Low RAM looks like broken tests: free ~2.5 GB before `npm test` or `npm run build`.
- Learnings: `_learnings/`, one file per lesson. Decisions: `DECISIONS.md`.
