"""Draw the pictures that shared links show: one for every page that is not a sketch (those show their thumbnail).

Writes one HTML page with all cards, 1200 x 630 each, and web/lib/cards.json, which says whose card is
whose. Claude photographs every card with Playwright into web/public/og/<file>. Run it after adding an
actor, a collection or a section; until then such a page shows the card of the archive.

Usage (~1 s):
    python scripts/build_share_cards.py --html <somewhere>/cards.html
    then serve that folder and take an element screenshot of every .card, jpeg, quality 82
"""
from __future__ import annotations

import argparse
import html
import json
import logging
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler(LOG_DIR / "build_share_cards.log", encoding="utf-8")])
log = logging.getLogger(__name__)

# address, file, title as on the page, sign, colour of the band
SECTIONS = [
    ("/", "home", "Գտի՛ր ցանկացած պահը", "", "#D90012"),
    ("/collections/", "collections", "Հավաքածուներ", "📚", "#F2A800"),
    ("/stats/", "stats", "Վիճակագրություն", "📊", "#0033A0"),
    ("/songs/", "songs", "Երաժշտություն", "🎵", "#D90012"),
    ("/soundboard/", "soundboard", "Ֆրազների պատ", "💬", "#F2A800"),
    ("/quizzes/", "quizzes", "Քուիզ", "❓", "#0033A0"),
    ("/find-my-name/", "find-my-name", "Գտի՛ր քո անունը", "🔎", "#D90012"),
    ("/data/", "data", "Տվյալները", "🗂️", "#0033A0"),
    ("/changelog/", "changelog", "Նորություններ", "🆕", "#F2A800"),
    ("/about/", "about", "Մասին", "🎬", "#D90012"),
]
SIGNS = {"cards": "🃏", "tv": "📺", "doctor": "🩺", "traffic_police": "🚓", "multer": "✏️"}
# Chosen by eye: sketches where nobody else of the cast is listed and the thumbnail shows one adult.
# The data knows who plays in a sketch, not who is on its thumbnail.
PICKED = {"Հայկո": ["P-82k6qN3KU", "LYmYokgBBx4", "keoWCJkrdqs"], "Մկո": ["qNDzi744SCY", "lfKiq6Qe880", "L3dPl0iBJ3g"]}
LATIN = dict(zip("աբգդեզէըթժիլխծկհձղճմյնշոչպջռսվտրցւփքօֆ",
                 "a b g d e z e y t zh i l kh ts k h dz gh ch m y n sh o ch p j r s v t r ts v p k o f".split()))


def latin(name: str) -> str:
    return "".join(LATIN.get(c, c) for c in name.lower().replace("ու", "u").replace("և", "ev"))


def build() -> tuple[list[dict], dict[str, str]]:
    sketches = json.loads((WEB / "public/data/sketches.json").read_text(encoding="utf-8"))
    collections = json.loads((WEB / "public/data/collections.json").read_text(encoding="utf-8"))
    main = sorted((s for s in sketches if not s.get("dupOf")), key=lambda s: -(s["viewCount"] or 0))
    used: set[str] = {v for l in PICKED.values() for v in l}

    def scenes(pool: list[dict], n: int = 3) -> list[str]:
        """The most viewed ones that no other card shows; a small group may repeat one rather than stay empty."""
        pick = [s for s in pool if s["videoId"] not in used][:n]
        pick += [s for s in pool if s not in pick][: n - len(pick)]
        used.update(s["videoId"] for s in pick)
        return [s["videoId"] for s in pick]

    cards, by_id = [], {s["id"]: s for s in sketches}
    names = Counter(a for s in sketches for a in s["actors"])
    # the smallest groups choose first: the others have plenty
    for c in sorted(collections, key=lambda c: len(c["sketchIds"])):
        pool = sorted((by_id[i] for i in c["sketchIds"]), key=lambda s: -(s["viewCount"] or 0))
        cards.append({"path": f"/collections/{c['slug']}/", "file": f"collection-{c['slug'].replace('_', '-')}", "title": c["name"],
                      "sign": SIGNS.get(c["slug"], "📚"), "colour": "#F2A800", "scenes": scenes(pool)})
    for name, _ in sorted(names.items(), key=lambda x: (x[1], x[0])):
        # scenes where few others play, so that the picture shows this person
        pool = sorted((s for s in main if name in s["actors"]), key=lambda s: (min(len(s["actors"]), 3) if names[name] > 20 else 0, -(s["viewCount"] or 0)))
        cards.append({"path": f"/actor/{name}/", "file": f"actor-{latin(name)}", "title": name, "sign": "🎭", "colour": "#0033A0", "scenes": PICKED.get(name) or scenes(pool)})
    filmed = [s for s in main if s["id"] not in next(c["sketchIds"] for c in collections if c["slug"] == "multer")]  # no cartoons on the cards of the sections
    for path, file, title, sign, colour in SECTIONS:
        pool = [s for s in filmed if s.get("songs")] if file == "songs" else [s for s in filmed if s["textCommon"]] if file in ("soundboard", "quizzes") else filmed
        cards.append({"path": path, "file": file, "title": title, "sign": sign, "colour": colour, "scenes": scenes(pool, 4 if file == "home" else 3)})
    files = [c["file"] for c in cards]
    if len(set(files)) != len(files):
        raise SystemExit(f"two pages want the same file: {[f for f, n in Counter(files).items() if n > 1]}")
    return cards, {c["path"]: c["file"] + ".jpg" for c in sorted(cards, key=lambda c: c["path"])}


STYLE = """
*{box-sizing:border-box;margin:0}body{background:#777}::-webkit-scrollbar{display:none}
.card{width:1200px;height:630px;position:relative;overflow:hidden;background:#FBF3E2;color:#1A1410;font-family:Anton,'Noto Sans Armenian',sans-serif;margin-bottom:20px}
.card h1{position:absolute;left:56px;top:56px;width:480px;height:400px;display:flex;align-items:center;font-weight:800;line-height:1.12;letter-spacing:-.5px}
.sign{position:absolute;right:24px;bottom:106px;width:112px;height:112px;z-index:2;border-radius:50%;border:6px solid #1A1410;background:var(--c);display:grid;place-items:center;font-size:56px;box-shadow:8px 8px 0 #1A1410}
.shot{position:absolute;width:404px;height:227px;border:6px solid #1A1410;box-shadow:12px 12px 0 #1A1410;object-fit:cover;background:#1A1410}
.s0{left:764px;top:20px;transform:rotate(3deg)}.s1{left:556px;top:166px;width:350px;height:197px;transform:rotate(-4deg);z-index:1}.s2{left:760px;top:296px;transform:rotate(2deg)}
.home .shot{width:330px;height:186px;transform:none;box-shadow:8px 8px 0 #1A1410}.home .s0{left:500px;top:34px}.home .s1{left:846px;top:34px}.home .s2{left:500px;top:234px}.home .s3{left:846px;top:234px}
.one .shot{width:540px;height:304px;left:606px;top:92px}
.home h1{width:420px}
.band{position:absolute;left:0;right:0;bottom:0;height:92px;border-top:6px solid #1A1410;background:var(--c);display:flex;align-items:center;justify-content:space-between;padding:0 56px;font-size:36px;font-weight:800;color:#fff}
.band.dark{color:#1A1410}.band b{font-weight:700;font-size:30px;background:#FFFDF7;color:#1A1410;border:4px solid #1A1410;border-radius:10px;padding:6px 16px}
"""
FIT = """
await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => i.dataset.bad = 1)));
for (const h of document.querySelectorAll('h1')) { const s = h.firstElementChild; let n = 104; for (h.style.fontSize = n + 'px'; n > 30 && (s.scrollWidth > h.clientWidth || s.offsetHeight > h.clientHeight); n -= 2) h.style.fontSize = n + 'px'; h.dataset.size = n; }
document.title = 'ready';
"""


def page(cards: list[dict]) -> str:
    def one(c: dict) -> str:
        shots = "".join(f'<img class="shot s{i}" src="https://img.youtube.com/vi/{v}/hqdefault.jpg">' for i, v in enumerate(c["scenes"]))
        sign = f'<div class="sign">{c["sign"]}</div>' if c["sign"] else ""
        dark = " dark" if c["colour"] == "#F2A800" else ""
        return (f'<div class="card {"home" if c["path"] == "/" else "one" if len(c["scenes"]) == 1 else ""}" id="{c["file"]}" style="--c:{c["colour"]}"><h1><span>{html.escape(c["title"])}</span></h1>{shots}{sign}'
                f'<div class="band{dark}"><span>Կարգին Արխիվ</span><b>karginhaghordum.am</b></div></div>')
    return ('<!doctype html><html lang="hy"><head><meta charset="utf-8"><title>…</title>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Noto+Sans+Armenian:wght@700;800&display=block">'
            f'<style>{STYLE}</style></head><body>{"".join(map(one, cards))}<script type="module">{FIT}</script></body></html>')


if __name__ == "__main__":
    t0 = time.time()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--html", required=True, type=Path, help="where the page with all cards goes; not part of the site")
    args = ap.parse_args()
    cards, index = build()
    args.html.write_text(page(cards), encoding="utf-8")
    (WEB / "lib/cards.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    log.info(f"{len(cards)} cards in {args.html}, {time.time() - t0:.1f} s")
