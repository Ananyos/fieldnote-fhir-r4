"""Render the local submission PDFs after running the tests and HL7 validator."""
import json
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from PIL import Image

root=Path(__file__).resolve().parents[1]
data=json.loads((root/"outputs/collection.json").read_text())
results=root/"05_test_results/validator.json"
summary="Official validator result pending."
if results.exists():
    issues=json.loads(results.read_text(encoding="utf-8-sig")).get("issue",[])
    counts=Counter(i["severity"] for i in issues)
    summary="HL7 validator 7.0.5 reported "+", ".join(f"{counts[k]} {k}" for k in ("fatal","error","warning","information"))+" issues on the collection. Remote terminology checks were disabled."
assert "20 passed" in (root/"05_test_results/tests.txt").read_text(encoding="utf-8-sig")
refs=sum(sum(f in v["resource"] for f in ("subject","encounter")) for v in data["entry"])
chapters=[
("The outpatient record","Which visit produced this reading?",[
("Scope","Two fictional participants each make two outpatient visits. The input includes registrations, recorded diagnoses, blood pressure panels and blood glucose values. A local consumer can retrieve them through a FHIR R4 interface."),
("Demo record","Expand Participant 01's September encounter and select Blood pressure. Follow either underlined reference to its governed read. The side panel connects a value of 127 / 79 mm[Hg] to event evt-004, participant demo-01 and encounter evt-002."),
("Success criteria","Project at least 20 resources across four types, resolve every reference, preserve the original inputs and demonstrate an audited denial. Supply at least ten tests and explain all validator exceptions.")]),
("The projection","One source event, one resource",[
("Source envelope","Each JSON event contains pseudonymous person and event IDs, two timestamps, a clinical domain, the source label, security, purpose, consent and one typed payload. Source files are read only during projection."),
("Transformation","The first pass maps fields into resources indexed by type and ID. The second checks that each reference resolves and that each encounter belongs to the same patient as its observation or condition. The application starts only after this pass succeeds."),
("Design tradeoff","A source-event identifier keeps provenance visible on each of the four resource types. The crosswalk documents its namespace. This works for one event per resource; tracking a resource assembled from several events would require richer provenance."),
("Outputs","The CLI exports separate JSON files and a collection Bundle. The API uses the same projection function. Stable IDs let a reviewer compare runs, including when event order changes.")]),
("Clinical semantics","Preserving a blood pressure panel",[
("Panel and components","Source event evt-004 carries the panel code 85354-9. Two FHIR components carry systolic code 8480-6 (127) and diastolic code 8462-4 (79). Each quantity uses UCUM mm[Hg]."),
("Other measurements","Glucose code 2339-0 is a single quantity in mg/dL. The date of measurement maps to effectiveDateTime. The recorded event timestamp is retained separately in the source."),
("Recorded diagnoses","The two fictional condition codes are I10 and E11.9. The projection copies the recorded code and links it to the documented visit. Diagnosis and measurement are separate source events."),
("Invalid input","The scoped payload contracts reject missing statuses, unsupported codes, incompatible units, malformed quantities and unmatched encounter references. No default numerical value is substituted.")]),
("Governed reads","The same query under two purposes",[
("Education request","A GET search on Observation with patient=demo-01 returns a searchset with five permitted observations. A direct read returns one resource. Headers carry the public local-demo token and education purpose."),
("Research request","Changing the purpose to research returns HTTP 403 with a structured OperationOutcome. The UI runs this request against the service. Requests without the demo token return 401."),
("Record restrictions","The service evaluates consent, purpose and security on each event and the referenced patient or visit. Denied events disappear from searches and from the timeline. A missing or unavailable record returns 404."),
("Audit evidence","An append-only local JSON lines file records UTC time, method, route and status. The demo credential is excluded from the audit file. This mock service is scoped to loopback and synthetic records.")]),
("Verification","What the checks established",[
("Measured results",f"The exporter produced 20 resources. All {refs} patient and encounter references resolve. The pytest suite passed 20 cases. Headless Edge exercised patient switching, JSON inspection and the allowed/denied search controls."),
("FHIR validation",summary),
("Two failure cases","Changing evt-004 to use another participant's encounter fails the projection even though that encounter exists. Requesting the same observations for research returns 403 and records the denial."),
("Repeatability","Tests compare the input checksum before and after projection and rebuild from reversed events. The outputs must match by resource ID. tests.txt and validator.json contain the raw verification evidence.")]),
("Defense and reuse","Reproducing the result",[
("Fresh local run","Use Python 3.11 and run.cmd. The first run installs the pinned dependencies. Open the loopback address, follow evt-004, run both access queries and inspect the audit. Use README.md to repeat the automated and HL7 checks."),
("AI decision reviewed","The original plan proposed a token and purpose header. An education header alone cannot express an event-specific denial. The implementation checks the underlying consent and linked records; test_consent exercises this correction."),
("Limits and handoff","The two journeys and terminology subset demonstrate a teaching workflow. Instructor confirmation of fixtures, individual manual review and a technical defense remain student responsibilities. Institutional reuse would need official schemas, governance review and production access controls."),
("Sources","ITCS405 Project 09 (2026); HL7 FHIR R4 4.0.1 resource, validation and search specifications; WHO ICD-10 2019; LOINC 2.83. See 02_design/design.md for links and 06_ai_log.md for assistance records.")])]
chapters.append(("Review evidence","Standards, assistance and limitations",[
("Review of a generated resource","A copy of Observation/evt-004 with its mandatory status removed was submitted separately to HL7 validator 7.0.5. Compare negative-validator.json with the validated collection. The deliberately invalid resource is isolated in the test directory."),
("Course references","ITCS405 Lecture 3, XML, XSLT, JSON, and Validation for Healthcare Standards, comprehensive v2; Lecture 6, HL7 Version 2 Messaging, comprehensive v2. Course copies consulted 26 November 2026. The Project 09 brief cites the September 2026 HDL v2.8 infographic; that description supplies the educational envelope."),
("Software and terminology","AI assisted with planning, implementation, tests and documentation. Python uses the PSF license, FastAPI and pytest use MIT, and Uvicorn uses BSD. LOINC and WHO ICD are subject to their publishers' terms. See the AI log and crosswalk for individual checks and source editions."),
("Outstanding review","The checksum identifies the saved bundle validation run. Independent terminology verification, student manual review, approval of fixtures and instructor gates remain documented limitations. Record actual reviews in review-record.md.")]))
ink="#183B35";accent="#377C64"
def write_doc(file,pages,slide=False):
    size=(920,520) if slide else A4
    c=Canvas(str(root/file),pagesize=size); c.setTitle(file.split(".")[0]); W,H=size
    for i,(kicker,title,sections) in enumerate(pages):
        c.setFillColor(HexColor("#FAF9F3"));c.rect(0,0,W,H,fill=1,stroke=0)
        def line(t,x,y,fs=12,font="Helvetica",color=ink):
            c.setFillColor(HexColor(color));c.setFont(font,fs);c.drawString(x,y,t)
        line("FIELDNOTE   /   HEALTHCARE INTEROPERABILITY LAB",40,H-35,10)
        line(kicker.upper(),40,H-80,11,"Helvetica-Bold",accent)
        line(title,40,H-119,30 if slide else 25,"Times-Roman")
        y=H-150
        for label,body in sections:
            line(label,40,y,14 if slide else 13,"Helvetica-Bold");y-=10
            fs=17 if slide else 13
            p=Paragraph(escape(body),ParagraphStyle("body",fontSize=fs,leading=fs*1.4,textColor=HexColor(ink)))
            _,h=p.wrap(W-80,900); p.drawOn(c,40,y-h);y-=h+27
        if i==0 and not slide and "report" in file:
            img=root/"outputs/explorer.png"; iw,ih=Image.open(img).size; h=min(y-49,270);c.drawImage(str(img),40,y-h,width=h*iw/ih,height=h)
        if i==1 and y>110:
            boxes=["Event log","Projection","FHIR store","Governed API"]
            gap=12; bw=(W-80-gap*3)/4
            for n,name in enumerate(boxes):
                x=40+n*(bw+gap)
                c.setFillColor(HexColor("#DFECE3"));c.roundRect(x,y-51,bw,42,6,stroke=0,fill=1)
                line(name,x+7,y-34,12 if slide else 10)
                if n<3: line(">",x+bw+2,y-34,10)
        if slide and i==0 and y>110:
            # Use the actual browser capture as the visual introduction.
            src=Image.open(root/"outputs/explorer.png")
            from reportlab.lib.utils import ImageReader
            crop=src.crop((58,272,1217,475))
            hh=min(y-45,105);ww=hh*crop.width/crop.height
            c.drawImage(ImageReader(crop),40,y-hh,width=ww,height=hh)
        assert y>25,(file,title,y)
        line(f"ITCS405  /  PROJECT 09     -     R4 4.0.1",40,22,9)
        line(f"{i+1} / {len(pages)}",W-66,22,10)
        c.showPage()
    c.save()
write_doc("01_charter.pdf",[("Project charter","A traceable read-only FHIR projection",chapters[0][2]+[("Delivery","Individual proof of concept. Provide a local API, four resource types, synthetic fixtures, a mapping crosswalk, validation evidence, tests and a reproducible final demonstration.")])])
write_doc("07_final_report.pdf",chapters)
slides=[(k,t,[(label,body) for label,body in sections[:2]]) for k,t,sections in chapters]
slides.append(("Live defense","Walk through evt-004", [("Show the evidence","Open the source event, compare the component values in FHIR JSON, then run the education and research queries. Expand the saved bundle evidence and explain the checksum match."),("Explain the decision","Discuss the one-event identifier tradeoff, the cross-patient reference test and how the consent check improved the original AI proposal.")]))
write_doc("08_presentation.pdf",slides,True)

