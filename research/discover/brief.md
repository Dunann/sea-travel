# Discover batch 1 — research brief

Goal: a pool of places for a "discover" page that shows one place at a time. The traveler wants **unique, somewhat hidden, but grand and beautiful** places to add as extras to a Southeast Asia trip.

Traveler's taste: peaceful places, a sense of adventure, historic and cultural marvels, impressive skylines and views, soaking up the atmosphere of a place. Prefers unguided visits and things that are *not* at the very top of tourist lists. Harsh rater.
- Learn their taste from past scores: `research/ratings.json` (itemId → score 1–10, with notes) joined with `ratings-page/items.json` (id → name, blurb, category). High scores = more like this; low scores = avoid this kind of thing.

## Rules
- About **25 candidates** for your city (the best ~20 will be kept). Quality over quantity: every one should make someone say "wait, that exists?".
- Within **~2 h each way** of the city (by car, train or boat). Mix: roughly half inside or near the city, half day trips.
- Must be open/running on the traveler's dates in that city (given in your assignment). Check weekly closures, seasonal closures, renovations, border closures (the Thailand–Cambodia border area is unsafe/closed — nothing within 20 km of it).
- **Exclude** everything listed for your city (and the "other" list) in `research/discover/exclude.json` — including alternative names/spellings of the same place. Also avoid the very famous top-10 sights.
- Variety: not all temples. Mix architecture, ruins, nature, viewpoints, night scenes, neighbourhoods, unusual museums, adventure, quiet sacred places, modern marvels.
- Use current sources (2025–2026). Verify hours/prices; say "unconfirmed" where you can't.

## Output: `research/discover/<city>.json`
A JSON array. Each item:
```json
{
  "id": "<cityprefix>-d-<slug>",            // prefixes: kl, bkk, cm, sr  e.g. "cm-d-wat-pa-tham-wua"
  "region": "Kuala Lumpur | Bangkok | Chiang Mai | Siem Reap",
  "name": "Name (local name if useful)",
  "area": "where it is",
  "distance": "e.g. 1 h 20 by car from the old city",
  "category": "History & temples | Nature & views | Architecture | Adventure | Neighbourhoods & life | Museums & art | Night",
  "tags": ["3–6 lowercase tags from: temple, ruin, palace, colonial, modern-architecture, viewpoint, skyline, nature, forest, waterfall, cave, river, lake, sea, island, mountain, garden, village, market, street-life, night, sunrise, sunset, museum, art, adventure, hike, bike, boat, quiet, sacred, local, food, unusual, grand"],
  "blurb": "2–4 sentences: what it is and what you see/do there. Concrete and vivid, plain English.",
  "why": "1 sentence: why it's special / why this traveler would love it.",
  "touristiness": 1-5,                       // 1 = almost no foreigners, 5 = packed
  "time_needed": "e.g. 2–3 h",
  "getting_there": "practical: how, how long, rough cost",
  "cost": "entry/costs with currency, or Free",
  "best_time": "hours + best time of day; note closures on the traveler's dates",
  "coords": [lat, lon],                      // 5 decimals, checked against a map source
  "image": "images/discover/<id>.jpg",
  "image_credit": "Author, Licence, https://commons.wikimedia.org/wiki/File:...",
  "links": ["2–3 source URLs"]
}
```

## Photos (required — drop places without one)
- Find a good, freely licensed photo on Wikimedia Commons that shows the place at its most beautiful (not a sign, not a blurry snapshot). Landscape preferred.
- Download it from the repo root with:
  `curl -sL -A "sea-travel-research/1.0" -o images/discover/<id>.jpg "https://commons.wikimedia.org/wiki/Special:FilePath/<File_name>?width=1600"`
- Check that it is a real image over 30 KB (`file images/discover/<id>.jpg`). Record the author and licence from the file page.

Do not edit any other files. When done, return a short summary: count, list of names with one-line why, anything unconfirmed.
