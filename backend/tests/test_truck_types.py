"""Cement plant: labelling trucks by type (tipper, bulk tanker, transit mixer, flatbed, loader)."""

import pytest

from app.config import settings
from app.db import SessionLocal
from app.detection import vehicles
from app.detection.vehicles import BayWatch
from app.industries import VEHICLE_TYPES, get_industry
from app.services.app_settings import get_settings
from tests.test_detection_api import isolate_detection, wait_for  # noqa: F401 (isolate_detection is an autouse fixture)
from tests.test_truck_unload import BAY, H, MIN, W, truck


def test_cement_offers_truck_types_without_a_zone():
    rule = next(r for r in get_industry("cement").zone_rules if r.key == "truck_types")
    assert rule.zone_types == () and not rule.counts
    assert list(VEHICLE_TYPES) == ["tipper", "tanker", "mixer", "flatbed", "loader", "oil_tanker"]
    assert VEHICLE_TYPES["oil_tanker"].label == "Oil tanker" and rule.not_vehicle  # e.g. a guard booth
    assert VEHICLE_TYPES["tanker"].label == "Bulk tanker" and all(t.prompts for t in VEHICLE_TYPES.values())


def test_an_unload_gets_the_type_most_frames_agree_on():
    w = BayWatch()
    counted = []
    for t in range(int(MIN) + 2):
        kind = "flatbed" if t in (3, 7) else None if t == 5 else "tanker"  # a few frames wrong or unlabelled
        counted += w.update(float(t), [truck(450)], [BAY], W, H, MIN, [(kind, 0.9 if kind else 0.0)])
    assert [c.kind for c in counted] == ["tanker"] and w.view[0]["kind"] == "tanker"


def test_unsure_frames_do_not_outvote_sure_ones():
    """Seen on demo video 13: as the tipper body starts to rise, a few frames say "flatbed", unsure."""
    w = BayWatch()
    counted = []
    for t in range(int(MIN) + 2):
        # As many wrong frames as right ones (sparse analyses), the wrong ones first, but unsure.
        vote = ("flatbed", 0.55) if t % 2 == 0 else ("tipper", 0.9)
        counted += w.update(float(t), [truck(450)], [BAY], W, H, MIN, [vote])
    assert [c.kind for c in counted] == ["tipper"]


def test_an_unload_without_labels_has_no_type():
    w = BayWatch()
    counted = []
    for t in range(int(MIN) + 2):
        counted += w.update(float(t), [truck(450)], [BAY], W, H, MIN)
    assert [c.kind for c in counted] == [None] and w.view[0]["kind"] is None


# --- end to end: fake engine, API, saved counts -------------------------------------------


@pytest.fixture
def cement(client, auth):
    client.put("/api/industry", headers=auth, json={"industry": "cement"})
    yield
    with SessionLocal() as db:
        get_settings(db).active_industry = "restaurant"
        db.commit()


def test_labels_every_truck_wholly_in_the_picture(client, auth, cement, test_video, monkeypatch):
    cam = client.post("/api/cameras", headers=auth, json={"name": "Yard road", "source_url": test_video, "area": "yard"}).json()
    # No zone needed. One tanker in the middle; a mixer half out of the picture (left edge): not labelled;
    # a guard booth the detector took for a truck: not drawn.
    monkeypatch.setattr(settings, "fake_vehicles", [[0.3, 0.3, 0.7, 0.9, "tanker"], [0.0, 0.3, 0.2, 0.9, "mixer"],
                                                    [0.75, 0.4, 0.95, 0.7, "not_vehicle"]])
    r = client.put(f"/api/detection/cameras/{cam['id']}/config", headers=auth, json={"enabled": True, "checks": ["truck_types"], "interval_s": 0.2})
    assert r.status_code == 200, r.text
    latest = lambda: client.get(f"/api/detection/cameras/{cam['id']}/latest", headers=auth)  # noqa: E731
    assert wait_for(lambda: latest().status_code == 200 and latest().json()["vehicles"], timeout=20)
    out = latest().json()
    by_kind = {v["kind"]: v for v in out["vehicles"]}
    assert set(by_kind) == {"tanker", None} and out["bays"] == []
    assert len(out["vehicles"]) == 2  # the guard booth is not drawn
    assert by_kind["tanker"]["kind_label"] == "Bulk tanker" and by_kind["tanker"]["kind_score"] == 0.9
    assert by_kind[None]["kind_label"] is None and by_kind[None]["label"] == "truck"
    assert client.get("/api/events", headers=auth).json()["total"] == 0  # labels never raise alerts


def test_without_the_rule_trucks_are_not_labelled(client, auth, cement, test_video, monkeypatch):
    monkeypatch.setattr(vehicles, "BAY_EMPTY_S", 1.0)
    cam = client.post("/api/cameras", headers=auth, json={"name": "Crusher hopper", "source_url": test_video, "area": "yard"}).json()
    zone = {"name": "Hopper 1", "zone_type": "hopper_bay", "polygon": [[0.3, 0.5], [0.9, 0.5], [0.9, 1], [0.3, 1]]}
    client.post(f"/api/cameras/{cam['id']}/zones", headers=auth, json=zone)
    monkeypatch.setattr(settings, "fake_vehicles", [[0.4, 0.3, 0.8, 0.9, "tipper"]])
    client.put(f"/api/detection/cameras/{cam['id']}/config", headers=auth,
               json={"enabled": True, "checks": ["truck_unload"], "interval_s": 0.2, "unload_min_s": 2})
    latest = lambda: client.get(f"/api/detection/cameras/{cam['id']}/latest", headers=auth).json()  # noqa: E731
    assert wait_for(lambda: client.get(f"/api/detection/cameras/{cam['id']}/latest", headers=auth).status_code == 200
                    and latest()["bays"] and latest()["bays"][0]["state"] == "counted", timeout=20)
    assert latest()["vehicles"][0]["kind"] is None and latest()["bays"][0]["kind"] is None
    today = client.get("/api/counts/today", headers=auth, params={"kind": "trucks"}).json()
    assert today["today"] == 1 and today["by_type"] == []


def test_unloads_are_counted_per_type(client, auth, cement, test_video, monkeypatch):
    monkeypatch.setattr(vehicles, "BAY_EMPTY_S", 1.0)
    cam = client.post("/api/cameras", headers=auth, json={"name": "Crusher hopper", "source_url": test_video, "area": "yard"}).json()
    zone = {"name": "Hopper 1", "zone_type": "hopper_bay", "polygon": [[0.3, 0.5], [0.9, 0.5], [0.9, 1], [0.3, 1]]}
    client.post(f"/api/cameras/{cam['id']}/zones", headers=auth, json=zone)
    r = client.put(f"/api/detection/cameras/{cam['id']}/config", headers=auth,
                   json={"enabled": True, "checks": ["truck_unload", "truck_types"], "interval_s": 0.2, "unload_min_s": 2})
    assert r.status_code == 200, r.text
    today = lambda: client.get("/api/counts/today", headers=auth, params={"kind": "trucks"}).json()  # noqa: E731
    latest = lambda: client.get(f"/api/detection/cameras/{cam['id']}/latest", headers=auth).json()  # noqa: E731

    for n, kind in enumerate(["tipper", "tanker", "tipper"], start=1):
        monkeypatch.setattr(settings, "fake_vehicles", [[0.4, 0.3, 0.8, 0.9, kind]])
        assert wait_for(lambda: today()["today"] == n, timeout=20), n
        bay = latest()["bays"][0]
        assert bay["state"] == "counted" and bay["kind"] == kind and bay["kind_label"] == VEHICLE_TYPES[kind].label
        assert latest()["vehicles"][0]["kind"] == kind  # the truck in the bay, labelled with the visit's type
        monkeypatch.setattr(settings, "fake_vehicles", [])  # drives off
        assert wait_for(lambda: latest()["bays"][0]["state"] == "empty", timeout=10)

    t = today()
    assert t["today"] == 3
    assert t["by_type"] == [{"key": "tipper", "label": "Tipper", "count": 2}, {"key": "tanker", "label": "Bulk tanker", "count": 1}]


# --- a truck keeps its type while it drives out of the picture -----------------------------

def _v(x0: int, x1: int, kind=None):
    from app.detection.vehicles import Vehicle

    return Vehicle("truck", (x0, 300, x1, 700), 0.9, kind, 0.95 if kind else 0.0)


def test_a_truck_keeps_its_type_while_it_drives_out_of_view():
    from app.detection.vehicles import TypeMemory

    m = TypeMemory()
    whole = [_v(400, 900, "tanker")]
    m.apply(0.0, whole, 1000)
    leaving = [_v(600, 1000)]  # cut by the right edge: not judged, so no type of its own
    m.apply(1.0, leaving, 1000)
    assert leaving[0].kind == "tanker" and leaving[0].kind_score == 0.95
    gone_long = [_v(850, 1000)]
    m.apply(3.5, gone_long, 1000)  # more than KEEP_TYPE_S after it was last seen whole: plain "truck" again
    assert gone_long[0].kind is None


def test_a_truck_coming_in_does_not_take_another_trucks_type():
    from app.detection.vehicles import TypeMemory

    m = TypeMemory()
    m.apply(0.0, [_v(400, 900, "tanker")], 1000)
    entering = [_v(0, 150)]  # a new truck at the other edge, while the tanker is still in view
    m.apply(0.5, entering + [_v(420, 920, "tanker")], 1000)
    assert entering[0].kind is None


def test_a_truck_queued_behind_another_does_not_take_its_type():
    """At a gate, trucks drive in one behind the other at the same left-right spot. A truck wholly in
    view that the model is unsure of stays plain "truck"; it does not take the oil tanker's type."""
    from app.detection.vehicles import TypeMemory

    m = TypeMemory()
    m.apply(0.0, [_v(450, 650, "oil_tanker")], 1000)
    tipper_in_front = _v(400, 700)  # wholly in view, unsure: no type of its own
    m.apply(0.25, [tipper_in_front, _v(450, 650, "oil_tanker")], 1000)
    assert tipper_in_front.kind is None
