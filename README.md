# VCAL data branch

This branch is written automatically every ~10 minutes by the **Live Transit Pulse archive** workflow
(`.github/workflows/transit-archive.yml` on the main branch). Do not edit it by hand: each run replaces it.

- `archive/index.json` lists the networks and days recorded, the time of the last run and any errors.
- `archive/<network>/<YYYY-MM-DD>.json` holds, for one day (Malaysia time): every run's summary
  (`runs`: time, vehicles reporting, vehicles with a measured speed, share moving at 10 km/h or more,
  average running speed km/h, average rain mm/h, vehicles in rain, their average speed);
  per route and hour (`routes`: vehicle reports, speed sum, speed count, moving count, measured count);
  and per ~500 m cell and hour (`cells`: speed sum, count).
- `archive/flood/<YYYY-MM-DD>.json` holds, per run, the number of JPS river stations at danger, warning,
  alert and normal level, and every station that went above normal that day, with its worst level and peak.

Sources: data.gov.my GTFS Realtime (Prasarana, BAS.MY), data.gov.my flood warning (JPS), Open-Meteo.
