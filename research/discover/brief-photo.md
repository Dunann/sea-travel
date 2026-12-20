# Discover batch 3 — giants over ordinary streets, and where to shoot them

Goal: more places for the "discover" page (one place shown at a time), aimed at a traveler who is **into photography**.

What triggered this batch, in the traveler's words (19 Dec 2026), about the Erawan Museum near Bangkok (a 29 m three-headed bronze elephant standing on a building):
> "I just think it's sick, especially since I'm into photography and it seems like there is a street nearby where I can get super cool shots of the elephants looming in the background, maybe some more stuff like that?"

So the theme is: **something huge, surreal or wildly out of scale that looms over an ordinary scene** (a street, a canal, houses, a market, rice fields, a motorway), where a photographer can frame the everyday foreground against the giant. Also in scope, if they give a shot of the same kind: buildings shaped like objects, colossal statues, abandoned or half-built hulks, a skyline tower rising straight behind an old lane or village, one unreal building among plain ones.

What they have saved so far on the page: Erawan Museum, the pink reclining Ganesha at Wat Saman Rattanaram, Wat Pariwat (the "David Beckham temple"), the crocodile monastery Wat Chakrawat, Phutthamonthon's giant walking Buddha, Wat Asokaram's white chedis by the sea, a new skyline roof park, two quiet old Chiang Mai temples, and the War Museum in Siem Reap. What they passed on: small plain ruins, "seen enough temples", a pagoda with only a view. Earlier rule that still holds: "I like places that are visually spectacular or have crazy backstory."

Other taste notes: unguided visits, not the very top of tourist lists, harsh rater. Past scores: `research/ratings.json` joined with `ratings-page/items.json`.

## Rules
- Every place must give a **specific, repeatable shot**: you must be able to say where to stand. If you cannot find evidence of the vantage point (photos, map street view descriptions, blog or forum posts, video), do not include the place.
- Prefer in the city and easy to reach. Up to about 1 hour each way is fine when the subject is truly spectacular (the traveler saved several places that far out). Nothing over 1 h 30.
- Must be visitable on the traveler's dates (in your assignment). The vantage point must be public and legal (no trespassing, no rooftops of private buildings, no drone-only views).
- **Exclude** (including other names/spellings): everything for your city and "other" in `research/discover/exclude.json`, and every place already in `research/discover/<city>.json` and `research/discover/<city>-city.json`. A viewpoint counts as new only if it is a different location and a different experience from an excluded entry.
- The number of places is in your assignment. Return fewer rather than pad: every one should make a photographer say "I need that frame".
- Use current sources (2025–2026). Verify that the thing still stands and the view is not now blocked; write "unconfirmed" where you can't.

## Output: `research/discover/<city>-photo.json`
A JSON array. Each item:
```json
{
  "id": "<cityprefix>-d-<slug>",            // prefixes: kl, bkk, cm, sr; must not clash with existing ids
  "region": "Kuala Lumpur | Bangkok | Chiang Mai | Siem Reap",
  "name": "Name (local name if useful)",
  "area": "neighbourhood or district",
  "distance": "e.g. 10 min walk from BTS Saphan Taksin",
  "category": "History & temples | Nature & views | Architecture | Adventure | Neighbourhoods & life | Museums & art | Night",
  "tags": ["3–6 lowercase tags from: temple, ruin, palace, colonial, modern-architecture, viewpoint, skyline, nature, forest, waterfall, cave, river, lake, sea, island, mountain, garden, village, market, street-life, night, sunrise, sunset, museum, art, adventure, hike, bike, boat, quiet, sacred, local, food, unusual, grand, photography"],
  "blurb": "2–4 sentences: what it is and what you see. Concrete and vivid, plain English. Include the backstory if it is a good one.",
  "why": "1 sentence: why this traveler would want it.",
  "photo_tip": "2–3 sentences: exactly where to stand for the shot (street or soi name, bridge, which side), what ends up in the foreground and background, the best time of day or light, and a rough focal length if it matters (wide, normal, telephoto).",
  "photo_coords": [lat, lon],                // the vantage point, 5 decimals, if you can pin it; else omit
  "touristiness": 1-5,
  "time_needed": "e.g. 45 min",
  "getting_there": "practical: how, how long, rough cost",
  "cost": "entry/costs with currency, or Free",
  "best_time": "hours + best time of day; note closures on the traveler's dates",
  "coords": [lat, lon],                      // the place itself, 5 decimals, checked against a map source
  "commons_category": "exact Wikimedia Commons category name without 'Category:', or \"\"",
  "photo_search": "2–4 words that would find photos of this exact place on Wikimedia Commons (few words: every word must match)",
  "links": ["2–3 https source URLs"],
  "video": {"id": "<11-character YouTube id>", "title": "...", "channel": "...", "shows": "one line", "start": 0}
}
```

## Photos: do NOT fetch them
A separate script downloads photos later. **Do not call any Wikimedia API (Commons, Wikipedia, Wikidata) and do not download from Wikimedia**: the shared connection is rate-limited and it breaks the photo step. Learn the Commons category name from an ordinary web search or from the place's Wikipedia page opened as a normal web page. Places with no free photo are dropped later, so prefer subjects that are well photographed.

## Video (include when a good one exists)
A YouTube video that shows the place (ideally the view from the vantage point). Check it: `curl -s -o /dev/null -w "%{http_code}" "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<id>&format=json"` must print 200. Leave `video` out if you cannot verify one.

## Extra task if your assignment lists "saved places"
For each listed place id, write a `photo_tip` (same style as above, with `photo_coords` if you can pin it) based on real evidence of where photographers shoot it. Output `research/discover/photo-tips-<city>.json`: `{"<place id>": {"photo_tip": "...", "photo_coords": [lat, lon]}}`. Leave a place out if you find nothing reliable.

Put any helper scripts or temporary files in a new sub-folder of your own; do not write to shared folders. Do not edit any other files. When done, return a short summary: count, each name with its shot in one line, anything unconfirmed.
