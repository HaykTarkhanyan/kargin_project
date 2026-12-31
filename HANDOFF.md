# Handoff

Pick-up note for the next session, overwritten at the end of each one. The history is in
`_work_sessions/`. Last written 2026-12-31 (`_work_sessions/2026-12-24-1256_review-and-fixes.toml`).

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

1. **Q42, yes or no: split the one-block dialogues into lines?** 88 sketches were typed as one long block,
   so there is no line to give a time to, and almost none has a clickable line. The words are recognised,
   so the block could be broken at the pauses in speech, on the page only: same words, same order, and
   `kargin_eng.csv` stays as it is. Times for the 171 sketches YouTube never captioned are done
   (OhanASR, DECISIONS #32). **The hand-typed text wins**, always (the owner, 2026-12-27).
   Optional: Ohan over the sketches that have YouTube's times would fill gaps (115 lines instead of 103
   of 158 in the test).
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
- `web/public/google099b7b684e9be28d.html` proves to Google Search Console that the site is ours
  (Aik's Google account, 2026-12-31). It must stay. How it works: global skill `site-launch-seo`.
- Learnings: `_learnings/`, one file per lesson. Decisions: `DECISIONS.md`.
