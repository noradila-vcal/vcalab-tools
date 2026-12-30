# HomeReach: how close is affordable housing to everyday services?

VCAL, Universiti Teknologi Malaysia · built 30 December 2026 · web tool: https://noradila-vcal.github.io/vcalab-tools/affordable-housing-access/

## Question
How far, along real roads and footpaths, is each affordable housing project in Peninsular Malaysia from the nearest school, clinic, hospital, bus stop, rail station and grocery shop or market?

## Data
- **Projects:** 185 affordable housing projects supplied by GRiSP (PPR 112, PR1MA 41, SPNB 14, PPAM 12, Residensi Wilayah 6).
- **Services:** OpenStreetMap exports (30 Dec 2026). Schools (7,105 in Peninsular Malaysia); clinics and doctors (2,938); hospitals (379); bus stops and stations (14,427); rail stations and halts (388); supermarkets, convenience shops and markets (9,125).
- **Network:** OpenStreetMap ways a person can walk, from the Geofabrik extract of 29 Dec 2026: all roads except motorways, plus footways, paths, steps, cycleways, tracks and service lanes, minus ways marked foot=no or private (263,622 km).

## Method
1. Each project and each service is joined to the nearest point on the network (piece with at least 1,000 nodes, so a project is not stuck on an isolated path). The gap is added to the distance. Median gap for projects: 24 m.
2. Shortest-path search (Dijkstra) from all services of one type at once finds, for every project, the nearest service along the network and the route to it. Search limit: 15 km (40 km for hospitals and rail).
3. **Score per service:** 100 at or below a near distance, 0 at or beyond a far distance, falling evenly in between. Daily services (school, clinic, bus stop, grocery): 400 m to 2 km, roughly a 5- to 25-minute walk. Rail: 800 m to 5 km. Hospital: 2 to 10 km. These thresholds are our choice, not an official standard.
4. **Project score:** average of the service scores (all six by default; the web tool lets users choose).
5. **Ratings:** Excellent, Good, Fair or Poor by distance bands (daily services 400 / 800 / 1,600 m; rail 800 / 1,600 / 3,000 m; hospital 2 / 5 / 10 km). Walking time assumes 4.8 km/h.

No population or demand estimate is used.

## Results
![Network distance from each project to its nearest service](service_distance_by_service.png)

Each point is one project. The black tick marks the median and the dashed tick the "good" distance; the right column gives the share of projects within it. Open circles: no such service within the search limit.

| Service | Median network distance | Within good distance |
|---|---|---|
| School | 1.4 km | 28% (≤ 0.8 km) |
| Clinic or doctor | 2.7 km | 21% (≤ 0.8 km) |
| Hospital | 5.1 km | 48% (≤ 5 km) |
| Bus stop | 1.0 km | 42% (≤ 0.8 km) |
| Rail station | 6.4 km | 17% (≤ 1.6 km) |
| Grocery or market | 1.3 km | 32% (≤ 0.8 km) |

- Median project score: **31 / 100** (interquartile range 11 to 73); 75 of 185 projects score 20 or less.
- **By scheme (median score):** Residensi Wilayah 80, PPR 38, PPAM 34, SPNB 19, PR1MA 19.
- **By state:** highest in W.P. Kuala Lumpur (86), Pulau Pinang (76) and Selangor (53); lowest in Perlis (9), Kedah (14), Pahang (14) and Terengganu (14).
- 147 of 185 projects have no clinic or doctor within 800 m along the network.
- Routes are longer than straight lines: median network-to-straight ratio 1.4 to 1.7 by service (school 1.72, the highest).

## Limits
- OpenStreetMap is incomplete in places: a missing school, clinic or footpath makes a project look farther than it is. Rural areas are mapped less fully.
- Paths are treated as walkable both ways, with no check for safe crossings, footpath quality, gradients or opening hours.
- Project points mark one spot on each site. Three points are more than 500 m from any mapped road or path (PPAM Pengerang 5.2 km, Luit 1.4 km, PPR Taman Perling 1.0 km); check their locations.
- Two points look mislabelled in the source file ("Pak Teh Tukang Urut Taman Ibol Jaya 1", "FELDA Jengka 24").
- Only the 185 projects supplied are included.

## Files
- `ha_projects.json`: every project with distances, nearest names and counts within 800 m.
- `states/*.json`: per state, routes to the nearest services, service points within 3 km of projects, district outlines.
- Downloads in the web tool give CSV and GeoJSON versions.

## Cite as
Rusli, N. (2026). *HomeReach: Affordable housing accessibility to surrounding services* [Web application]. Virtual City Analytics Lab (VCAL), Universiti Teknologi Malaysia. https://noradila-vcal.github.io/vcalab-tools/affordable-housing-access/

Credits: OpenStreetMap contributors (ODbL), Geofabrik; DOSM district boundaries; Esri basemaps.
