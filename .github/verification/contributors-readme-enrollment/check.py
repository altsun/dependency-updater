"""L3 bounded synthetic planner enrollment; external public pinned source only."""
import base64
import copy
import hashlib
import importlib.util
import json
from itertools import product
from pathlib import Path
import subprocess
import sys
import types
from urllib.parse import urlencode
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
BASE="7bcd27956a57bc6dc9f66526c7f3a78ad992d48f"
CENTRAL="e78d4afa5bad00c66084618d3064b1e4378ebb45"
REPO="altsun/dependency-updater"
RID=1385635242
OLD_ID=232590514
NEW_ID=9000000008
START=b"<!-- agent-ops:contributors:start -->"
END=b"<!-- agent-ops:contributors:end -->"
ACK=b"<!-- agent-ops:contributors:acknowledged-ids=232590514 -->"
APPEND=b"\n"+ACK+b"\n"+START+b"\n"+END+b"\n"
NEW_LINE=b"- [@FixtureNew](https://github.com/FixtureNew) ([#99](https://github.com/altsun/dependency-updater/pull/99)) <!-- contributor-id:9000000008 -->"
OLD_LINE=b"- [@anushkasingh-commits](https://github.com/anushkasingh-commits) - ki\xe1\xbb\x83m th\xe1\xbb\xad th\xe1\xbb\xa9 t\xe1\xbb\xb1 \xc6\xb0u ti\xc3\xaan phi\xc3\xaan b\xe1\xba\xa3n SemVer prerelease ([#5](https://github.com/altsun/dependency-updater/pull/5))."
SOURCE_BLOBS={"scripts/run-contributors-reader-pilot.py":"1be7b5cc06531e546c1b2a32c7ecf38d92fd5b93",
              "scripts/plan-contributors-readme.py":"31dcc9bdd2a4127e7c9d271187b67e00fc88ef28",
              "scripts/read-contributors-transport.py":"6b04d103fddfc9755c1633ae9e4b6ba8eb032d72",
              "scripts/preview-contributors-reader-p2.py":"56c0293c7968a3ebfb4bae2864b3f8ed00571015",
              ".github/workflows/contributors-readme.yml":"86653ca430f0d792d247169bb8cb61863900aadd"}


def need(ok,msg):
    if not ok:raise RuntimeError(msg)


def blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()


def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args])


def module(path):
    spec=importlib.util.spec_from_file_location("pinned_reader",path)
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj


def row(n,uid,login,typ="User",merged=True):
    return {"id":8000000000+n,"number":n,"state":"closed",
            "base":{"ref":"main","repo":{"id":RID}},
            "merged_at":"2026-12-28T05:37:29Z" if merged else None,
            "user":{"id":uid,"login":login,"type":typ}}


def transcript(raw,*,new=False,old=True,duplicate=False,drift=False,competing=False,branch=False):
    # Offline fictional metadata, only historical public PR#5 identity is real.
    # SHA values represent the fictional candidate; no provider data call.
    sha="a"*40;tree="b"*40
    root="/repos/"+REPO
    meta={"full_name":REPO,"id":RID,"owner":{"id":23631165},"private":False,
          "archived":False,"disabled":False,"fork":False,"default_branch":"main"}
    ref={"ref":"refs/heads/main","object":{"type":"commit","sha":sha}}
    match={"ref":"refs/heads/main","node_id":"fixture_main",
           "url":"https://api.github.com/repos/"+REPO+"/git/refs/heads/main",
           "object":{"type":"commit","sha":sha,"url":"https://api.github.com/repos/"+REPO+"/git/commits/"+sha}}
    target="automation/contributors-readme"
    target_row={"ref":"refs/heads/"+target,"node_id":"fixture_target",
           "url":"https://api.github.com/repos/"+REPO+"/git/refs/heads/"+target,
           "object":{"type":"commit","sha":sha,"url":"https://api.github.com/repos/"+REPO+"/git/commits/"+sha}}
    rows=[row(1,23631165,"FixtureOwner")]
    if old:rows.append(row(5,OLD_ID,"anushkasingh-commits"))
    if new:rows.append(row(99,NEW_ID,"FixtureNew"))
    if duplicate:rows.append(copy.deepcopy(rows[-1]))
    entries=[]
    def add(route,value):
        entries.append((root+route,copy.deepcopy(value)))
    def pulls(state):
        return "/pulls?"+urlencode({"state":state,"base":"main","sort":"created","direction":"asc","per_page":"100","page":"1"})
    add("",meta);add("/git/matching-refs/heads/main",[match])
    add("",meta);add("/git/ref/heads/main",ref)
    add(pulls("closed"),rows)
    add(pulls("closed"),rows+[row(98,9000000009,"FixtureDrift")] if drift else rows)
    add("/git/commits/"+sha,{"sha":sha,"tree":{"sha":tree}})
    add("/git/trees/"+tree,{"sha":tree,"truncated":False,"tree":[{"path":"README.md","type":"blob","mode":"100644","sha":blob(raw)}]})
    add("/contents/README.md?ref="+sha,{"type":"file","path":"README.md","encoding":"base64","sha":blob(raw),"size":len(raw),"content":base64.b64encode(raw).decode()})
    add("/git/ref/heads/main",ref)
    if new:
        open_row={"id":901,"number":100,"state":"open","head":{"ref":target,"sha":"c"*40,"repo":{"id":RID}},"base":{"ref":"main","sha":sha,"repo":{"id":RID}}}
        add(pulls("open"),[open_row] if competing else [])
        add("/git/matching-refs/heads/main",[match])
        add("/git/matching-refs/heads/"+target,[target_row] if branch else [])
        add("/git/matching-refs/heads/"+target,[target_row] if branch else [])
        add("/git/matching-refs/heads/main",[match])
        add("/git/ref/heads/main",ref)
    add("",meta);add("/git/ref/heads/main",ref)
    # run_plan repeats known default and final metadata after planner finish.
    entries += [(root+"/git/matching-refs/heads/main",[match]),(root,meta),(root+"/git/ref/heads/main",ref)]
    return sha,entries


class Exchange:
    def __init__(self,entries):self.entries=entries;self.calls=[]
    def __call__(self,route,timeout,cap):
        n=len(self.calls);self.calls.append(route)
        need(n<len(self.entries) and self.entries[n][0]==route,"fixture route mismatch")
        raw=json.dumps(self.entries[n][1]).encode()
        return 200,[("Content-Type","application/json"),("Content-Length",str(len(raw)))],raw


def run(q,mods,raw,*,expected_changes=None,**options):
    planner,transport,p2,ns=mods
    sha,entries=transcript(raw,**options)
    env={**q.FIXED,"GITHUB_SHA":sha,"GITHUB_WORKFLOW_SHA":sha,"PILOT_CENTRAL_SHA":CENTRAL,"GITHUB_RUN_ID":"123"}
    scope,binding=q.context(env);ex=Exchange(entries)
    if expected_changes is None:
        receipt=q.run_plan(planner,transport,p2,ns,scope,binding,ex,synthetic=True)
    else:
        original_plan=planner.plan_from_reader
        observed=[]
        def witness(*args,**kwargs):
            result=original_plan(*args,**kwargs)
            observed.append((result[1],result[2]))
            return result
        # Observe actual planner outputs without changing its decisions.
        with patch.object(planner,"plan_from_reader",witness):
            receipt=q.run_plan(planner,transport,p2,ns,scope,binding,ex,synthetic=True)
        need(observed==[({"README.md":raw},expected_changes)],"actual exact planner bytes")
    need(len(ex.calls)==len(entries) and receipt["read_count"]==len(entries),"complete transcript")
    return receipt


def hold(q,mods,raw,**opts):
    planner,transport,p2,ns=mods
    try:run(q,mods,raw,**opts)
    except (q.Hold,planner.Hold,transport.Hold,p2.Hold) as error:return str(error)
    return None


def validate_enrollment(original,candidate):
    need(candidate==original+APPEND and original.count(OLD_LINE)==1
         and candidate.count(OLD_LINE)==1,"exact manual credit bytes")


def main():
    central=Path(sys.argv[1]).resolve()
    need(git(central,"rev-parse","HEAD").decode().strip()==CENTRAL,"exact pinned central checkout")
    for path,want in SOURCE_BLOBS.items():
        need(blob((central/path).read_bytes())==want,"pinned source bytes "+path)
    q=module(central/"scripts/run-contributors-reader-pilot.py")
    mods=q.modules();planner,transport,p2,ns=mods
    original=git(ROOT,"show",BASE+":README.md")
    candidate=git(ROOT,"show",":README.md")
    need(blob(original)=="e8c5cfb4a854432d8f191b2dcf8c00472aa3e0f2","exact original")
    validate_enrollment(original,candidate)
    need(hold(q,mods,original)=="missing_or_duplicate_ack_marker","actual original deterministic refusal")
    receipt=run(q,mods,candidate,expected_changes={})
    need(receipt["status"]=="NO_CHANGE" and receipt["change_count"]==0 and receipt["eligible_contributors"]==1,"historical author acknowledged")
    literal=original+b"\n"+ACK+b"\n"+START+b"\n"+NEW_LINE+b"\n"+END+b"\n"
    receipt=run(q,mods,candidate,new=True,expected_changes={"README.md":literal})
    need(receipt["status"]=="PROPOSAL_ONLY" and receipt["change_count"]==1 and receipt["eligible_contributors"]==2,"new synthetic contributor")
    # Actual pinned pure function renders exactly the literal new line, preserves
    # the complete prior bytes outside the opted-in generated block.
    authors={OLD_ID:("anushkasingh-commits",5),NEW_ID:("FixtureNew",99)}
    new=ns["update"](candidate,ns["render"](REPO,ns["acknowledged"](candidate,authors)))
    need(new==literal and new.count(OLD_LINE)==1 and new.count(NEW_LINE)==1 and b"contributor-id:232590514" not in new,"literal exact byte oracle")
    # 64 states: independent contract; any missing historical evidence,
    # duplicate PR, drift, competing generated PR or branch on changed path holds.
    worlds=fp=fn=0
    for old,new,dupe,drift,competing,branch in product((False,True),repeat=6):
        want=old and not dupe and not drift and (not new or not competing and not branch)
        got=hold(q,mods,candidate,old=old,new=new,duplicate=dupe,drift=drift,competing=competing,branch=branch) is None
        fp+=int(got and not want);fn+=int(want and not got);worlds+=1
    need(worlds==64 and fp==fn==0,"bounded truth table")
    for bad in (candidate.replace(ACK,b""),candidate.replace(ACK,ACK+b"\n"+ACK),candidate.replace(START,b""),candidate.replace(END,b""),candidate.replace(b"232590514",b"9000000008"),candidate.replace(START+b"\n"+END,END+b"\n"+START)):
        need(hold(q,mods,bad) is not None,"malformed marker accepted")
    # Mutate actual candidate bytes, not a duplicate implementation: detect
    # altered history, absent ack, duplicate markers and visible old duplicate.
    mutants=(candidate.replace(OLD_LINE,b"changed historical credit"),candidate.replace(ACK,b""),candidate.replace(END,END+b"\n"+END),candidate.replace(START+b"\n"+END,START+b"\n"+b"- duplicated old credit"+b"\n"+END))
    for changed in mutants:
        try:validate_enrollment(original,changed)
        except RuntimeError as error:need(str(error)=="exact manual credit bytes","wrong mutation failure")
        else:raise RuntimeError("candidate mutation survived exact byte oracle")
    print(json.dumps({"worlds":worlds,"FP":fp,"FN":fn,"original_marker_refusal":1,
          "historical_NO_CHANGE":1,"new_PROPOSAL_ONLY":1,"literal_byte_controls":1,
          "marker_negative_controls":6,"candidate_mutants_detected":len(mutants),
          "actual_provider_calls":0,"candidate_blob":blob(candidate)},sort_keys=True))


if __name__=="__main__":main()
