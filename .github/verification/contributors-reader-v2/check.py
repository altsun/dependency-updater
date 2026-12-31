"""Reuse historical consumer grammar + final pinned V2 worker in offline fixtures."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
V1=ROOT/".github/verification/contributors-reader-pilot/check.py"
ENROLL=ROOT/".github/verification/contributors-readme-enrollment/check.py"
OLD="e78d4afa5bad00c66084618d3064b1e4378ebb45"
PIN="445ba5f6391b2b68cd7139c2cbb2a332efea9c02"
BASE="7bcd27956a57bc6dc9f66526c7f3a78ad992d48f"
WORKFLOW=".github/workflows/contributors-reader-pilot.yml"
CHANGED={"README.md",WORKFLOW}
ADDED={".github/verification/contributors-readme-enrollment/"+p for p in ("README.md","check.py","evidence.json")}
ADDED|={".github/verification/contributors-reader-v2/"+p for p in ("README.md","check.py","evidence.json")}
WORKFLOW_SHA="a3551efb42169d1c3b55f227460c13de8fc93113224842134654ba5c799a2c28"
WORKFLOW_BLOB="76359581c8e52a57b2cb89cfb6e23d004327c769"
LEGACY=b"ghs_fixture_only_synthetic_0000"
DOTTED=b"synthetic."+b"A"*500+b".-fixture"+b"Z"


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def need(ok,msg):
    if not ok:raise RuntimeError(msg)


def workflow_proof(v1,enroll,central):
    # Historical checker remains unchanged as a narrowly scoped receipt.
    # Reuse its exact grammar, semantic mutation and byte controls, changing
    # only expected pin/digest and the genuinely different tree scope.
    old=enroll.git(ROOT,"show",BASE+":"+WORKFLOW)
    current=v1.git_bytes(WORKFLOW)
    need(old.count(OLD.encode())==4 and current==old.replace(OLD.encode(),PIN.encode())
         and v1.blob(current)==WORKFLOW_BLOB,"exact four pin replacements")
    template=v1.git_bytes(v1.TEMPLATE)
    need(template==(central/"verification/contributors-reader-pilot/manual-workflow.yml.example").read_bytes(),
         "final central template unchanged")
    for path in CHANGED:
        p=ROOT/path;need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),"ordinary changed file")
    v1.BASE=BASE;v1.PIN=PIN;v1.WORKFLOW_SHA256=WORKFLOW_SHA;v1.EXPECTED_ADDITIONS=ADDED
    def scope(original,candidate):
        v1.need(set(candidate)==set(original)|ADDED and not (set(original)&ADDED),"exact_scope")
        v1.need(all(candidate[k]==v for k,v in original.items() if k not in CHANGED),"prior_blob_drift")
        v1.need(all(candidate[k][0]=="100644" for k in ADDED|CHANGED),"added_mode")
        v1.need(all(candidate[k][1]!=original[k][1] for k in CHANGED),"changed_identity")
        v1.need(candidate["README.md"][1]=="cd20aa656fe0ad4032855145d73f1baa5bed0547"
                and candidate[WORKFLOW][1]==WORKFLOW_BLOB,"changed_identity")
        return len(original)-len(CHANGED)
    v1.scope=scope
    with contextlib.redirect_stdout(io.StringIO()) as out:v1.check()
    result=json.loads(out.getvalue())
    need(result["worlds"]==512 and result["admitted"]==1 and result["FP"]==result["FN"]==0
         and result["workflow_mutants_killed"]==25 and result["central_pin"]==PIN,"reused exact policy")
    # Additional mixed and wholly stale pin controls, not relying on hash only.
    for wrong in (current.replace(PIN.encode(),OLD.encode(),1),old):
        try:v1.exact(template,wrong)
        except v1.Hold as error:need(str(error)=="central_pin_and_bytes","wrong pin reason")
        else:raise RuntimeError("stale pin admitted")
    result["v2_installed_remotely"]=result.pop("workflow_installed_remotely")
    return result


def worker(q,mods,enroll,raw,token,new=False,expect_hold=False):
    planner,transport,p2,ns=mods
    sha,entries=enroll.transcript(raw,new=new)
    env={**q.FIXED,"GITHUB_SHA":sha,"GITHUB_WORKFLOW_SHA":sha,"PILOT_CENTRAL_SHA":PIN,"GITHUB_RUN_ID":"123"}
    ex=enroll.Exchange(entries)
    captured=[]
    original_plan=planner.plan_from_reader
    def observe(*args,**kwargs):
        result=original_plan(*args,**kwargs);captured.append((result[1],result[2]));return result
    def wire(instance,route,timeout,cap):
        need(instance._token.encode("ascii")==token,"exact fictional opaque input")
        return ex(route,timeout,cap)
    # Actual worker, constructor, bounded reader, planner and receipt. Only
    # the transport exchange is a trusted synthetic transcript.
    with patch.object(q,"modules",return_value=mods),patch.object(transport.HttpsGet,"__call__",wire),patch.object(planner,"plan_from_reader",observe),contextlib.redirect_stdout(io.StringIO()) as out:
        rc=q.main(["--worker"],env,io.BytesIO(token))
    text=out.getvalue();result=json.loads(text)
    need(token.decode("ascii") not in text and result["writer_authority"] is False
         and result["permission_verified"] is False,"receipt privacy/no inferred authority")
    if expect_hold:
        need(rc==1 and result=={"status":"HOLD","evidence":"NO_ACCEPTED_RECEIPT","writer_authority":False,
             "permission_verified":False,"actual_provider_calls":"UNKNOWN","diagnostic_schema":"contributors-pilot-hold-v1",
             "failure_stage":"WORKER_OBSERVE"} and captured==[],"original worker refusal")
        return
    literal=raw.replace(enroll.START+b"\n"+enroll.END,enroll.START+b"\n"+enroll.NEW_LINE+b"\n"+enroll.END)
    expected={"README.md":literal} if new else {}
    need(rc==0 and result["status"]==("PROPOSAL_ONLY" if new else "NO_CHANGE")
         and result["central_sha"]==PIN and result["read_count"]==len(ex.calls)==len(entries)
         and captured==[({"README.md":raw},expected)],"actual V2 worker result and exact bytes")


def main():
    central=Path(sys.argv[1]).resolve()
    v1=load("historical_scope",V1);enroll=load("enrollment",ENROLL)
    need(enroll.git(central,"rev-parse","HEAD").decode().strip()==PIN,"exact final central checkout")
    enroll.CENTRAL=PIN
    enroll.SOURCE_BLOBS["scripts/run-contributors-reader-pilot.py"]="cdc37db2fcc40b028642774f232d4db046466c3d"
    for p,want in enroll.SOURCE_BLOBS.items():
        need(enroll.blob((central/p).read_bytes())==want,"exact central raw bytes")
    workflow=workflow_proof(v1,enroll,central)
    # Run prior enrollment's complete bounded matrix under final reader
    # source using the same exact external pinned planner blobs.
    old=sys.argv
    try:
        sys.argv=[old[0],str(central)]
        with contextlib.redirect_stdout(io.StringIO()) as out:enroll.main()
        e=json.loads(out.getvalue())
    finally:sys.argv=old
    need(e["worlds"]==64 and e["FP"]==e["FN"]==0,"enrollment matrix")
    q=enroll.module(central/"scripts/run-contributors-reader-pilot.py");mods=q.modules()
    raw=enroll.git(ROOT,"show",":README.md");original=enroll.git(ROOT,"show",BASE+":README.md")
    need(len(DOTTED)==520 and len(LEGACY)<512,"literal synthetic length")
    for token in (LEGACY,DOTTED):
        worker(q,mods,enroll,raw,token)
        worker(q,mods,enroll,raw,token,new=True)
        worker(q,mods,enroll,original,token,expect_hold=True)
    env={**q.FIXED,"GITHUB_SHA":"a"*40,"GITHUB_WORKFLOW_SHA":"a"*40,"PILOT_CENTRAL_SHA":PIN,"GITHUB_RUN_ID":"123"}
    negative=0
    for token,context,stage in ((b"bad token",env,"TOKEN_FORMAT"),(b"A"*4097,env,"TOKEN_FORMAT"),
                                (DOTTED,{**env,"GITHUB_ACTOR_ID":"1"},"CONTEXT")):
        with patch.object(q,"modules",side_effect=RuntimeError("unexpected module")) as loader,contextlib.redirect_stdout(io.StringIO()) as out:
            rc=q.main(["--worker"],context,io.BytesIO(token))
        r=json.loads(out.getvalue())
        need(rc==1 and loader.call_count==0 and r["failure_stage"]==stage and r["actual_provider_calls"]=="UNKNOWN"
             and r["writer_authority"] is False and r["permission_verified"] is False and token.decode() not in out.getvalue(),"negative entry before transport")
        negative+=1
    print(json.dumps({"workflow":workflow,"enrollment":e,"worker_mocked_NO_CHANGE":2,
          "worker_mocked_PROPOSAL_ONLY":2,"worker_original_HOLD":2,"worker_preload_negatives":negative,
          "additional_stale_pin_negatives":2,"actual_provider_calls":0},sort_keys=True))


if __name__=="__main__":main()
