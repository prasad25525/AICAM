"""Driver drowsiness (bus fleet, K602): candidate events from the driver's face. Pure logic, fed once per
analysed frame with the face signals (MediaPipe face landmarks, see PPEEngine.face_signals).

- Eyes closed: both eyes closed (eyeBlink >= EYES_CLOSED) on every analysed frame for EYES_CLOSED_S.
- Yawning: mouth wide open (jawOpen >= YAWN) for YAWN_S; talking opens it far less (demo video 03: 0.04).
- Head nodding: the head drops NOD_DEG below the driver's own usual position (the median of recent frames
  with eyes open), NODS times within NOD_WINDOW_S.
- No face found (turned away, covered, dark): "unobservable", never an event; a run is broken by it.

Limit, and why these are *candidate* events: from a camera above the driver, eyes looking down (at a phone,
a ticket machine) look closed — on the demo videos the eyelid gap was 0.04-0.07 looking at a phone vs
0.01-0.08 asleep. So eyes closed isn't counted while the phone check sees a phone in use (that is its own
alert), and every event should be reviewed. Head angle depends on where the camera is, hence the driver's
own baseline rather than a fixed angle.
"""

from collections import deque
from dataclasses import dataclass
from statistics import median

EYES_CLOSED = 0.6  # eyeBlink score (0 open .. 1 closed); demo: awake <= 0.48, asleep 0.65-0.78
EYES_CLOSED_S = 2.0
YAWN = 0.5  # jawOpen score; demo: yawning 0.6-0.7, talking on the phone <= 0.04
YAWN_S = 1.0  # a yawn lasts 2-3 s; at one analysis a second it is then seen on 2-3 frames
NOD_DEG = 12.0  # head this far below its usual angle = a nod; demo: asleep +15-24 deg
NOD_WINDOW_S = 60.0
NODS = 2
BASELINE_S = 60.0  # the driver's usual head angle: median over this long (eyes open, not yawning)
BASELINE_MIN = 3  # frames needed before nods are judged


@dataclass
class FaceSignals:
    eyes_closed: float  # 0..1, both eyes averaged
    jaw_open: float  # 0..1
    pitch: float  # degrees, larger = head tipped further down


@dataclass
class DrowsyEvent:
    kind: str  # "eyes_closed" | "yawning" | "nodding"
    message: str
    seconds: float  # how long it lasted (nodding: over how long the nods came)

    @property
    def label(self) -> str:
        """Short, for the snapshot, e.g. "EYES CLOSED 2.4s"."""
        return {"eyes_closed": f"EYES CLOSED {self.seconds:g}s", "yawning": f"YAWNING {self.seconds:g}s"}.get(self.kind, "HEAD NODDING")


class DrowsinessMonitor:
    def __init__(self):
        self._closed_since: float | None = None
        self._closed_fired = False
        self._yawn_since: float | None = None
        self._yawn_fired = False
        self._head_down = False
        self._nods: deque[float] = deque()
        self._pitches: deque[tuple[float, float]] = deque()
        self.view: dict = {"state": "unobservable", "seconds": 0.0}  # for the live view

    def update(self, now: float, face: FaceSignals | None, phone_in_use: bool = False) -> list[DrowsyEvent]:
        events: list[DrowsyEvent] = []
        if face is None:
            self._closed_since = self._yawn_since = None
            self._closed_fired = self._yawn_fired = self._head_down = False
            self.view = {"state": "unobservable", "seconds": 0.0}
            return events

        # The driver's usual head angle, from frames that look normal.
        baseline = median(p for _, p in self._pitches) if len(self._pitches) >= BASELINE_MIN else None
        if face.eyes_closed < EYES_CLOSED and face.jaw_open < YAWN:
            self._pitches.append((now, face.pitch))
        while self._pitches and now - self._pitches[0][0] > BASELINE_S:
            self._pitches.popleft()

        closed = face.eyes_closed >= EYES_CLOSED and not phone_in_use
        if closed:
            self._closed_since = self._closed_since if self._closed_since is not None else now
            if not self._closed_fired and now - self._closed_since >= EYES_CLOSED_S:
                self._closed_fired = True
                s = round(now - self._closed_since, 1)
                events.append(DrowsyEvent("eyes_closed", f"Driver's eyes closed for {s:g}s (K602)", s))
        else:
            self._closed_since, self._closed_fired = None, False

        yawning = face.jaw_open >= YAWN
        if yawning:
            self._yawn_since = self._yawn_since if self._yawn_since is not None else now
            if not self._yawn_fired and now - self._yawn_since >= YAWN_S:
                self._yawn_fired = True
                s = round(now - self._yawn_since, 1)
                events.append(DrowsyEvent("yawning", f"Driver yawning for {s:g}s (K602)", s))
        else:
            self._yawn_since, self._yawn_fired = None, False

        head_down = baseline is not None and face.pitch - baseline >= NOD_DEG
        if head_down and not self._head_down:  # the head just dropped: one nod
            self._nods.append(now)
        self._head_down = head_down
        while self._nods and now - self._nods[0] > NOD_WINDOW_S:
            self._nods.popleft()
        if len(self._nods) >= NODS:
            s = round(now - self._nods[0], 1)
            events.append(DrowsyEvent("nodding", f"Driver's head nodding: {len(self._nods)} nods in {s:g}s (K602)", s))
            self._nods.clear()

        if closed:
            self.view = {"state": "eyes_closed", "seconds": round(now - self._closed_since, 1)}
        elif yawning:
            self.view = {"state": "yawning", "seconds": round(now - self._yawn_since, 1)}
        elif head_down:
            self.view = {"state": "head_down", "seconds": 0.0}
        else:
            self.view = {"state": "awake", "seconds": 0.0}
        return events
