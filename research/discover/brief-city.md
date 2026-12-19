# Discover batch 2 — places inside the city

Goal: more places for the "discover" page (one place shown at a time). Batch 1 leaned too far towards day trips; the traveler said most places were "a bit away and not so easy to get to". This batch is **only places inside the city that are easy to reach**.

The traveler wants **unique, somewhat hidden, but grand and beautiful** places. Taste: peaceful places, a sense of adventure, historic and cultural marvels, impressive skylines and views, soaking up the atmosphere of a place. Prefers unguided visits and things that are *not* at the very top of tourist lists. Harsh rater.
- Learn their taste from past scores: `research/ratings.json` (itemId → score 1–10, with notes) joined with `ratings-page/items.json` (id → name, blurb, category).

## Rules
- **Spectacular or storied** (added by the traveler on 19 Dec 2026: "I like places that are visually spectacular or have crazy backstory"). Every place must be visually spectacular, or have a remarkable true story behind it (strange origin, eccentric founder, scandal, war, lost-and-found, record-breaking oddity). Drop places that are merely pleasant. Tell the story concretely in the blurb.
- **In the city and easy to reach**: on foot, by rail/metro/boat, or a short ride (at most about 20 minutes) from where a visitor stays. Your assignment says what "the centre" means for your city. No day trips.
- The number of places is in your assignment. Quality over quantity: every one should make someone say "wait, that exists?". If the city runs out of places that are both hidden and impressive, return fewer.
- Must be open/running on the traveler's dates (in your assignment). Check weekly closures, public-holiday closures (25 Dec, 31 Dec, 1 Jan), renovations.
- **Exclude** (including other names/spellings of the same place):
  - everything for your city and under "other" in `research/discover/exclude.json`;
  - every place already in `research/discover/<city>.json` (batch 1).
  - the very famous top-10 sights.
- Variety: not all temples. Mix architecture, viewpoints and rooftops, night scenes, neighbourhoods and lanes, unusual museums, canals and riversides, quiet sacred places, modern marvels, markets with character.
- Use current sources (2025–2026). Verify hours and prices; write "unconfirmed" where you can't.

## Output: `research/discover/<city>-city.json`
A JSON array. Each item:
```json
{
  "id": "<cityprefix>-d-<slug>",            // prefixes: kl, bkk, cm, sr
  "region": "Kuala Lumpur | Bangkok | Chiang Mai | Siem Reap",
  "name": "Name (local name if useful)",
  "area": "neighbourhood",
  "distance": "e.g. 10 min walk from BTS Saphan Taksin",
  "category": "History & temples | Nature & views | Architecture | Adventure | Neighbourhoods & life | Museums & art | Night",
  "tags": ["3–6 lowercase tags from: temple, ruin, palace, colonial, modern-architecture, viewpoint, skyline, nature, forest, waterfall, cave, river, lake, sea, island, mountain, garden, village, market, street-life, night, sunrise, sunset, museum, art, adventure, hike, bike, boat, quiet, sacred, local, food, unusual, grand"],
  "blurb": "2–4 sentences: what it is and what you see/do there. Concrete and vivid, plain English.",
  "why": "1 sentence: why it's special / why this traveler would love it.",
  "touristiness": 1-5,                       // 1 = almost no foreigners, 5 = packed
  "time_needed": "e.g. 1–2 h",
  "getting_there": "practical: how, how long, rough cost",
  "cost": "entry/costs with currency, or Free",
  "best_time": "hours + best time of day; note closures on the traveler's dates",
  "coords": [lat, lon],                      // 5 decimals, checked against a map source
  "commons_category": "exact Wikimedia Commons category name without the 'Category:' prefix, or \"\" if you did not find one",
  "photo_search": "2–5 words that would find photos of this exact place on Wikimedia Commons",
  "links": ["2–3 https source URLs"],
  "video": {"id": "<11-character YouTube id>", "title": "...", "channel": "...", "shows": "one line: what the video shows", "start": 0}
}
```

## Photos: do NOT fetch them
- A separate script downloads photos later. **Do not call the Wikimedia Commons API, do not download from Commons or upload.wikimedia.org, and do not open Commons pages in bulk**: parallel callers get rate-limited and break the photo step for everyone.
- Only fill in `commons_category` and `photo_search`. You may learn the category name from the place's Wikipedia article (the "Commons category" link) or an ordinary web search.
- Places with no Commons photos will be dropped later, so prefer places that have a Wikipedia article or are well photographed.

## Video (optional per place, include when a good one exists)
- A YouTube video that shows the place itself well (walk-through, drone, recent visit), ideally 2023 or later, not a slideshow or a talking head.
- Check it exists: `curl -s -o /dev/null -w "%{http_code}" "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<id>&format=json"` must print 200. Leave `video` out if you cannot verify one.

Do not edit any other files. When done, return a short summary: count, list of names with a one-line why, anything unconfirmed.
