# Projection contract · release 1.0
Synthetic event log → two-pass Python projection → in-memory FHIR resource store → purpose-checked local reads. The CLI exports the same projection as individual resources and a collection Bundle. The explorer reads the API on the same origin.

## Envelope and crosswalk
One envelope per event. Each field below occurs once. Each payload is one object; extra fields fail projection. Only the teaching subset in this table is supported.

| Source | FHIR or local destination | Rule |
|---|---|---|
| event_uid | identifier[0].value | Stable source identifier, system urn:uuid:d33218ce-1027-459d-8bb4-003237efd32c |
| person_uid | Patient.id or subject.reference | One Patient per person; children reference Patient/{id} |
| resource_type | resourceType | Patient, Encounter, Condition or Observation |
| occurred_at | Encounter.period.start or Observation.effectiveDateTime | Time of visit or measurement with UTC offset |
| recorded_at | Condition.recordedDate; event detail | Preserve time of recording separately |
| domain, source | Local event detail | Context and provenance retained in original envelope |
| security, purpose, consent | Mock access policy | Require synthetic, education and allow; references inherit restrictions |
| Patient payload.alias | name[0].text | One fictional participant label |
| Encounter status, visit_class | status, class | finished; AMB from HL7 v3 ActCode |
| Condition encounter, code | encounter.reference, code.coding[0] | One visit; WHO ICD-10 2019 I10 or E11.9 |
| Observation encounter, status | encounter.reference, status | One visit and a recorded final status |
| Observation code | code.coding[0] | LOINC 2.83; 85354-9 BP panel or 2339-0 blood glucose |
| systolic, diastolic, unit | component[*].valueQuantity | Exactly two components in this subset: 8480-6 and 8462-4; UCUM mm[Hg] |
| value, unit | valueQuantity | One blood glucose value; UCUM mg/dL |

All child logical IDs equal event_uid. Patient logical IDs use person_uid; an event identifier remains on each Patient. The two-pass resolver accepts out-of-order inputs and rejects visits belonging to another person. No clinical diagnosis is inferred from an observation.

## Interface and evidence matrix
| Requirement | Interface or evidence |
|---|---|
| FR-09-01 | HL7 validator with -version 4.0.1; evidence in 05_test_results |
| FR-09-02 | Four resource types, checked links, blood-pressure component reference test |
| FR-09-03 | identifier system and value; Source event and FHIR JSON views |
| FR-09-04 | CLI reads fixtures, writes derived files only; test_immutable_repeatable |
| FR-09-05 | Authorization: Bearer local-demo and X-Purpose: education; policy checks source and linked events; local audit records |
| T-09-01 / 02 | test_reference_values, test_invalid_payload, test_wrong_type, test_missing_required |
| T-09-03 / 04 | test_access_and_audit, test_consent, test_immutable_repeatable |

GET /fhir/{type}/{id} returns one resource. GET /fhir/{type}?patient={id} returns a searchset for Encounter, Condition or Observation. GET /explorer/events provides only visible synthetic envelopes. Errors return OperationOutcome; missing credentials 401, wrong purpose 403, unavailable item 404, unsupported filter 400, write method 405. Empty results return 200 and total 0. Search returns only visible records.

## Reference sources
- [HL7 FHIR R4 4.0.1](https://hl7.org/fhir/R4/) and [R4 blood pressure profile](https://hl7.org/fhir/R4/bp.html).
- [LOINC release notes, version 2.83](https://loinc.org/kb/loinc-release-notes), [blood glucose](https://loinc.org/2339-0), [BP panel](https://loinc.org/85354-9).
- [WHO ICD-10, 2019](https://icd.who.int/browse10/2019/en), [R4 terminology system URIs](https://hl7.org/fhir/R4/terminologies-systems.html).
- ITCS405 Project 09 brief, October 12–November 22, 2026; HDL v2.8 educational envelope described there. No official MU schema or institutional policy approval was provided. Planning references reviewed November 9, 2026. Synthetic fixture selection awaits instructor sign-off.



## Course materials and evidence view
Course copies consulted on 26 November 2026:
- ITCS405 Lecture 3, *XML, XSLT, JSON, and Validation for Healthcare Standards*, comprehensive v2, title slide. Used for the distinction between syntax and semantic validation.
- ITCS405 Lecture 6, *HL7 Version 2 Messaging*, comprehensive v2, title slide; course baseline HL7 v2.9.1. Event messaging provides course context; this implementation consumes the assignment's JSON envelope.
- *HDL_v2.8_Editable_Infographic.pptx*, Library, September 2026, as cited by Project 09 section 14. The brief was consulted directly; the original infographic was unavailable for independent inspection.
- GET /explorer/validation uses the same education-purpose gate. It reports saved bundle-level issue counts only with a matching report digest, and compares the current export against the release digest. It never runs the validator at query time.
