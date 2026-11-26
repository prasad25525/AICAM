"""Bus fleet: the industry pack, and the seat belt check on a seated driver (K603)."""

from app.detection.regions import LSH, RSH, regions_for
from app.industries import ALL_PPE_CHECKS, get_industry
from tests.test_detection_rules import FRONT_FACE, PERSON, H, W, kp_of
from tests.test_industries import login


def test_seat_belt_is_judged_on_the_chest_with_only_the_shoulders_visible():
    """A seated driver: the steering wheel hides the hips, so there is no torso region, but there is a chest."""
    r = regions_for(kp_of({**FRONT_FACE, str(LSH): (250, 230), str(RSH): (390, 230)}), PERSON, W, H)
    assert "torso" not in r and len(r["chest"]) == 1
    x0, y0, x1, y1 = r["chest"][0]
    assert x0 < 250 and x1 > 390  # both shoulders, where the belt starts
    assert y0 < 230 < y1 and 70 < y1 - 230 < 100  # from the shoulders down the chest, not down to the steering wheel
    assert "chest" not in regions_for(kp_of({**FRONT_FACE, str(LSH): (250, 230)}), PERSON, W, H)  # one shoulder: unknown


def test_phone_use_is_judged_on_the_head_shoulders_and_raised_hands():
    """A phone at the ear: the wrist is up by the head. The region spans the head down past the shoulders."""
    from app.detection.regions import RWR

    pts = {**FRONT_FACE, str(LSH): (250, 230), str(RSH): (390, 230)}
    (x0, y0, x1, y1), = regions_for(kp_of(pts), PERSON, W, H)["upper"]
    assert y0 == PERSON[1] and y1 > 230 and x0 < 250 and x1 > 390
    (_, _, wx1, _), = regions_for(kp_of({**pts, str(RWR): (470, 140)}), PERSON, W, H)["upper"]  # hand raised to the ear
    assert wx1 > 470  # widened to include the raised hand
    assert "upper" not in regions_for(kp_of({str(LSH): (250, 230), str(RSH): (390, 230)}), PERSON, W, H)  # no face: unknown


def test_bus_pack():
    bus = get_industry("bus")
    assert bus.name == "Bus fleet" and bus.score_label == "Safety score" and bus.default_area == "cab"
    belt = ALL_PPE_CHECKS["no_seatbelt"]
    assert belt.region == "chest" and belt.show_unobservable and belt.item == "Seat belt"
    assert not ALL_PPE_CHECKS["no_helmet"].show_unobservable  # other items keep the quiet "unknown"
    assert {"no_seatbelt", "driver_phone", "drowsiness"} <= set(bus.event_types)
    assert bus.planned == ()  # all five yellow use cases built
    assert [r.key for r in bus.zone_rules] == ["drowsiness", "passengers_in", "passengers_out"] and bus.zone_rules[0].watches_face and bus.zone_rules[0].zone_types == ()


def test_a_bus_camera_checks_the_seat_belt(client, test_video):
    auth = login(client, "bus")
    try:
        p = client.get("/api/industry", headers=auth).json()
        assert p["key"] == "bus" and p["icon"] == "bus"
        assert p["ppe_checks"] == [{"key": "no_seatbelt", "item": "Seat belt", "missing": "No seat belt", "show_unobservable": True},
                                   {"key": "driver_phone", "item": "Mobile phone use", "missing": "Phone in use", "show_unobservable": False}]
        cam = client.post("/api/cameras", headers=auth, json={"name": "Driver cam", "source_url": test_video}).json()
        assert cam["industry"] == "bus" and cam["area"] == "cab"
        assert client.get(f"/api/detection/cameras/{cam['id']}/config", headers=auth).json()["checks"] == ["no_seatbelt", "driver_phone", "drowsiness", "passengers_in", "passengers_out"]
        r = client.post("/api/events/test", headers=auth, json={"camera_id": cam["id"], "event_type": "no_seatbelt"})
        assert r.status_code in (200, 201), r.text
        assert client.get("/api/events", headers=auth).json()["items"][0]["event_type"] == "no_seatbelt"
    finally:
        login(client, "restaurant")
