# Affordable housing access by road network, Peninsular Malaysia

**Finding.** Measured along the road network, about 1.06 million of the Peninsula's estimated 2.56 million B40 households (41.4%) have no affordable housing project from this dataset within a 15-minute drive, and 15.8% have none within 30 minutes. Road distance leaves far more households out of reach than straight-line distance: 50.4% have no project within 10 km by road, against 37.5% by straight line on the same demand. 95 of 457 seats form a housing gap (above-median B40 need, below-median 15-minute access) holding 26.8% of B40 households, and the gap clusters in space (global Moran's I = 0.423, pseudo p = 0.001; 44 seats in High–High clusters: Selangor 15, Kedah 10, Perak 9, Johor 6, Kelantan 3, Pulau Pinang 1).

![B40 households beyond a 15-minute drive](housing_access_drive15.png)

Share of each seat's estimated B40 households with no affordable project within a 15-minute drive. 124 seats have every B40 household within reach and 114 seats have none.

![Straight line, road distance and drive time](access_method_comparison.png)

(a) Share of B40 households with no project in reach by straight line and by road, at 5, 10 and 20 km: 61.8% vs 76.3%, 37.5% vs 50.4%, 16.1% vs 25.7%. (b) By drive time: 41.4% at 15 minutes, 15.8% at 30 minutes. All on the same 28,552 residential demand cells.

![Typology and clusters](housing_gap_typology_clusters.png)

(a) Seat typology from B40 need, 15-minute drive access and the quality of projects in reach: Housing gap 95 seats (26.8% of B40 households), Access with weaker locations 110 (24.0%), Well served 119 (32.4%), Lower need with low access 133 (16.8%). 76.1% of seats keep the class they had under the straight-line method. (b) Local Moran's I of the gap score: 44 High–High, 52 Low–Low, 2 High–Low, 2 Low–High at p < 0.05.

![Location quality](project_location_quality.png)

Location Quality Index of the 185 projects (unchanged from the straight-line analysis): median Residensi Wilayah/RUMAWIP 82.2, PPR 45.3, PPAM 33.4, PR1MA 31.5, SPNB 31.0.

Largest housing-gap seats by B40 households: Lunas (Kedah), Paya Jaras (Selangor), Paya Terubong (Pulau Pinang), Kota Iskandar (Johor), Beserah (Pahang), Mengkibol (Johor), Tanjong Dawai (Kedah), Changkat Jong (Perak).

## Data
- Road network: OpenStreetMap extract for Malaysia, Singapore and Brunei from Geofabrik (29 Dec 2026), supplied by GRiSP. Drivable roads (motorway to residential, living streets; private and no-access roads excluded) in Peninsular Malaysia: 163,450 km. Singapore and southern Thailand removed; sea bridges kept, so Penang Island joins the mainland; Langkawi, Tioman and Pangkor keep their own networks.
- Projects: 185 cleaned affordable housing projects (PPR 112, PR1MA 41, SPNB 14, PPAM 12, Residensi Wilayah/RUMAWIP 6), supplied by GRiSP.
- Demand: estimated B40 households per seat from the 2020 Census by state seat (Kuala Lumpur and Putrajaya by parliamentary seat), as before.
- Amenities for location quality: OpenStreetMap exports of 30 Dec 2026, as before.

## Method
1. **Road graph**: road segments between OpenStreetMap nodes, length in metres and time from road-class speeds (motorway 90, trunk 80, primary 60, secondary 50, tertiary 40, unclassified 30, residential 25, living street 15 km/h; links 30–50). Treated as two-way; no congestion.
2. **Where B40 households live**: each seat's B40 households spread over 1 km cells in proportion to residential street length (28,552 cells; totals preserved exactly). Each cell and project linked to its nearest road node (median 33 m for cells, 35 m for projects), with the link leg added at 30 km/h.
3. **Shortest paths**: Dijkstra from each project to every cell, by distance (to 21 km) and by time (to 40 min). Road routes average 1.32 times the straight-line distance (interquartile range 1.25–1.45).
4. **Access (Gaussian 2SFCA)**: catchments of 15 and 30 minutes and 5, 10 and 20 km; each project counts as 1. A cell with no project in the catchment has no access. Seat access = B40-weighted mean of its cells; seat share beyond 15 minutes = share of its B40 households in cells with no access.
5. **Typology and clusters**: as before, with 15-minute drive access in place of 10 km straight-line access, and quality of projects in reach weighted by drive time.

## Checks
- B40 allocated to cells equals the seat total (2,563,681 households).
- Every project reaches some demand within 20 km by road.
- Detour ratio of 1.32 is in the usual range for road networks.
- Seat access by straight line (10 km) and by drive time (15 min) correlate at Spearman 0.71, so the broad pattern holds but many seats move.

## Limits
- Results describe the projects in this dataset, not the full national stock; some gaps may be missing data.
- Each project counts as one, whatever its size.
- Driving time uses free-flow speeds and ignores traffic, public transport and walking; B40 households without a car face longer trips.
- Residential street length is a proxy for where people live.
- Location quality still uses straight-line counts within 1 km.
- Flood, heat and walkability are not included.

## Files
- `housing_access_dun.csv`: one row per seat (457): B40 households; straight-line access (straight_5km, straight_10km, straight_20km, earlier typology and clusters); road access (road_5km, road_10km, road_20km), drive-time access (drive_15min, drive_30min), shares beyond 10 km by road and 15 minutes, quality in reach, gap score, typology and cluster.
- `project_quality.csv`: one row per project (185), unchanged.
- `housing_access_10km.png`: the earlier straight-line map, kept for comparison.
