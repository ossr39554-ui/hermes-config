---
name: maps
description: "Geocode, POIs, routes, timezones via OpenStreetMap/OSRM."
version: 1.2.0
author: Mibayy
license: MIT
metadata:
  hermes:
    tags: [maps, geocoding, places, routing, distance, directions, nearby, location, openstreetmap, nominatim, overpass, osrm]
    category: productivity
    requires_toolsets: [terminal]
    supersedes: [find-nearby]
---

# Maps Skill

Location intelligence using free, open data sources. 8 commands, 44 POI
categories, zero dependencies (Python stdlib only), no API key required.

Data sources: OpenStreetMap/Nominatim, Overpass API, OSRM, TimeAPI.io.

This skill supersedes the old `find-nearby` skill — all of find-nearby's
functionality is covered by the `nearby` command below, with the same
`--near "<place>"` shortcut and multi-category support.

## When to Use

- User sends a Telegram location pin (latitude/longitude in the message) → `nearby`
- User wants coordinates for a place name → `search`
- User has coordinates and wants the address → `reverse`
- User asks for nearby restaurants, hospitals, pharmacies, hotels, etc. → `nearby`
- User wants driving/walking/cycling distance or travel time → `distance`
- User wants turn-by-turn directions between two places → `directions`
- User wants timezone information for a location → `timezone`
- User wants to search for POIs within a geographic area → `area` + `bbox`

**Output formatting rule:** Keep route/directions results concise — distance + duration + key steps only.
Long API responses (like full step-by-step turn-by-turn) must be summarized; never dump raw JSON or ultra-long
output to terminal. Users cannot see truncated content. Format as a clean table or short bullet list.

## Prerequisites

Python 3.8+ (stdlib only — no pip installs needed).

Script path: `~/.hermes/skills/maps/scripts/maps_client.py`

## Commands

```bash
MAPS=~/.hermes/skills/maps/scripts/maps_client.py
```

### search — Geocode a place name

```bash
python3 $MAPS search "Eiffel Tower"
python3 $MAPS search "1600 Pennsylvania Ave, Washington DC"
```

Returns: lat, lon, display name, type, bounding box, importance score.

### reverse — Coordinates to address

```bash
python3 $MAPS reverse 48.8584 2.2945
```

Returns: full address breakdown (street, city, state, country, postcode).

### nearby — Find places by category

```bash
# By coordinates (from a Telegram location pin, for example)
python3 $MAPS nearby 48.8584 2.2945 restaurant --limit 10
python3 $MAPS nearby 40.7128 -74.0060 hospital --radius 2000

# By address / city / zip / landmark — --near auto-geocodes
python3 $MAPS nearby --near "Times Square, New York" --category cafe
python3 $MAPS nearby --near "90210" --category pharmacy

# Multiple categories merged into one query
python3 $MAPS nearby --near "downtown austin" --category restaurant --category bar --limit 10
```

46 categories: restaurant, cafe, bar, hospital, pharmacy, hotel, guest_house,
camp_site, supermarket, atm, gas_station, parking, museum, park, school,
university, bank, police, fire_station, library, airport, train_station,
bus_stop, church, mosque, synagogue, dentist, doctor, cinema, theatre, gym,
swimming_pool, post_office, convenience_store, bakery, bookshop, laundry,
car_wash, car_rental, bicycle_rental, taxi, veterinary, zoo, playground,
stadium, nightclub.

Each result includes: `name`, `address`, `lat`/`lon`, `distance_m`,
`maps_url` (clickable Google Maps link), `directions_url` (Google Maps
directions from the search point), and promoted tags when available —
`cuisine`, `hours` (opening_hours), `phone`, `website`.

### distance — Travel distance and time

```bash
python3 $MAPS distance "Paris" --to "Lyon"
python3 $MAPS distance "New York" --to "Boston" --mode driving
python3 $MAPS distance "Big Ben" --to "Tower Bridge" --mode walking
```

Modes: driving (default), walking, cycling. Returns road distance, duration,
and straight-line distance for comparison.

**Note:** OSRM (the default engine) supports driving/walking/cycling only — no transit/public transport.
For driving with higher accuracy in China, use 高德 (Amap) directly via curl with a valid API key.
See `references/gaode-api.md` for endpoint details and known issues (SSL on macOS, transit privilege required).

### directions — Turn-by-turn navigation

```bash
python3 $MAPS directions "Eiffel Tower" --to "Louvre Museum" --mode walking
python3 $MAPS directions "JFK Airport" --to "Times Square" --mode driving
```

Returns numbered steps with instruction, distance, duration, road name, and
maneuver type (turn, depart, arrive, etc.).

### timezone — Timezone for coordinates

```bash
python3 $MAPS timezone 48.8584 2.2945
python3 $MAPS timezone 35.6762 139.6503
```

Returns timezone name, UTC offset, and current local time.

### transit — Public transport (China: use 高德 instead)

> ⚠️ **Status**: No free, keyless public transit API covers Guangzhou.
> OpenRouteService transit requires a free API key. For reliable Guangzhou
> transit (bus, metro, combined routes with duration estimates), use 高德地图
> instead — see the "Transit for China" reference card below.

**OpenRouteService transit** (requires free key from openrouteservice.org):
```bash
# Sign up → get free API key → set in environment
export ORS_KEY="your-free-key"
curl -s "https://api.openrouteservice.org/v2/directions/transit-foot?api_key=$ORS_KEY&start=lon1,lat1&end=lon2,lat2"
```

**高德地图 transit** (recommended for China, requires key):
- Register: https://console.amap.com/dev/key/app
- Product: "公交/路径规划" Web 服务 API
- Endpoint: `https://restapi.amap.com/v3/direction/transit/integrated`

### area — Bounding box and area for a place

```bash
python3 $MAPS area "Manhattan, New York"
python3 $MAPS area "London"
```

Returns bounding box coordinates, width/height in km, and approximate area.
Useful as input for the bbox command.

### bbox — Search within a bounding box

```bash
python3 $MAPS bbox 40.75 -74.00 40.77 -73.98 restaurant --limit 20
```

Finds POIs within a geographic rectangle. Use `area` first to get the
bounding box coordinates for a named place.

## Working With Telegram Location Pins

When a user sends a location pin, the message contains `latitude:` and
`longitude:` fields. Extract those and pass them straight to `nearby`:

```bash
# User sent a pin at 36.17, -115.14 and asked "find cafes nearby"
python3 $MAPS nearby 36.17 -115.14 cafe --radius 1500
```

Present results as a numbered list with names, distances, and the
`maps_url` field so the user gets a tap-to-open link in chat. For "open
now?" questions, check the `hours` field; if missing or unclear, verify
with `web_search` since OSM hours are community-maintained and not always
current.

## Workflow Examples

**"Find Italian restaurants near the Colosseum":**
1. `nearby --near "Colosseum Rome" --category restaurant --radius 500`
   — one command, auto-geocoded

**"What's near this location pin they sent?":**
1. Extract lat/lon from the Telegram message
2. `nearby LAT LON cafe --radius 1500`

**"How do I walk from hotel to conference center?":**
1. `directions "Hotel Name" --to "Conference Center" --mode walking`

**"What restaurants are in downtown Seattle?":**
1. `area "Downtown Seattle"` → get bounding box
2. `bbox S W N E restaurant --limit 30`

## Pitfalls

- **macOS Python 3.13 SSL failure**: `maps_client.py` may fail with
  `SSL: CERTIFICATE_VERIFY_FAILED` on macOS Python 3.13 due to missing system
  SSL certificates. **Workaround**: call OSRM directly via curl instead:
  ```bash
  # macOS fix: bypass SSL check for OSRM (use demo server)
  curl -k "https://router.project-osrm.org/route/v1/driving/lon1,lat1;lon2,lat2"
  # Or without SSL verification flag:
  curl --cacert /etc/ssl/cert.pem "https://router.project-osrm.org/route/v1/driving/..."
  ```
- **高德 transit API** (if using Amap key): Returns `INSUFFICIENT_PRIVILEGES (10012)` unless 公交路径规划 service is enabled in the Amap console. Driving mode works fine with the same key.
  The OSRM demo server (`router.project-osrm.org`) works; the SSL issue is
  Python stdlib's certificate store on macOS, not OSRM itself.
- Nominatim ToS: max 1 req/s (handled automatically by the script)
- `nearby` requires lat/lon OR `--near "<address>"` — one of the two is needed
- OSRM routing coverage is best for Europe and North America; China routing
  works on the demo server but data quality varies
- Overpass API can be slow during peak hours; the script automatically
  falls back between mirrors (overpass-api.de → overpass.kumi.systems)
- `distance` and `directions` use `--to` flag for the destination (not positional)
- If a zip code alone gives ambiguous results globally, include country/state
- **Transit/public transport**: No free, keyless API covers Guangzhou or China
  generally. OpenRouteService requires a free API key (sign up at
  https://openrouteservice.org). For production transit in China, use 高德地图
  (Amap) Web Services API — register at https://console.amap.com, create a
  Web Service key, enable the "公交规划" product.高德 covers Guangzhou
  transit data comprehensively including real-time-like estimates.

## Reference Cards

| Card | Contents |
|------|----------|
| `references/transit-china.md` | 高德地图 API 申请流程 + 广州公交查询完整参数；OpenRouteService 备用方案；验证 Key 是否有效 |

## Verification

```bash
python3 ~/.hermes/skills/maps/scripts/maps_client.py search "Statue of Liberty"
# Should return lat ~40.689, lon ~-74.044

python3 ~/.hermes/skills/maps/scripts/maps_client.py nearby --near "Times Square" --category restaurant --limit 3
# Should return a list of restaurants within ~500m of Times Square
```
