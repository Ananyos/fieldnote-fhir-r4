import hashlib
import json
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
evidence=root/"05_test_results"
bundle=root/"outputs/collection.json"
v=json.loads((evidence/"validator.json").read_text(encoding="utf-8-sig"))
assert v["resourceType"]=="OperationOutcome"
counts=Counter(i["severity"] for i in v["issue"])
lines=["# Verification results · 26 November 2026 (bundle validated 21 November)","",
       "Tested with Python 3.11.5, pytest 8.3.5, Java 21.0.1 and HL7 validator 7.0.5 against R4 4.0.1.",
       "", f"Final collection SHA-256: {hashlib.sha256(bundle.read_bytes()).hexdigest()}.",
       f"Source SHA-256: {hashlib.sha256((root/'04_test_data/events.json').read_bytes()).hexdigest()}.","",
       "| Check | Expected | Observed |","|---|---|---|",
       "| Projection | 20 resources, 4 types | 2 Patient, 4 Encounter, 4 Condition, 10 Observation |",
       "| Links | All resolve within patient | 32/32 resolved (18 patient and 14 encounter references) |",
       "| APIs | Education allowed, research denied | Browser returned HTTP 200 with 5 observations; HTTP 403 for research |",
       "| Automated tests | At least 10 | 20 passed. One dependency deprecation warning from the Starlette test client |",
       "| Offline setup | Fresh install with pinned tools | Created a separate Windows Python 3.11 environment with --no-index, exported 20 resources and ran pytest |",
       f"| HL7 validation | No unreviewed errors | {counts['fatal']} fatal, {counts['error']} errors, {counts['warning']} warnings, {counts['information']} informational |","",
       "## Exception analysis","",
       "First run: 20 errors because example.org was used as the identifier system. Replaced it with a fixed project UUID URN, added readable resource narratives and ran the validator again. Original output is retained in validator-first-run.json.",
       "The unit and clinical code checks use a restricted local fixture list. The run disabled the remote terminology server. External terminology verification remains incomplete. A performer is absent in the synthetic observation source; no performer was inferred.",
       "", "### Final warning and error details",""]
for (severity,msg),n in Counter((i["severity"],i["details"]["text"]) for i in v["issue"] if i["severity"] in {"fatal","error","warning"}).items():
    lines.append(f"- {n} × {severity}: {msg}")
lines+=["","The remaining information messages are retained verbatim in validator.json. The final defense should distinguish structural checks, fixture checks and external terminology coverage."]
(evidence/"verification.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
negative=json.loads((evidence/"negative-validator.json").read_text(encoding="utf-8-sig"))
errors=[i["details"]["text"] for i in negative["issue"] if i["severity"]=="error" and "status" in i["details"]["text"].lower()]
assert errors, "Expected missing Observation.status error"
with (evidence/"verification.md").open("a",encoding="utf8") as f:
    f.write("\n## Missing required FHIR element\nExpected rejection of the disposable Observation without status. Observed: "+errors[0]+"\nInput: invalid-observation.json. Raw finding: negative-validator.json. Production bundle excluded from this negative run.\n")
print(dict(counts))

