# VigilSiddhi — Cement plant demo guide

## Set up (once, or to refresh)
From the backend folder, with the backend running:
```
.\.venv\Scripts\python.exe scripts\setup_demo.py --industry cement --clear-events
```
This switches the app to **Cement plant**, adds the 7 demo videos as cameras, draws the crusher danger
zone on camera 4, the floor-under-conveyor zone on cameras 5 and 6, the loader-belt counting zone on camera 7
and the crusher hopper bay on cameras 13 and 14, and switches detection on for all of them.
Then open http://127.0.0.1:5173, pick the **Cement plant** tab, and log in.
Check **Settings → Record events** and **Pop-up alerts** are ON, or no alerts appear.

## What each camera shows
| Camera | What to show | Detection |
|---|---|---|
| Cement 1 · PPE compliant | Green "OK": helmet and vest worn | ✅ helmet + vest |
| Cement 2 · No helmet or vest | Red "No helmet / No vest", critical alert | ✅ helmet + vest |
| Cement 3 · Mixed crew | One green, one red — judged per person | ✅ helmet + vest |
| Cement 4 · Restricted area | Red "IN DANGER ZONE" marker, critical alert with the zone and time inside | ✅ restricted area (+ PPE) |
| Cement 5 · Conveyor spillage | Red "CONVEYOR SPILLAGE" badge on the floor zone, warning alert | ✅ spillage |
| Cement 6 · Conveyor normal | Green "Floor under conveyor: clear" — never alerts | ✅ spillage |
| Cement 7 · Bag counting | Counting line on the belt, "BAGS 44 · 28/min"; Dashboard tile "Bags counted today" | ✅ bag counting |
| Cement 13 · Truck unloading | Truck box "TIPPER"; badge "Hopper 1: truck 0:03 / 0:04" → "UNLOADING 0:05 · #7 · Tipper"; Dashboard tile "Trucks unloaded today" with "N Tipper" under it | ✅ truck unloading count + truck types |
| Cement 14 · Truck passing | A tipper drives through the hopper bay without stopping: badge "Hopper 1: truck …" while it passes, never "UNLOADING"; count stays 0 | ✅ no false count |
| Cement 15 · Bulk tanker | Box "BULK TANKER 99%" while the whole tanker is in view; "TRUCK" while it enters / leaves the picture | ✅ truck types |
| Cement 16 · Transit mixer | Box "TRANSIT MIXER …%" | ✅ truck types |
| Cement 17 · Flatbed with bags | Box "FLATBED …%" | ✅ truck types |
| Cement 18 · Wheel loader | Box "LOADER …%" | ✅ truck types |
| Cement 20 · Gate: trucks coming in | Several trucks in view at once, each with its own label: "TIPPER", "OIL TANKER", "TRANSIT MIXER"; the guard booth isn't drawn | ✅ truck types |
| Cement 21 · Yard: several vehicles | Oil tanker, cement tanker, flatbed and tipper labelled at the same time | ✅ truck types |
| Cement 19 · Yard: all truck types | One camera, all five types in turn: "BULK TANKER", "TRANSIT MIXER", "FLATBED", "LOADER", "TIPPER" | ✅ truck types |

Use the **Camera to show** dropdown with **Fast detection** for one camera at a time (about 3 AI checks per second).

**Too many cameras for a laptop:** with all 12 demo cameras detecting, decoding the videos fills the CPU and each
camera is checked only every few seconds (the truck count then misses trucks). Present a few at a time:
`.\.venv\Scripts\python.exe scripts\setup_demo.py --industry cement --only 13,15,16,17,18` (the truck cameras;
the others stay set up with detection off). Run it again without `--only` to switch them all back on.

## Accuracy on these videos (scripts\analyze_videos.py data\demo_cement)
| Item | Accuracy | Model gave an answer |
|---|---|---|
| Safety helmet | 99% | 88% of frames |
| Safety vest | 100% | 99% |

Danger zone (camera 4): the worker is inside for about 4.5 s of each 10 s loop; the live view measured 4.1 s.
Only the feet count — walking past the line does not.

Spillage (1 minute live): camera 5 "spillage" in 59 of 59 checks (P 0.98–1.00); camera 6 "clear" in 59 of 59
(P 0.00–0.01) — no false alarm.

Bag counting: 5 bags per 10 s loop (the bags the worker loads; about 9 different bags are seen, the rest
are still on the belt when the clip loops). Live for 1 minute with all 7 cameras running: 29 counted, 30 expected.
Counting needs the gap or seam between bags to show: bags pressed tightly end to end may be counted as one.

Truck unloading (camera 13): one tipper per 10 s loop backs in, stands at the hopper and tips, then drives off.
Live for 70 s with all 8 cameras running: 7 counted, 7 expected. The demo counts a truck after it has stood
still for **4 s** (a real hopper camera: 30 s, the default — set per camera under Cameras → Detection settings).
Tipping dust that hides the truck or merges with it in the picture doesn't count it twice.
Driving past (camera 14): replayed with the real detections at every analysis speed, 0 counted in every run.

Truck types (cameras 13, 15-18): five types — tipper, bulk tanker, transit mixer, flatbed, loader — told apart
by the same image model as the helmet check, no training. On the five videos (4 frames a second): **98% of
labelled frames right (82 of 84)**. A truck is only labelled when it is wholly in the picture: half a tanker
or mixer entering the view looks like a tipper, so it shows as plain "TRUCK" until it is fully in. At the
hopper, each unload gets the type most frames of that visit agreed on, and the Dashboard tile splits the count
per type. Switch it on per camera ("Truck type labels" in Detection settings; off for new cameras, as it runs
on every frame). Similar-looking trucks (two tipper models, different companies' trucks) and number plates
would need training on the plant's own footage.
Several vehicles at once (cameras 20, 21), with a sixth type, **oil tanker** (silver tank, red stripe), told apart
from the white bulk cement tanker: 1 wrong of about 48 labels, checked by eye per truck (a tipper seen exactly
head-on at the gate, called "flatbed" for one frame). The detector takes the guard booth for a truck; a
"not a vehicle" check drops it. Trucks far away (under 8% of the picture width) or not clearly one type show
plain "TRUCK". Single-truck videos 13, 15-18 with these rules: 83 of 83 labelled frames right.
Camera 19 shows all five types on one camera: videos 15-18 and 13 joined into one 50 s clip. Checked with the
app's engine: 83 of 84 labelled frames right (99%). Two of its five parts (loader, tipper) were filmed at other
spots, so the picture changes there; a real yard camera would show them all against the same background.

Be clear with the audience: these are **clean AI-generated videos**. Real plants (dust, glare, distant
workers) will score lower until the system is tuned on footage from the actual site.

## Switch back to the restaurant demo
Top bar → **Cement plant ▾ → Restaurant**, or log out and pick the Restaurant tab.
