#!/usr/bin/env python3
"""
Live Transit Pulse archive collector (Virtual City Analytics Lab, GRiSP, UTM).

Runs every ~10 minutes on GitHub Actions. Each run:
  1. takes two snapshots of each bus network's GTFS Realtime vehicle positions
     (about 90 s apart) from api.data.gov.my, and measures each vehicle's speed
     from the distance it moved between them;
  2. reads JPS river levels (data.gov.my flood-warning API);
  3. reads rain now from Open-Meteo on a 3 x 3 grid around each city;
  4. merges hourly summaries into one JSON file per network per day, plus one
     flood file per day, under archive/ in the data branch.

Only the Python standard library is used. data.gov.my allows 4 requests per
minute, so requests to it are spaced at least 15.5 s apart.
"""
import json, math, os, struct, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

OUT = sys.argv[1] if len(sys.argv) > 1 else "archive"
MYT = timezone(timedelta(hours=8))
API = "https://api.data.gov.my/gtfs-realtime/vehicle-position/"
NETWORKS = [
    # key, display name, feed path, city centre for the rain grid
    ("rapid-bus-kl", "Rapid Bus · Kuala Lumpur", "prasarana?category=rapid-bus-kl", (3.139, 101.687)),
    ("rapid-bus-mrtfeeder", "MRT feeder bus · Klang Valley", "prasarana?category=rapid-bus-mrtfeeder", (3.11, 101.65)),
    ("rapid-bus-penang", "Rapid Penang", "prasarana?category=rapid-bus-penang", (5.38, 100.35)),
    ("mybas-johor", "BAS.MY · Johor Bahru", "mybas-johor", (1.50, 103.72)),
    ("mybas-kuching", "BAS.MY · Kuching", "mybas-kuching", (1.55, 110.35)),
]
CELL = 0.0045          # ~500 m grid for slow spots (same as the web tool)
GAP = 15.5             # seconds between data.gov.my requests (limit: 4 per minute)
UA = {"User-Agent": "VCAL-LiveTransitPulse-archive/1.0 (+https://noradila-vcal.github.io/vcalab-tools/)"}

_last_call = [0.0]
def get(url, gov=True, timeout=40):
    if gov:
        wait = _last_call[0] + GAP - time.time()
        if wait > 0:
            time.sleep(wait)
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    finally:
        if gov:
            _last_call[0] = time.time()

# ---------------- GTFS Realtime protobuf (vehicle positions only) ----------------
def _varint(b, p):
    r = s = 0
    while True:
        x = b[p]; p += 1
        r |= (x & 0x7F) << s; s += 7
        if not x & 0x80:
            return r, p

def _msg(b, spec):
    p, o = 0, {}
    while p < len(b):
        t, p = _varint(b, p)
        f, w = t >> 3, t & 7
        if w == 0:
            v, p = _varint(b, p)
        elif w == 1:
            v = struct.unpack_from("<d", b, p)[0]; p += 8
        elif w == 2:
            n, p = _varint(b, p); v = b[p:p + n]; p += n
        elif w == 5:
            v = struct.unpack_from("<f", b, p)[0]; p += 4
        else:
            raise ValueError("wire type %d" % w)
        d = spec.get(f)
        if not d:
            continue
        name, kind = d[0], d[1]
        if kind == "str" and w == 2:
            v = v.decode("utf-8", "replace")
        elif kind == "msg" and w == 2:
            v = _msg(v, d[2])
        elif (kind == "f32" and w == 5) or (kind == "f64" and w == 1) or (kind == "int" and w == 0):
            pass
        else:
            continue
        if len(d) > 3 and d[3]:
            o.setdefault(name, []).append(v)
        else:
            o[name] = v
    return o

TRIP = {1: ("trip_id", "str"), 5: ("route_id", "str")}
POS = {1: ("lat", "f32"), 2: ("lon", "f32"), 3: ("bearing", "f32"), 5: ("speed", "f32")}
VDESC = {1: ("id", "str"), 2: ("label", "str"), 3: ("plate", "str")}
VPOS = {1: ("trip", "msg", TRIP), 2: ("position", "msg", POS), 5: ("timestamp", "int"), 8: ("vehicle", "msg", VDESC)}
ENT = {1: ("id", "str"), 2: ("deleted", "int"), 4: ("vehicle", "msg", VPOS)}
HEAD = {3: ("timestamp", "int")}
FEED = {1: ("header", "msg", HEAD), 2: ("entity", "msg", ENT, True)}

def decode(buf):
    m = _msg(buf, FEED)
    hts = m.get("header", {}).get("timestamp", 0)
    out = {}
    for e in m.get("entity", []):
        v = e.get("vehicle")
        if not v or "position" not in v or e.get("deleted"):
            continue
        lat, lon = v["position"].get("lat"), v["position"].get("lon")
        if lat is None or lon is None or (abs(lat) < .01 and abs(lon) < .01) or not math.isfinite(lat):
            continue
        vid = v.get("vehicle", {}).get("id") or v.get("vehicle", {}).get("label") or e.get("id")
        out[vid] = {"lat": lat, "lon": lon, "route": v.get("trip", {}).get("route_id", ""), "ts": v.get("timestamp") or hts}
    return out

def hav(a, b, c, d):
    r = math.pi / 180
    h = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))

def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default

def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, separators=(",", ":"))
    os.replace(tmp, path)

# ---------------- rain (Open-Meteo, one request for every city) ----------------
def rain_points():
    pts = []
    for k, _, _, (la, lo) in NETWORKS:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                pts.append((k, round(la + .12 * i, 3), round(lo + .12 * j, 3)))
    return pts

def fetch_rain():
    pts = rain_points()
    url = ("https://api.open-meteo.com/v1/forecast?latitude=" + ",".join(str(p[1]) for p in pts) +
           "&longitude=" + ",".join(str(p[2]) for p in pts) + "&current=precipitation&timezone=Asia%2FKuala_Lumpur")
    data = json.loads(get(url, gov=False))
    if isinstance(data, dict):
        data = [data]
    res = {}
    for (k, la, lo), d in zip(pts, data):
        res.setdefault(k, []).append((la, lo, (d.get("current") or {}).get("precipitation") or 0.0))
    return res

def main():
    t_start = datetime.now(MYT)
    day, hhmm, hour = t_start.strftime("%Y-%m-%d"), t_start.strftime("%H:%M"), str(t_start.hour)
    index = load(os.path.join(OUT, "index.json"), {"networks": {}, "flood_days": []})
    errors = {}

    # rain first (not rate limited)
    try:
        rain = fetch_rain()
    except Exception as e:  # noqa: BLE001
        rain, errors["rain"] = {}, str(e)[:200]

    # snapshot A of every network, then river levels, then snapshot B
    snap_a, snap_b = {}, {}
    for k, _, path, _ in NETWORKS:
        try:
            snap_a[k] = (time.time(), decode(get(API + path)))
        except Exception as e:  # noqa: BLE001
            errors[k] = "snapshot A: " + str(e)[:200]
    flood = None
    try:
        flood = json.loads(get("https://api.data.gov.my/flood-warning?limit=5000"))
        if isinstance(flood, dict):
            flood = flood.get("data", [])
    except Exception as e:  # noqa: BLE001
        errors["flood"] = str(e)[:200]
    for k, _, path, _ in NETWORKS:
        if k not in snap_a:
            continue
        try:
            snap_b[k] = (time.time(), decode(get(API + path)))
        except Exception as e:  # noqa: BLE001
            errors[k] = "snapshot B: " + str(e)[:200]

    # ---------------- transit summaries ----------------
    for k, name, _, _ in NETWORKS:
        if k not in snap_b:
            continue
        t_b, B = snap_b[k]
        A = snap_a[k][1]
        pts = rain.get(k, [])
        def rain_at(la, lo):
            if not pts:
                return None
            best = min(pts, key=lambda p: (p[0] - la) ** 2 + (p[1] - lo) ** 2)
            return best[2] if abs(best[0] - la) < .1 and abs(best[1] - lo) < .1 else None
        f = load(os.path.join(OUT, k, day + ".json"), {"network": k, "date": day, "runs": [], "routes": {}, "cells": {}})
        active = meas_n = moving = 0
        sp, wet = [], []
        for vid, b in B.items():
            if t_b - b["ts"] > 120:
                continue                      # silent for over 2 minutes
            active += 1
            route = b["route"] or "(none)"
            rr = f["routes"].setdefault(route, {}).setdefault(hour, [0, 0.0, 0, 0, 0])
            rr[0] += 1
            a = A.get(vid)
            if not a:
                continue
            dt = b["ts"] - a["ts"]
            if dt < 10 or dt > 600:
                continue
            kmh = hav(a["lat"], a["lon"], b["lat"], b["lon"]) / dt * 3.6
            if kmh > 110:
                continue
            meas_n += 1; rr[4] += 1
            if kmh >= 10:
                moving += 1; rr[3] += 1
            if kmh >= 2:
                sp.append(kmh); rr[1] = round(rr[1] + kmh, 1); rr[2] += 1
            mid_la, mid_lo = (a["lat"] + b["lat"]) / 2, (a["lon"] + b["lon"]) / 2
            ck = "%d_%d" % (math.floor(mid_la / CELL), math.floor(mid_lo / CELL))
            cc = f["cells"].setdefault(ck, {}).setdefault(hour, [0.0, 0])
            cc[0] = round(cc[0] + kmh, 1); cc[1] += 1
            r = rain_at(b["lat"], b["lon"])
            if r is not None and r >= 0.5 and kmh >= 2:
                wet.append(kmh)
        city_rain = [p[2] for p in pts]
        f["runs"].append([
            hhmm, active, meas_n,
            round(moving / meas_n, 3) if meas_n else None,
            round(sum(sp) / len(sp), 1) if sp else None,
            round(sum(city_rain) / len(city_rain), 2) if city_rain else None,
            len(wet), round(sum(wet) / len(wet), 1) if wet else None,
        ])
        save(os.path.join(OUT, k, day + ".json"), f)
        net = index["networks"].setdefault(k, {"name": name, "days": []})
        net["name"] = name
        if day not in net["days"]:
            net["days"].append(day); net["days"].sort()
        net["last"] = {"time": t_start.isoformat(timespec="minutes"), "active": active, "measured": meas_n,
                       "avg_kmh": round(sum(sp) / len(sp), 1) if sp else None}

    # ---------------- river levels ----------------
    if flood:
        rank = {"ALERT": 2, "WARNING": 3, "DANGER": 4}
        ff = load(os.path.join(OUT, "flood", day + ".json"), {"date": day, "runs": [], "stations": {}})
        cnt = {"DANGER": 0, "WARNING": 0, "ALERT": 0, "NORMAL": 0}
        for d in flood:
            ind = str(d.get("water_level_indicator") or "").upper()
            if ind in cnt:
                cnt[ind] += 1
            if ind not in rank:
                continue
            sid = str(d.get("station_id") or d.get("station_code"))
            try:
                lat, lon = float(d.get("latitude")), float(d.get("longitude"))
            except (TypeError, ValueError):
                continue
            lvl = d.get("water_level_current")
            lvl = None if lvl in (None, "", -9999) else float(lvl)
            s = ff["stations"].setdefault(sid, {"name": d.get("station_name", ""), "lat": lat, "lon": lon,
                                                "district": d.get("district", ""), "state": d.get("state", ""),
                                                "river": d.get("sub_basin", ""), "hits": {"ALERT": 0, "WARNING": 0, "DANGER": 0},
                                                "worst": 0, "peak": None, "first": hhmm, "last": hhmm})
            s["hits"][ind] += 1
            s["worst"] = max(s["worst"], rank[ind])
            s["last"] = hhmm
            if lvl is not None and (s["peak"] is None or lvl > s["peak"]):
                s["peak"] = lvl
        ff["runs"].append([hhmm, cnt["DANGER"], cnt["WARNING"], cnt["ALERT"], cnt["NORMAL"]])
        save(os.path.join(OUT, "flood", day + ".json"), ff)
        if day not in index["flood_days"]:
            index["flood_days"].append(day); index["flood_days"].sort()

    index["updated"] = datetime.now(MYT).isoformat(timespec="minutes")
    index["errors"] = errors
    index["cell_deg"] = CELL
    save(os.path.join(OUT, "index.json"), index)
    print("run", hhmm, "networks:", sorted(snap_b), "errors:", errors)

if __name__ == "__main__":
    main()
