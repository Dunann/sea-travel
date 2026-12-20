"""Build discover-page/places.json and discover-page/images from research/discover/*.json.

Run from the repo root:  python scripts/build_discover_page.py
"""
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "research" / "discover"
PAGE = ROOT / "discover-page"
OUT_IMAGES = PAGE / "images"
# batch 1, the in-city batch, then the photography batch (giants looming over ordinary scenes)
CITY_FILES = ["kl", "bangkok", "chiang-mai", "siem-reap"]
FILES = [f"{c}{batch}.json" for batch in ("", "-city", "-photo") for c in CITY_FILES]
MAX_WIDTH = 1400        # main photo
EXTRA_WIDTH = 1280      # other slideshow photos
REQUIRED = ["id", "region", "name", "blurb", "why", "coords", "image", "image_credit", "links", "distance", "tags"]
# A place counts as "in the city" (shown first) when it is within this many km of the centre.
# Siem Reap's limit is wide enough to take in the main Angkor park, a 20-30 minute tuk-tuk ride.
CENTRES = {
    "Kuala Lumpur": ((3.1478, 101.7068), 8),
    "Bangkok": ((13.7455, 100.5200), 9),
    "Chiang Mai": ((18.7883, 98.9853), 7),
    "Siem Reap": ((13.3540, 103.8552), 13),
}


def km_between(a, b):
    lat = math.radians(b[0] - a[0])
    lon = math.radians(b[1] - a[1]) * math.cos(math.radians(a[0]))
    return 6371 * math.hypot(lat, lon)


def compress(src: Path, dest: Path, max_width: int = MAX_WIDTH) -> bool:
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
        return True
    try:
        with Image.open(src) as im:
            im = im.convert("RGB")
            if im.width > max_width:
                im = im.resize((max_width, round(im.height * max_width / im.width)), Image.LANCZOS)
            im.save(dest, "JPEG", quality=78, optimize=True, progressive=True)
        return True
    except Exception as e:  # broken download, HTML error page, etc.
        print(f"  ! bad image {src.name}: {e}")
        return False


def norm(name: str) -> str:
    """Lower-case name without brackets or punctuation, for duplicate checks."""
    name = re.sub(r"\(.*?\)", "", name.lower())
    return re.sub(r"[^a-z0-9]+", " ", name).strip()


def main():
    exclude = json.load(open(SRC / "exclude.json", encoding="utf-8"))
    excluded = {norm(n) for names in exclude.values() for n in names}
    OUT_IMAGES.mkdir(parents=True, exist_ok=True)

    # where to stand for the shot, researched later for places the traveler saved
    tips = {}
    for c in CITY_FILES:
        tpath = SRC / f"photo-tips-{c}.json"
        if tpath.exists():
            tips.update(json.load(open(tpath, encoding="utf-8")))

    places, seen_ids, seen_names = [], set(), set()
    for f in FILES:
        path = SRC / f
        if not path.exists():
            print(f"  ! missing {f}")
            continue
        kept = 0
        vpath, ppath = SRC / ("videos-" + f), SRC / ("photos-" + f)
        videos = json.load(open(vpath, encoding="utf-8")) if vpath.exists() else {}
        photos = json.load(open(ppath, encoding="utf-8")) if ppath.exists() else {}
        for p in json.load(open(path, encoding="utf-8")):
            p["video"] = videos.get(p.get("id")) or p.get("video")
            for k, v in tips.get(p.get("id"), {}).items():
                p.setdefault(k, v)
            extra = list(photos.get(p.get("id"), []))
            if not p.get("image") and extra:   # later batches: the first chosen photo is the main one
                p.update(extra.pop(0))
            missing = [k for k in REQUIRED if not p.get(k)]
            n = norm(p.get("name", ""))
            if missing:
                print(f"  ! {p.get('id')}: missing {missing}")
                continue
            if p["id"] in seen_ids or n in seen_names:
                print(f"  ! duplicate {p['id']}")
                continue
            if n in excluded:
                print(f"  ! already researched or planned: {p['name']}")
                continue
            src = ROOT / p["image"]
            if not src.exists() or src.stat().st_size < 30_000:
                print(f"  ! no usable photo for {p['id']}")
                continue
            dest = OUT_IMAGES / (p["id"] + ".jpg")
            if not compress(src, dest):
                continue
            p["image"] = "images/" + dest.name
            p["photos"] = []
            for ph in extra:
                esrc = ROOT / ph["image"]
                edest = OUT_IMAGES / esrc.name
                if esrc.exists() and esrc.stat().st_size >= 30_000 and compress(esrc, edest, EXTRA_WIDTH):
                    p["photos"].append({"image": "images/" + edest.name, "image_credit": ph["image_credit"]})
            centre, limit = CENTRES[p["region"]]
            p["km"] = round(km_between(centre, p["coords"]), 1)
            # every place in a "-city" file was researched as in-city (some sit at a rail station further out)
            p["near"] = p["km"] <= limit or f.endswith("-city.json")
            for k in ("commons_category", "photo_search"):
                p.pop(k, None)
            seen_ids.add(p["id"])
            seen_names.add(n)
            places.append(p)
            kept += 1
        print(f"{f}: {kept} places")

    # remove photos of places that were dropped
    keep = {Path(ph["image"]).name for p in places for ph in [p] + p["photos"]}
    for img in OUT_IMAGES.glob("*.jpg"):
        if img.name not in keep:
            img.unlink()

    (PAGE / "places.json").write_text(json.dumps(places, ensure_ascii=False, indent=1), encoding="utf-8")
    size = sum(i.stat().st_size for i in OUT_IMAGES.glob("*.jpg")) / 1e6
    with_video = sum(1 for p in places if p.get("video"))
    n_photos = sum(1 + len(p["photos"]) for p in places)
    near = {r: sum(1 for p in places if p["region"] == r and p["near"]) for r in CENTRES}
    print(f"total: {len(places)} places | {n_photos} photos | {with_video} with video | images {size:.1f} MB")
    print("in the city:", ", ".join(f"{r} {n}" for r, n in near.items()))
    print("with a photo spot:", sum(1 for p in places if p.get("photo_tip")))


if __name__ == "__main__":
    main()
