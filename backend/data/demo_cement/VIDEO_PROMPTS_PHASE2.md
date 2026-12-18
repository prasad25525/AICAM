# VigilSiddhi — Cement plant demo videos (Phase 2) — generation prompts

Put the finished videos in THIS folder (`backend\data\demo_cement\`) with exactly these file names
(remove any double `.mp4.mp4` the download adds):

| File name | Scene | What it demonstrates |
|---|---|---|
| `08_damaged_bag.mp4` | Bags on the loader belt, one torn and leaking powder | "Damaged cement bag" alert |
| `09_truck_entry.mp4` | A truck drives in through the plant gate | Truck logged **IN** |
| `10_truck_exit.mp4` | A loaded truck drives out through the same gate | Truck logged **OUT** |
| `11_dust_emission.mp4` | Grey dust cloud rising from a conveyor transfer point | "Visible dust" alert |
| `12_dust_clear.mp4` | The same spot, clear air | No alert (proves no false alarms) |
| `13_truck_unloading.mp4` | A tipper truck stops at the crusher hopper, tips its load, drives off | **1 truck unloaded** per loop |
| `14_truck_passing.mp4` | The same spot; a truck drives past the hopper without stopping | **0 counted** (proves driving past isn't counted) |
| `15_bulk_tanker.mp4` | A bulk cement tanker drives across the plant yard | Labelled **BULK TANKER** |
| `16_transit_mixer.mp4` | A concrete transit mixer drives across the same yard | Labelled **TRANSIT MIXER** |
| `17_flatbed_bags.mp4` | A flatbed truck loaded with cement bags drives across the same yard | Labelled **FLATBED / BAG TRUCK** |
| `18_wheel_loader.mp4` | A wheel loader drives across the same yard | Labelled **LOADER** |

(`07_bag_counting.mp4` from Phase 1 already shows intact bags, so it is the "no damage" check for 08.)

## Settings for every video
- Aspect ratio **16:9**, 720p or 1080p. Length: as long as the tool allows (8–20 s); the app loops it.
- **Camera motion: Static / None.** One continuous shot, no cuts.
- **Audio: OFF.**
- **Style: none / realistic / "raw footage".** Not "cinematic".
- Paste the NEGATIVE PROMPT below — **except for video 11**, which uses its own (it needs the dust).

## NEGATIVE PROMPT (videos 08, 09, 10, 12, 14, 15-18)
```
cinematic, movie scene, film look, dramatic lighting, epic, sci-fi, futuristic, neon, fantasy, music, soundtrack, sound effects, voiceover, narration, camera movement, panning, zooming, drone shot, handheld shake, cuts, scene changes, slow motion, motion blur, smoke, fog, haze, fire, flames, sparks, explosion, accident, injury, lens flare, depth of field blur, text, captions, subtitles, watermark, logo, brand name, readable signs, readable number plates, distorted vehicles, morphing objects, objects appearing or disappearing, top-down view, fisheye, cartoon, anime, illustration, 3D render
```

## NEGATIVE PROMPT (videos 11 and 13 — they need the dust)
```
cinematic, movie scene, film look, dramatic lighting, epic, sci-fi, futuristic, neon, fantasy, music, soundtrack, sound effects, voiceover, narration, camera movement, panning, zooming, drone shot, handheld shake, cuts, scene changes, slow motion, fire, flames, sparks, explosion, black smoke, steam, accident, injury, lens flare, text, captions, subtitles, watermark, logo, brand name, morphing objects, top-down view, fisheye, cartoon, anime, illustration, 3D render
```

For **13**, also add to its negative prompt: `two trucks, truck driving into the pit, truck falling, overturned truck`.

---

## 08 — Damaged bag (`08_damaged_bag.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. Inside a typical Indian cement plant packing area in daylight: a short steel belt conveyor runs from the left side of the picture to the right side across the middle of the picture. The camera is fixed high on a steel column, looking from the side at about 30 degrees down at the belt, fairly close so the bags look large; the camera never moves. Full 50 kg cement bags — plain white woven bags with no readable text or logo — move along the belt one at a time from left to right, with clear gaps between them. One bag in the middle of the line is badly torn open along its side: a large rip, with grey cement powder pouring out of the tear and spreading in a small grey heap on the black belt around it and leaving a grey trail behind it. All the other bags are intact and clean. No people in the picture. One continuous shot, the belt moving slowly at a steady speed.
```

## 09 — Truck entry (`09_truck_entry.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The main vehicle gate of a typical Indian cement plant in daylight: a wide open sliding steel gate, a small security cabin on one side, a concrete road leading into a dusty plant yard with grey silos in the background. The camera is fixed high on a pole beside the gate, looking down at about 35 degrees across the road, so vehicles pass from the LEFT side of the picture to the RIGHT side; the camera never moves. One empty Indian heavy goods truck (a plain orange or yellow lorry with an open cargo body, no readable text, no readable number plate) drives slowly in from the LEFT edge of the picture, through the open gate, and continues out of the RIGHT edge of the picture into the plant. The whole truck is clearly visible while it passes. No other vehicles. One continuous shot, steady slow driving speed.
```

## 10 — Truck exit (`10_truck_exit.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The main vehicle gate of a typical Indian cement plant in daylight: a wide open sliding steel gate, a small security cabin on one side, a concrete road leading out of a dusty plant yard with grey silos in the background. The camera is fixed high on a pole beside the gate, looking down at about 35 degrees across the road; the camera never moves. One Indian heavy goods truck (a plain orange or yellow lorry, no readable text, no readable number plate) loaded with stacked white cement bags covered by a tarpaulin drives slowly in from the RIGHT edge of the picture, through the open gate, and continues out of the LEFT edge of the picture, leaving the plant. The whole truck is clearly visible while it passes. No other vehicles. One continuous shot, steady slow driving speed.
```

## 11 — Visible dust (`11_dust_emission.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. Inside a typical Indian cement plant in daylight: a conveyor transfer point where one conveyor belt drops crushed grey material onto another, under a steel chute, with steel structures and grey silos in the background. The camera is fixed high on a steel column, looking at the transfer point from about 10 metres away at 30 degrees down; the camera never moves. A thick cloud of light grey cement dust is continuously billowing out of the chute and the transfer point, rising and drifting to the side and clearly hazing the steel structures behind it, so the area around the transfer point looks visibly dusty and blurred by grey dust. No people in the picture. One continuous shot, the dust moving naturally.
```

## 12 — Clear air (`12_dust_clear.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. Inside a typical Indian cement plant in daylight: a conveyor transfer point where one conveyor belt drops crushed grey material onto another, under a steel chute, with steel structures and grey silos in the background. The camera is fixed high on a steel column, looking at the transfer point from about 10 metres away at 30 degrees down; the camera never moves. The air is completely clear: no dust cloud at all, the steel structures and silos behind are sharp and clearly visible, and the material moves cleanly from one belt to the other. No people in the picture. One continuous shot, the belts moving at a steady speed.
```

---

## If the result is not right
- **08 — the tear isn't obvious:** add "a large clearly visible rip, a lot of grey powder pouring out". Generate a still image first and animate it if the tool keeps hiding the damage.
- **09 / 10 — truck changes shape or appears from nowhere:** regenerate, or shorten to "drives slowly across the picture from left to right". The truck must **enter from one side and leave from the other** — that's what the counter needs.
- **11 — looks like fire smoke:** say "light grey powdery cement dust" and keep "black smoke, fire" in the negative prompt.
- **11 and 12 must show the same spot** from the same angle: generate 12 first, then use its first frame as the start image for 11 (image-to-video) if your tool allows.
- Real footage beats all of these — even a short phone video from the plant gate or packing line.

## 13 — Truck unloading at the crusher hopper (`13_truck_unloading.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The truck unloading point of a primary limestone crusher at a typical Indian cement plant in daylight: on the LEFT side of the picture a large square concrete hopper pit at ground level with a low yellow-painted concrete wall at its edge and a steel grid over the opening, a dusty flat concrete apron in front of it, the crusher building and steel structures in the background. The camera is fixed high on a steel pole, seeing the apron and the hopper from the side at about 35 degrees down, wide enough that a whole truck fits in the picture; the camera never moves. One plain orange Indian tipper dump truck (no readable text, no readable number plate) loaded with grey limestone rocks backs slowly in from the RIGHT edge of the picture until its rear wheels stop against the yellow wall of the hopper, and stands completely still. Its tipper body rises at the front, and the grey rocks slide out of the back into the hopper pit with a small puff of grey dust. Then the empty body lowers and the truck drives slowly forward out of the RIGHT edge of the picture. One truck only. One continuous shot.
```
If the tool makes clips shorter than about 12 s, it is fine to **start with the truck already standing at the hopper** and tipping, then lowering the body and driving off to the right — but the truck must **stand still for at least 4–5 seconds** and must **leave the picture** at the end.

## 14 — Truck driving past the hopper (`14_truck_passing.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The truck unloading point of a primary limestone crusher at a typical Indian cement plant in daylight: on the LEFT side of the picture a large square concrete hopper pit at ground level with a low yellow-painted concrete wall at its edge and a steel grid over the opening, a dusty flat concrete apron in front of it, the crusher building and steel structures in the background. The camera is fixed high on a steel pole, seeing the apron and the hopper from the side at about 35 degrees down; the camera never moves. One plain orange Indian tipper dump truck (no readable text, no readable number plate) with its body down drives slowly and steadily across the apron in front of the hopper, from the RIGHT edge of the picture to the LEFT edge, without stopping and without tipping, and leaves the picture. One truck only. One continuous shot, steady slow driving speed.
```
Make 13 first; if your tool allows image-to-video, start 14 from 13's first frame so both show the same spot.

### Tips for 13 / 14
- **The truck morphs, or two trucks appear:** regenerate; shorten the prompt to the stop, the tipping and the drive-off.
- **The truck drives into the pit:** add "stops at the wall" again and the extra negative prompt above.
- After you add the videos I will draw the hopper bay zone on them (like the danger zone in 04) and check the count.

---

# Truck classification (videos 15-18)

Each video shows **one** vehicle type, at the **same yard spot and camera angle**, driving across side-on so its shape is clear. Video 13 (tipper at the hopper) is the fifth type, **dumper / tipper**. Use the first NEGATIVE PROMPT above, plus: `two vehicles, trailer detaching, vehicle changing shape, vehicle changing colour`.

## 15 — Bulk cement tanker (`15_bulk_tanker.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The internal road of a typical Indian cement plant yard in daylight: a flat dusty concrete road crossing the picture from left to right, grey silos, steel structures and a conveyor gallery in the background, no people. The camera is fixed high on a steel pole beside the road, seeing the road from the side at about 30 degrees down, wide enough that a whole truck fits in the picture with space around it; the camera never moves. One plain white Indian bulk cement tanker truck (a cab pulling a large round horizontal powder tank on the trailer, no readable text, no readable number plate) drives slowly and steadily along the road from the LEFT edge of the picture to the RIGHT edge, fully side-on to the camera, and leaves the picture. One vehicle only. One continuous shot, steady slow driving speed.
```

## 16 — Transit mixer (`16_transit_mixer.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The internal road of a typical Indian cement plant yard in daylight: a flat dusty concrete road crossing the picture from left to right, grey silos, steel structures and a conveyor gallery in the background, no people. The camera is fixed high on a steel pole beside the road, seeing the road from the side at about 30 degrees down, wide enough that a whole truck fits in the picture with space around it; the camera never moves. One plain Indian concrete transit mixer truck (a cab with a large rotating striped mixing drum on the back, tilted upwards at the rear, no readable text, no readable number plate) drives slowly and steadily along the road from the LEFT edge of the picture to the RIGHT edge, fully side-on to the camera, its drum turning slowly, and leaves the picture. One vehicle only. One continuous shot, steady slow driving speed.
```

## 17 — Flatbed truck with cement bags (`17_flatbed_bags.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The internal road of a typical Indian cement plant yard in daylight: a flat dusty concrete road crossing the picture from left to right, grey silos, steel structures and a conveyor gallery in the background, no people. The camera is fixed high on a steel pole beside the road, seeing the road from the side at about 30 degrees down, wide enough that a whole truck fits in the picture with space around it; the camera never moves. One plain blue Indian flatbed lorry with low side boards, its open back stacked with grey cement bags (no readable text on the bags, no readable number plate), drives slowly and steadily along the road from the LEFT edge of the picture to the RIGHT edge, fully side-on to the camera, and leaves the picture. No tarpaulin over the bags. One vehicle only. One continuous shot, steady slow driving speed.
```

## 18 — Wheel loader (`18_wheel_loader.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The internal road of a typical Indian cement plant yard in daylight: a flat dusty concrete road crossing the picture from left to right, grey silos, steel structures and a conveyor gallery in the background, no people. The camera is fixed high on a steel pole beside the road, seeing the road from the side at about 30 degrees down, wide enough that a whole truck fits in the picture with space around it; the camera never moves. One plain yellow wheel loader (a front-end loader with four large tyres, a cab in the middle and a big empty bucket held low at the front, no readable text) drives slowly and steadily along the road from the LEFT edge of the picture to the RIGHT edge, fully side-on to the camera, and leaves the picture. One vehicle only. One continuous shot, steady slow driving speed.
```

### Tips for 15-18
- Make 15 first; if your tool allows image-to-video, start the others from 15's empty-road first frame so all four show the same spot.
- **The vehicle turns into another type halfway** (tanker becomes a tipper, the mixer drum disappears): regenerate; that frame would teach the wrong answer.
- If a clip is short, it is fine for the vehicle to start already in the picture, as long as it is whole and side-on for at least 3-4 seconds.

---

# Several vehicles at once (videos 20-21)

The client wants several trucks in the picture **at the same time**, including **oil (fuel) tankers**, at the
entry gate and in an open yard. Use the first NEGATIVE PROMPT above, plus:
`vehicles merging into each other, vehicles changing shape or type, vehicles appearing or disappearing, vehicles driving through each other, collision`.

Video tools find several different vehicles hard: if the result is messy, ask for 3 vehicles instead of 4-5,
or regenerate. Every vehicle should be **wholly in the picture** for at least 3-4 seconds; some overlap is fine
(that is what a real yard looks like).

## 20 — Entry gate, a line of trucks coming in (`20_gate_trucks.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The camera is fixed high on a steel pole; the camera never moves. No readable text anywhere, no readable number plates, no logos. The entry gate of a typical Indian cement plant in daylight: an open sliding gate with a raised red-and-white boom barrier and a small security cabin on the right, a straight concrete road running from the bottom of the picture through the gate into the plant, grey silos and steel structures in the distance. The camera looks down the road from above, about 15 metres inside the gate, seeing the whole width of the road. A line of four different trucks drives slowly in through the gate one behind the other, a few metres apart, coming towards the camera and passing out of the bottom of the picture, so that two or three of them are in view at the same time: first an orange tipper dump truck loaded with grey rocks, then a fuel tanker truck carrying oil: a long, polished silver cylindrical tank with an oval cross-section, a red stripe along its side, a ladder and a railed walkway on top, then a white bulk cement tanker: a large round white powder tank on the trailer, tilted slightly upwards at the back, then a concrete transit mixer truck with a striped mixing drum. Each truck keeps the same shape and colour the whole time. One continuous shot, slow steady driving speed.
```

## 21 — Open yard, several vehicles at once (`21_yard_trucks.mp4`)
```
Silent, ordinary CCTV surveillance camera recording, not cinematic, plain everyday footage with no music and no sound. The camera is fixed high on a steel pole; the camera never moves. No readable text anywhere, no readable number plates, no logos. A wide, open, dusty concrete yard inside a typical Indian cement plant in daylight, seen from above at about 40 degrees, grey silos and a conveyor gallery in the background, no people. Five different vehicles are in the picture at the same time, well apart from each other: a fuel tanker truck carrying oil: a long, polished silver cylindrical tank with an oval cross-section, a red stripe along its side, a ladder and a railed walkway on top is parked on the left; a blue flatbed lorry stacked with grey cement bags is parked in the middle at the back; an orange tipper dump truck loaded with grey rocks drives slowly from right to left across the front; a white bulk cement tanker: a large round white powder tank on the trailer, tilted slightly upwards at the back drives slowly from left to right behind it; a yellow wheel loader with its bucket held low stands on the right. All five stay in view and keep the same shape and colour the whole time. One continuous shot.
```

### Tips for 20-21
- **The oil tanker must look different from the cement tanker:** silver, oval, red stripe, walkway on top (oil) vs
  white, round, tilted (cement). If the tool makes them look the same, regenerate; that is the test.
- **Short clips:** 3 vehicles is enough; keep the oil tanker and the cement tanker among them.
- Image-to-video from a still of an empty gate or yard helps the tool keep the scene steady.
