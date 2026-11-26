"""Bus fleet: passengers boarding (K401) and getting off (K402), counted through a doorway zone."""

from app.config import settings
from app.detection.doors import DoorCounter
from app.detection.zones import ZoneShape
from tests.test_detection_api import isolate_detection, wait_for  # noqa: F401 (isolate_detection is an autouse fixture)
from tests.test_industries import login

W, H = 1000, 1000
DOOR = ZoneShape(7, "Front door", ((0.2, 0.4), (0.8, 0.4), (0.8, 1.0), (0.2, 1.0)), "doorway")  # line at y = 0.7


def person(cx: float, cy: float, w: float = 0.15, h: float = 0.4):
    """A person whose box centre is at (cx, cy), fractions of the picture."""
    return (int((cx - w / 2) * W), int((cy - h / 2) * H), int((cx + w / 2) * W), int((cy + h / 2) * H))


def walk(c: DoorCounter, path, t0: float = 0.0, step: float = 1 / 12, others=lambda i: []):
    """One person along `path` (list of centres), one video frame each."""
    for i, (x, y) in enumerate(path):
        c.update(t0 + i * step, [person(x, y)] + others(i), W, H)
    return t0 + len(path) * step


def line(y0: float, y1: float, x: float = 0.5, n: int = 12):
    return [(x, y0 + (y1 - y0) * i / (n - 1)) for i in range(n)]


def test_down_across_the_line_is_boarding_up_is_getting_off():
    c = DoorCounter(DOOR)
    assert c.line == (0.7, 0.2, 0.8)
    t = walk(c, line(0.55, 0.9))  # from outside, up the steps, into the bus
    assert (c.boarded, c.alighted) == (1, 0)
    walk(c, line(0.9, 0.45), t0=t + 5)  # someone else gets off
    assert (c.boarded, c.alighted) == (1, 1) and c.take_unsaved() == (1, 1) and c.take_unsaved() == (0, 0)


def test_standing_on_the_line_is_not_counted_again_and_again():
    c = DoorCounter(DOOR)
    t = walk(c, line(0.55, 0.72))
    walk(c, [(0.5, 0.7 + (0.02 if i % 2 else -0.02)) for i in range(60)], t0=t)  # waits on the step, swaying
    assert (c.boarded, c.alighted) == (0, 0)


def test_people_outside_the_doorway_do_not_count():
    c = DoorCounter(DOOR)
    walk(c, line(0.5, 0.9, x=0.95))  # beside the door (e.g. walking along, seen through a window)
    assert (c.boarded, c.alighted) == (0, 0)


def test_one_in_and_one_out_at_the_same_time():
    """Demo video 01: one passenger leaves while another comes in, passing each other in the doorway."""
    c = DoorCounter(DOOR)
    out = line(0.9, 0.5, x=0.35)
    walk(c, line(0.5, 0.9, x=0.6), others=lambda i: [person(*out[i])])
    assert (c.boarded, c.alighted) == (1, 1)


def test_a_slow_analysis_rate_still_sees_one_crossing():
    c = DoorCounter(DOOR)
    walk(c, [(0.5, 0.55), (0.5, 0.75), (0.5, 0.95)], step=0.5)  # 2 frames a second
    assert (c.boarded, c.alighted) == (1, 0)


def test_passenger_counts_end_to_end(client, test_video, monkeypatch):
    auth = login(client, "bus")
    try:
        p = client.get("/api/industry", headers=auth).json()
        assert [(r["key"], r["counts"]) for r in p["zone_rules"] if r["counts"]] == [("passengers_in", "boarded"), ("passengers_out", "alighted")]
        cam = client.post("/api/cameras", headers=auth, json={"name": "Front door", "source_url": test_video, "area": "doors"}).json()
        zone = {"name": "Front door", "zone_type": "doorway", "polygon": [[0.2, 0.4], [0.8, 0.4], [0.8, 1.0], [0.2, 1.0]]}
        assert client.post(f"/api/cameras/{cam['id']}/zones", headers=auth, json=zone).status_code == 201
        r = client.put(f"/api/detection/cameras/{cam['id']}/config", headers=auth,
                       json={"enabled": True, "checks": ["passengers_in", "passengers_out"], "interval_s": 0.5})
        assert r.status_code == 200, r.text
        latest = lambda: client.get(f"/api/detection/cameras/{cam['id']}/latest", headers=auth)  # noqa: E731
        today = lambda k: client.get("/api/counts/today", headers=auth, params={"kind": k, "tz_offset": 0}).json()["today"]  # noqa: E731
        assert wait_for(lambda: latest().status_code == 200 and latest().json()["doors"], timeout=20)
        (door,) = latest().json()["doors"]
        assert door["line"] == [0.2, 0.7, 0.8] and door["counts_in"] and door["counts_out"]

        # Someone steps in: outside the door (centre 0.55), then on board (0.9). The fake engine is read per frame.
        monkeypatch.setattr(settings, "fake_people", [[0.42, 0.35, 0.58, 0.75]])
        wait_for(lambda: False, timeout=1)
        monkeypatch.setattr(settings, "fake_people", [[0.42, 0.7, 0.58, 1.0]])
        assert wait_for(lambda: today("boarded") == 1, timeout=20)
        # ...and gets off again.
        monkeypatch.setattr(settings, "fake_people", [[0.42, 0.4, 0.58, 0.8]])  # centre 0.85 -> 0.6: a step, not a jump
        assert wait_for(lambda: today("alighted") == 1, timeout=20)
        d = latest().json()["doors"][0]
        assert (d["boarded"], d["alighted"]) == (1, 1) and today("boarded") == 1
        assert client.get("/api/events", headers=auth).json()["total"] == 0  # counting never raises alerts
    finally:
        login(client, "restaurant")
