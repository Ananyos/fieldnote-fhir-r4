# AI assistance record
The entries below summarize actual requests and implementation checks. The student can add personal review decisions after reproducing the results. Advisor approvals and student edits have not been recorded.

| Date | Request or actual verification activity | Response and disposition |
|---|---|---|
| Nov 9 | Read the project brief and design an advisor-ready healthcare IT portfolio plan. | Proposed a local FHIR explorer with source traceability. Student chose to read before implementation. |
| Nov 9 | Clarify existing progress and advisor format. | Student selected starting now and a short pitch. Scope was limited to two patient journeys. |
| Nov 9 | Clarify timing. | Student kept Nov 22 with extra hours. Plan budgeted 25 hours. |
| Nov 9 | Request a shorter explanation. | Condensed pitch to synthetic records, four resource types, governed reading and a visual timeline. |
| Nov 21 | Implement the plan and show how to run the result. | Built a local API and explorer; captured a real browser session and supplied a launcher. |

## Checks on AI decisions
1. Tested blood-pressure component codes and both quantities against an independent known-answer assertion (evt-004).
2. Tested the distinction between a missing resource (404) and an empty patient search (200 searchset). Reference: https://hl7.org/fhir/R4/search.html.
3. Checked that rebuilding or reordering events neither alters the source content nor changes the resource map.
4. The initial global purpose-header check described in the pitch could grant a permitted requester access to a restricted event. Implementation also checks event consent/security and linked patient/visit visibility. A controlled consent-denial test verifies search and timeline filtering.

AI contributed planning, code, tests and report drafts. Two entries above are scope clarifications; add further substantive student prompt/response critiques, verification and actual human changes if required by the assessor. No individual review or sign-off is implied.
5. During the actual HL7 check, all 20 identifiers failed the default example-URL rule. The source namespace was changed to a stable UUID URN and the validator was rerun. See validator-first-run.json and validator.json for the before/after evidence.

## Implementation review, 26 November 2026
| Actual user request (abridged) | Response and decision | Human action |
|---|---|---|
| Check whether the requirements are met and suggest a more realistic design. | Compared the brief to the ZIP, reran 18 tests and identified the missing negative FHIR-output case and manual review evidence. Proposed grouping by actual encounter links. | User requested implementation of these proposals. |
| Implement the proposed changes. | Added governed reference navigation, a field comparison, checksum-linked evidence and an isolated invalid FHIR fixture. Kept student and instructor sign-offs pending. | Personal inspection and any accepted/rejected portions or edits should be entered by the student. |

Reviewer's dated decisions / changes: ____________________.
