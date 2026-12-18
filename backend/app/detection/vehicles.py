"""Counting trucks that unload at a crusher hopper (cement plant). Pure logic, fed once per analysed frame.

Each hopper bay zone is watched as a whole, not truck by truck: while a truck tips, its dust often
hides it from the detector for a few seconds, and a per-truck tracker would then see a "new" truck
and count it twice. One bay = one tipping position (draw one zone per position).

    empty ──truck in the bay──► truck (timer) ──standing still for unload_min_s──► counted
      ▲                                                                              │
      └──── truck drove off, or nothing seen in the bay for BAY_EMPTY_S ◄────────────┘

- In the bay: the bottom-centre of the truck's box (where its wheels meet the ground) is inside the
  zone. The largest such truck is the one watched.
- Standing still: that point stays within STILL_FRACTION of the truck's width of where it stopped.
  Moving further restarts the timer, so a truck driving slowly through the bay isn't counted. The
  bottom of the box is used because a raised tipper body changes the top of the box, not the bottom.
- Unseen (dust): the visit goes on, and its timer keeps running, for up to BAY_EMPTY_S — but once a
  truck has been seen just outside the bay it isn't hidden, it has left, and it can't be counted until it
  is seen in the bay again (seen on demo video 14, a truck driving past: its one frame in the bay was an
  oversized box, so no movement, then it was beside the bay, then out of the picture).
- Left: the visit ends after only LEFT_S out of the bay once the truck has been seen driving off —
  after being counted it moved away from where it stopped, or a truck was visible just outside the bay
  with its wheels clearly away from its last spot in the bay (but within a truck's width of it). Once
  seen leaving, it stays "left" even if a truck shows up there again before LEFT_S is over. Dust hides
  a truck, or merges it with the dust cloud into one big box around the same spot; it doesn't move its
  wheels away.
- Reshaped boxes: while tipping, the detector often draws one box around truck and dust cloud (twice
  as wide), or only part of a half-hidden truck. Such a box (width off by more than RESHAPED) still
  means "the truck is there", but says nothing about whether it moved, so it doesn't restart the timer.
  Draw the bay generously around the tipping spot, down to the bottom of the picture if the apron
  continues there, so such a dust box still has its bottom-centre inside.

Limit: two trucks less than LEFT_S apart in the same bay (one leaving, the next already standing in
its place) are one visit — at a hopper the next truck has to manoeuvre in, which takes longer.

Drawn on the live view: only the truck standing in a bay, with its last normal-shaped box while the
detector draws truck + dust (a reshaped box). Trucks elsewhere aren't drawn: the detector sometimes
takes the empty hopper itself for a truck (seen on the Gemini demo video, after the truck has left).
Keep the hopper's own bottom edge out of the bay zone, or it would hold the bay "occupied".

Replayed on the Gemini demo video (cement demo 13, original and 12 fps copy) with the real detections:
every loop counted once at a steady 0.4 to 2.5 s per analysis, and 19-20 of 20 loops with random gaps
of 0.1-1.5 s; the hopper never drawn, a dust box drawn on under 1% of frames.
"""

from collections import Counter
from dataclasses import dataclass, field

from app.detection.types import Box
from app.detection.zones import ZoneShape, zones_at_feet

STILL_FRACTION = 0.25  # may move this much of its width and still be "the same stop"
RESHAPED = 0.4  # a box this much wider or narrower than the stopped truck is it merged with dust or half hidden, not moving
BAY_EMPTY_S = 15.0  # nothing in the bay this long ends the visit (covers dust hiding the truck)
LEFT_S = 2.0  # ...or this long, once the truck has been seen driving off
HOUR_S = 3600.0
# Truck types are only judged on a truck wholly in the picture: half a tanker or mixer entering the
# view looks like a tipper (demo videos: 97% right when whole, 76-94% when cut by the edge).
EDGE_MARGIN = 0.01  # of the picture width
KEEP_TYPE_S = 2.0  # a truck keeps the type it had when last seen whole for this long while it drives out of view


@dataclass
class Vehicle:
    label: str  # e.g. "truck"
    box: Box  # pixels
    score: float = 0.0
    kind: str | None = None  # its type (e.g. "tanker") when the truck_types rule is on and it is wholly in view
    kind_score: float = 0.0
    not_vehicle: bool = False  # the type check says it isn't a vehicle at all (e.g. a guard booth): not drawn


@dataclass
class _Bay:
    visit_start: float | None = None  # None = empty
    last_seen: float = 0.0
    still_since: float = 0.0
    ref: tuple[float, float] = (0.0, 0.0)  # where the truck stopped: bottom-centre, pixels
    ref_width: float = 1.0  # the truck's width there, pixels
    counted: bool = False
    drove_off: bool = False  # counted, then moved away from where it stopped
    seen_outside: bool = False  # since last seen in the bay, a truck was seen just outside it: not hidden by dust
    box: Box | None = None  # the truck, as last seen
    shown: Box | None = None  # ...as drawn: its last box of normal shape (not truck + dust)
    total: int = 0  # counted since detection started
    counted_at: list[float] = field(default_factory=list)  # times of counts in the last hour
    last_unload_s: float | None = None  # how long the last finished visit lasted
    kinds: Counter = field(default_factory=Counter)  # this visit's truck: each type's summed confidence over the frames


@dataclass
class BayCount:
    """One truck counted at a bay."""

    zone: ZoneShape
    box: Box | None
    waited_s: float  # stood still this long when counted
    kind: str | None = None  # the type most frames of the visit agreed on (None = not labelled)


def _foot(box: Box) -> tuple[float, float]:
    return ((box[0] + box[2]) / 2, float(box[3]))


def _dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def cut_by_edge(box, width: int) -> bool:
    return box[0] <= EDGE_MARGIN * width or box[2] >= (1 - EDGE_MARGIN) * width


def _width(box: Box) -> float:
    return max(box[2] - box[0], 1)


class TypeMemory:
    """Truck types are only judged on a truck wholly in the picture (half a tanker looks like a tipper). A
    truck driving out of the picture keeps the type it had when last seen whole, for KEEP_TYPE_S, if it is
    still near there (its centre within its own width). Not longer: the next truck may come in at the same
    spot, and a truck entering the picture shows plain "truck" until it is wholly in view. Only trucks cut by
    the edge take a remembered type: one wholly in view that the model is unsure of stays plain "truck" (at a
    gate, trucks queue one behind the other at the same left-right spot, so a nearby type isn't theirs)."""

    def __init__(self):
        self._seen: list[tuple[float, Vehicle]] = []  # (when, the truck as last seen whole and typed)

    def apply(self, now: float, vehicles: list[Vehicle], width: int) -> None:
        self._seen = [(t, v) for t, v in self._seen if now - t <= KEEP_TYPE_S]
        typed = [v for v in vehicles if v.kind]
        for v in vehicles:
            if v.kind or not self._seen or not cut_by_edge(v.box, width):
                continue
            cx = (v.box[0] + v.box[2]) / 2
            near = [(abs(cx - (w.box[0] + w.box[2]) / 2), w) for _, w in self._seen
                    if abs(cx - (w.box[0] + w.box[2]) / 2) <= max(_width(w.box), _width(v.box))]
            if near:
                w = min(near, key=lambda n: n[0])[1]
                v.kind, v.kind_score = w.kind, w.kind_score
        if typed:  # newest sightings replace older ones of the same truck (near the same place)
            kept = [(t, w) for t, w in self._seen
                    if not any(abs((w.box[0] + w.box[2]) / 2 - (v.box[0] + v.box[2]) / 2) <= _width(w.box) for v in typed)]
            self._seen = kept + [(now, Vehicle(v.label, v.box, v.score, v.kind, v.kind_score)) for v in typed]


class BayWatch:
    def __init__(self):
        self._bays: dict[int, _Bay] = {}
        self.view: list[dict] = []  # each bay's state after the last update, for the live view

    def update(self, now: float, trucks: list[Box], bays: list[ZoneShape], width: int, height: int, unload_min_s: float,
               kinds: list[tuple[str | None, float]] | None = None) -> list[BayCount]:
        """`kinds`: each truck's (type or None, confidence), when trucks are labelled by type. A visit's
        type is a vote weighted by confidence, so a few unsure frames (e.g. while the tipper body
        starts to rise) don't outvote the sure ones."""
        kind_of = dict(zip(trucks, kinds or []))
        counted: list[BayCount] = []
        view = []
        for zone in bays:
            b = self._bays.setdefault(zone.id, _Bay())
            inside = [t for t in trucks if zones_at_feet(t, width, height, [zone])]
            truck = max(inside, key=lambda t: (t[2] - t[0]) * (t[3] - t[1]), default=None)

            if truck is not None:
                foot = ((truck[0] + truck[2]) / 2, float(truck[3]))
                if b.visit_start is None:  # a truck arrives
                    b.visit_start, b.still_since, b.counted, b.drove_off = now, now, False, False
                    b.kinds = Counter()
                    b.ref, b.ref_width = foot, max(truck[2] - truck[0], 1)
                if not _reshaped(b, truck) and _moved(b, foot, truck[2] - truck[0]):
                    b.ref, b.ref_width = foot, max(truck[2] - truck[0], 1)
                    if b.counted:
                        b.drove_off = True
                    else:
                        b.still_since = now  # still manoeuvring: the timer starts again
                if b.shown is None or not _reshaped(b, truck):
                    b.shown = truck
                b.last_seen, b.box, b.seen_outside = now, truck, False
                kind, score = kind_of.get(truck, (None, 0.0))
                if kind:
                    b.kinds[kind] += score
            elif b.visit_start is not None:
                b.drove_off = b.drove_off or _driving_off(b, trucks)  # seen leaving: it doesn't come back
                b.seen_outside = b.seen_outside or _beside(b, trucks)
                if now - b.last_seen >= (LEFT_S if b.drove_off else BAY_EMPTY_S):
                    b.last_unload_s = round(b.last_seen - b.visit_start, 1)  # the visit is over
                    b.visit_start, b.box, b.shown, b.counted, b.drove_off, b.seen_outside = None, None, None, False, False, False

            # Out of sight counts as standing only while it really is out of sight (dust): once a truck was seen
            # just outside the bay, it has left it (e.g. driving past) until it is seen in the bay again.
            if b.visit_start is not None and not b.counted and not b.seen_outside and now - b.still_since >= unload_min_s - 1e-6:
                b.counted = True
                b.total += 1
                b.counted_at.append(now)
                counted.append(BayCount(zone, b.box, round(now - b.still_since, 1), _majority(b.kinds)))

            b.counted_at = [t for t in b.counted_at if now - t <= HOUR_S]
            xs, ys = [p[0] for p in zone.polygon], [p[1] for p in zone.polygon]
            in_bay = b.visit_start is not None
            view.append({
                "zone_id": zone.id, "name": zone.name,
                "state": "counted" if in_bay and b.counted else "truck" if in_bay else "empty",
                "seen": truck is not None,  # False while the truck is hidden (e.g. by dust)
                "seconds": round(now - b.visit_start, 1) if in_bay else 0.0,  # in the bay this long
                "still_s": round(now - b.still_since, 1) if in_bay and not b.counted else 0.0,
                "unload_min_s": unload_min_s,
                "total": b.total, "last_hour": len(b.counted_at), "last_unload_s": b.last_unload_s,
                "box": list(b.shown) if in_bay and b.shown else None,  # the truck to draw
                "kind": _majority(b.kinds) if in_bay else None,  # its type so far
                "anchor": [round(sum(xs) / len(xs), 4), round(min(ys), 4)],  # top-centre of the zone, 0..1
            })
        self._bays = {k: v for k, v in self._bays.items() if any(z.id == k for z in bays)}  # forget removed zones
        self.view = view
        return counted


def _majority(kinds: Counter) -> str | None:
    return kinds.most_common(1)[0][0] if kinds else None


def _moved(b: _Bay, foot: tuple[float, float], width: float) -> bool:
    """The wheels are further than STILL_FRACTION of the truck's width from where it stopped."""
    return ((foot[0] - b.ref[0]) ** 2 + (foot[1] - b.ref[1]) ** 2) ** 0.5 > STILL_FRACTION * max(width, b.ref_width, 1)


def _reshaped(b: _Bay, truck: Box) -> bool:
    return abs((truck[2] - truck[0]) - b.ref_width) > RESHAPED * b.ref_width


def _beside(b: _Bay, trucks: list[Box]) -> bool:
    """A truck in view near where the bay's truck was last seen (within a truck's width or so)."""
    if b.box is None:
        return False
    last, last_w = _foot(b.box), _width(b.box)
    return any(abs(_foot(t)[0] - last[0]) <= 1.5 * max(last_w, b.ref_width) for t in trucks)


def _driving_off(b: _Bay, trucks: list[Box]) -> bool:
    """A truck outside the bay, near where the bay's truck was last seen in it but with its wheels away
    from there: that truck leaving. (Measured from its last position, not from where it stopped: a truck
    that crept forward while tipping may still be close to that spot as it pulls away.) Trucks further
    than a truck's width away (e.g. at another bay) don't count."""
    if b.box is None:
        return False
    last, last_w = _foot(b.box), _width(b.box)
    for t in trucks:
        foot = _foot(t)
        if abs(foot[0] - last[0]) <= 1.5 * max(last_w, b.ref_width) and _dist(foot, last) > STILL_FRACTION * max(_width(t), last_w):
            return True
    return False
