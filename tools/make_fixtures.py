"""Create the teaching fixtures explicitly. The projection never calls this script."""
import json
from pathlib import Path

events = []
def add(person, kind, time, **payload):
    event = dict(event_uid=f"evt-{len(events)+1:03}", person_uid=person,
                 occurred_at=time, recorded_at=time, resource_type=kind,
                 domain="outpatient", source="fictional-outpatient-register",
                 security="synthetic", purpose="education", consent="allow", payload=payload)
    events.append(event)
    return event["event_uid"]

for i, diagnosis in enumerate(["I10", "E11.9"], start=1):
    person = f"demo-{i:02}"
    add(person, "Patient", "2026-09-01T08:00:00+07:00", alias=f"Participant {i:02}")
    for visit, day in enumerate(["2026-09-08", "2026-10-13"]):
        def stamp(minute):
            return f"{day}T09:{minute:02}:00+07:00"
        encounter = add(person, "Encounter", stamp(0), status="finished", visit_class="AMB")
        add(person, "Condition", stamp(5), encounter=encounter, code=diagnosis)
        add(person, "Observation", stamp(10), encounter=encounter, status="final",
            code="85354-9", unit="mm[Hg]", systolic=124+i*3-visit, diastolic=78+i-visit)
        for sample in range(1+visit):
            add(person, "Observation", stamp(15+sample*5), encounter=encounter,
                status="final", code="2339-0", unit="mg/dL", value=96+i*7-visit+sample)

path = Path(__file__).resolve().parents[1] / "04_test_data/events.json"
path.write_text(json.dumps(events, indent=2)+"\n", encoding="utf-8")

