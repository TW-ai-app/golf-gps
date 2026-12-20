"""Download a ground-height grid (about every 30 m) round each course and save it as elev.js,
in local metres like COURSE_MAP in courses.js. Used for the slope part of "plays like".

Run:  python -I get_elevation.py courses.js elev.js
Source: Open-Meteo elevation API (free, no key, up to 100 points per call). Only course coordinates are sent.
Standard library only; nothing to install.
"""
import json, math, re, sys, time, urllib.request

src, out = sys.argv[1], sys.argv[2]
STEP, PAD = 60, 100  # grid spacing and padding round the holes, metres (the height source is about 90 m, so finer adds nothing)
text = open(src, encoding="utf-8").read()

courses = []
heads = list(re.finditer(r"\{id:'([^']+)',name:'[^']*',lat:([-\d.]+),lon:([-\d.]+)(?:,map:'([^']+)')?,holes:\[", text))
for i, m in enumerate(heads):
    body = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]  # every hole of this course
    cid, lat, lon, key = m.group(1), float(m.group(2)), float(m.group(3)), m.group(4) or m.group(1)
    pts = [(float(a), float(b)) for a, b in re.findall(r"\[(-?\d+\.\d+),(-?\d+\.\d+)\]", body)]
    courses.append(dict(id=cid, lat=lat, lon=lon, key=key, pts=pts))

origin = {c["id"]: c for c in courses}
groups = {}
for c in courses:
    groups.setdefault(c["key"], []).append(c)

result = {}
try:  # keep grids from an earlier run (the free service limits requests, so a run can be finished later); delete elev.js to redo all
    result = json.loads(open(out, encoding="utf-8").read().split("COURSE_ELEV=", 1)[1].rstrip().rstrip(";"))
except Exception:
    pass
for key, cs in groups.items():
    if key in result:
        print(key, "already have it, skipping")
        continue
    o = origin.get(key, cs[0])
    k = math.cos(math.radians(o["lat"]))
    xy = [((p[1] - o["lon"]) * k * 111320, (p[0] - o["lat"]) * 110540) for c in cs for p in c["pts"]]
    if not xy:
        continue
    x0 = math.floor((min(p[0] for p in xy) - PAD) / STEP) * STEP
    x1 = math.ceil((max(p[0] for p in xy) + PAD) / STEP) * STEP
    y0 = math.floor((min(p[1] for p in xy) - PAD) / STEP) * STEP
    y1 = math.ceil((max(p[1] for p in xy) + PAD) / STEP) * STEP
    nx, ny = (x1 - x0) // STEP + 1, (y1 - y0) // STEP + 1
    pts = [(o["lat"] + (y0 + j * STEP) / 110540, o["lon"] + (x0 + i * STEP) / (111320 * k)) for j in range(ny) for i in range(nx)]
    print(key, f"{nx}x{ny} = {len(pts)} points")
    h, ok = [], True
    for a in range(0, len(pts), 100):
        chunk = pts[a:a + 100]
        url = ("https://api.open-meteo.com/v1/elevation?latitude=" + ",".join(f"{p[0]:.6f}" for p in chunk)
               + "&longitude=" + ",".join(f"{p[1]:.6f}" for p in chunk))
        for attempt in range(5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "golf-gps-local-script"})
                e = json.load(urllib.request.urlopen(req, timeout=60))["elevation"]
                if len(e) != len(chunk):
                    raise ValueError("wrong count")
                h += [None if v is None else round(v, 1) for v in e]
                break
            except Exception as ex:
                print("  retry", attempt + 1, ex)
                time.sleep(30 * (attempt + 1))
        else:
            ok = False
            break
        time.sleep(8)  # stay under the free per-minute limit
    if not ok:
        print(key, "FAILED, left out")
        continue
    print("  heights", min(v for v in h if v is not None), "to", max(v for v in h if v is not None), "m")
    result[key] = {"x0": x0, "y0": y0, "s": STEP, "nx": nx, "ny": ny, "h": h}

with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("/* Ground height grid round each course (metres), from the Open-Meteo elevation API (Copernicus DEM, about 90 m source, whole metres).\n"
            "   x0/y0 = south-west corner in local metres like COURSE_MAP, s = spacing, h = rows south to north. Re-make with: python -I get_elevation.py courses.js elev.js */\n")
    f.write("const COURSE_ELEV=" + json.dumps(result, separators=(",", ":")) + ";\n")
print("saved", out)
