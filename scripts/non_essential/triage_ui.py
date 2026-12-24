"""
Local triage page for new candidate sketches (plan step A6,
docs/superpowers/plans/2026-11-03-extend-archive.md).

One item per cluster of copies of the same recording, from data/candidates/matches.csv:
every `new` and `new*` cluster with at least one copy still playable, plus a seeded sample
of 30 `have` verdicts to spot-check the engine. Fan uploads die (92 of 418 clusters lost
every copy between 3 Nov and 24 Dec 2026), so refresh first: fetch_candidate_status.py,
then match_candidates.py. The chosen copy (A5) plays from data/candidates/video/ when it was
saved (backup_candidates.py), else in a YouTube embed; the alternates are listed and can be
picked instead. build_strips.py adds a strip of frames per video, and data/candidates/hints.csv
(video_id, scope, why, shape, have) a guess that preselects the buttons: Enter confirms it.

Each save APPENDS a row to data/candidates/decisions.csv (the latest row per cluster
wins), so closing the tab never loses work. Binds to 127.0.0.1 only.

Usage:
  uv run --group review python scripts/non_essential/triage_ui.py      # then open http://127.0.0.1:5056
"""

from __future__ import annotations

import argparse
import csv
import logging
import random
import re
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_file

ROOT = Path(__file__).resolve().parents[2]
CAND = ROOT / "data" / "candidates"
DECISIONS = CAND / "decisions.csv"   # --decisions overrides it (tests write elsewhere)
FIELDS = ["decided_at", "cluster_id", "canonical_video_id", "scope", "shape", "already_in_archive",
          "archive_id_note", "bad_copies", "title_needs_curation", "notes"]
SCOPES = {"haghordum", "multer", "kaset", "out_of_scope", "not_kargin"}
SHAPES = {"one_sketch", "compilation", "fragment"}   # fragment: a piece of a sketch, a lead for a full copy
SPOTCHECK_N = 30
MAX_NOTE = 5000         # longer is refused with a 400, never silently cut
MAX_ARCHIVE_NOTE = 500
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
_WRITE_LOCK = threading.Lock()   # overlapping saves must not interleave appends (lost a row in review)

app = Flask(__name__, template_folder=str(ROOT / "scripts" / "review_templates"))
log = logging.getLogger("triage_ui")


def latest_decisions() -> dict[str, dict]:
    if not DECISIONS.exists():
        return {}
    return {r["cluster_id"]: r for r in csv.DictReader(open(DECISIONS, encoding="utf-8"))}


def decision_for(members: list[dict], done: dict[str, dict]) -> dict | None:
    """The newest saved decision for this cluster, under whatever id it had then.

    A cluster's id is the smallest video id in it, so re-running the matcher can rename a
    cluster (a new copy joins, two clusters merge). The old id is still one of its members,
    so looking up every member keeps the owner's answer instead of asking again."""
    found = [done[m["video_id"]] for m in members if m["video_id"] in done]
    return max(found, key=lambda d: d["decided_at"]) if found else None


_CACHE: dict = {"mtime": None, "items": []}


def load_hints() -> dict[str, dict]:
    """{video_id: {scope, why, shape?, have?}}: guesses made beforehand, shown as guesses."""
    path = CAND / "hints.csv"
    if not path.exists():
        return {}
    hints = {r["video_id"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}
    wrong = {v: h["scope"] for v, h in hints.items() if h["scope"] not in SCOPES}
    if wrong:
        raise ValueError(f"hints.csv: scope must be one of {sorted(SCOPES)}: {dict(list(wrong.items())[:5])}")
    wrong = {v: h["shape"] for v, h in hints.items() if (h.get("shape") or "one_sketch") not in SHAPES}
    if wrong:
        raise ValueError(f"hints.csv: shape must be one of {sorted(SHAPES)}: {dict(list(wrong.items())[:5])}")
    return hints


def _build_items() -> list[dict]:
    """Clusters to triage, built once per version of matches.csv (plain Python: pandas
    per-group overhead made this 5.5 s, run on every save)."""
    rows = list(csv.DictReader(open(CAND / "matches.csv", encoding="utf-8")))
    by: dict[str, list[dict]] = {}
    for r in rows:
        by.setdefault(r["cluster_id"], []).append(r)
    items = []
    # nothing to watch, nothing to add: counted in the log, still in matches.csv
    dead = {cid for cid, ms in by.items() if all(m["status"] == "gone" for m in ms)}
    for cid, members in by.items():
        if cid in dead:
            continue
        verdicts = {m["verdict"] for m in members}
        if verdicts & {"new", "new*"}:
            items.append((cid, "new*" if "new*" in verdicts else "new", members))
        elif any(m.get("extra_sec") and m["status"] != "gone" for m in members):
            items.append((cid, "longer", members))
    # Spot-checks come only from clusters not already queued (a new* cluster also has a
    # `have` member; sampling it again would queue it twice with conflicting defaults).
    queued = {cid for cid, _, _ in items}
    have_ids = sorted({r["cluster_id"] for r in rows if r["verdict"] == "have"} - queued - dead)
    rng = random.Random(509)
    for cid in rng.sample(have_ids, min(SPOTCHECK_N, len(have_ids))):
        items.append((cid, "spotcheck_have", by[cid]))
    out, hints = [], load_hints()
    for cid, kind, members in items:
        members = sorted(members, key=lambda m: (m["role"] != "canonical", m["video_id"]))
        if kind == "longer":         # the longest copy is the one to judge
            members.sort(key=lambda m: -float(m.get("extra_sec") or 0))
        for m in members:
            m["local"] = (CAND / "video" / f"{m['video_id']}.mp4").exists()
            m["strip"] = (CAND / "strips" / f"{m['video_id']}.jpg").exists()
        out.append({"cluster_id": cid, "kind": kind, "members": members, "size": len(members),
                    "official": any(m["source"] == "kargintv" for m in members),
                    "hint": next((hints[m["video_id"]] for m in members if m["video_id"] in hints), None)})
    n_dead = sum(1 for cid in dead if {m["verdict"] for m in by[cid]} & {"new", "new*"})
    log.info(f"left out {n_dead} new clusters: every copy is gone from YouTube")
    # Official uploads first, then the most-copied (popular) sketches, then the rest, and
    # the ones with a guess together at the end: mostly one Enter each.
    out.sort(key=lambda x: (x["kind"] == "spotcheck_have", x["kind"] != "longer", x["hint"] is not None, (x["hint"] or {}).get("why", ""),
                            not x["official"], -x["size"], x["cluster_id"]))
    return out


def queue() -> list[dict]:
    """The cached clusters plus the CURRENT decisions (re-read per request: cheap, and the
    one thing that changes while the page is open)."""
    mtime = (CAND / "matches.csv").stat().st_mtime
    if _CACHE["mtime"] != mtime:
        _CACHE["items"], _CACHE["mtime"] = _build_items(), mtime
    done = latest_decisions()
    out = []
    for x in _CACHE["items"]:
        d = decision_for(x["members"], done)
        out.append({**x, "decided": d is not None, "decision": d})
    return out


@app.route("/")
def index():
    return render_template("triage.html")


def _media(folder: str, video_id: str, ext: str):
    if not VIDEO_ID.fullmatch(video_id):
        abort(404)
    path = CAND / folder / f"{video_id}{ext}"
    if not path.exists():
        abort(404)
    return send_file(path, conditional=True)      # conditional: byte ranges, so the player can seek


@app.route("/video/<video_id>")
def video(video_id: str):
    return _media("video", video_id, ".mp4")


@app.route("/strip/<video_id>")
def strip(video_id: str):
    return _media("strips", video_id, ".jpg")


@app.route("/api/queue")
def api_queue():
    return jsonify(queue())


@app.route("/api/decide/<cluster_id>", methods=["POST"])
def api_decide(cluster_id: str):
    # JSON only (no force=True): a text/plain cross-site POST from another page in the
    # browser must not be able to record decisions.
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        abort(400, "body must be a JSON object sent as application/json")
    known = {x["cluster_id"]: x for x in queue()}
    if cluster_id not in known:
        abort(404, f"unknown cluster {cluster_id}")
    members = {x["video_id"] for x in known[cluster_id]["members"]}
    if d.get("canonical_video_id") not in members:
        abort(400, "canonical_video_id is not a member of this cluster")
    if d.get("scope") not in SCOPES:
        abort(400, f"scope must be one of {sorted(SCOPES)}")
    if d.get("shape") not in SHAPES:
        abort(400, f"shape must be one of {sorted(SHAPES)}")
    bad_in = d.get("bad_copies", [])
    if not isinstance(bad_in, list) or not all(isinstance(v, str) for v in bad_in):
        abort(400, "bad_copies must be a list of video ids")
    unknown = [v for v in bad_in if v not in members]
    if unknown:
        abort(400, f"bad_copies holds ids that are not in this cluster: {unknown[:5]}")
    if d["canonical_video_id"] in bad_in:
        abort(400, "the chosen copy is also marked bad; pick another copy or un-mark it")
    for flag in ("already_in_archive", "title_needs_curation"):
        if not isinstance(d.get(flag, False), bool):
            abort(400, f"{flag} must be true or false")
    notes, archnote = d.get("notes", ""), d.get("archive_id_note", "")
    if not isinstance(notes, str) or not isinstance(archnote, str):
        abort(400, "notes and archive_id_note must be strings")
    if len(notes) > MAX_NOTE or len(archnote) > MAX_ARCHIVE_NOTE:
        abort(400, f"notes over {MAX_NOTE} or archive note over {MAX_ARCHIVE_NOTE} characters; shorten it")
    row = {"decided_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "cluster_id": cluster_id,
           "canonical_video_id": d["canonical_video_id"], "scope": d["scope"], "shape": d["shape"],
           "already_in_archive": "yes" if d.get("already_in_archive", False) else "no",
           "archive_id_note": archnote, "bad_copies": ";".join(bad_in),
           "title_needs_curation": "yes" if d.get("title_needs_curation", False) else "no",
           "notes": notes}
    with _WRITE_LOCK:
        new_file = not DECISIONS.exists()
        with open(DECISIONS, "a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new_file:
                w.writeheader()
            w.writerow(row)
    log.info(f"decided {cluster_id}: {row['scope']}/{row['shape']} canonical {row['canonical_video_id']}")
    return jsonify({"ok": True})


def main() -> int:
    global DECISIONS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decisions", type=Path, default=DECISIONS)
    ap.add_argument("--port", type=int, default=5056)
    args = ap.parse_args()
    DECISIONS = args.decisions
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(ROOT / "logs" / "triage_ui.log", encoding="utf-8")])
    if not (CAND / "matches.csv").exists():
        raise FileNotFoundError("data/candidates/matches.csv missing: run match_candidates.py first")
    q = queue()
    shown = {m["video_id"] for x in q for m in x["members"]}
    lost = sorted(set(latest_decisions()) - shown)
    if lost:
        log.warning(f"{len(lost)} saved decisions belong to clusters no longer in the queue "
                    f"(kept in {DECISIONS.name}): {lost[:5]}")
    log.info(f"{len(q)} clusters to triage ({sum(x['decided'] for x in q)} already decided); "
             f"open http://127.0.0.1:{args.port}  (decisions -> {DECISIONS})")
    app.run(host="127.0.0.1", port=args.port, debug=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
