# Eight-minute individual defense
| Time | Show | Explain |
|---|---|---|
| 0:00–0:50 | Title and field explorer | A downstream reader needs a measurement, its encounter and the event it came from. Introduce the two fictional journeys. |
| 0:50–1:45 | Architecture | Run the projection from the project directory. Show the 20 derived records and the immutable input. Explain why a derived view is rebuildable. |
| 1:45–3:10 | Participant 01, evt-004 | Switch from source to FHIR JSON. Point out both quantities and units. Click the patient and visit references and the identifier back to evt-004. |
| 3:10–4:15 | Education query | Read the actual search response. Explain its five results and why a search Bundle differs from a single resource. |
| 4:15–5:25 | Research purpose | Trigger denial, read the OperationOutcome and show the 403 audit entry. Explain why the demo token and declared purpose only model authorization. |
| 5:25–6:35 | Verification results | Expand Bundle validation evidence, show the digest match, then show negative-validator.json and the missing status error. Describe the reference-integrity test that substitutes another patient's existing encounter. Explain offline terminology coverage. |
| 6:35–7:40 | Design tradeoff and AI review | Explain why an event identifier is enough for the one-to-one teaching projection. Explain why event-level consent had to supplement the initial purpose-header proposal. |
| 7:40–8:30 | Scope and handoff | Point to the crosswalk, standards versions and reproducible package. State what would require additional review for production use. |

