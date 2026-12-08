# Verification results · 26 November 2026 (bundle validated 21 November)

Tested with Python 3.11.5, pytest 8.3.5, Java 21.0.1 and HL7 validator 7.0.5 against R4 4.0.1.

Final collection SHA-256: 4f387588078350ff2af5645df02d594a7e446038b1ddc7b69eee5700395b7316.
Source SHA-256: f0c0c338067eb6c150ffe05c808ad10b0d3c2b4994c4c9fb6c945a77398decb8.

| Check | Expected | Observed |
|---|---|---|
| Projection | 20 resources, 4 types | 2 Patient, 4 Encounter, 4 Condition, 10 Observation |
| Links | All resolve within patient | 32/32 resolved (18 patient and 14 encounter references) |
| APIs | Education allowed, research denied | Browser returned HTTP 200 with 5 observations; HTTP 403 for research |
| Automated tests | At least 10 | 20 passed. One dependency deprecation warning from the Starlette test client |
| Offline setup | Fresh install with pinned tools | Created a separate Windows Python 3.11 environment with --no-index, exported 20 resources and ran pytest |
| HL7 validation | No unreviewed errors | 0 fatal, 0 errors, 32 warnings, 20 informational |

## Exception analysis

First run: 20 errors because example.org was used as the identifier system. Replaced it with a fixed project UUID URN, added readable resource narratives and ran the validator again. Original output is retained in validator-first-run.json.
The unit and clinical code checks use a restricted local fixture list. The run disabled the remote terminology server. External terminology verification remains incomplete. A performer is absent in the synthetic observation source; no performer was inferred.

### Final warning and error details

- 8 × warning: Unable to validate code without using server because: Resolved system http://unitsofmeasure.org (v3.0.1), but the definition doesn't include any codes, so the code has not been validated
- 10 × warning: Best Practice Recommendation: In general, all observations should have a performer
- 8 × warning: Unable to validate code 'mm[Hg]' in system 'http://unitsofmeasure.org' because the validator is running without terminology services
- 6 × warning: Unable to validate code 'mg/dL' in system 'http://unitsofmeasure.org' because the validator is running without terminology services

The remaining information messages are retained verbatim in validator.json. The final defense should distinguish structural checks, fixture checks and external terminology coverage.

## Missing required FHIR element
Expected rejection of the disposable Observation without status. Observed: Observation.status: minimum required = 1, but only found 0 (from http://hl7.org/fhir/StructureDefinition/Observation|4.0.1)
Input: invalid-observation.json. Raw finding: negative-validator.json. Production bundle excluded from this negative run.
