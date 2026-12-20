"""Find and download extra Wikimedia Commons photos for the discover page.

Step 1, find candidates (small previews + one contact sheet per place):
    python scripts/fetch_discover_photos.py candidates <work_dir> [set ...]
Step 2, after picks-<city>.json files exist in <work_dir> (place id -> list of candidate numbers):
    python scripts/fetch_discover_photos.py download <work_dir> [set ...]

Step 2 saves the chosen photos to images/discover/<id>-2.jpg, -3.jpg ... and writes
research/discover/photos-<set>.json (place id -> [{image, image_credit}]).
For a place with no main photo yet, the first pick becomes the main photo, <id>.jpg.

Optional second pass for places that found little (simpler Commons searches; a query written "ov:words" searches Openverse):
    python scripts/fetch_discover_photos.py extra <work_dir> <queries.json>

Places with no photo yet also get up to four frames from their YouTube video as last-resort candidates.
To add those frames to places searched earlier:
    python scripts/fetch_discover_photos.py stills <work_dir> <place id> [place id ...]

All requests go through one slow queue, because Commons rate-limits parallel callers.
"""
import html
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import unquote

import requests
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "research" / "discover"
# batch 1 files already have a main photo; the "-city" batch gets its main photo here too
SETS = [f"{c}{batch}" for batch in ("", "-city", "-photo", "-more") for c in ("kl", "bangkok", "chiang-mai", "siem-reap")]
API = "https://commons.wikimedia.org/w/api.php"
SESSION = requests.Session()
SESSION.headers["User-Agent"] = "TripPhotoFetch/1.0 (personal trip planning script; python-requests)"
MAX_CANDIDATES = 12
GENERIC = {"temple", "temples", "mosque", "museum", "park", "national", "palace", "village", "market", "waterfall",
           "cave", "caves", "lake", "garden", "gardens", "hill", "forest", "fort", "river", "bridge", "church",
           "cathedral", "sunset", "boat", "from", "with", "near", "thailand", "malaysia", "cambodia", "bangkok",
           "chiang", "kuala", "lumpur", "siem", "reap", "angkor", "royal", "old", "stone", "view", "viewpoint"}


def get(url, **kw):
    """GET with a pause and a retry when Commons says to slow down."""
    for attempt in range(6):
        try:
            r = SESSION.get(url, timeout=60, **kw)
        except requests.exceptions.ConnectionError:   # dropped connection: wait and try again
            time.sleep(10)
            continue
        if r.status_code in (429, 503):
            wait = int(r.headers.get("Retry-After", 0) or 0) or 20 * (attempt + 1)
            print(f"    rate limited, waiting {wait}s")
            time.sleep(wait)
            continue
        time.sleep(0.4)
        return r
    raise RuntimeError(f"gave up on {url}")


def api(**params):
    """Call the Commons API. It answers HTTP 200 with an "error" body when search is too busy, so retry on that."""
    params.update(format="json", formatversion="2")
    for attempt in range(10):
        data = get(API, params=params).json()
        if "error" not in data:
            return data
        print(f"    api error {data['error'].get('code')}, retrying")
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Commons API kept failing: {data['error'].get('code')}")


def tokens(text):
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return {w for w in text.split() if len(w) >= 4 and w not in GENERIC}


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


IMAGE_PROPS = dict(prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=500,
                   iiextmetadatafilter="Artist|LicenseShortName")


def usable(pages, main_title, source, min_width=1280, min_shape=0.9):
    out = []
    for pg in pages or []:
        info = (pg.get("imageinfo") or [{}])[0]
        w, h = info.get("width", 0), info.get("height", 1)
        if pg["title"] == main_title or info.get("mime") != "image/jpeg" or w < min_width:
            continue
        if not min_shape <= w / h <= 2.4 or "thumburl" not in info:
            continue
        meta = info.get("extmetadata", {})
        size = 1920 if w >= 1920 else 1280 if w >= 1280 else 960
        out.append({
            "title": pg["title"],
            "thumb": info["thumburl"],
            "full": info["thumburl"].replace("/500px-", f"/{size}px-"),
            "page": info["descriptionurl"],
            "artist": strip_tags(meta.get("Artist", {}).get("value", ""))[:80] or "Unknown",
            "license": strip_tags(meta.get("LicenseShortName", {}).get("value", "")) or "see source",
            "source": source,
        })
    return out


def spread(items, n):
    """Pick n items spread evenly through the list (neighbours are often near-copies)."""
    if len(items) <= n:
        return items
    return [items[round(i * (len(items) - 1) / (n - 1))] for i in range(n)]


def find_candidates(place):
    credit_url = re.search(r"https://\S+$", place.get("image_credit", ""))
    main_title = unquote(credit_url.group(0).split("/wiki/")[1]).replace("_", " ") if credit_url else ""
    want = tokens(place["name"])
    found, picked_cats = [], []

    hint = (place.get("commons_category") or "").replace("Category:", "").strip()
    if hint:
        picked_cats = ["Category:" + hint]
        res = api(action="query", generator="categorymembers", gcmtitle=picked_cats[0], gcmtype="file", gcmlimit=80, **IMAGE_PROPS)
        found += sorted(usable(res.get("query", {}).get("pages"), main_title, "category"), key=lambda m: m["title"])
    elif main_title:
        pages = api(action="query", titles=main_title, prop="categories", clshow="!hidden", cllimit=50)["query"]["pages"]
        cats = [c["title"] for c in pages[0].get("categories", [])]
        scored = [(len(want & tokens(c)), c) for c in cats]
        scored = [s for s in scored if s[0] > 0]
        if scored:
            info = api(action="query", titles="|".join(c for _, c in scored), prop="categoryinfo")["query"]["pages"]
            files = {p["title"]: p.get("categoryinfo", {}).get("files", 0) for p in info}
            scored = sorted((s for s in scored if files.get(s[1], 0) >= 2), key=lambda s: (-s[0], files[s[1]]))
            picked_cats = [c for _, c in scored[:2]]
        for cat in picked_cats:
            res = api(action="query", generator="categorymembers", gcmtitle=cat, gcmtype="file", gcmlimit=80, **IMAGE_PROPS)
            members = usable(res.get("query", {}).get("pages"), main_title, "category")
            found += sorted(members, key=lambda m: m["title"])

    by_title = {}
    for c in spread(found, 9):
        by_title.setdefault(c["title"], c)

    query = place.get("photo_search") or re.sub(r"\(.*?\)", "", place["name"]).strip()
    res = api(action="query", generator="search", gsrsearch=query, gsrnamespace=6, gsrlimit=25, **IMAGE_PROPS)
    for c in usable(res.get("query", {}).get("pages"), main_title, "search"):
        if len(by_title) >= MAX_CANDIDATES:
            break
        by_title.setdefault(c["title"], c)
    return list(by_title.values()), picked_cats


def video_of(place, set_name):
    """The place's YouTube video: inline, or from videos-<set>.json for batch 1."""
    if place.get("video"):
        return place["video"]
    vpath = SRC / f"videos-{set_name}.json"
    return json.load(open(vpath, encoding="utf-8")).get(place["id"]) if vpath.exists() else None


def add_stills(place, set_name, kept, folder):
    """Add frames from the place's video as last-resort candidates (not free-licensed; credited to the channel)."""
    video = video_of(place, set_name)
    if not video or not re.fullmatch(r"[\w-]{11}", video.get("id", "")):
        return 0
    page = f"https://www.youtube.com/watch?v={video['id']}"
    if any(c["page"] == page for c in kept):
        return 0
    added = 0
    for name in ("maxres1", "maxres2", "maxres3", "maxresdefault"):   # three frames from the video, then its cover
        url = f"https://i.ytimg.com/vi/{video['id']}/{name}.jpg"
        r = get(url)
        if r.status_code != 200 or len(r.content) < 15_000:
            continue
        n = len(kept) + 1
        (folder / f"{n}.jpg").write_bytes(r.content)
        kept.append({"n": n, "title": f"Video still ({name}) from: {video.get('title', '')}"[:110], "thumb": url, "full": url,
                     "page": page, "artist": (video.get("channel") or "YouTube")[:80], "license": "video still",
                     "source": "video still"})
        added += 1
    return added


def contact_sheet(place, cands, folder, sheet_path):
    """Main photo (tile 0) plus numbered candidates, 4 per row."""
    tile_w, tile_h, cols = 400, 300, 4
    tiles = [("0 MAIN", ROOT / place["image"])] if place.get("image") else []
    tiles += [(str(c["n"]), folder / f"{c['n']}.jpg") for c in cands]
    if not tiles:
        return
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), "#222")
    draw = ImageDraw.Draw(sheet)
    for i, (label, path) in enumerate(tiles):
        x, y = (i % cols) * tile_w, (i // cols) * tile_h
        try:
            with Image.open(path) as im:
                im = im.convert("RGB")
                im.thumbnail((tile_w - 4, tile_h - 4))
                sheet.paste(im, (x + (tile_w - im.width) // 2, y + (tile_h - im.height) // 2))
        except Exception as e:
            print(f"    ! tile {label}: {e}")
        draw.rectangle([x, y, x + 74, y + 22], fill="#000")
        draw.text((x + 5, y + 5), label, fill="#fff")
    sheet.save(sheet_path, "JPEG", quality=80)


def candidates(work, sets):
    for city in sets:
        if not (SRC / f"{city}.json").exists():
            continue
        for place in json.load(open(SRC / f"{city}.json", encoding="utf-8")):
            folder = work / "cand" / place["id"]
            if (folder / "candidates.json").exists():
                continue
            folder.mkdir(parents=True, exist_ok=True)
            try:
                cands, cats = find_candidates(place)
            except Exception as e:
                print(f"! {place['id']}: {e}")
                continue
            kept = []
            for c in cands:
                r = get(c["thumb"])
                if r.status_code != 200 or len(r.content) < 3000:
                    continue
                c["n"] = len(kept) + 1
                (folder / f"{c['n']}.jpg").write_bytes(r.content)
                kept.append(c)
            if not place.get("image"):   # places with no photo yet may fall back on a frame from their video
                add_stills(place, city, kept, folder)
            (folder / "candidates.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
            sheets = work / "sheets" / city
            sheets.mkdir(parents=True, exist_ok=True)
            contact_sheet(place, kept, folder, sheets / f"{place['id']}.jpg")
            print(f"{place['id']}: {len(kept)} candidates | categories: {cats}")


def openverse(query):
    """Creative Commons photos (mostly Flickr) from the Openverse index."""
    r = get("https://api.openverse.org/v1/images/", params={"q": query, "page_size": 20})
    if r.status_code != 200:
        print(f"    openverse {r.status_code} for {query!r}")
        return []
    out = []
    for x in r.json().get("results", []):
        w, h = x.get("width") or 0, x.get("height") or 1
        if w < 1000 or not 0.7 <= w / h <= 2.4 or x.get("source") == "wikimedia":
            continue
        licence = "CC " + (x.get("license") or "").upper() + " " + (x.get("license_version") or "")
        out.append({"title": x.get("title") or "untitled", "thumb": x["thumbnail"], "full": x["url"],
                    "page": x["foreign_landing_url"], "artist": (x.get("creator") or "Unknown")[:80],
                    "license": licence.strip(), "source": "openverse: " + query})
    return out


def extra(work, args):
    """Second pass for thin places: args[0] is a JSON file, place id -> list of simpler search queries.

    New candidates are added after the existing ones (numbers continue) and the contact sheet is redrawn.
    """
    queries = json.load(open(args[0], encoding="utf-8"))
    places = {}
    for st in SETS:
        if (SRC / f"{st}.json").exists():
            for pl in json.load(open(SRC / f"{st}.json", encoding="utf-8")):
                places[pl["id"]] = (st, pl)
    for pid, qs in queries.items():
        st, place = places[pid]
        folder = work / "cand" / pid
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "candidates.json"
        kept = json.load(open(path, encoding="utf-8")) if path.exists() else []
        have = {c["page"] for c in kept}
        found = []
        for q in qs:
            try:
                if q.startswith("ov:"):   # Openverse allows only about 10 anonymous searches a day, so it is opt-in
                    found += openverse(q[3:])[:12]
                else:
                    res = api(action="query", generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=20, **IMAGE_PROPS)
                    found += usable(res.get("query", {}).get("pages"), "", "search: " + q, min_width=1000, min_shape=0.7)[:8]
            except Exception as e:
                print(f"    ! {q!r}: {e}")
        added = 0
        for c in found:
            if c["page"] in have or added >= 14:
                continue
            have.add(c["page"])
            r = get(c["thumb"])
            if r.status_code != 200 or len(r.content) < 3000:
                continue
            c["n"] = len(kept) + 1
            (folder / f"{c['n']}.jpg").write_bytes(r.content)
            kept.append(c)
            added += 1
        path.write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
        (work / "sheets" / st).mkdir(parents=True, exist_ok=True)
        contact_sheet(place, kept, folder, work / "sheets" / st / f"{pid}.jpg")
        print(f"{pid}: +{added} (now {len(kept)})")


def stills(work, ids):
    """Add video stills to places that already went through the search (place ids given on the command line)."""
    for st in SETS:
        if not (SRC / f"{st}.json").exists():
            continue
        for place in json.load(open(SRC / f"{st}.json", encoding="utf-8")):
            if place["id"] not in ids:
                continue
            folder = work / "cand" / place["id"]
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / "candidates.json"
            kept = json.load(open(path, encoding="utf-8")) if path.exists() else []
            added = add_stills(place, st, kept, folder)
            path.write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
            (work / "sheets" / st).mkdir(parents=True, exist_ok=True)
            contact_sheet(place, kept, folder, work / "sheets" / st / f"{place['id']}.jpg")
            print(f"{place['id']}: +{added} stills (now {len(kept)})")


def download(work, sets):
    out_dir = ROOT / "images" / "discover"
    for city in sets:
        picks_path = work / f"picks-{city}.json"
        if not picks_path.exists():
            print(f"! no {picks_path.name}")
            continue
        picks = json.load(open(picks_path, encoding="utf-8"))
        has_main = {p["id"]: bool(p.get("image")) for p in json.load(open(SRC / f"{city}.json", encoding="utf-8"))}
        photos = {}
        for pid, numbers in picks.items():
            if not numbers:
                continue
            cands = {c["n"]: c for c in json.load(open(work / "cand" / pid / "candidates.json", encoding="utf-8"))}
            for n in numbers:
                c = cands.get(n)
                if not c:
                    print(f"  ! {pid}: no candidate {n}")
                    continue
                slot = len(photos.get(pid, [])) + (2 if has_main.get(pid) else 1)
                dest = out_dir / (f"{pid}.jpg" if slot == 1 else f"{pid}-{slot}.jpg")
                if not dest.exists():
                    r = get(c["full"])
                    if r.status_code != 200 or len(r.content) < 30_000:
                        print(f"  ! {pid} #{n}: download failed ({r.status_code})")
                        continue
                    dest.write_bytes(r.content)
                photos.setdefault(pid, []).append({
                    "image": f"images/discover/{dest.name}",
                    "image_credit": f"{c['artist']}, {c['license']}, {c['page']}",
                })
        (SRC / f"photos-{city}.json").write_text(json.dumps(photos, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{city}: {sum(len(v) for v in photos.values())} extra photos for {len(photos)} places")


if __name__ == "__main__":
    mode, work = sys.argv[1], Path(sys.argv[2])
    {"candidates": candidates, "download": download, "extra": extra, "stills": stills}[mode](work, sys.argv[3:] or SETS)
