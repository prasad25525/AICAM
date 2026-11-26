"""Counting passengers through a bus door (bus fleet, K401 boarding / K402 getting off). Pure logic, fed
once per analysed frame with the people the pose model found.

Runs on its own thread, on the newest frame each time (DetectionService._doors_loop): as many frames a
second as the GPU allows, which must be about 5 or more — people cross a door in 1-2 seconds.

The counting line runs across the middle of the doorway zone. Each person is followed from analysis to
analysis by the centre of their box (nearest, within MATCH of the picture height); crossing the line
downwards is boarding, upwards is getting off. That suits a camera inside the bus by the door, looking out
through it: people boarding come towards the camera (down the picture), people leaving walk away from it
(up). The centre of the box is used, not the feet: people boarding walk out of the bottom of the picture
and, seen from above, the pavement outside is low in the picture too.

- Hysteresis: a person is "above" or "below" only when their centre is more than BAND past the line, so
  someone standing on it isn't counted again and again.
- Every crossing counts: if the follower mixes up two people at the same spot (one leaving, the next
  coming in, as in demo video 01), each one's crossing is still counted, in its own direction.
- People outside the zone's width (e.g. walking along the pavement, seen through the door) never count.

Limit: people walking through the door side by side, overlapping in the picture, may be seen as one.
"""

from dataclasses import dataclass, field

from app.detection.types import Box
from app.detection.zones import ZoneShape

LINE_AT = 0.5  # the line's height within the zone (0 = top, 1 = bottom)
BAND = 0.04  # of the picture height, either side of the line
MATCH = 0.3  # of the picture height: how far a person's centre may move between two analyses
FORGET_S = 2.5  # a person not seen this long is forgotten


@dataclass
class _Walker:
    x: float  # box centre, fractions of the picture
    y: float
    side: int  # -1 above the line, +1 below, 0 not yet known (started on it)
    last_seen: float


@dataclass
class DoorCounter:
    zone: ZoneShape
    boarded: int = 0  # since detection started
    alighted: int = 0
    unsaved_in: int = 0  # counted but not yet written to the database
    unsaved_out: int = 0
    _walkers: list[_Walker] = field(default_factory=list)
    _frames: list[float] = field(default_factory=list)  # times of recent updates, for the frame rate

    @property
    def line(self) -> tuple[float, float, float]:
        """(y, x0, x1) of the counting line, fractions of the picture."""
        xs, ys = [p[0] for p in self.zone.polygon], [p[1] for p in self.zone.polygon]
        return min(ys) + LINE_AT * (max(ys) - min(ys)), min(xs), max(xs)

    def update(self, now: float, people: list[Box], width: int, height: int) -> tuple[int, int]:
        """New (boarded, alighted) counts from this frame's people."""
        self._frames = [t for t in self._frames if now - t <= 5.0] + [now]
        y_line, x0, x1 = self.line
        points = [((b[0] + b[2]) / 2 / width, (b[1] + b[3]) / 2 / height) for b in people]
        points = [p for p in points if x0 <= p[0] <= x1]

        # Nearest pairs first, one to one.
        pairs = sorted(
            (((p[0] - w.x) ** 2 + (p[1] - w.y) ** 2) ** 0.5, wi, pi)
            for wi, w in enumerate(self._walkers) for pi, p in enumerate(points)
        )
        used_w, used_p = set(), set()
        boarded = alighted = 0
        for dist, wi, pi in pairs:
            if dist > MATCH or wi in used_w or pi in used_p:
                continue
            used_w.add(wi)
            used_p.add(pi)
            w = self._walkers[wi]
            w.x, w.y, w.last_seen = points[pi][0], points[pi][1], now
            side = _side(w.y, y_line, w.side)
            if w.side == -1 and side == 1:
                boarded += 1
            elif w.side == 1 and side == -1:
                alighted += 1
            w.side = side
        for pi, p in enumerate(points):
            if pi not in used_p:
                self._walkers.append(_Walker(p[0], p[1], _side(p[1], y_line, 0), now))
        self._walkers = [w for w in self._walkers if now - w.last_seen <= FORGET_S]

        self.boarded += boarded
        self.alighted += alighted
        self.unsaved_in += boarded
        self.unsaved_out += alighted
        return boarded, alighted

    def take_unsaved(self) -> tuple[int, int]:
        n = (self.unsaved_in, self.unsaved_out)
        self.unsaved_in = self.unsaved_out = 0
        return n

    def view(self) -> dict:
        y, x0, x1 = self.line
        return {"zone_id": self.zone.id, "name": self.zone.name, "line": [round(x0, 4), round(y, 4), round(x1, 4)],
                "boarded": self.boarded, "alighted": self.alighted,
                "fps": round(len(self._frames) / 5.0, 1)}  # frames counted a second (needs about 5)


def _side(y: float, y_line: float, current: int) -> int:
    if y > y_line + BAND:
        return 1
    if y < y_line - BAND:
        return -1
    return current
