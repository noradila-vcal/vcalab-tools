# VCAL Tools: Virtual City Analytics Lab

Free, browser-based urban analytics tools from the GRiSP Research Group, Universiti Teknologi Malaysia.

| Tool | Folder | Web address after publishing |
|---|---|---|
| Landing page (lists all tools) | `/` | `https://noradila-vcal.github.io/vcalab-tools/` |
| Mangrove Carbon Hub | `mangrove-carbon-hub/` | `https://noradila-vcal.github.io/vcalab-tools/mangrove-carbon-hub/` |
| GeoAI Segmentation | `geoai-segmentation/` | `https://noradila-vcal.github.io/vcalab-tools/geoai-segmentation/` |
| ReviewLens | `reviewlens/` | `https://noradila-vcal.github.io/vcalab-tools/reviewlens/` |
| GeoLens Studio | `geolens-studio/` | `https://noradila-vcal.github.io/vcalab-tools/geolens-studio/` |
| Urban Heat & Shade Mapper | `heat-shade-mapper/` | `https://noradila-vcal.github.io/vcalab-tools/heat-shade-mapper/` |
| UTM Campus Digital Twin | `utm-digital-twin/` | `https://noradila-vcal.github.io/vcalab-tools/utm-digital-twin/` |
| Gerik 2030 Flood adaptation digital twin | `gerik-flood-twin/` | `https://noradila-vcal.github.io/vcalab-tools/gerik-flood-twin/` |
| Sultanahmet Crowd Twin (Istanbul) | `istanbul-crowd-twin/` | `https://noradila-vcal.github.io/vcalab-tools/istanbul-crowd-twin/` |
| Live Transit Pulse | `live-transit-pulse/` | `https://noradila-vcal.github.io/vcalab-tools/live-transit-pulse/` |
| HomeReach (affordable housing access to services) | `affordable-housing-access/` | `https://noradila-vcal.github.io/vcalab-tools/affordable-housing-access/` |
| CareReach Ipoh | `carereach-ipoh/` | `https://noradila-vcal.github.io/vcalab-tools/carereach-ipoh/` |
| CareReach Ipoh street network (data, written automatically every week) | `carereach-data` branch, `ipoh_net.json` | `https://raw.githubusercontent.com/noradila-vcal/vcalab-tools/carereach-data/ipoh_net.json` |
| Live Transit Pulse history archive (data, written automatically) | `data` branch, `archive/` | `https://raw.githubusercontent.com/noradila-vcal/vcalab-tools/data/archive/index.json` |



---

## Publish it (no coding, about 10 minutes)

1. **Create a free GitHub account** at https://github.com/signup (skip this if you have one).
2. **Create the repository.** Click **+** (top right) › **New repository**.
   - Repository name: `vcalab-tools` (keep this exact name, because the "page not found" link uses it)
   - Visibility: **Public** (free GitHub Pages needs a public repository)
   - Click **Create repository**.
3. **Upload the files.** On the new repository page, click **uploading an existing file**.
   - Unzip `vcalab-tools.zip` on your computer.
   - Open the unzipped `vcalab-tools` folder, select **everything inside it** (the four tool folders, `index.html`, `404.html` and `README.md`) and drag it onto the GitHub page. Drag the contents, not the outer folder.
   - Wait until all files are listed, then click **Commit changes**.
4. **Turn on GitHub Pages.** Go to **Settings** › **Pages**.
   - Under **Build and deployment**, set **Source** to **Deploy from a branch**.
   - Branch: **main**, folder: **/ (root)**. Click **Save**.
5. **Wait 1–3 minutes,** then refresh the Pages settings. Your address appears at the top: `https://noradila-vcal.github.io/vcalab-tools/`.

## Update a tool later

Open the tool's folder on GitHub (for example `reviewlens/`), click **Add file** › **Upload files**, and drop in the new version **renamed to `index.html`**. Click **Commit changes**. The site updates in about a minute, and GitHub keeps every earlier version under **History**.

## Add a new tool

Create a new folder with a short lowercase name (for example `heat-explorer`) and upload the tool into it as `index.html`. Then add a card for it to the landing page (`index.html`), or ask Claude to add one.

---

## Check that each tool works (do this after publishing)

Open each address in Chrome or Edge, then on a phone, and run one small job from start to finish.

| Tool | Quick test | Online services it relies on |
|---|---|---|
| Mangrove Carbon Hub | Choose the "Matang mangroves" preset › **Run Analysis** at 20 m | Element84 Earth Search (Sentinel-2), Microsoft Planetary Computer (ESA WorldCover), Esri and OpenStreetMap map tiles |
| GeoAI Segmentation | **New study** › upload 2–3 street photos › **Run segmentation** with DeepLab v3 | TensorFlow.js DeepLab model (downloaded once from Google), Esri map tiles |
| ReviewLens | **Load sample data** › **Run VADER** › open **Dashboard** | VADER lexicon from GitHub. Optional: Google Places API, Apify |
| GeoLens Studio | Upload a small GeoJSON or CSV with coordinates › try **Analysis › Buffer zones** | Esri and OpenStreetMap map tiles. Optional: Gemini, Groq or OpenRouter for the Geo Agent |
| Urban Heat & Shade Mapper | Choose **Plant trees** › drag across the red hot spot › check the green outline and the cooling figure; then load a GeoTIFF exported with the built-in Earth Engine script | Esri map tiles, Leaflet (cdnjs), geotiff.js (jsDelivr, only when a GeoTIFF is loaded) |
| UTM Campus Digital Twin | Wait for the 3D campus to load › press **Play day** › click a path for its sun timeline › **Plant trees** and click a few spots › load a Landsat GeoTIFF from the built-in Earth Engine script and check the comparison | OpenStreetMap via the Overpass API (cached in the browser for 30 days), Esri map tiles, MapLibre GL JS (unpkg), geotiff.js (jsDelivr, only when a GeoTIFF is loaded) |
| Gerik 2030 Flood adaptation digital twin | Wait for the land-use map to load › choose **1-in-50 yr** › tick **Riverside bund** in step 3 › open **Methods & Data** | MapLibre GL JS (unpkg), basemap tiles from OpenFreeMap, CARTO, Esri or OpenStreetMap, geotiff.js (jsDelivr, only when a GeoTIFF is imported) |
| Sultanahmet Crowd Twin | Wait for the 3D map › set **July**, **Saturday** › press **Play day** › set **Extra ships** to 3 and check the cruise summary › open **Data and method** | MapLibre GL JS (unpkg), basemap and 3D buildings from OpenFreeMap (OpenStreetMap data), Google Fonts |
| Live Transit Pulse | Choose **Rapid Bus · Kuala Lumpur** › wait for buses to appear › after the second update (30 s) check the network pulse › open **Routes** and click a route › tick **Slow zones** › download **Positions (CSV)**. Click **Ask Transit Agent** › ask "what is happening now?" (works without a key) › add a free Gemini key in ⚙ AI settings and ask "any flood risk here?". Open **People** › check the status line names the timetable date › choose **Need against service** and click a pink area. Open the **Flood** tab › check that river stations, the rain chart and the sources list show "updated" › tick **Rain now** to see the rain grid › download **Report (GeoJSON)**. If no bus data loads, choose **Simulated demo** to check the page itself | data.gov.my APIs (GTFS Realtime vehicle positions, JPS flood-warning river levels, MET Malaysia weather warnings), Open-Meteo (rainfall), RainViewer (radar), corsproxy.io (only if the browser blocks the direct request), Esri and OpenStreetMap basemap tiles, Leaflet (unpkg) |
| HomeReach | Wait for the map › check the overview reads a median score of 31 › choose **Pahang** as the state, then **Kuantan** as the district › click a project and check coloured routes appear with a table of nearest services › untick **Rail station** and check the scores change › **Ask AI**: "How far are projects from clinics?" (works without a key) › click **Start free AI** in Chrome or Edge and wait for "ready" (about 1 GB, first time only), then ask "Which projects in Pahang are far from a clinic?" › **About** tab › **Data** tab: download **Projects in this area (CSV)** | Leaflet (cdnjs), Esri basemap tiles (server.arcgisonline.com), Google Fonts, WebLLM (jsDelivr) and the Qwen2.5-1.5B model files (Hugging Face) for the free on-device AI. Optional: Gemini, Groq, OpenRouter or Claude for the AI assistant (key shared with GeoLens Studio and Live Transit Pulse); OpenStreetMap Nominatim when the assistant looks up a place |

If a tool loads but shows no data, the outside service is usually the cause (temporarily down, or it changed its rules), not your files. Try again later.

## The history archive (automatic)

A scheduled job (**Actions** tab › **Live Transit Pulse archive**, file `.github/workflows/transit-archive.yml`) runs every 30 minutes and records 5 times per run, 10 minutes apart (GitHub often skips frequent schedules). It records bus speeds for Rapid Bus KL, MRT feeder, Rapid Penang, BAS.MY Johor Bahru and BAS.MY Kuching, plus JPS river levels and rainfall, into the `data` branch. The History tab in Live Transit Pulse reads it. Nothing needs doing day to day.

- **If the History tab says the recorder seems paused:** GitHub pauses scheduled jobs after 60 days without activity in the repository. Open **Actions** › **Live Transit Pulse archive** › **Enable workflow**, or click **Run workflow** to record one snapshot now.
- **To record other networks,** edit the `NETWORKS` list in `.github/archive/collect.py`. data.gov.my allows only 4 requests a minute, so each extra network adds about 30 seconds to every run; keep the list to about 6.
- **Timetables:** a second job (**Live Transit Pulse timetables**, every Monday 04:13) reads the official GTFS timetables and saves weekday departures per stop to `archive/stops.json` for the People tab. BAS.MY Kangar, Alor Setar, Kota Bharu and Kuala Terengganu currently publish timetables with no trips, so they show as outside the networks.
- **Census areas:** `live-transit-pulse/data/dun2020.json` holds the 2020 Census (DOSM) for the 600 state seats and the 13 Federal Territory parliamentary seats, with simplified boundaries.
- **Size:** about 0.5–1 MB a day across the five networks. The job keeps the data branch as a single commit, so the repository does not grow with every run.

## Good practice for a public site

- **AI keys are shared on this site.** A key saved in GeoLens Studio also works in Live Transit Pulse's Transit Agent, and the other way round, because both tools run on the same web address.
- **Restrict API keys.** If you use a Google API key in ReviewLens, restrict it in Google Cloud Console to **HTTP referrers** `https://noradila-vcal.github.io/*`, so nobody else can use it.
- **Saved keys are per browser.** GeoLens Studio and the other tools keep saved keys and studies in the visitor's own browser, not on GitHub. All tools on this site share one web address, so only host your own trusted tools here.
- **Library versions.** The tools load fixed library versions, except GeoLens Studio, which loads `@turf/turf@7` (the newest 7.x). If GeoLens Studio ever breaks after a Turf update, change that line to an exact version.
- **Re-test every few months,** and after any update to a tool.

## Credits and data

Contains modified Copernicus Sentinel data (Element84 Earth Search). ESA WorldCover 10 m 2021 © ESA, CC BY 4.0, via Microsoft Planetary Computer. Landsat 8/9 Collection 2 courtesy of the U.S. Geological Survey (via Google Earth Engine, in the Heat & Shade Mapper export script). Basemaps © Esri and OpenStreetMap contributors. Campus buildings, trees and land cover © OpenStreetMap contributors (ODbL). Sun position after SunCalc (V. Agafonkin). Gerik 2030 Flood Twin: land use © PLANMalaysia; population © DOSM; Copernicus DEM GLO-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; flood damage functions after Huizinga et al. (2017), JRC. VADER: Hutto & Gilbert (2014). DeepLab models: TensorFlow.js and VainF/DeepLabV3Plus-Pytorch (Cityscapes). HomeReach: affordable housing project locations from GRiSP; district boundaries, DOSM; amenities © OpenStreetMap contributors (ODbL), exported 30 December 2026; walkable road and path network © OpenStreetMap contributors (ODbL), Geofabrik extract of 29 December 2026. Live Transit Pulse: vehicle positions from the GTFS Realtime API, Government of Malaysia open data (data.gov.my); river levels from JPS and weather warnings from MET Malaysia, both via data.gov.my; rainfall from Open-Meteo (CC BY 4.0); radar: Weather data by RainViewer; basemaps © Esri and OpenStreetMap contributors; population: Census 2020, DOSM, by state and parliamentary seat; timetables: GTFS static, data.gov.my.

© Virtual City Analytics Lab · GRiSP Research Group, Universiti Teknologi Malaysia
