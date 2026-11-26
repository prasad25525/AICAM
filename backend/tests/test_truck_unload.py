"""Cement plant: counting trucks that unload at the crusher hopper."""

import pytest

from app.config import settings
from app.db import SessionLocal
from app.detection import vehicles
from app.detection.vehicles import BAY_EMPTY_S, LEFT_S, BayWatch
from app.detection.zones import ZoneShape
from app.services.app_settings import get_settings
from tests.test_detection_api import isolate_detection, wait_for  # noqa: F401 (isolate_detection is an autouse fixture)

W, H = 1000, 1000
# The tipping position in front of the hopper: the truck's wheels stand in here.
BAY = ZoneShape(3, "Hopper 1", ((0.4, 0.6), (0.8, 0.6), (0.8, 0.9), (0.4, 0.9)), "hopper_bay")
BAY2 = ZoneShape(4, "Hopper 2", ((0.0, 0.6), (0.3, 0.6), (0.3, 0.9), (0.0, 0.9)), "hopper_bay")
MIN = 30.0


def truck(x: float, top: float = 400, width: float = 300, bottom: float = 800):
    """A truck whose box starts at x (pixels); its wheels touch the ground at `bottom`."""
    return (int(x), int(top), int(x + width), int(bottom))


class Clock:
    """Feeds a BayWatch one analysed frame per second."""

    def __init__(self, bays=(BAY,), unload_min_s=MIN):
        self.w, self.t, self.counts, self.bays, self.min = BayWatch(), 0.0, [], list(bays), unload_min_s

    def run(self, seconds: float, trucks_at=lambda t: []):
        end = self.t + seconds
        while self.t < end:
            self.counts += self.w.update(self.t, trucks_at(self.t), self.bays, W, H, self.min)
            self.t += 1.0
        return self

    @property
    def view(self):
        return self.w.view[0]


def test_a_truck_that_stops_to_unload_counts_once():
    c = Clock()
    c.run(10, lambda t: [truck(t * 40)])  # drives in from the left: wheels reach the bay at x = 250+
    assert c.counts == [] and c.view["state"] == "truck"
    c.run(MIN + 1, lambda t: [truck(450)])  # stops at the hopper
    assert len(c.counts) == 1 and c.counts[0].zone == BAY and c.view["state"] == "counted" and c.view["total"] == 1
    c.run(120, lambda t: [truck(450)])  # a long unload is still one truck
    assert len(c.counts) == 1
    start = c.t
    c.run(10, lambda t: [truck(450 + (t - start) * 60)])  # drives off to the right
    c.run(LEFT_S + 1)
    assert c.view["state"] == "empty" and c.view["last_unload_s"] > MIN + 120
    c.run(MIN + 2, lambda t: [truck(460)])  # the next truck
    assert len(c.counts) == 2 and c.view["total"] == 2 and c.view["last_hour"] == 2


def test_a_truck_driving_slowly_through_the_bay_is_not_counted():
    c = Clock()
    c.run(200, lambda t: [truck(t * 5)])  # 5 px a second, but it never stops
    assert c.counts == []


def test_the_timer_restarts_while_the_truck_is_still_manoeuvring():
    c = Clock()
    c.run(MIN - 5, lambda t: [truck(450)])  # stopped...
    c.run(1, lambda t: [truck(560)])  # ...then reversed into position
    c.run(MIN - 5, lambda t: [truck(560)])
    assert c.counts == []  # 25 s still since the last move: not yet
    c.run(6, lambda t: [truck(560)])
    assert len(c.counts) == 1


def test_dust_hiding_the_truck_does_not_count_it_twice():
    c = Clock()
    c.run(10, lambda t: [truck(450)])
    c.run(BAY_EMPTY_S - 3)  # tipping: dust hides the truck; the timer keeps running
    assert c.view["state"] == "truck" and not c.view["seen"]
    c.run(MIN, lambda t: [truck(455)])
    assert len(c.counts) == 1
    c.run(BAY_EMPTY_S - 3)  # hidden again, after being counted
    c.run(30, lambda t: [truck(450)])
    assert len(c.counts) == 1


def test_dust_merged_with_the_truck_into_one_big_box_is_not_movement():
    """While tipping, the detector may draw one box around truck and dust cloud: twice as wide, its
    bottom-centre far from the wheels. Still the same truck standing there (seen on the Gemini demo video)."""
    c = Clock()
    c.run(10, lambda t: [truck(450)])
    c.run(5, lambda t: [truck(60, top=50, width=900, bottom=980)])  # foot (510, 980): 190 px from the wheels
    assert c.view["state"] == "truck" and c.view["still_s"] == 14
    c.run(MIN - 14, lambda t: [truck(450)])
    assert len(c.counts) == 1


def test_seen_driving_off_beside_the_bay_ends_the_visit_quickly():
    c = Clock()
    c.run(MIN + 1, lambda t: [truck(450)])
    c.run(2, lambda t: [truck(560)])  # pulls forward a little (still in the bay)...
    c.run(LEFT_S + 1, lambda t: [truck(700)])  # ...and its wheels are past the bay's edge
    assert c.view["state"] == "empty"
    c.run(MIN + 1, lambda t: [truck(450)])  # the next truck, soon after
    assert len(c.counts) == 2


def test_driving_off_is_measured_from_where_it_was_last_in_the_bay():
    """It stopped near the bay's edge, crept back a little while tipping (less than STILL_FRACTION), then
    pulled out: just outside the bay it is still close to where it first stopped, but clearly away from
    where it last stood (seen on the Gemini demo video)."""
    c = Clock()
    c.run(5, lambda t: [truck(610)])  # stops: wheels at x = 760, the bay ends at 800
    c.run(MIN + 1, lambda t: [truck(550)])  # crept back 60 px (a truck is 300 wide: not a move)
    assert len(c.counts) == 1
    c.run(LEFT_S + 1, lambda t: [truck(670)])  # wheels at 820: just outside, 120 px from its last spot
    assert c.view["state"] == "empty"


def test_a_truck_at_another_bay_does_not_end_a_visit_hidden_by_dust():
    c = Clock(bays=(BAY, BAY2))
    c.run(10, lambda t: [truck(450)])
    c.run(BAY_EMPTY_S - 3, lambda t: [truck(0, width=250)])  # Hopper 1's truck in dust; a truck stands at Hopper 2
    assert c.w.view[0]["state"] == "truck"
    c.run(MIN, lambda t: [truck(450), truck(0, width=250)])
    assert [x.zone.name for x in c.counts].count("Hopper 1") == 1


def test_a_truck_seen_just_outside_the_bay_is_not_hidden():
    """Demo video 14 (driving past), analysed every 2.5 s: its only frame in the bay is an oversized box (no
    movement), and the next one shows it beside the bay without clearly driving off. It hasn't stood there."""
    c = Clock(unload_min_s=4)
    c.run(1, lambda t: [truck(450, width=300), truck(30, width=900)])  # in the bay: the big box is the one watched
    c.run(1, lambda t: [truck(150, width=300)])  # beside the bay (wheels at 300), 210 px from the big box's foot
    c.run(10)  # ...then out of the picture: it left, it isn't hidden by dust
    assert c.counts == []


def test_counted_while_hidden_once_it_has_stood_long_enough():
    c = Clock()
    c.run(MIN - 5, lambda t: [truck(450)])
    c.run(10)  # dust: not seen, but it hasn't left
    assert len(c.counts) == 1


def test_a_raised_tipper_body_is_not_movement():
    c = Clock()
    c.run(10, lambda t: [truck(450)])
    c.run(MIN, lambda t: [truck(450, top=100)])  # the body rises: the top of the box moves, the wheels don't
    assert len(c.counts) == 1


def test_a_truck_beside_the_bay_is_not_counted():
    c = Clock()
    c.run(100, lambda t: [truck(450, top=100, bottom=500)])  # its box overlaps the bay, but its wheels are behind it
    c.run(100, lambda t: [truck(50)])  # waiting in the queue, to the left of the bay
    assert c.counts == [] and c.view["state"] == "empty"


def test_two_bays_count_their_own_trucks_and_a_removed_bay_is_forgotten():
    c = Clock(bays=(BAY, BAY2))
    c.run(MIN + 1, lambda t: [truck(450), truck(0, width=250)])
    assert sorted(x.zone.name for x in c.counts) == ["Hopper 1", "Hopper 2"]
    c.bays = [BAY]
    c.run(1, lambda t: [truck(450)])
    assert [v["name"] for v in c.w.view] == ["Hopper 1"]


def test_view_for_the_live_view():
    c = Clock()
    c.run(12, lambda t: [truck(450)])
    v = c.view
    assert v["zone_id"] == 3 and v["name"] == "Hopper 1" and v["state"] == "truck" and v["seen"]
    assert v["seconds"] == 11 and v["still_s"] == 11 and v["unload_min_s"] == MIN and v["box"] == [450, 400, 750, 800]
    assert v["anchor"] == [0.6, 0.6] and v["total"] == 0 and v["last_unload_s"] is None


def test_while_dust_swallows_the_truck_it_is_drawn_with_its_own_box():
    c = Clock()
    c.run(5, lambda t: [truck(450)])
    c.run(3, lambda t: [truck(60, top=50, width=900, bottom=890)])  # truck + dust cloud, bottom-centre still in the bay
    assert c.view["seen"] and c.view["box"] == list(truck(450))
    c.run(1, lambda t: [truck(455)])
    assert c.view["box"] == list(truck(455))


# --- end to end: fake engine, API, saved counts -------------------------------------------


@pytest.fixture
def hopper_camera(client, auth, test_video, monkeypatch):
    monkeypatch.setattr(vehicles, "BAY_EMPTY_S", 1.0)  # so the test doesn't wait 15 s for a truck to leave
    client.put("/api/industry", headers=auth, json={"industry": "cement"})
    cam = client.post("/api/cameras", headers=auth, json={"name": "Crusher hopper", "source_url": test_video, "area": "yard"}).json()
    zone = {"name": "Hopper 1", "zone_type": "hopper_bay", "polygon": [[0.3, 0.5], [0.9, 0.5], [0.9, 1], [0.3, 1]]}
    assert client.post(f"/api/cameras/{cam['id']}/zones", headers=auth, json=zone).status_code == 201
    yield cam
    with SessionLocal() as db:
        get_settings(db).active_industry = "restaurant"
        db.commit()


def test_truck_unloading_end_to_end(client, auth, hopper_camera, monkeypatch):
    cid = hopper_camera["id"]
    r = client.put(f"/api/detection/cameras/{cid}/config", headers=auth,
                   json={"enabled": True, "checks": ["truck_unload"], "interval_s": 0.2, "unload_min_s": 2})
    assert r.status_code == 200 and r.json()["unload_min_s"] == 2, r.text
    latest = lambda: client.get(f"/api/detection/cameras/{cid}/latest", headers=auth)  # noqa: E731
    today = lambda: client.get("/api/counts/today", headers=auth, params={"kind": "trucks", "tz_offset": 0}).json()  # noqa: E731

    # An empty bay: watched, nothing counted.
    assert wait_for(lambda: latest().status_code == 200 and latest().json()["bays"], timeout=20)
    (bay,) = latest().json()["bays"]
    assert bay["name"] == "Hopper 1" and bay["state"] == "empty" and latest().json()["vehicles"] == []

    # A truck stops in the bay: counted once, however long it stays.
    monkeypatch.setattr(settings, "fake_vehicles", [[0.4, 0.3, 0.8, 0.9]])
    assert wait_for(lambda: today()["today"] == 1, timeout=20)
    wait_for(lambda: False, timeout=1.5)
    assert today()["today"] == 1
    out = latest().json()
    assert out["bays"][0]["state"] == "counted" and out["bays"][0]["total"] == 1
    assert out["vehicles"][0]["label"] == "truck"

    # It leaves. Something truck-like outside the bay (e.g. the hopper itself) isn't drawn.
    monkeypatch.setattr(settings, "fake_vehicles", [[0.0, 0.1, 0.25, 0.4]])
    assert wait_for(lambda: latest().json()["bays"][0]["state"] == "empty", timeout=10)
    assert latest().json()["vehicles"] == []
    monkeypatch.setattr(settings, "fake_vehicles", [[0.45, 0.3, 0.85, 0.9]])
    assert wait_for(lambda: today()["today"] == 2, timeout=20)
    t = today()
    assert t["kind"] == "trucks" and [c["camera_name"] for c in t["by_camera"]] == ["Crusher hopper"] and sum(t["by_hour"]) == 2
    assert client.get("/api/events", headers=auth).json()["total"] == 0  # counting never raises alerts
    assert client.get("/api/counts/today", headers=auth, params={"kind": "bags"}).json()["today"] == 0


def test_focus_on_another_camera_does_not_pause_truck_counting(client, auth, hopper_camera, test_video):
    cid = hopper_camera["id"]
    other = client.post("/api/cameras", headers=auth, json={"name": "Gate", "source_url": test_video}).json()
    for c, checks in ((cid, ["truck_unload"]), (other["id"], ["no_helmet"])):
        client.put(f"/api/detection/cameras/{c}/config", headers=auth, json={"enabled": True, "checks": checks, "interval_s": 0.2})
    assert wait_for(lambda: len(client.get("/api/detection/status", headers=auth).json()["cameras"]) == 2, timeout=20)
    # Both cameras analysed at least once (opening the video takes a moment under load).
    assert wait_for(lambda: all(client.get(f"/api/detection/cameras/{c}/latest", headers=auth).status_code == 200 for c in (cid, other["id"])), timeout=20)
    client.put("/api/detection/focus", headers=auth, json={"camera_id": other["id"]})
    cams = {c["camera_id"]: c for c in client.get("/api/detection/status", headers=auth).json()["cameras"]}
    assert cams[cid]["paused"] is False
    before = client.get(f"/api/detection/cameras/{cid}/latest", headers=auth).json()["at"]
    assert wait_for(lambda: client.get(f"/api/detection/cameras/{cid}/latest", headers=auth).json()["at"] != before, timeout=10)
    client.put("/api/detection/focus", headers=auth, json={"camera_id": None})


def test_truck_unload_setting_is_validated(client, auth, hopper_camera):
    cid = hopper_camera["id"]
    assert client.get(f"/api/detection/cameras/{cid}/config", headers=auth).json()["unload_min_s"] == 30
    assert client.put(f"/api/detection/cameras/{cid}/config", headers=auth, json={"enabled": False, "unload_min_s": 1}).status_code == 422
    assert "truck_unload" in client.get("/api/detection/status", headers=auth).json()["available_checks"]
