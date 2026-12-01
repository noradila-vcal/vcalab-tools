#!/usr/bin/env python3
"""
Timetable stops for Live Transit Pulse (Virtual City Analytics Lab, GRiSP, UTM).

Downloads the official GTFS static timetables from api.data.gov.my (Prasarana
bus and rail, KTMB, BAS.MY), and for one reference weekday (the next Wednesday,
Malaysia time) counts, for every stop:
  - departures in the whole day,
  - departures in the morning peak (07:00-09:59),
  - the number of routes serving it.
Writes archive/stops.json in the data branch for the People tab.
Standard library only. data.gov.my allows 4 requests a minute, so downloads are
spaced 16 s apart.
"""
import csv, io, json, os, sys, time, urllib.request, zipfile
from datetime import datetime, timedelta, timezone

OUT = sys.argv[1] if len(sys.argv) > 1 else "archive"
MYT = timezone(timedelta(hours=8))
BASE = "https://api.data.gov.my/gtfs-static/"
FEEDS = [
    ("rapid-rail-kl", "Rapid Rail KL (LRT, MRT, monorail)", "prasarana?category=rapid-rail-kl"),
    ("rapid-bus-kl", "Rapid Bus KL", "prasarana?category=rapid-bus-kl"),
    ("rapid-bus-mrtfeeder", "MRT feeder bus", "prasarana?category=rapid-bus-mrtfeeder"),
    ("rapid-bus-penang", "Rapid Penang", "prasarana?category=rapid-bus-penang"),
    ("ktmb", "KTMB", "ktmb"),
    ("mybas-johor", "BAS.MY Johor Bahru", "mybas-johor"),
    ("mybas-kuching", "BAS.MY Kuching", "mybas-kuching"),
    ("mybas-melaka", "BAS.MY Melaka", "mybas-melaka"),
    ("mybas-ipoh", "BAS.MY Ipoh", "mybas-ipoh"),
    ("mybas-seremban-a", "BAS.MY Seremban (A)", "mybas-seremban-a"),
    ("mybas-seremban-b", "BAS.MY Seremban (B)", "mybas-seremban-b"),
    ("mybas-kangar", "BAS.MY Kangar", "mybas-kangar"),
    ("mybas-alor-setar", "BAS.MY Alor Setar", "mybas-alor-setar"),
    ("mybas-kota-bharu", "BAS.MY Kota Bharu", "mybas-kota-bharu"),
    ("mybas-kuala-terengganu", "BAS.MY Kuala Terengganu", "mybas-kuala-terengganu"),
]
UA = {"User-Agent": "VCAL-LiveTransitPulse-timetables/1.0 (+https://noradila-vcal.github.io/vcalab-tools/)"}
GAP = 16
WEEKDAY = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

def rows(z, name):
    names = {n.split("/")[-1]: n for n in z.namelist()}
    if name not in names:
        return
    with z.open(names[name]) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))

def secs(t):
    try:
        h, m, s = (int(x) for x in t.strip().split(":"))
        return h * 3600 + m * 60 + s
    except (ValueError, AttributeError):
        return None

def active_services(z, day):
    ds, wd = day.strftime("%Y%m%d"), WEEKDAY[day.weekday()]
    on, all_weekday = set(), {}
    has_cal = False
    for r in rows(z, "calendar.txt"):
        has_cal = True
        sid = r.get("service_id")
        if r.get(wd) == "1":
            all_weekday[sid] = True
            if r.get("start_date", "0") <= ds <= r.get("end_date", "99999999"):
                on.add(sid)
    dates = {}
    for r in rows(z, "calendar_dates.txt"):
        sid = r.get("service_id")
        if r.get("date") == ds:
            if r.get("exception_type") == "1":
                on.add(sid)
            elif r.get("exception_type") == "2":
                on.discard(sid)
        dates.setdefault(sid, set()).add(r.get("date"))
    note = ""
    if not on:
        # timetable dates have run out (or only exceptions are given): use every weekday service
        on = set(all_weekday) if all_weekday else set(dates)
        note = "calendar dates do not cover %s; all %s services counted" % (ds, wd)
    return on, note, has_cal

def process(k, buf, day):
    z = zipfile.ZipFile(io.BytesIO(buf))
    on, note, _ = active_services(z, day)
    rtype = {r["route_id"]: (r.get("route_type") or "3").strip() for r in rows(z, "routes.txt")}
    trips = {}
    for r in rows(z, "trips.txt"):
        if r.get("service_id") in on:
            trips[r["trip_id"]] = r.get("route_id", "")
    if not trips and on:
        note = (note + "; " if note else "") + "no trips matched the services"
    dep, peak, routes, rail = {}, {}, {}, {}
    for r in rows(z, "stop_times.txt"):
        rid = trips.get(r.get("trip_id"))
        if rid is None:
            continue
        sid = r.get("stop_id")
        t = secs(r.get("departure_time") or r.get("arrival_time") or "")
        dep[sid] = dep.get(sid, 0) + 1
        if t is not None and 7 * 3600 <= t < 10 * 3600:
            peak[sid] = peak.get(sid, 0) + 1
        routes.setdefault(sid, set()).add(rid)
        if rtype.get(rid, "3") not in ("3", "700", "702", "704", "715"):
            rail[sid] = True
    out = []
    for r in rows(z, "stops.txt"):
        sid = r.get("stop_id")
        try:
            lat, lon = float(r["stop_lat"]), float(r["stop_lon"])
        except (KeyError, ValueError):
            continue
        if not sid in dep or abs(lat) < .1:
            continue
        out.append([round(lat, 5), round(lon, 5), 1 if rail.get(sid) else 0, dep[sid], peak.get(sid, 0),
                    len(routes.get(sid, ())), (r.get("stop_name") or "")[:48]])
    return out, {"trips": len(trips), "stops": len(out), "note": note}

def main():
    now = datetime.now(MYT)
    day = (now + timedelta(days=(2 - now.weekday()) % 7 or 7)).date()   # next Wednesday
    feeds, stops, last = {}, [], 0.0
    for i, (k, name, path) in enumerate(FEEDS):
        wait = last + GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers=UA), timeout=120) as r:
                buf = r.read()
            last = time.time()
            s, info = process(k, buf, day)
            for row in s:
                stops.append([i] + row)
            feeds[k] = {"name": name, **info}
            print(k, info)
        except Exception as e:  # noqa: BLE001
            last = time.time()
            feeds[k] = {"name": name, "error": str(e)[:200]}
            print(k, "ERROR", e)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "stops.json"), "w") as f:
        json.dump({"generated": now.isoformat(timespec="minutes"), "reference_day": day.isoformat(),
                   "fields": ["feed", "lat", "lon", "rail", "departures_day", "departures_7_10am", "routes", "name"],
                   "feed_keys": [k for k, _, _ in FEEDS], "feeds": feeds, "stops": stops}, f, separators=(",", ":"))
    print("stops", len(stops))

if __name__ == "__main__":
    main()
