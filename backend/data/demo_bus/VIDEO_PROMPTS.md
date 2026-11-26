# VigilSiddhi — Bus fleet demo videos — generation prompts

Put the finished videos in THIS folder (`backend\data\demo_bus\`) with exactly these file names
(remove any double `.mp4.mp4` the download adds):

| File name | Camera | Scene | What it demonstrates |
|---|---|---|---|
| `01_boarding.mp4` | Door | Passengers step in through the front door, one after another | **K401** passengers boarding counted |
| `02_alighting.mp4` | Door | Passengers step out through the same door | **K402** passengers getting off counted |
| `03_driver_phone.mp4` | Driver | The driver holds a phone to the ear, then looks down at it | **K601** mobile phone use alert |
| `04_driver_no_seatbelt.mp4` | Driver | The driver drives normally, no seat belt | **K603** seat belt alert |
| `05_driver_drowsy.mp4` | Driver | The driver's eyes close and his head nods forward, falling asleep | **K602** eye closure / head nodding |
| `07_driver_yawning.mp4` | Driver | The driver yawns widely, twice | **K602** yawning |
| `06_driver_normal.mp4` | Driver | Seat belt on, hands on the wheel, alert, no phone | No alerts (proves no false alarms) |

## Settings for every video
- Aspect ratio **16:9**, 720p or 1080p. Length: as long as the tool allows (8–20 s); the app loops it.
- **Camera motion: Static / None.** One continuous shot, no cuts.
- **Audio: OFF.**
- **Style: none / realistic / "raw footage".** Not "cinematic".
- Paste the NEGATIVE PROMPT below.
- Driver videos 03–06: **the same driver, seat and camera angle** if your tool allows it (image-to-video from the first
  frame of 06 works best), so the only difference between them is the behaviour.

## NEGATIVE PROMPT (all videos)
```
cinematic, movie scene, film look, dramatic lighting, epic, sci-fi, futuristic, neon, fantasy, music, soundtrack, sound effects, voiceover, narration, camera movement, panning, zooming, drone shot, handheld shake, cuts, scene changes, slow motion, motion blur, lens flare, depth of field blur, text, captions, subtitles, watermark, logo, brand name, readable signs, readable number plates, timestamp overlay, distorted faces, distorted hands, extra fingers, morphing objects, people appearing or disappearing, objects appearing or disappearing, fisheye, cartoon, anime, illustration, 3D render, accident, crash
```

---

## 01 — Passengers boarding (`01_boarding.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. Inside a typical city bus in daylight, a camera fixed high on the ceiling just inside the front door, looking down at the open door and its two steps at about 45 degrees; the doorway, the steps and the pavement just outside are clearly visible at the TOP of the picture, the bus floor near the driver is at the BOTTOM of the picture; the camera never moves. Four ordinary adult passengers in plain everyday clothes, one after another with a short gap of about one second between them, step up from the pavement through the open doorway, climb the two steps and walk into the bus, moving from the TOP of the picture down and out of the BOTTOM of the picture. Each passenger is fully visible as they pass through the doorway. No one comes out of the bus. One continuous shot, normal walking speed.
```

## 02 — Passengers getting off (`02_alighting.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. Inside a typical city bus in daylight, a camera fixed high on the ceiling just inside the front door, looking down at the open door and its two steps at about 45 degrees; the doorway, the steps and the pavement just outside are clearly visible at the TOP of the picture, the bus floor near the driver is at the BOTTOM of the picture; the camera never moves. Three ordinary adult passengers in plain everyday clothes, one after another with a short gap of about one second between them, walk from inside the bus towards the door, go down the two steps and step out onto the pavement, moving from the BOTTOM of the picture up and out through the doorway at the TOP. Each passenger is fully visible as they pass through the doorway. No one gets on. One continuous shot, normal walking speed.
```

## 03 — Driver using a mobile phone (`03_driver_phone.mp4`)
```
Silent, ordinary in-vehicle driver-monitoring camera recording, not cinematic, plain everyday footage with no music and no sound. Inside the driver's cab of a city bus in daylight, a small camera fixed on the dashboard just below the windscreen, facing the driver from the front and slightly to the side, showing the driver's face, chest, both hands and the top of the large steering wheel; the camera never moves. A middle-aged male bus driver in a plain light-blue uniform shirt, wearing a dark grey seat belt clearly visible diagonally across his chest, is driving. He holds a black mobile phone to his right ear with his right hand and talks on it, steering with his left hand only, for about five seconds; then he lowers the phone and looks down at its screen held in his hand above the steering wheel for a few seconds. His face, both hands and the phone stay clearly visible. One continuous shot.
```

## 04 — Driver without a seat belt (`04_driver_no_seatbelt.mp4`)
**Generate this one from the text only — NOT from 06's first frame** (that frame has the belt). The prompt never says
"seat belt": video tools draw whatever is named, even after "no". The belt goes in the negative prompt instead.
```
A bus driver in a plain light-blue short-sleeved uniform shirt, the whole front of his shirt clearly visible from his collar down to his belt buckle, nothing over his shirt, his chest and shoulders completely bare of any straps, the buttons of his shirt clearly visible. He drives attentively with both hands on the steering wheel, looking ahead through the windscreen. Silent, ordinary in-vehicle driver-monitoring camera footage, not cinematic, no music. A small camera fixed on the dashboard facing the driver from the front, showing his face, chest, hands and the top of the steering wheel of a city bus in daylight; the camera never moves. Middle-aged male driver, no phone. One continuous shot.
```
Add to the negative prompt for 04: `seat belt, seatbelt, safety belt, strap, diagonal strap across the chest, shoulder strap, harness, sash, bag strap, suspenders, tie, jacket, vest`.

## 05 — Drowsy driver: eyes closing, head nodding (`05_driver_drowsy.mp4`)
**Generate this one from the text only — NOT from 06's first frame** (starting from the alert driver makes the tool
keep him alert). The action comes first in the prompt on purpose.
```
A very sleepy bus driver falling asleep at the wheel: his eyes slowly close and stay fully shut, his head sinks forward until his chin almost touches his chest, then he jerks his head back up with his eyes wide open, and a few seconds later his eyes close again and his head drops forward again. Silent, ordinary in-vehicle driver-monitoring camera footage, not cinematic, no music. A small camera fixed on the dashboard facing the driver from the front, showing his face, chest, hands and the top of the steering wheel of a city bus in daylight; the camera never moves. Middle-aged male driver in a plain light-blue uniform shirt with a dark grey seat belt across his chest, both hands resting on the steering wheel, no sunglasses, his face clearly visible. One continuous shot.
```
Add to the negative prompt for 05: `alert driver, eyes open the whole time, looking ahead, smiling, talking`.

## 07 — Driver yawning (`07_driver_yawning.mp4`)
```
A tired bus driver yawning widely: he opens his mouth very wide in a long, deep yawn for about three seconds, closes it, and a few seconds later yawns widely again. Silent, ordinary in-vehicle driver-monitoring camera footage, not cinematic, no music. A small camera fixed on the dashboard facing the driver from the front, showing his face, chest, hands and the top of the steering wheel of a city bus in daylight; the camera never moves. Middle-aged male driver in a plain light-blue uniform shirt with a dark grey seat belt across his chest, both hands on the steering wheel, no sunglasses, his face clearly visible. One continuous shot.
```
Add to the negative prompt for 07: `mouth closed the whole time, talking, smiling, covering the mouth with a hand`.

## 06 — Normal, alert driver (`06_driver_normal.mp4`)
```
Silent, ordinary in-vehicle driver-monitoring camera recording, not cinematic, plain everyday footage with no music and no sound. Inside the driver's cab of a city bus in daylight, a small camera fixed on the dashboard just below the windscreen, facing the driver from the front and slightly to the side, showing the driver's face, chest, both hands and the top of the large steering wheel; the camera never moves. A middle-aged male bus driver in a plain light-blue uniform shirt, wearing a dark grey seat belt clearly visible diagonally across his chest, drives attentively with both hands on the steering wheel, eyes open and looking ahead through the windscreen, blinking normally, occasionally glancing at the side mirror. No phone, no yawning. One continuous shot.
```

---

## If the result is not right
- **The driver's face or hands morph:** regenerate; keep the prompt to the one action.
- **The seat belt appears in 04:** generate it from text only (not from 06's frame), with its extra negative prompt;
  if it still appears, regenerate. **The belt disappears in 03/05/06:** regenerate.
- **01/02: passengers walk in both directions or pass through each other:** regenerate; fewer passengers is fine (2–3).
- **05 looks like 06 (an alert driver):** generate 05 from the text only (not from 06's frame), and add its extra negative prompt.
  The eyes must be fully closed for at least 2 seconds.
- **07: the yawn is small or hidden by a hand:** regenerate; the mouth must open wide.
- After you add the videos I will draw the door counting line and check every count and alert against what really happens.
