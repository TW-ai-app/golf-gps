# Golf GPS

A small phone web app with **live GPS yardages** for the Ayrshire courses in the Hub's Caddie.
It lives outside claude.ai (on GitHub Pages) because claude.ai pages are not allowed to use your location.

**Live:** https://tw-ai-app.github.io/golf-gps/ (repo `TW-ai-app/golf-gps`, public, GitHub Pages from `main` / root, first deployed 2026-12-19).

## What it does
- **📍 Use my location**: asks once, then a blue dot follows you (with an accuracy circle).
- Big **front / middle / back** yards to the green on your line.
- **Auto hole**: picks the course and hole from where you stand (can be turned off in Clubs & help).
- **Tap to measure**: tap the map for yards to that spot and from there to the flag. Tap again to clear. On a slope a smaller second line under the first leg's yards, `slope 156`, gives what that shot plays like for height only (no wind or temperature, the same figure as the Clubs tab's tapped target); under 2 m of height change, or with no height data, only the plain yards show.
- **📌 Mark shot** (v17; bottom left of the map, only while tracking): tap it where you hit from, walk to the ball and a chip shows `187 yds from mark` (straight line, roll included, no slope or wind), with **Mark again** and **✕**; a pink pin shows the spot. Over ±20 m GPS at either end it reads `about 187 (±22)`. The mark is saved on the phone (`gps.mark`) so a locked screen or reload keeps it, survives changing hole, and is dropped after 20 minutes or when a fix of ±50 m or better is over 600 yds away. Hidden while Clubs & wind is open. Works with no signal. Not sent to the Hub.
- **Hazards strip**: the nearest four bunkers/water on this hole ahead of you, as reach–carry yards (L/R/middle of your line).
- **Hazard yards on the map**: every bunker and water on this hole ahead of you gets two thin lines, from its front and back edges (nearest and farthest point from you), running out to the side away from the hole's path (they may cross a neighbouring hole), with the front and back yards at the ends (e.g. `264` / `275`). If the two numbers would touch they're spread a line apart (the lines angle to meet them); if a column is taken they move further out (14 / 46 / 78 px); room is kept for F/B, aim and suggested-shot labels; with no room they're left off (the strip still lists them).
- **Look (yardage-book style)**: dark green rough, light fairway/tees/greens with a thin dark edge, speckled sand, water with a wave line (textures sized to the screen, so they don't shimmer when zooming). Woods are a slightly darker green filled with little drawn pine trees; tree rows and single trees are pines too; scrub/gorse is small bushes with yellow flowers. Tree spots sit on a fixed 11 m grid (8 m for gorse) with a fixed jitter, so they don't move when you zoom, and none go on a fairway, green, tee, sand or water. Labels are dark ink with a cream halo; coloured lines (suggested shot, tap) have a dark casing.
- **Zoom**: pinch and drag on a phone; mouse wheel, drag and the **+ / − / ⤢** buttons on a PC (⤢ shows the whole view again). Up to 8×. Zoom/pan (`S.zv`) sits on top of the automatic view and resets when you change hole or course. While pinching or dragging only the viewBox moves; labels are redrawn at their normal size 0.12 s after you stop. A drag or pinch is never taken as a tap-to-measure.
- **Opened from the Hub** (Golf → Caddie → *📍 Open Golf GPS*): the link carries the selected course/hole and the bag after `#hub=` (JSON `{course, hole, clubs:[[name, carry, total, [[shot, carry, total], …]], …]}`; the part after `#` never reaches GitHub). Clubs and clock swings (as "7 iron 12 → 9") are saved on the phone (localStorage `gps.clubs`), then the `#` part is cleared. Open it from the Hub again after yards change.
- **🌬 Weather**: Open-Meteo (free, no key, no account), Met Office UK model `ukmo_seamless`, retried once then falling back to Open-Meteo's standard blend. Sends only the **course's** lat/lon. Saved in `gps.wx`; refreshes every 30 min while tracking; ignored after 6 h or if the course is over 15 km from where it was fetched.
- **Plays like** (same maths as the Hub's Caddie): headwind +1%/mph, tailwind −0.5%/mph, ±0.2%/°C from 20 °C, crosswind drift 0.8 yd per mph per 150 yds. Direction = you → middle of the green, so it changes as you walk. Shows only the adjustments (into wind / helping, cold / warm, aim L/R), not the weather figures. Aim ≥ 2 yds draws a yellow ring that far left/right of the flag. **Slope** (v13): the height difference you → flag from `elev.js` (a ground-height grid every 30 or 60 m, bilinear) adds 1.094 yds per metre to the plays-like yards, capped at ±15% of the distance and ignored under 2 m or when a course has no grid; shown as `uphill +6` / `downhill −6`. It works without 🌬 Weather too, and the Clubs tab target includes it. The height source is coarse (about 90 m source, whole metres), so treat it as a guide.
- **Clubs & wind tab fixes (v14)**: the panel only redraws when its text changes (scroll and keyboard focus stay put; a hidden live region announces just the best club); wind and gust yards use the same factor as Plays like (carry minus yards x factor); gusts are ignored under 1 mph (no more NaN); weather over 6 h old says how old it is and to tap Weather; courses with no height grid in `elev.js` show "No slope data for this course yet" (read from the data, so it clears itself after `get_elevation.py`); the pull tab and Back to green are at least 44 px.
- **Suggested shot** (`layup`; drawn like tap-to-measure: a cyan line you → target → flag with the yards on each leg and the club name by the ring, plus a line under the yards; the plain white you → flag line is hidden while it shows): on par 4s and 5s when the green is out of reach (plays-like yards more than 3 over your longest allowed carry; driver only from the tee). For each full-swing club it finds where the ball finishes (total) along the hole's path from you, trying the middle then 6/12/18 m either side, and keeps spots that are on light-green fairway (OSM `f`, not a cut-out `r`; all dark green is treated as rough/trees), where both the landing (carry) and finishing spots are ~10 yds clear of sand and water (then ~4 yds if nothing fits), that leave at least your shortest full carry − 5, and with a club at least 60% of your longest total. It picks the one leaving the shortest next shot and names the club for that. Holes with no fairway on the map (most of Royal Troon, Dalmilling) aim down the middle (±12 m) and say so; with no clear spot it says "pick your own target". Clock swings aren't used for lay-ups. **Slope (v16):** where the ball lands and finishes is worked out with the same slope rule as *Plays like* (shorter uphill, further downhill; wind is not moved onto the spots), and the next-shot club is picked from the yards left plus their slope. The yards shown on the map and after "leaves" stay plain.
- **Hazards belong to holes** by nearest hole path (tee → bends → green, within 90 m), so dogleg fairway bunkers count on their own hole. Reach/carry are straight-line yards from you to the bunker's near and far edge.
- **Club pick**: the first club or clock swing that carries the plays-like yards (2 yds leeway), else the longest; no driver once you're 30 m+ from the tee. Shown when tracking, and from the tee on par 3s.
- Works **offline** once opened (service worker), installable to the home screen, keeps the screen awake while tracking.
- Location never leaves the phone: no server, no tracking. Saved on the phone only: course/hole choice, clubs from the Hub link, last weather, the marked shot.

## Files
| File | What |
|---|---|
| `index.html` | the whole app (HTML, CSS, JS) |
| `courses.js` | course data copied from the Hub: `COURSES` (hole lines, lat/lon) and `COURSE_MAP` (fairway/green/bunker/water/tee shapes in local metres). © OpenStreetMap contributors |
| `sw.js` | offline cache. **Bump `VERSION`** whenever any file changes, so phones fetch the new copy |
| `manifest.webmanifest`, `icon-192.png`, `icon-512.png` | home-screen app details and icon |
| `trees.js` | `COURSE_TREES`: woods, scrub/gorse, tree rows and single trees round each course from OpenStreetMap, local metres like `COURSE_MAP`. © OpenStreetMap contributors. Girvan has none mapped; Royal Troon only a little gorse and one tree row |
| `elev.js` | `COURSE_ELEV`: ground-height grid (30 or 60 m) round each course for the slope in plays-like |
| `get_elevation.py` | re-downloads `elev.js` from the free Open-Meteo elevation API (sends only course coordinates, no key): run `python -I get_elevation.py courses.js elev.js` in this folder; if it hits the rate limit (429) it waits and retries |
| `get_trees.py` | re-downloads `trees.js` from OpenStreetMap (Overpass API, free; sends only each course's map box): run `python -I get_trees.py courses.js trees.js` in this folder |
| `copy_courses.py` | re-copies course data from `../tracker-app/index.html` |
| `make_icons.py` | redraws the icons (needs Pillow) |

## Updating course data
When courses change in the Hub:
```powershell
& "E:\Ai Agent\tracker-app\club-photos\.venv\Scripts\python.exe" -I "E:\Ai Agent\golf-gps\copy_courses.py" "E:\Ai Agent\tracker-app\index.html" "E:\Ai Agent\golf-gps\courses.js"
```
Then bump `VERSION` in `sw.js` and upload the changed files.

## Testing on the PC
Open with a local server (script files don't load from `file://`):
```powershell
& "E:\Ai Agent\tracker-app\club-photos\.venv\Scripts\python.exe" -I -m http.server 8765 --bind 127.0.0.1 --directory "E:\Ai Agent\golf-gps"
```
Then visit `http://127.0.0.1:8765/#demo`: **demo mode** walks a fake you down the selected hole (no GPS needed).

## Putting it online (GitHub Pages, free)
1. Create a free account at github.com.
2. New repository, e.g. `golf-gps`, **Public**, tick "Add a README".
3. *Add file → Upload files*: drag in `index.html`, `courses.js`, `trees.js`, `elev.js`, `sw.js`, `manifest.webmanifest`, `icon-192.png`, `icon-512.png`. Commit.
4. *Settings → Pages*: Source "Deploy from a branch", branch `main`, folder `/ (root)`. Save.
5. After a minute it's live at `https://<your-username>.github.io/golf-gps/`. Open it on your phone and add it to the home screen.

### Updates: double-click `Update GPS.bat`
This folder is a Git copy of the repo (Git for Windows, installed 2026-12-19; remote `origin` = `https://github.com/TW-ai-app/golf-gps.git`, branch `main`). `Update GPS.bat` adds every changed file, commits it as "Update <date time>", pulls anything changed on the GitHub website, then pushes. The first push opens a browser to sign in to GitHub (Git Credential Manager remembers it). Commits are named `TW-ai-app` with GitHub's no-reply email, so no personal email goes into the public history. `.gitignore` leaves out `__pycache__`, `.venv` and `_test-*` files. Still bump `VERSION` in `sw.js` when the app changes.

## Accuracy
Phone GPS is usually ±3–5 yds in the open. Green middles come from OpenStreetMap shapes, not pin positions, so treat yards as a guide.

## Weather site (`weather/`)

My own forecast page at https://tw-ai-app.github.io/golf-gps/weather/ (one file, `weather/index.html`, sent with `Update GPS.bat` like the rest).

- **Forecast:** Met Office UK model (`ukmo_seamless`) from Open-Meteo: free, no key. Now, wind and gusts, rain chance, UV, sunrise/sunset, a golf verdict, 48 hours hour by hour, 7 days (tap a day for its hours).
- **Rain map:** Leaflet on OpenStreetMap tiles. *Forecast* mode shades the model's hourly rain on an 8×8 grid over the visible area (next 24 h, slider + play); *Radar* shows RainViewer radar for the last 2 hours.
- **Places:** search, 📍 my location (only sent to the forecast service), saved places (Ayr, Troon, Girvan to start). Stored in the browser's localStorage.
- **Look:** Scottish outdoors 08:00–18:00, dark after, same as the Hub.
- The free forecast service limits requests per minute; the map only asks again when the view really changes.

## Clubs & wind tab (v12)

A pull tab on the left edge of the map (`#ctab`, `renderCtab`). Open, it shows the wind for this shot (arrow relative to the hole, speed, gusts, temperature) and the 3–4 clubs or clock swings nearest the target: the middle of the green, or the tapped spot if you've tapped the map (✕ Back to green clears it). Each row: normal carry → carry in this wind (and in the gusts), where it finishes (on the green / yds short or long, using front–back) and where to aim for crosswind. The best one has a yellow outline. Same maths as *plays like*: a club's carry in the wind = carry ÷ (1 + headwind 1%/mph or tailwind −0.5%/mph + 0.2%/°C below 20 °C). Needs 🌬 Weather for wind (otherwise normal carries) and clubs from the Hub link. Open/closed is remembered on the phone.
