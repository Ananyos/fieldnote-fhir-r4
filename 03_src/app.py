import json
from datetime import datetime, timezone
from threading import Lock
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException
from evidence import bundle_evidence
from projection import ROOT, BASE, TYPES, load

app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
events, store=load()
source={e["event_uid"]:e for e in events}
audit_file=ROOT/"05_test_results/access.jsonl"
audit_lock=Lock()

def outcome(status,message):
    codes={400:"invalid",401:"login",403:"forbidden",404:"not-found",405:"not-supported"}
    return JSONResponse({"resourceType":"OperationOutcome","issue":[{"severity":"error","code":codes.get(status,"processing"),"diagnostics":message}]},status_code=status,media_type="application/fhir+json")

@app.exception_handler(HTTPException)
async def http_error(request,exc):
    return outcome(exc.status_code,str(exc.detail))

def policy(e):
    return e["purpose"]=="education" and e["consent"]=="allow" and e["security"]=="synthetic"

def event_for(r):
    return source[r["identifier"][0]["value"]]

def visible(r):
    return policy(event_for(r)) and all(policy(event_for(store[r[k]["reference"]])) for k in ("subject","encounter") if k in r)

@app.middleware("http")
async def access(request:Request, call_next):
    path=request.url.path
    if path.startswith(("/fhir/","/explorer/")):
        if request.headers.get("authorization")!="Bearer local-demo":
            response=outcome(401,"A local demo token is required.")
        elif request.headers.get("x-purpose")!="education":
            response=outcome(403,"The requested purpose is outside the education policy.")
        else:
            response=await call_next(request)
        with audit_lock, audit_file.open("a",encoding="utf-8") as f:
            f.write(json.dumps({"utc":datetime.now(timezone.utc).isoformat(),"method":request.method,"route":path,"status":response.status_code})+"\n")
        response.headers["Cache-Control"]="no-store"
        return response
    return await call_next(request)

@app.get("/")
def home():
    return FileResponse(ROOT/"03_src/index.html")

@app.get("/explorer/events")
def timeline():
    return [{"event":event_for(r),"key":key} for key,r in store.items() if visible(r)]

@app.get("/fhir/{kind}/{rid}")
def read(kind:str,rid:str):
    r=store.get(kind+"/"+rid)
    if r is None or not visible(r):
        return outcome(404,"Resource unavailable.")
    return JSONResponse(r,media_type="application/fhir+json")

@app.get("/fhir/{kind}")
def search(kind:str,request:Request):
    params=request.query_params
    if kind not in TYPES[1:] or list(params.keys())!=["patient"] or len(params.getlist("patient"))!=1 or not params["patient"]:
        return outcome(400,"Supply one patient filter for Encounter, Condition or Observation.")
    patient=params["patient"].removeprefix("Patient/")
    entries=[{"fullUrl":str(request.base_url)+"fhir/"+k,"resource":r} for k,r in store.items() if r["resourceType"]==kind and r["subject"]["reference"]=="Patient/"+patient and visible(r)]
    result={"resourceType":"Bundle","type":"searchset","total":len(entries),"link":[{"relation":"self","url":str(request.url)}]}
    if entries:
        result["entry"]=entries
    return JSONResponse(result,media_type="application/fhir+json")


@app.get("/explorer/validation")
def validation():
    return bundle_evidence(ROOT)

@app.get("/explorer.js")
def explorer_script():
    return FileResponse(ROOT/"03_src/explorer.js",media_type="text/javascript")
