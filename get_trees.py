"""Download woods, tree rows, single trees and scrub/gorse round each course from OpenStreetMap (Overpass API, free)
and save them as trees.js in local metres, like COURSE_MAP in courses.js.

Run:  python -I get_trees.py courses.js trees.js
Only each course's map area (a lat/lon box round its holes) is sent to Overpass.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import json, math, re, sys, time, urllib.parse, urllib.request

src, out = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()

# courses: id, lat, lon, map key; and each course's hole points (for its area)
courses = []
for m in re.finditer(r"\{id:'([^']+)',name:'[^']*',lat:([-\d.]+),lon:([-\d.]+)(?:,map:'([^']+)')?,holes:\[(.*?)\]\}", text, re.S):
    cid, lat, lon, key, holes = m.group(1), float(m.group(2)), float(m.group(3)), m.group(4) or m.group(1), m.group(5)
    pts = [(float(a), float(b)) for a, b in re.findall(r"\[([-\d.]+),([-\d.]+)\]", holes)]
    courses.append(dict(id=cid, lat=lat, lon=lon, key=key, pts=pts))
print("courses:", [(c["id"], c["key"], len(c["pts"])) for c in courses])

origin = {c["id"]: c for c in courses}
groups = {}
for c in courses:
    groups.setdefault(c["key"], []).append(c)

def to_xy(o, lat, lon):
    k = math.cos(math.radians(o["lat"]))
    return round((lon - o["lon"]) * k * 111320), round((lat - o["lat"]) * 110540)

def flat(pts):
    outl = []
    for p in pts:
        if not outl or (outl[-2], outl[-1]) != p:
            outl += [p[0], p[1]]
    return outl

result = {}
for key, cs in groups.items():
    o = origin.get(key, cs[0])
    allp = [p for c in cs for p in c["pts"]]
    if not allp:
        continue
    pad_lat, pad_lon = 250 / 110540, 250 / (111320 * math.cos(math.radians(o["lat"])))
    s, n = min(p[0] for p in allp) - pad_lat, max(p[0] for p in allp) + pad_lat
    w, e = min(p[1] for p in allp) - pad_lon, max(p[1] for p in allp) + pad_lon
    bb = f"{s:.5f},{w:.5f},{n:.5f},{e:.5f}"
    q = f"""[out:json][timeout:90];(
      way["natural"="wood"]({bb});way["landuse"="forest"]({bb});
      relation["natural"="wood"]({bb});relation["landuse"="forest"]({bb});
      way["natural"="scrub"]({bb});relation["natural"="scrub"]({bb});
      way["natural"="tree_row"]({bb});node["natural"="tree"]({bb}););out geom;"""
    req = urllib.request.Request("https://overpass-api.de/api/interpreter",
                                 data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "golf-gps-local-script"})
    for attempt in range(3):
        try:
            data = json.load(urllib.request.urlopen(req, timeout=120))
            break
        except Exception as ex:
            print(key, "retry", attempt + 1, ex)
            time.sleep(10)
    else:
        print(key, "FAILED")
        continue
    r = {"wood": [], "scrub": [], "row": [], "tree": []}
    for el in data["elements"]:
        tags = el.get("tags", {})
        kind = "scrub" if tags.get("natural") == "scrub" else "row" if tags.get("natural") == "tree_row" else "tree" if el["type"] == "node" else "wood"
        if el["type"] == "node":
            r["tree"] += list(to_xy(o, el["lat"], el["lon"]))
        elif el["type"] == "way":
            pts = [to_xy(o, g["lat"], g["lon"]) for g in el.get("geometry", [])]
            if len(pts) >= 2:
                r[kind].append(flat(pts[:-1] if kind != "row" and pts[0] == pts[-1] else pts))
        else:  # multipolygon relation: keep its closed outer rings
            for mem in el.get("members", []):
                g = mem.get("geometry") or []
                if mem.get("role") == "outer" and len(g) > 3 and (g[0]["lat"], g[0]["lon"]) == (g[-1]["lat"], g[-1]["lon"]):
                    r[kind].append(flat([to_xy(o, p["lat"], p["lon"]) for p in g[:-1]]))
    result[key] = r
    print(key, {k: len(v) if k != "tree" else len(v) // 2 for k, v in r.items()})
    time.sleep(3)

with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("/* Woods, scrub/gorse, tree rows and single trees round each course, from OpenStreetMap (c) OpenStreetMap contributors, ODbL.\n"
            "   Local metres east/north of the course origin, like COURSE_MAP. Re-make with: python -I get_trees.py courses.js trees.js */\n")
    f.write("const COURSE_TREES=" + json.dumps(result, separators=(",", ":")) + ";\n")
print("saved", out)
