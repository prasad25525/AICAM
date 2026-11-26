# VigilSiddhi — Bus fleet demo

Five AI-generated videos (prompts in `VIDEO_PROMPTS.md`) show the client's camera use cases K401, K402, K601,
K602 and K603. (The GPS ones — K306 extended stops, K204 route deviations, K303 speed — are not camera use cases.)

```
cd backend
.\.venv\Scripts\python.exe scripts\setup_demo.py --industry bus              # all bus cameras
.\.venv\Scripts\python.exe scripts\setup_demo.py --industry bus --only 1,2   # door cameras only (passenger counting)
.\.venv\Scripts\python.exe scripts\setup_demo.py --industry bus --only 3,4,5 # driver cameras only
```

**One laptop can't run all five at full speed** (decoding five videos fills the CPU; door counting needs about
5 frames a second per door). Present the door cameras and the driver cameras one group at a time with `--only`.
Alerts need **Settings → Record events** (and pop-ups) switched on.

| Camera | What you see | Use case |
|---|---|---|
| Bus 1 · Door: boarding | Dashed counting line across the door, "Front door: IN 3 · OUT 1" per loop | K401 / K402 |
| Bus 2 · Door: getting off | "Front door: IN 0 · OUT 3" per loop | K402 |
| Bus 3 · Driver: phone | Red "Phone in use"; alert "Mobile phone use (K601)" | K601 |
| Bus 4 · Driver: no seat belt | Red "No seat belt"; alert (K603) | K603 |
| Bus 5 · Driver: drowsy | "EYES CLOSED 4.7s" in red, "YAWNING"; critical alert "Drowsiness" (K602) | K602 |

Dashboard: "Passengers boarded today" and "Passengers got off today" tiles.

## Results on these videos
- **Seat belt (K603):** 118 of 118 judged frames right on videos 03-05 (2 "unobservable" while the head dropped).
  The chest crop stops above the steering wheel: its dark rim looks like a belt.
- **Phone use (K601):** video 03 "Phone in use" 38 of 40 frames (2 unsure), at the ear and in the hand; 0 false
  on 04 and 05. Without GPS it can't confirm "while driving".
- **Drowsiness (K602):** replayed on the measured face signals at up to 1 analysis a second: eyes closed and
  yawning caught in every loop of 05; nodding most loops; 0 false events on 03 and 04. Live: Bus 5 eyes
  closed 4.7 s, Bus 3/4 none.
- **Passengers (K401/K402):** replayed at 12 frames a second: 01 = 3 boarding + 1 getting off, 02 = 3 getting
  off, exactly. Live (door cameras only, about 6 loops each): 18 boarded / 8 off vs about 17 / 6 on Bus 1,
  16 off / 0 boarded vs about 17 on Bus 2.

## Limits to tell the client
- **Eyes down = eyes closed** from a camera above the driver: looking at a phone or a ticket machine looks
  like closed eyes on one frame. Eyes closed isn't counted while a phone is in use, and brief glances don't
  alert; drowsiness alerts are *candidate events* for review. At night the cab needs an IR camera.
- **Crowded doors:** people passing each other or overlapping in the picture can be miscounted (video 01's
  two passengers passing in the doorway sometimes count an extra "off"). The door camera should look down
  on the doorway, from inside the bus.
- Door direction: people moving **down** the picture are counted as boarding (camera inside, looking out).
- These are clean AI-generated videos; real buses (vibration, glare, night) will need tuning on real footage.
