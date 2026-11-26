"""Bus fleet: driver drowsiness candidate events (K602) — eyes closed, yawning, nodding."""

from app.config import settings
from app.detection.drowsiness import EYES_CLOSED_S, NOD_DEG, DrowsinessMonitor, FaceSignals
from tests.test_detection_api import isolate_detection, wait_for  # noqa: F401 (isolate_detection is an autouse fixture)
from tests.test_industries import login

AWAKE = FaceSignals(eyes_closed=0.15, jaw_open=0.02, pitch=-5.0)
CLOSED = FaceSignals(eyes_closed=0.72, jaw_open=0.02, pitch=-5.0)
YAWN = FaceSignals(eyes_closed=0.7, jaw_open=0.65, pitch=-5.0)  # eyes squeeze shut while yawning


def feed(m: DrowsinessMonitor, start: float, seconds: float, face, step: float = 1.0, phone: bool = False):
    events, t = [], start
    while t < start + seconds:
        events += [(t, e.kind) for e in m.update(t, face, phone)]
        t += step
    return events, t


def test_eyes_closed_for_two_seconds_is_one_event_per_closure():
    m = DrowsinessMonitor()
    ev, t = feed(m, 0, 5, AWAKE)
    ev, t = feed(m, t, 1, CLOSED)  # a blink or a short look down: not yet
    assert ev == [] and m.view["state"] == "eyes_closed"
    ev, t = feed(m, t, 6, CLOSED)  # still closed: one event, not one per frame
    assert [k for _, k in ev] == ["eyes_closed"]
    ev, t = feed(m, t, 2, AWAKE)
    ev, t = feed(m, t, EYES_CLOSED_S + 1, CLOSED)  # a new closure: a new event
    assert [k for _, k in ev] == ["eyes_closed"]


def test_looking_down_at_a_phone_is_not_drowsiness():
    """From above, eyes looking down at a phone look closed; that is the phone alert's business."""
    m = DrowsinessMonitor()
    feed(m, 0, 5, AWAKE)
    ev, _ = feed(m, 5, 10, CLOSED, phone=True)
    assert ev == []


def test_yawning():
    m = DrowsinessMonitor()
    feed(m, 0, 5, AWAKE)
    ev, _ = feed(m, 5, 2, YAWN)
    assert "yawning" in [k for _, k in ev]
    talking = DrowsinessMonitor()
    ev, _ = feed(talking, 0, 20, FaceSignals(0.15, 0.3, -5.0))  # mouth a little open, as when talking
    assert ev == []


def test_head_nodding_against_the_drivers_own_usual_angle():
    """The camera may look down on the driver (usual pitch +10) or up at them (-5): a nod is a drop from his own usual."""
    for usual in (-5.0, 10.0):
        m = DrowsinessMonitor()
        down = FaceSignals(0.3, 0.02, usual + NOD_DEG + 3)
        ev, t = feed(m, 0, 10, FaceSignals(0.15, 0.02, usual))
        ev, t = feed(m, t, 1, down)  # first nod
        ev2, t = feed(m, t, 3, FaceSignals(0.15, 0.02, usual))
        ev3, t = feed(m, t, 1, down)  # second nod within the minute
        assert [k for _, k in ev + ev2 + ev3] == ["nodding"], usual
    steady = DrowsinessMonitor()  # sitting with the head down all along is his usual, not nodding
    ev, _ = feed(steady, 0, 30, FaceSignals(0.15, 0.02, 25.0))
    assert ev == []


def test_no_face_is_unobservable_and_breaks_a_closure():
    m = DrowsinessMonitor()
    feed(m, 0, 5, AWAKE)
    ev, t = feed(m, 5, 1.5, CLOSED)
    ev2, t = feed(m, t, 1, None)
    assert m.view["state"] == "unobservable"
    ev3, t = feed(m, t, 1.5, CLOSED)
    assert ev + ev2 + ev3 == []


def test_drowsiness_alert_end_to_end(client, test_video, monkeypatch):
    auth = login(client, "bus")
    try:
        cam = client.post("/api/cameras", headers=auth, json={"name": "Driver cam", "source_url": test_video}).json()
        assert "drowsiness" in client.get(f"/api/detection/cameras/{cam['id']}/config", headers=auth).json()["checks"]
        monkeypatch.setattr(settings, "fake_face", {"eyes_closed": 0.1, "jaw_open": 0.0, "pitch": 0.0})
        r = client.put(f"/api/detection/cameras/{cam['id']}/config", headers=auth,
                       json={"enabled": True, "checks": ["drowsiness"], "interval_s": 0.2})
        assert r.status_code == 200, r.text
        latest = lambda: client.get(f"/api/detection/cameras/{cam['id']}/latest", headers=auth)  # noqa: E731
        assert wait_for(lambda: latest().status_code == 200 and (latest().json()["driver"] or {}).get("state") == "awake", timeout=20)

        monkeypatch.setattr(settings, "fake_face", {"eyes_closed": 0.9, "jaw_open": 0.0, "pitch": 0.0})  # he falls asleep
        assert wait_for(lambda: client.get("/api/events", headers=auth).json()["total"] == 1, timeout=20)
        e = client.get("/api/events", headers=auth).json()["items"][0]
        assert e["event_type"] == "drowsiness" and e["severity"] == "critical"
        assert e["message"].startswith("Driver's eyes closed for") and e["message"].endswith("(K602)")
        d = latest().json()["driver"]
        assert d["state"] == "eyes_closed" and d["seconds"] >= 2 and d["box"]

        monkeypatch.setattr(settings, "fake_face", None)  # turned away: unobservable, no more events
        assert wait_for(lambda: latest().json()["driver"]["state"] == "unobservable", timeout=10)
        assert client.get("/api/events", headers=auth).json()["total"] == 1
    finally:
        login(client, "restaurant")
