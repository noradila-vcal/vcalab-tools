"""CareReach Ipoh street network builder.

Downloads OpenStreetMap streets and amenities for Ipoh (Kinta), from the
Geofabrik Malaysia extract cut with osmium (or the Overpass API as a fallback), and writes a compact routable network, ipoh_net.json, that the
CareReach Ipoh web tool loads on opening. Run by the "CareReach Ipoh street
data" workflow; it can also be run by hand:  python3 build_net.py OUTDIR
Data © OpenStreetMap contributors, ODbL.
"""
import json, os, sys, time, socket, subprocess, urllib.parse, urllib.request, datetime
import xml.etree.ElementTree as ET

# GitHub runners sometimes cannot reach servers over IPv6: use IPv4 only
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda host, port, family=0, *a, **k: _gai(host, port, socket.AF_INET, *a, **k)

GEOFABRIK = "https://download.geofabrik.de/asia/malaysia-singapore-brunei-latest.osm.pbf"

BBOX = (4.40, 100.98, 4.80, 101.30)  # south, west, north, east: Ipoh and its 13 state constituencies
ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
QUERY = """[out:json][timeout:600][maxsize:1073741824][bbox:%s,%s,%s,%s];
way["highway"]->.w;
(.w;.w>;)->.net;
(nwr["amenity"];nwr["healthcare"];nwr["shop"~"supermarket|convenience|greengrocer|mall|department_store|bakery"];
 nwr["leisure"~"park|garden|playground|sports_centre|fitness_station"];node["highway"="bus_stop"];
 nwr["public_transport"];nwr["railway"="station"];)->.am;
.net out body qt;
.am out center tags qt;""" % BBOX

# road classes, in the order the web tool expects
HW = ["motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link", "secondary",
      "secondary_link", "tertiary", "tertiary_link", "unclassified", "residential", "living_street",
      "service", "road", "footway", "path", "pedestrian", "steps", "cycleway", "track", "other"]
WALK_EXCLUDE = {"motorway", "motorway_link", "proposed", "construction", "raceway", "abandoned",
                "platform", "bus_stop", "elevator", "rest_area", "services"}
CARS = {"motorway": 90, "motorway_link": 50, "trunk": 70, "trunk_link": 40, "primary": 50,
        "primary_link": 40, "secondary": 40, "secondary_link": 35, "tertiary": 35, "tertiary_link": 30,
        "unclassified": 30, "residential": 25, "living_street": 15, "service": 15, "road": 25}
NEEDS = ["health", "care", "food", "eat", "transport", "worship", "public", "parks"]


def cat_of(t):
    a, s, l = t.get("amenity", ""), t.get("shop", ""), t.get("leisure", "")
    if t.get("healthcare") or a in ("clinic", "hospital", "doctors", "dentist", "pharmacy"):
        return "health"
    if a in ("nursing_home", "social_facility", "social_centre", "childcare") or t.get("social_facility"):
        return "care"
    if a == "community_centre":
        return "public"
    if a == "marketplace" or s in ("supermarket", "convenience", "greengrocer", "mall", "department_store", "bakery", "butcher"):
        return "food"
    if a in ("restaurant", "cafe", "fast_food", "food_court"):
        return "eat"
    if (t.get("highway") == "bus_stop" or t.get("public_transport") in ("platform", "station")
            or t.get("railway") == "station" or a in ("bus_station", "taxi")):
        return "transport"
    if a == "place_of_worship":
        return "worship"
    if a in ("post_office", "police", "townhall", "library", "bank", "atm", "fire_station", "courthouse"):
        return "public"
    if l in ("park", "garden", "playground", "sports_centre", "fitness_station", "pitch"):
        return "parks"
    return None


def tag_label(t):
    for k in ("amenity", "healthcare", "shop", "leisure", "public_transport", "highway", "railway"):
        if t.get(k):
            return t[k].replace("_", " ")
    return ""


def fetch():
    body = urllib.parse.urlencode({"data": QUERY}).encode()
    last = None
    for attempt in range(3):
        for ep in ENDPOINTS:
            try:
                req = urllib.request.Request(ep, data=body, headers={"User-Agent": "CareReach-Ipoh/1.0 (VCAL, UTM)"})
                with urllib.request.urlopen(req, timeout=900) as r:
                    data = json.load(r)
                if data.get("elements"):
                    print(f"Downloaded {len(data['elements'])} elements from {ep}")
                    return data
                last = f"empty answer from {ep}: {data.get('remark', '')}"
            except Exception as e:  # try the next server
                last = f"{ep}: {e}"
            print("Overpass failed:", last)
        time.sleep(60)
    raise SystemExit("Could not download OpenStreetMap data: " + str(last))


def from_geofabrik(work):
    """Download the Malaysia extract, cut it to the Ipoh box with osmium and read it as Overpass-like elements."""
    os.makedirs(work, exist_ok=True)
    pbf = os.path.join(work, "my.osm.pbf")
    print("Downloading", GEOFABRIK)
    req = urllib.request.Request(GEOFABRIK, headers={"User-Agent": "CareReach-Ipoh/1.0 (VCAL, UTM)"})
    with urllib.request.urlopen(req, timeout=900) as r, open(pbf, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    s, w, n, e = BBOX
    cut, flt, osm = (os.path.join(work, x) for x in ("ipoh.osm.pbf", "flt.osm.pbf", "ipoh.osm"))
    run = lambda *c: subprocess.run(c, check=True)
    run("osmium", "extract", "-b", f"{w},{s},{e},{n}", "--strategy", "complete_ways", "-O", "-o", cut, pbf)
    run("osmium", "tags-filter", "-O", "-o", flt, cut, "w/highway", "nwr/amenity", "nwr/healthcare", "nwr/shop",
        "nwr/leisure", "n/highway=bus_stop", "nwr/public_transport", "nwr/railway=station")
    run("osmium", "cat", "-O", "-o", osm, flt)
    els = []
    for _, el in ET.iterparse(osm, events=("end",)):
        if el.tag not in ("node", "way"):
            continue
        tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
        if el.tag == "node":
            d = {"type": "node", "id": int(el.get("id")), "lat": float(el.get("lat")), "lon": float(el.get("lon"))}
        else:
            d = {"type": "way", "id": int(el.get("id")), "nodes": [int(x.get("ref")) for x in el.findall("nd")]}
        if tags:
            d["tags"] = tags
        els.append(d)
        el.clear()
    print(f"Read {len(els)} elements from Geofabrik")
    return {"elements": els}


def build(osm):
    nodes = {}
    for e in osm["elements"]:
        if e["type"] == "node":
            nodes[e["id"]] = e
    idx, flat = {}, []

    def ni(nid):
        if nid not in idx:
            n = nodes[nid]
            idx[nid] = len(flat) // 2
            flat.extend((round(n["lon"] * 1e5), round(n["lat"] * 1e5)))
        return idx[nid]

    ways, am, seen = [], [], set()
    for e in osm["elements"]:
        t = e.get("tags") or {}
        if e["type"] == "way" and t.get("highway") and t.get("area") != "yes":
            hw = t["highway"]
            walk = hw not in WALK_EXCLUDE and t.get("foot") != "no" and t.get("access") != "no"
            cv = CARS.get(hw, 0)
            if t.get("access") in ("no", "private") or t.get("motor_vehicle") == "no" or t.get("motorcar") == "no":
                cv = 0
            try:
                ms = float(str(t.get("maxspeed", "")).split()[0])
                if cv and ms > 0:
                    cv = min(ms, 110)
            except (ValueError, IndexError):
                pass
            ow = 0
            if t.get("oneway") in ("yes", "1", "true") or t.get("junction") == "roundabout" or hw == "motorway":
                ow = 1
            if t.get("oneway") == "-1":
                ow = -1
            if t.get("oneway") == "no":
                ow = 0
            if not walk and not cv:
                continue
            ids = [ni(r) for r in e.get("nodes", []) if r in nodes]
            if len(ids) < 2:
                continue
            ways.append([HW.index(hw) if hw in HW else HW.index("other"), ow, int(cv), 1 if walk else 0] + ids)
        elif t:
            c = cat_of(t)
            if not c:
                continue
            if e["type"] == "node":
                lat, lon = e["lat"], e["lon"]
            elif e.get("center"):
                lat, lon = e["center"]["lat"], e["center"]["lon"]
            elif e.get("nodes"):
                pts = [nodes[r] for r in e["nodes"] if r in nodes]
                if not pts:
                    continue
                lat, lon = sum(p["lat"] for p in pts) / len(pts), sum(p["lon"] for p in pts) / len(pts)
            else:
                continue
            key = (round(lat, 5), round(lon, 5), c)
            if key in seen:
                continue
            seen.add(key)
            am.append([round(lon * 1e5), round(lat * 1e5), NEEDS.index(c),
                       t.get("name") or t.get("name:en") or t.get("name:ms") or "", tag_label(t)])
    return {
        "fmt": "carereach-net-1",
        "updated": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M MYT"),
        "bbox": BBOX, "hw": HW, "needs": NEEDS,
        "source": "© OpenStreetMap contributors, ODbL",
        "n": flat, "w": ways, "a": am,
    }


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    src = sys.argv[2] if len(sys.argv) > 2 else None  # optional: a saved Overpass JSON instead of downloading
    if src:
        osm = json.load(open(src))
    else:
        try:
            osm = from_geofabrik(os.path.join(out, "_work"))
        except Exception as e:
            print("Geofabrik route failed, trying Overpass:", e)
            osm = fetch()
    net = build(osm)
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "ipoh_net.json")
    with open(path, "w") as f:
        json.dump(net, f, separators=(",", ":"), ensure_ascii=False)
    subprocess.run(["rm", "-rf", os.path.join(out, "_work")])
    print(f"Wrote {path}: {len(net['n']) // 2} points, {len(net['w'])} ways, {len(net['a'])} amenities, "
          f"{os.path.getsize(path) / 1e6:.1f} MB")
