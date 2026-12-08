import json
import math
import re
from html import escape
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "04_test_data/events.json"
BASE = "https://example.org/fhir"
SOURCE_SYSTEM = "urn:uuid:d33218ce-1027-459d-8bb4-003237efd32c"
LOINC = "http://loinc.org"
UCUM = "http://unitsofmeasure.org"
DIAG = {"I10":"Essential (primary) hypertension", "E11.9":"Type 2 diabetes mellitus without complications"}
OBS = {"85354-9":"Blood pressure panel with all children optional", "2339-0":"Glucose [Mass/volume] in Blood"}
TYPES = ("Patient","Encounter","Condition","Observation")
ENVELOPE = set("event_uid person_uid occurred_at recorded_at resource_type domain source security purpose consent payload".split())

class ProjectionError(ValueError):
    pass

def require(ok, message):
    if not ok:
        raise ProjectionError(message)

def concept(system, code, display):
    return {"coding":[{"system":system,"code":code,"display":display}]}

def quantity(value, unit):
    require(type(value) in (int,float) and math.isfinite(value), "Measurement must be numeric and finite")
    return {"value":value,"unit":unit,"system":UCUM,"code":unit}

def fields(p, names):
    require(isinstance(p,dict) and set(p)==set(names.split()), "Incorrect or missing payload fields")

def project(events):
    resources = {}
    ids = set()
    for e in events:
        require(isinstance(e,dict) and set(e)==ENVELOPE, "Invalid event envelope")
        kind, uid, person, p = (e[k] for k in ("resource_type","event_uid","person_uid","payload"))
        require(all(isinstance(e[k],str) and e[k] for k in ENVELOPE-{"payload"}), "Invalid metadata")
        require(kind in TYPES and uid not in ids, f"Unsupported type or duplicate event: {uid}")
        require(all(re.fullmatch(r"[a-zA-Z0-9.-]{1,64}", x) for x in (uid,person)), "Invalid logical ID")
        for k in ("occurred_at","recorded_at"):
            try:
                require(datetime.fromisoformat(e[k]).utcoffset() is not None, "Timezone required")
            except ValueError as exc:
                raise ProjectionError("Invalid event timestamp") from exc
        ids.add(uid)
        rid = person if kind=="Patient" else uid
        r = {"resourceType":kind,"id":rid,"identifier":[{"system":SOURCE_SYSTEM,"value":uid}]}
        key = f"{kind}/{rid}"
        require(key not in resources, f"Duplicate resource {key}")
        if kind=="Patient":
            fields(p,"alias")
            require(isinstance(p["alias"],str) and p["alias"].strip(), "Missing alias")
            r["name"]=[{"text":p["alias"]}]
        else:
            r["subject"]={"reference":"Patient/"+person}
        if kind=="Encounter":
            fields(p,"status visit_class")
            require(p=={"status":"finished","visit_class":"AMB"}, "Unsupported encounter fixture")
            r.update(status=p["status"],period={"start":e["occurred_at"]})
            r["class"]={"system":"http://terminology.hl7.org/CodeSystem/v3-ActCode","code":p["visit_class"]}
        if kind in ("Condition","Observation"):
            require(isinstance(p,dict) and isinstance(p.get("encounter"),str), "Missing encounter")
            r["encounter"]={"reference":"Encounter/"+p["encounter"]}
        if kind=="Condition":
            fields(p,"encounter code")
            require(isinstance(p["code"],str) and p["code"] in DIAG,"Unknown diagnosis code")
            r.update(code=concept("http://hl7.org/fhir/sid/icd-10",p["code"],DIAG[p["code"]]),recordedDate=e["recorded_at"])
        if kind=="Observation":
            bp = p.get("code")=="85354-9"
            fields(p,"encounter status code unit "+("systolic diastolic" if bp else "value"))
            require(isinstance(p["code"],str) and p["code"] in OBS and p["unit"]==("mm[Hg]" if bp else "mg/dL") and p["status"]=="final","Invalid observation code, status or unit")
            r.update(status=p["status"],code=concept(LOINC,p["code"],OBS[p["code"]]),effectiveDateTime=e["occurred_at"])
            if bp:
                r["category"]=[concept("http://terminology.hl7.org/CodeSystem/observation-category","vital-signs","Vital Signs")]
                r["component"]=[{"code":concept(LOINC,c,label),"valueQuantity":quantity(p[k],p["unit"])} for k,c,label in [("systolic","8480-6","Systolic blood pressure"),("diastolic","8462-4","Diastolic blood pressure")]]
            else:
                r["valueQuantity"]=quantity(p["value"],p["unit"])
        description = ", ".join(f"{field}: {value}" for field,value in p.items())
        narrative = escape(f"{kind} for {person} on {e['occurred_at']}. {description}. Source: {uid}.")
        r["text"]={"status":"generated","div":f'<div xmlns="http://www.w3.org/1999/xhtml"><p>{narrative}</p></div>'}
        resources[key]=r
    for key,r in resources.items():
        for field in ("subject","encounter"):
            if field in r:
                target=r[field]["reference"]
                require(target in resources,f"{key}: missing {target}")
                if field=="encounter":
                    require(resources[target]["subject"]==r["subject"],f"{key}: encounter belongs to another patient")
    return resources

def load():
    events=json.loads(SOURCE.read_text(encoding="utf-8"))
    return events,project(events)

if __name__=="__main__":
    try:
        events,resources=load()
    except (ValueError,OSError) as exc:
        raise SystemExit(json.dumps({"error":"projection-failed","detail":str(exc)}))
    out=ROOT/"outputs"
    out.mkdir(exist_ok=True)
    for key,r in resources.items():
        (out/(key.replace("/","-")+".json")).write_text(json.dumps(r,indent=2),encoding="utf-8")
    bundle={"resourceType":"Bundle","type":"collection","entry":[{"fullUrl":BASE+"/"+k,"resource":r} for k,r in resources.items()]}
    (out/"collection.json").write_text(json.dumps(bundle,indent=2),encoding="utf-8")
    print(f"{len(events)} events -> {len(resources)} resources")

