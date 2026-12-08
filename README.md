# Fieldnote — FHIR R4 Patient Journey Explorer

A healthcare interoperability prototype that turns **20 synthetic outpatient events** into linked **FHIR R4 4.0.1** resources. Follow a measurement from its original event to its FHIR representation, navigate its patient and encounter, and compare allowed and denied API requests.

![Fieldnote patient timeline, event-to-FHIR mapping, and validation evidence](outputs/explorer.png)

## Healthcare problem

A blood pressure value needs a patient, a visit, a unit, and a clear record of where it came from. Fieldnote preserves those relationships while projecting source events into standard resources. The explorer makes the mapping and access decisions inspectable.

Built as an individual ITCS405 Project 09 proof of concept using fictional records. Its focus is data interoperability, source traceability, governed reading, and reproducible verification.

## What you can explore

- **Encounter timelines** for two fictional participants, with diagnoses and measurements grouped by visit.
- **Source-to-FHIR field comparison**, original event JSON, and generated FHIR JSON.
- **Patient and encounter links** retrieved through the governed API.
- **Purpose-based mock authorization** with allowed education queries and denied research queries.
- **Bundle validation evidence** with saved issue counts, warning explanations, and SHA-256 comparisons.

## Architecture

```mermaid
flowchart TD
    A[Synthetic event file] --> B[Shared projection and reference checks]
    B --> C[CLI export: JSON resources and collection Bundle]
    B --> D[Application startup: in-memory FHIR store]
    C --> E[Separately invoked HL7 validator]
    E --> F[Saved validation report and release checksums]
    D --> G[Mock authorization and read API]
    G --> H[Visual explorer]
    F --> H
```

The Windows launcher exports the resources first, then starts the server. Application startup reads the same source and builds its in-memory store using the shared projection code. Browser clicks read that store. Run the validator separately to generate evidence.

## Quick start

Requires **Python 3.11**. Python dependencies are pinned in [requirements.txt](03_src/requirements.txt).

### Windows

```powershell
git clone https://github.com/Ananyos/fieldnote-fhir-r4.git
cd fieldnote-fhir-r4
.\run.cmd
```

Open **http://127.0.0.1:8765/**. Keep the terminal open and press Ctrl+C to stop the server. First setup downloads dependencies; subsequent application runs work offline.

If port 8765 is already occupied by a running Fieldnote instance, open the existing page. You can run a separate instance on another port:

```powershell
.\.venv\Scripts\python -m uvicorn app:app --app-dir 03_src --host 127.0.0.1 --port 8766
```

### macOS and Linux

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r 03_src/requirements.txt
python 03_src/projection.py
python -m uvicorn app:app --app-dir 03_src --host 127.0.0.1 --port 8765
```

Windows Python 3.11 was verified locally. The macOS/Linux commands are provided for portability and have not been independently tested on those systems.

## Two-minute walkthrough

1. Select **Participant 01**, expand **2026-09-08**, and open **Blood pressure**.
2. Compare source event `evt-004` with its FHIR Observation. Confirm **127/79 mmHg**, patient `demo-01`, and encounter `evt-002`.
3. Click the patient and encounter references, then inspect **Source event** and **FHIR JSON**.
4. Run **education query**. Expect HTTP 200 and five observations.
5. Try **research purpose**. Expect HTTP 403 and an OperationOutcome.
6. Expand **Bundle validation evidence**. Inspect the saved run, warning breakdown, and matching checksums.

## Data model and terminology

| Resource | Count | Example |
|---|---:|---|
| Patient | 2 | Fictional participant registration |
| Encounter | 4 | Finished ambulatory visit |
| Condition | 4 | Recorded diagnosis linked to a visit |
| Observation | 10 | Blood pressure panel or blood glucose |

Every event has a source ID, pseudonymous person ID, occurrence and recording times, source context, access labels, and one typed payload. Every projected resource retains its source event ID in an identifier.

The two-pass projection creates the resources, then checks that patient and encounter references resolve and belong to the same person. Invalid input fails explicitly.

- **LOINC** identifies the blood pressure panel, systolic/diastolic components, and blood glucose.
- **UCUM** supplies `mm[Hg]` and `mg/dL`.
- **WHO ICD-10 2019** supplies the two recorded diagnosis concepts.
- The clinical fixture list is documented against **LOINC 2.83**.

See the [crosswalk, API contract, and source references](02_design/design.md) and [synthetic fixture notes](04_test_data/README.md).

## API

Every protected request requires the demonstration headers:

```http
Authorization: Bearer local-demo
X-Purpose: education
```

| Request | Response |
|---|---|
| `GET /fhir/{type}/{id}` | One permitted resource |
| `GET /fhir/Observation?patient=demo-01` | FHIR searchset Bundle |
| `GET /fhir/Encounter?patient=demo-01` | Permitted encounters |
| `GET /fhir/Condition?patient=demo-01` | Permitted conditions |
| `GET /explorer/events` | Visible source events for the timeline |
| `GET /explorer/validation` | Saved bundle validation evidence |

PowerShell example:

```powershell
$headers = @{Authorization='Bearer local-demo'; 'X-Purpose'='education'}
Invoke-RestMethod 'http://127.0.0.1:8765/fhir/Observation/evt-004' -Headers $headers
```

The server checks the fixed token and requested purpose, then evaluates consent, purpose, and security on each event and its linked patient/encounter. The research button sends the same search with `X-Purpose: research`, triggering a 403 response.

Errors use OperationOutcome. Unsupported filters return 400, missing credentials 401, disallowed purposes 403, unavailable resources 404, and write methods 405. A search with no permitted matches returns 200 with an empty searchset.

The demo token is public configuration embedded in the frontend. It models authorization behavior. Production identity, trusted purpose assignment, and institutional access policy require further development. Local access audit records are generated at runtime and excluded from version control.

## Verification

```powershell
.\.venv\Scripts\python -m pytest -q 05_test_results
.\.venv\Scripts\python 03_src\projection.py
```

| Evidence | Recorded result |
|---|---|
| Automated tests, November 26, 2026 | **20 passed** |
| Reference integrity | **32/32** patient and encounter references resolve |
| Official HL7 validator 7.0.5, FHIR R4 4.0.1, November 21, 2026 | **0 fatal, 0 errors, 32 warnings, 20 informational** |
| Negative FHIR-output validation | Missing required Observation.status correctly rejected |
| UI walkthrough | Patient switching, source/FHIR views, reference navigation, permitted and denied queries |

The 32 warnings include **22 unit-verification messages** with external terminology services disabled and **10 missing-performer recommendations**. The fixture did not supply performers. External terminology verification remains incomplete.

The evidence panel displays the saved report and checks the exported Bundle and report against recorded SHA-256 digests. It establishes which files the evidence belongs to. It does not execute the validator or establish clinical accuracy.

See [verification and exception analysis](05_test_results/verification.md), [test results](05_test_results/tests.txt), [raw validator output](05_test_results/validator.json), and [negative validator output](05_test_results/negative-validator.json).

### Run the official validator

Install Java 21, download `validator_cli.jar` from the [pinned 7.0.5 release](https://github.com/hapifhir/org.hl7.fhir.core/releases/tag/7.0.5), and place it in `tools/`.

```powershell
java "-Duser.home=$PWD\tools\validator-home" -Xmx1500m -jar tools/validator_cli.jar outputs/collection.json -version 4.0.1 -tx n/a -output 05_test_results/validator-new.json
java "-Duser.home=$PWD\tools\validator-home" -Xmx1500m -jar tools/validator_cli.jar 05_test_results/invalid-observation.json -version 4.0.1 -tx n/a -output 05_test_results/negative-validator-new.json
```

First setup may download FHIR packages. `-tx n/a` disables the external terminology server. New runs can resolve newer supporting packages, so retain their logs and version information. The two commands use separate output names to preserve the recorded release evidence.

After changing source events, export and restart the application. The API reads its startup snapshot, while the evidence panel checks the exported file on disk.

## Project structure

```text
02_design/         Architecture, mapping, API contract, defense guide
03_src/            Python API and projection, HTML/JavaScript explorer
04_test_data/      Synthetic fixture and generation notes
05_test_results/   Tests, reports, negative fixture, review record
outputs/           Generated FHIR resources, collection Bundle, screenshot
tools/             Fixture, verification, document, and packaging helpers
01_charter.pdf     Assignment charter
07_final_report.pdf
08_presentation.pdf
06_ai_log.md       AI assistance and reviewed decisions
run.cmd            Windows launcher
```

The API runtime uses Python, FastAPI, and Uvicorn. Tests use pytest and HTTPX. Optional `tools/documents.py` regeneration requires ReportLab and Pillow; these authoring dependencies are separate from the API requirements. The optional browser check `tools/preview.cjs` requires Node.js, Playwright, and Microsoft Edge on Windows.

## Design tradeoffs and scope

The in-memory store and one-event-per-resource mapping keep this educational prototype small and reproducible. Larger deployments would need persistent storage, richer provenance for combined events, identity integration, terminology services, and operational governance.

All supplied patient records are fictional. Institutional schema validation, terminology fixture approval, individual manual review, and advisor sign-off remain documented review items. No production MU connection or institutional certification is claimed.

## Attribution and AI assistance

AI assisted with planning, implementation, tests, and documentation. [The AI log](06_ai_log.md) records reviewed decisions and pending personal review. One documented correction replaced an example-URL identifier namespace after the official validator rejected it.

Dependencies retain their own licenses: Python (PSF), FastAPI and pytest (MIT), Uvicorn (BSD), and HL7 tooling under its published terms. LOINC and WHO ICD content remain subject to their publishers' terms. No open-source license has been assigned to the project's own code.

**Author:** Ananyos Yaibuathes · **Course:** ITCS405 · **Project:** 09

