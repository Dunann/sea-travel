# Discover batch 4 — a big batch

Goal: many more places for the "discover" page (one place shown at a time, with a photo slideshow). The traveler has been through all 130 places so far and said (20 Dec 2026): "I want at least 50-100 more to scroll through."

Read first, it is short: `research/discover/preferences.md` (what they saved, what they passed, their own words).

## What they like
- "I like places that are visually spectacular or have crazy backstory."
- The surreal and the out-of-scale: giant statues, object-shaped buildings, strange temples, odd collections, abandoned hulks.
- "I'm into photography": frames where something huge looms over an ordinary scene; dramatic light; skylines from an unusual spot.
- Also (from the start of the project): peaceful places, a sense of adventure, historic and cultural marvels, impressive skylines, soaking up atmosphere. Unguided visits. Not the very top of tourist lists. Harsh rater.
- They pass on: small plain ruins, ordinary temples ("seen enough temples"), places that are merely pleasant.

## Rules
- **The bar:** each place must be visually spectacular, or surreal/unusual, or have a remarkable true story (tell it concretely in the blurb: who, when, what happened). A normal temple, market or viewpoint does not pass.
- **Distance:** anything from inside the city to about **2 hours each way**. Aim for roughly half in or near the city and half day trips. Day trips must be worth the journey.
- **Open on the traveler's dates** (in your assignment). Check closures and renovations. Nothing within 20 km of the Thailand–Cambodia border.
- **Exclude** (including other names and spellings of the same place):
  - everything for your city and under "other" in `research/discover/exclude.json`;
  - every place in every existing `research/discover/<city>*.json` file for your city (batch 1, `-city`, `-photo`), whether or not it reached the page.
  Check your final list against these by script, not by eye.
- **Count:** in your assignment. This is a large batch, so work through themes methodically (list below) and through each district or surrounding province in turn. Do not pad: if you run out of places that pass the bar, return fewer and say so.
- **Variety:** at most a third of your list may be Buddhist temples, and each of those needs something no other temple has.
- Use current sources (2025–2026). Write "unconfirmed" where you could not verify hours, prices or that something still exists.

### Themes to work through
colossal statues and figures; buildings shaped like objects or animals; surreal or eccentric temples and shrines (hell gardens, glass or steel temples, UFO or ship shapes, temples built of bottles or dishes); abandoned or unfinished structures that can be seen legally; ghost stories and crime or war history sites; strange museums and private collections; extreme interiors (mirror halls, giant murals, caves with shrines); engineering giants (bridges, dams, viaducts, towers) over ordinary scenes; dramatic nature (caves with light beams, karst, gorges, waterfalls, sea of mist viewpoints); unusual viewpoints of the skyline; night spectacles; places of other faiths and minorities with striking architecture; royal or colonial follies; record-breakers.

## Output: `research/discover/<city>-more.json`
A JSON array. Each item:
```json
{
  "id": "<cityprefix>-d-<slug>",            // prefixes: kl, bkk, cm, sr; must not clash with any existing id
  "region": "Kuala Lumpur | Bangkok | Chiang Mai | Siem Reap",
  "name": "Name (local name if useful)",
  "area": "neighbourhood, district or province",
  "distance": "e.g. 10 min walk from BTS Saphan Taksin, or 1 h 30 by car north of Bangkok",
  "category": "History & temples | Nature & views | Architecture | Adventure | Neighbourhoods & life | Museums & art | Night",
  "tags": ["3–6 lowercase tags from: temple, ruin, palace, colonial, modern-architecture, viewpoint, skyline, nature, forest, waterfall, cave, river, lake, sea, island, mountain, garden, village, market, street-life, night, sunrise, sunset, museum, art, adventure, hike, bike, boat, quiet, sacred, local, food, unusual, grand, photography"],
  "blurb": "2–4 sentences: what it is and what you see. Concrete and vivid, plain English. Include the story.",
  "why": "1 sentence: why this traveler would want it.",
  "photo_tip": "optional, only if you have real evidence: where to stand for the best shot, what is in the frame, best light",
  "photo_coords": [lat, lon],                // optional, the standing point
  "touristiness": 1-5,                       // 1 = almost no foreigners, 5 = packed
  "time_needed": "e.g. 1–2 h",
  "getting_there": "practical: how, how long, rough cost",
  "cost": "entry/costs with currency, or Free",
  "best_time": "hours + best time of day; note closures on the traveler's dates",
  "coords": [lat, lon],                      // 5 decimals, checked against a map source
  "commons_category": "exact Wikimedia Commons category name without 'Category:', or \"\"",
  "photo_search": "2–3 words that find photos of this exact place on Wikimedia Commons (every word must match, so keep it short: usually just the name)",
  "links": ["2–3 https source URLs"],
  "video": {"id": "<11-character YouTube id>", "title": "...", "channel": "...", "shows": "one line: what the video shows", "start": 0}
}
```

## Photos: do NOT fetch them
A separate script finds photos later. **Do not call any Wikimedia API (Commons, Wikipedia, Wikidata), do not download from Wikimedia, and do not open Wikipedia pages in bulk**: the shared connection is rate-limited and it breaks the photo step. Fill in `commons_category` only when an ordinary web search shows you the category name; otherwise leave it "".

## Video: required for every place if at all possible
The video matters more in this batch: when no free photo exists, a still from the video is used as the place's picture. So pick a video that **shows the place clearly** (walk-through, drone or visit footage, HD, ideally 2023 or later; not a slideshow, not a talking head, not a compilation of many places unless `start` points at this place). Check it: `curl -s -o /dev/null -w "%{http_code}" "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<id>&format=json"` must print 200. Leave `video` out only if you truly cannot find one.

Put helper scripts and temporary files in a new sub-folder of your own inside the scratchpad folder given in your assignment, never in the repo. Do not edit any other files. When done, return a short summary: the count, a one-line list of names grouped as "in or near the city" and "day trips", your five strongest, your five weakest, and anything unconfirmed that matters.
