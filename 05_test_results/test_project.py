import copy
import hashlib
import json
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"03_src"))
import app as service
from projection import SOURCE, load, project, ProjectionError
from fastapi.testclient import TestClient

client=TestClient(service.app)
auth={"Authorization":"Bearer local-demo","X-Purpose":"education"}

@pytest.fixture(autouse=True)
def isolated_audit(tmp_path,monkeypatch):
    monkeypatch.setattr(service,"audit_file",tmp_path/"audit.jsonl")

def test_counts_and_lineage():
    events,rs=load()
    assert [sum(x["resourceType"]==k for x in rs.values()) for k in service.TYPES]==[2,4,4,10]
    assert {r["identifier"][0]["value"] for r in rs.values()}=={e["event_uid"] for e in events}

def test_immutable_repeatable():
    digest=hashlib.sha256(SOURCE.read_bytes()).digest()
    events,first=load()
    original=copy.deepcopy(events)
    assert project(list(reversed(events)))==first and events==original
    assert digest==hashlib.sha256(SOURCE.read_bytes()).digest()

def test_reference_values():
    _,rs=load()
    r=rs["Observation/evt-004"]
    assert r["subject"]["reference"]=="Patient/demo-01" and r["encounter"]["reference"]=="Encounter/evt-002"
    assert [(c["code"]["coding"][0]["code"],c["valueQuantity"]["value"],c["valueQuantity"]["code"]) for c in r["component"]]==[("8480-6",127,"mm[Hg]"),("8462-4",79,"mm[Hg]")]

@pytest.mark.parametrize("field,value",[("status",None),("code","UNKNOWN"),("unit","mg/dL"),("encounter","absent"),("encounter","evt-012"),("systolic",[120])])
def test_invalid_payload(field,value):
    events,_=load()
    events[3]["payload"][field]=value
    with pytest.raises(ProjectionError): project(events)

def test_wrong_type():
    events,_=load()
    events[0]["resource_type"]="Procedure"
    with pytest.raises(ProjectionError): project(events)

def test_missing_required():
    events,_=load()
    del events[3]["payload"]["status"]
    with pytest.raises(ProjectionError): project(events)

@pytest.mark.parametrize("headers,status",[({},401),(dict(auth,**{"X-Purpose":"research"}),403),(auth,200)])
def test_access_and_audit(headers,status):
    response=client.get("/fhir/Patient/demo-01",headers=headers)
    assert response.status_code==status
    assert json.loads(service.audit_file.read_text())["status"]==status
    if status!=200: assert response.json()["resourceType"]=="OperationOutcome"

def test_search():
    data=client.get("/fhir/Observation?patient=demo-01",headers=auth).json()
    assert data["type"]=="searchset" and data["total"]==5
    assert all(i["resource"]["subject"]["reference"]=="Patient/demo-01" for i in data["entry"])

def test_missing_and_empty():
    assert client.get("/fhir/Patient/missing",headers=auth).status_code==404
    assert client.get("/fhir/Observation?patient=missing",headers=auth).json()["total"]==0

def test_consent(monkeypatch):
    monkeypatch.setitem(service.source["evt-001"],"consent","deny")
    assert client.get("/fhir/Observation?patient=demo-01",headers=auth).json()["total"]==0
    assert all(x["event"]["person_uid"]!="demo-01" for x in client.get("/explorer/events",headers=auth).json())

def test_write_and_bad_filter():
    assert client.post("/fhir/Patient/demo-01",headers=auth).status_code==405
    assert client.get("/fhir/Observation?foo=1",headers=auth).status_code==400

def test_bundle_evidence_is_governed():
    assert client.get("/explorer/validation").status_code == 401
    report=client.get("/explorer/validation", headers=auth).json()
    assert report["state"]=="matched" and report["counts"]["warning"]==32

def test_evidence_changes_and_missing_files(tmp_path):
    import shutil
    from evidence import bundle_evidence
    for path in ("05_test_results/validated-release.json","05_test_results/validator.json","outputs/collection.json"):
        dest=tmp_path/path
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(service.ROOT/path,dest)
    (tmp_path/"outputs/collection.json").write_text("{}")
    assert bundle_evidence(tmp_path)["state"]=="changed"
    (tmp_path/"05_test_results/validator.json").write_text("{}")
    assert bundle_evidence(tmp_path)["state"]=="unavailable"
    (tmp_path/"05_test_results/validator.json").unlink()
    assert bundle_evidence(tmp_path)["state"]=="unavailable"
