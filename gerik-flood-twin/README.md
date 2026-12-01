# Gerik 2030 Flood adaptation digital twin

A browser-based flood adaptation digital twin for Gerik town centre, Hulu Perak, Malaysia. Users build a scenario in five steps (event → projection → measures → scenario → data) and see flooded areas, people affected, direct damage, homes, facilities, roads and relief-centre (PPS) space on a 3D land-use map. Bilingual (Bahasa Melayu / English).

**Web address after publishing:** `https://noradila-vcal.github.io/vcalab-tools/gerik-flood-twin/`

Research prototype by Dr. Noradila Rusli, Virtual City Analytics Lab (GRiSP), Universiti Teknologi Malaysia.

## Files

| File | Purpose |
|---|---|
| `index.html` | The web app (published by GitHub Pages) |
| `lots.json` | App data: land-use lots, flood-model inputs, population and terrain (loaded by `index.html`) |
| `Gerik2030_Flood_Twin_offline.html` | Single-file copy with all data built in; download and open in Chrome or Edge |
| `Gerik2030_Flood_Twin_package.zip` | Model export package for HydroMT-SFINCS and Delft-FIAT (see its README) |

## Data used

| Dataset | Provider · year | Resolution / unit | Used for | Type |
|---|---|---|---|---|
| GT GERIK – current land use (Guna Tanah Semasa) | PLANMalaysia · 2022–2023 | 8,755 lots in a 7.5 × 7 km study area; GDM2000 Perak Cassini converted to WGS84 | 3D blocks, exposure, damage, population allocation | Real data |
| Population and Housing Census 2020 – DUN statistics and boundaries | DOSM (OpenDOSM) · 2020 | DUN N.02 Temengor and N.03 Kenering | People affected, children and elderly, DUN profile and boundaries | Real data |
| Census 2020 – Mukim Gerik and Bandar Gerik totals | DOSM (via citypopulation.de) · 2020 | 20,746 and 10,122 persons | Lower bound of people per residential lot | Real data |
| Copernicus DEM GLO-30, tile N05E101 | ESA / Copernicus (AWS Open Data) | 1 arc-second ≈ 30 m, metres above EGM2008 | Elevation, flow directions, HAND flood model, relief map | Real data |
| Global flood depth-damage functions, Asia | JRC, Huizinga et al. (2017) | Damage factor 0–1 for 0–6 m depth; maximum damage €/m² (2010) | Direct damage | Real data |
| Relief centre (PPS) locations | News reports (Bernama, RTM, The Star) · Aug 2024 | SMK Gerik, SK Basia Lama | PPS markers and flood status | Real data |
| PPS capacity | This study | 3.5 m² per person (Sphere), assumed classrooms + hall | PPS space check | Assumption |
| Return-period water levels | This study | 1-in-10 / 50 / 100 = 1.5 / 3 / 4 m above normal river level | Synthetic flood events | Assumption |
| Building cover and exchange rate | This study | 0.35 / 0.7 / 0.5 / 0.3 of lot area; 4.3 RM per € | Maximum damage per lot | Assumption |
| Basemaps | OpenFreeMap, CARTO, Esri World Imagery, OpenStreetMap | Map tiles | Background only | Real data |

## Methods

1. **Land use.** The PLANMalaysia shapefile was read and converted from Perak Cassini (GDM2000) to WGS84. Lots are drawn as 3D blocks raised by land-use class (residential 5 m, strata 12 m, commercial 10–12 m, institutional and industrial 8 m). This is a block model of lots, not of individual buildings.
2. **Terrain.** The Copernicus GLO-30 DEM was cropped to 317 × 286 cells. A 3 × 3 minimum filter followed by a 3 × 3 mean filter reduces tree and roof effects, because the DEM is a surface model.
3. **Synthetic flood (HAND).** The DEM is filled (priority-flood), D8 flow directions are computed, and rivers are the GTN water bodies plus channels draining more than 5 km². Each cell's Height Above Nearest Drainage (HAND) is its height above the river cell it drains to. A cell or lot floods when the water level is above its HAND. Rainfall increase scales the water level; a riverside bund lowers it for areas more than 30 m from water; retention ponds lower it everywhere.
4. **Damage.** Depth at each lot → JRC Asia damage factor × maximum damage (JRC €/m² × 4.3 RM/€ × lot area × building cover). Raised homes subtract the floor height from depth; floodproofed shops have no damage below the protection level.
5. **Population.** DOSM 2020 totals are spread over residential lots (weight 1; strata 1 per 200 m²; shop-houses 0.5): 4.1 people per lot from Mukim + Bandar Gerik and 5.0 from DUN Temengor, shown as a range. Projections apply the Hulu Perak 2010–2020 growth rate (0.6% a year, DOSM) by default. Children and elderly use each DUN's age shares.
6. **Relief centres.** People needing a PPS = people affected × a user-set share (default 30%), compared with the capacity of PPS that stay dry.
7. **Workflow and model links.** The event → projection → measures → scenario → impacts structure follows Deltares FloodAdapt. This app is an independent JavaScript implementation and does not run FloodAdapt, SFINCS or Delft-FIAT. It exports Delft-FIAT and HydroMT-SFINCS input files and imports their outputs (a flood-depth GeoTIFF and the FIAT `output.csv`).

## Limitations

- HAND is a fast screening method: it ignores flood volume, timing, bridges, culverts and drains. Use SFINCS for decisions.
- Return-period water levels are assumptions until calibrated with JPS water-level and discharge records.
- The Copernicus DEM includes trees and roofs; filtering reduces but does not remove this bias.
- Damage values are JRC Asia averages at 2010 prices, not local construction costs.
- Population is allocated from DUN and mukim totals, not counted per lot.
- PPS capacities are estimates; confirm with JKM.

## Online services it relies on

MapLibre GL JS 4.7.1 (unpkg, jsDelivr fallback), geotiff.js 2.1.3 (jsDelivr, only when a GeoTIFF is imported), basemap tiles from OpenFreeMap, CARTO, Esri and OpenStreetMap, and Google Fonts.

## Credits

Land use © PLANMalaysia. Population © Department of Statistics Malaysia (DOSM). Copernicus DEM © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA. Damage functions: Huizinga, J., de Moel, H., Szewczyk, W. (2017), Global flood depth-damage functions, JRC, doi:10.2760/16510. Basemaps © OpenStreetMap contributors, OpenFreeMap, CARTO, Esri.
