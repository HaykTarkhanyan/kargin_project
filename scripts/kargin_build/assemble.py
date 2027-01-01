"""Turn a joined CSV row into the site's sketch dict, and build the full list."""
import pandas as pd
from .parse import extract_video_id, parse_seq
from .canon import canonicalize_actors, canonicalize_location, canonicalize_languages
from .songs import load_songs
from .transcripts import load_transcripts, novelty
from .visual import load_visual
from .neighbors import load_neighbors
from .compilations import add_contents, load_spans
from .fan_names import load_fan_names
from .name_details import load_name_details
from .annotations import add_annotations, load_annotations

# Seed from the known cast; refined empirically from top non-allowlist tokens (Task 4).
ACTOR_ALLOWLIST = {
    "Հայկո", "Մկո", "Հասմիկ", "Լևոն", "Անդո", "Քրիստինե", "Աշոտ", "Արմինե",
    "Ռաֆո", "Արմեն", "Սմբո", "Մարի", "Հայո", "Սիմոնյան", "Հովո", "Սամվել", "Սամ",
    "Գեղամ", "Վաղո", "Պետրոսյան", "Վարդան", "Սաքո", "Մամիկոն", "Գագո",
    "Վաչո", "Ստյոպ", "Գուգո",
}
ACTOR_TYPOS = {"Հակյո": "Հայկո", "ՄԿո": "Մկո"}

# A transcript rides along only when at least this fraction of its sentences say
# something curation does not already contain.
#
# This replaced a length-ratio test, which measured the wrong thing. Curation and
# a transcript routinely run the SAME LENGTH while covering different parts of a
# sketch -- the curator writes the punchlines, the recogniser catches a monologue.
# The length rule dropped 26 of 31 pilot videos whose transcripts carried a median
# 27% new dialogue.
MIN_TRANSCRIPT_NOVELTY = 0.25


def _s(v):
    return "" if pd.isna(v) else str(v).strip()


def _fmt_date(raw):
    d = _s(raw).split(".")[0]                      # "20130410.0" -> "20130410"
    return f"{d[0:4]}-{d[4:6]}-{d[6:8]}" if len(d) == 8 else ""


def row_to_sketch(row, allowlist, typos, songs=None, transcripts=None, visual=None,
                  neighbors=None):
    vid = extract_video_id(_s(row.get("links")))
    actors, roles_extra = canonicalize_actors(_s(row.get("main_actors")), allowlist, typos)
    roles = _s(row.get("roles_names"))
    text = _s(row.get("text"))
    out = {
        "id": vid,
        "videoId": vid,
        "seq": parse_seq(_s(row.get("titles"))),
        "title": _s(row.get("titles")),
        "url": f"https://youtu.be/{vid}" if vid else "",
        "thumbnail": f"https://img.youtube.com/vi/{vid}/mqdefault.jpg" if vid else "",
        "text": text,
        "textCommon": _s(row.get("text_common")),
        "actors": actors,
        "actorsRaw": _s(row.get("main_actors")),
        "rolesNames": ", ".join([r for r in [roles, *roles_extra] if r]),
        "location": canonicalize_location(_s(row.get("location"))),
        "languages": canonicalize_languages(_s(row.get("languages"))),
        "lighting": _s(row.get("lighting")),
        "durationSec": int(row["duration_sec"]) if not pd.isna(row["duration_sec"]) else None,
        "viewCount": int(row["view_count"]) if not pd.isna(row["view_count"]) else None,
        "uploadDate": _fmt_date(row.get("upload_date")),
    }
    series = _s(row.get("series"))
    if series and series != "haghordum":       # the default is not worth a field on every row
        out["series"] = series
    uploader = _s(row.get("uploader"))
    if uploader and uploader != "KarginTV":    # a fan saved it: the page says who (owner, Q17)
        out["uploader"] = uploader
    # Omitted when empty rather than shipped as [] on all 702 rows: song
    # recognition covers only part of the archive, and an always-empty field is
    # exactly what the 2026-06-22 payload cleanup removed.
    found = (songs or {}).get(vid)
    if found:
        out["songs"] = found

    # Same rule as songs: omitted entirely when absent rather than shipped empty
    # on all 702 rows. Kept under its own key, never merged into `text` -- one is
    # a person's transcription, the other a machine's, and the page says which.
    #
    # Shipped only when it ADDS something, judged by how much of it curation does
    # not already say -- not by how long it is.
    tr = (transcripts or {}).get(vid)
    if tr:
        n = novelty(text, tr["text"])
        if n >= MIN_TRANSCRIPT_NOVELTY:
            out["transcript"] = {**tr, "novelty": round(n, 2)}

    # Machine-read scene metadata from the contact sheets. Ships whole (unlike
    # transcripts there is no novelty gate): even where curation is rich, the
    # visual layer holds facts text never carries — props, animals, drag, the
    # fine-grained setting.
    vis = (visual or {}).get(vid)
    if vis:
        out["visual"] = vis

    # Semantic neighbours (DECISIONS.md #12). Same omit-when-empty rule: only 292
    # of 702 sketches have a match above the cosine floor, and padding the rest
    # with weak ones is what the score threshold exists to prevent.
    sim = (neighbors or {}).get(vid)
    if sim:
        out["similar"] = sim
    return out


def _groups(by_id, duplicate_of):
    """Uploads of one recording, following every link: A-B and B-C are one group of three."""
    left, groups = set(by_id), []
    links = {v: set() for v in by_id}
    for v, others in duplicate_of.items():
        for d in others:
            if v in links and d in links:
                links[v].add(d)
                links[d].add(v)
    for v in by_id:
        if v not in left or not links[v]:
            continue
        group, todo = [], [v]
        while todo:
            x = todo.pop()
            if x in left:
                left.remove(x)
                group.append(x)
                todo += links[x]
        groups.append([by_id[x] for x in by_id if x in set(group)])
    return groups


def mark_duplicates(sketches, duplicate_of):
    """Point every second upload of a recording at the one to show: the most viewed.

    duplicate_of: {id: [ids]} from the symmetric `duplicate_of` column. A marked sketch
    keeps its page and its data; lists, search and the counts show the recording once, so
    the shown upload takes over what was curated only on the others. Words that differ go
    into `otherUploads`, which is searched but never displayed: without it "sketch 107",
    a hidden upload's title, found nothing."""
    by_id = {s["id"]: s for s in sketches}
    for group in _groups(by_id, duplicate_of):
        best = max(group, key=lambda s: (s["viewCount"] or 0, s["id"]))
        rest = [s for s in group if s is not best]
        for s in rest:
            s["dupOf"] = best["id"]
        for field in ("actors", "languages"):
            best[field] = list(dict.fromkeys(v for s in [best, *rest] for v in s[field]))
        for field in ("text", "textCommon", "songs", "topics", "visual"):
            if not best.get(field):
                have = next((s[field] for s in rest if s.get(field)), None)
                if have:
                    best[field] = have
        if best["location"] == "Այլ":
            best["location"] = next((s["location"] for s in rest if s["location"] != "Այլ"), "Այլ")
        # one recording, one name: a fan copy was matched to only one of the uploads
        for field in ("fanName", "alsoKnownAs"):
            have = next((s[field] for s in [best, *rest] if s.get(field)), None)
            if have:
                for s in group:
                    s[field] = have
        words = lambda s: [s["title"], s["textCommon"], s["text"], s["rolesNames"], (s.get("transcript") or {}).get("text", "")]
        own = set(words(best))
        other = [w for s in rest for w in words(s) if w and w not in own]
        best["otherUploads"] = "\n".join(dict.fromkeys(other))


_METADATA_COLS = ["video_id", "duration_sec", "view_count", "upload_date", "uploader"]


def build_all(kargin_csv, metadata_csv, allowlist=ACTOR_ALLOWLIST, typos=ACTOR_TYPOS,
              songs_csv=None, transcripts_dir=None, visual_dir=None, neighbors_json=None,
              fan_names_csv=None, annotations_dir=None, title_fixes_csv=None, compilations_csv=None,
              name_details_csv=None):
    k = pd.read_csv(kargin_csv)
    m = pd.read_csv(metadata_csv)
    missing = [c for c in _METADATA_COLS if c not in m.columns]
    if missing:
        raise ValueError(f"metadata CSV missing required columns: {missing}")  # loud fail
    m = m[_METADATA_COLS]
    if m["video_id"].duplicated().any():
        dups = m.loc[m["video_id"].duplicated(), "video_id"].tolist()
        raise ValueError(f"metadata CSV has duplicate video_ids: {dups[:10]}")  # a left-merge would fan out rows
    k["video_id"] = k["links"].map(lambda u: extract_video_id(u) if isinstance(u, str) else None)
    if k["video_id"].isna().any():
        raise ValueError(f"{k['video_id'].isna().sum()} rows have no parseable video_id")  # loud fail
    df = k.merge(m, on="video_id", how="left")
    if len(df) != len(k):
        raise ValueError(f"row count changed in merge: {len(k)} -> {len(df)} (duplicate video_ids?)")
    songs = load_songs(songs_csv) if songs_csv else {}
    transcripts = load_transcripts(transcripts_dir) if transcripts_dir else {}
    visual = load_visual(visual_dir) if visual_dir else {}
    neighbors = load_neighbors(neighbors_json) if neighbors_json else {}
    sketches = [row_to_sketch(r, allowlist, typos, songs, transcripts, visual, neighbors)
                for _, r in df.iterrows()]
    names = load_fan_names(fan_names_csv) if fan_names_csv else {}
    stray = set(names) - {s["id"] for s in sketches}
    if stray:
        raise ValueError(f"fan names for ids that are not sketches: {sorted(stray)[:10]}")  # loud fail
    details = load_name_details(name_details_csv) if name_details_csv else {}
    stray = set(details) - {s["id"] for s in sketches}
    if stray:
        raise ValueError(f"name details for ids that are not sketches: {sorted(stray)[:10]}")  # loud fail
    for s in sketches:
        s.update(names.get(s["id"], {}))
        if s["id"] in details:
            s["nameDetail"] = details[s["id"]]
    if "duplicate_of" in df.columns:
        mark_duplicates(sketches, {v: [extract_video_id(u) for u in _s(d).split(";") if u.strip()]
                                   for v, d in zip(df["video_id"], df["duplicate_of"])})
    if annotations_dir:       # after the fan names and duplicates: an AI title is the last resort
        add_annotations(sketches, load_annotations(annotations_dir, title_fixes_csv,
                                                   [f"{s['text']} {s['textCommon']}" for s in sketches]))
    if compilations_csv:      # after the duplicates, so each sketch inside is the listed upload
        add_contents(sketches, load_spans(compilations_csv))
    # A neighbour id that is not itself a sketch would silently vanish in the UI.
    known = {s["id"] for s in sketches}
    dangling = {n["id"] for s in sketches for n in s.get("similar", [])} - known
    if dangling:
        raise ValueError(f"neighbour ids not present as sketches: {sorted(dangling)[:10]}")  # loud fail
    return sketches
