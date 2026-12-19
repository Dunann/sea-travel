"""Build discover-page/places.json and discover-page/images from research/discover/*.json.

Run from the repo root:  python scripts/build_discover_page.py
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "research" / "discover"
PAGE = ROOT / "discover-page"
OUT_IMAGES = PAGE / "images"
FILES = ["kl.json", "bangkok.json", "chiang-mai.json", "siem-reap.json"]
MAX_WIDTH = 1400
REQUIRED = ["id", "region", "name", "blurb", "why", "coords", "image", "image_credit", "links", "distance", "tags"]


def compress(src: Path, dest: Path) -> bool:
    try:
        with Image.open(src) as im:
            im = im.convert("RGB")
            if im.width > MAX_WIDTH:
                im = im.resize((MAX_WIDTH, round(im.height * MAX_WIDTH / im.width)), Image.LANCZOS)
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

    places, seen_ids, seen_names = [], set(), set()
    for f in FILES:
        path = SRC / f
        if not path.exists():
            print(f"  ! missing {f}")
            continue
        kept = 0
        vpath = SRC / ("videos-" + f)
        videos = json.load(open(vpath, encoding="utf-8")) if vpath.exists() else {}
        for p in json.load(open(path, encoding="utf-8")):
            p["video"] = videos.get(p.get("id"))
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
            if (not dest.exists() or dest.stat().st_mtime < src.stat().st_mtime) and not compress(src, dest):
                continue
            p["image"] = "images/" + dest.name
            seen_ids.add(p["id"])
            seen_names.add(n)
            places.append(p)
            kept += 1
        print(f"{f}: {kept} places")

    # remove photos of places that were dropped
    keep = {p["id"] + ".jpg" for p in places}
    for img in OUT_IMAGES.glob("*.jpg"):
        if img.name not in keep:
            img.unlink()

    (PAGE / "places.json").write_text(json.dumps(places, ensure_ascii=False, indent=1), encoding="utf-8")
    size = sum(i.stat().st_size for i in OUT_IMAGES.glob("*.jpg")) / 1e6
    with_video = sum(1 for p in places if p.get("video"))
    print(f"total: {len(places)} places | {with_video} with video | images {size:.1f} MB")


if __name__ == "__main__":
    main()
