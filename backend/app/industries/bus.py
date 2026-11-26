"""Bus fleet: passenger counting at the doors and driver safety in the cab.

Detection ready now: seat belt (K603), the same pose + image-prompt method as the helmet check, on the
driver's chest (shoulders only: a seated driver's hips are hidden by the steering wheel). When the chest
isn't clearly visible the check says "unknown" (unobservable) instead of guessing. Mobile phone use (K601):
the same method on the driver's head, shoulders and raised hands (a phone at the ear or held up), without
GPS, so "while driving" isn't confirmed. Drowsiness (K602): candidate events from the driver's face —
eyes closed for 2 s, yawning, repeated nodding (detection/drowsiness.py). Passengers boarding / getting
off (K401 / K402): people crossing a line across a doorway zone, on every video frame (detection/doors.py).
Codes in brackets are the client's use case numbers.
"""

from app.industries import EventType, Industry, PPECheck, ZoneRule, ZoneTypeDef
from app.models import Severity

DOORS, CAB = "doors", "cab"

BUS = Industry(
    key="bus",
    name="Bus fleet",
    description="Passenger counting & driver safety",
    icon="bus",
    score_label="Safety score",
    areas={CAB: "Driver cab", DOORS: "Doors", "other": "Other"},
    default_area=CAB,
    zone_types=(
        ZoneTypeDef("doorway", "Doorway (passenger count)", "#3987e5"),
        ZoneTypeDef("driver_seat", "Driver seat", "#c98500"),
        ZoneTypeDef("other", "Other", "#8f9690"),
    ),
    ppe_checks=(
        PPECheck(
            "no_seatbelt", "Seat belt", "No seat belt", "chest",
            # What is visible on the chest crop: a strap, or a plain shirt front. Chosen on bus demo videos 03-05
            # (59 of 60 chest crops right; "a seat belt" vs "no seat belt" got 20 of 60).
            ("a dark seat belt strap running diagonally across the chest from the shoulder", "a person wearing a car seat belt across the shoulder and chest"),
            ("a plain shirt front with buttons and pockets and nothing across it", "a person's chest in a shirt with no seat belt"),
            show_unobservable=True,
        ),
        # Phone use as a "worn" check turned round: "worn" = no phone, "missing" = a phone in use. Prompts chosen
        # on bus demo videos 03-05 (phone in 20 of 20 frames of 03, at the ear and in hand; 0 of 40 without).
        PPECheck(
            "driver_phone", "Mobile phone use", "Phone in use", "upper",
            ("a photo of a man driving with both hands on the steering wheel", "a photo of a man with empty hands"),
            ("a photo of a man talking on a mobile phone held to his ear", "a photo of a man looking at a smartphone in his hand"),
        ),
    ),
    zone_rules=(
        # Candidate events from the driver's face (MediaPipe face landmarks): eyes closed 2 s, yawning, nodding.
        ZoneRule("drowsiness", "Drowsiness", "Watches the driver's face: eyes closed, yawning, nodding", (), watches_face=True),
        # Counts, never alerts: people crossing the middle of a doorway zone, on every video frame
        # (detection/doors.py). Down the picture = boarding (camera inside, looking out through the door).
        ZoneRule("passengers_in", "Passengers boarding (K401)", "Needs a Doorway zone", (("doorway",),), counts="boarded", counts_by="door"),
        ZoneRule("passengers_out", "Passengers getting off (K402)", "Needs a Doorway zone", (("doorway",),), counts="alighted", counts_by="door"),
    ),
    event_types={
        "no_seatbelt": EventType("No seat belt", Severity.WARNING, CAB, "Driver without a seat belt (K603)"),
        "driver_phone": EventType("Mobile phone use", Severity.CRITICAL, CAB, "Driver using a mobile phone (K601)"),
        "drowsiness": EventType("Drowsiness", Severity.CRITICAL, CAB, "Driver showing signs of drowsiness (K602)"),
    },
    planned=(),
)
