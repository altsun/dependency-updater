"""Exact immutable review-comment policy adoption; no runtime enforcement."""
import hashlib
import itertools
import json
import re
import subprocess
import sys
from pathlib import Path

CFG = {'repo': 'altsun/dependency-updater', 'branch': 'main', 'base': '6967cf2ee8aeaff863b6e9312798314fd176aa2b', 'agent_blob': '95b11eee904ef332fc9e6ab4d157b5f5c7ea3ca4', 'old_pin': '3ed815ae3d55aa405935b203e47987bc19ad6eda', 'snapshot': True, 'old_source_blob': '046dd48a645793299cc22b12fe3aa70aaf0835be', 'new_source_blob': '208ee89e89538c47176f032c5b108a4cda7c667a', 'new_pin': 'c8e697af74d986270fa21459c13625dc611b605c'}
BASE = CFG["base"]
OLD = CFG["old_pin"]
NEW = CFG["new_pin"]
OLD_BLOB = CFG["old_source_blob"]
NEW_BLOB = CFG["new_source_blob"]
AGENT_BLOB = CFG["agent_blob"]
SNAPSHOT = CFG["snapshot"]
PIN_PATH = ".agents/rules/shared/verification.md"
RECEIPT = "verification/shared-rule-review-comment-adoption"
ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {"AGENTS.md", RECEIPT+"/check.py", RECEIPT+"/README.md"}
if SNAPSHOT:
    EXPECTED.add(PIN_PATH)


def token(pin):
    return ("https://github.com/altsun/agent-ops/blob/"+pin+
            "/catalog/rules/core/verification.md").encode("ascii")


def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args])


def get(rev,path):
    raw=git("ls-files","--stage","-z","--",path) if rev=="" else git("ls-tree","-z",rev,"--",path)
    if not raw:
        return None
    return git("show",rev+":"+path)


def oid(data):
    if data is None:
        return None
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data,usedforsecurity=False).hexdigest()


def check(paths,old_agents,agents,prev,snap):
    if paths!=EXPECTED:
        return "paths"
    if oid(old_agents)!=AGENT_BLOB:
        return "old-agents"
    if old_agents.count(token(OLD))!=1 or token(NEW) in old_agents:
        return "old-pin"
    if agents is None or agents.count(token(NEW))!=1 or token(OLD) in agents:
        return "pin"
    # Replace the full verification URL only; old SHA may legitimately be
    # present in other rule URLs (Dependency Updater has three references).
    if agents.replace(token(NEW),token(OLD),1)!=old_agents:
        return "other-agent-guidance"
    if SNAPSHOT:
        if oid(prev)!=OLD_BLOB:
            return "old-snapshot"
        if oid(snap)!=NEW_BLOB:
            return "snapshot"
    elif prev is not None or snap is not None:
        return "unexpected-snapshot"
    return "PASS"


def require(ok,message):
    if not ok:
        raise SystemExit(message)


def verify(paths,old_agents,agents,prev,snap):
    require(check(paths,old_agents,agents,prev,snap)=="PASS","exact adoption mismatch")
    # Literal independent known-answer oracle: every one of six provenance
    # constraints must hold. The model exercises the actual byte checker,
    # not a simulated remote adoption or source-commit authenticity.
    worlds = admitted = fp = fn = 0
    for bits in itertools.product((True,False),repeat=6):
        p=paths if bits[0] else paths|{"unrelated-file"}
        o=old_agents if bits[1] else old_agents+b"\n"
        a=agents if bits[2] else agents.replace(token(NEW),token(OLD))
        if not bits[3]:
            a+=b"\nunrelated guidance\n"
        old=prev if bits[4] else (prev or b"")+b"\n"
        new=snap if bits[5] else (snap or b"")+b"\n"
        expected=bits==(True,True,True,True,True,True)
        actual=check(p,o,a,old,new)=="PASS"
        worlds+=1;admitted+=int(actual);fp+=int(actual and not expected);fn+=int(expected and not actual)
    require((worlds,admitted,fp,fn)==(64,1,0,0),"finite adoption oracle mismatch")
    controls=[
        ("missing-path",paths-{"AGENTS.md"},old_agents,agents,prev,snap,"paths"),
        ("historical-receipt-edit",paths|{"verification/shared-rule-contributor-hold-adoption/README.md"},
         old_agents,agents,prev,snap,"paths"),
        ("drifted-old-agent",paths,old_agents+b"\n",agents,prev,snap,"old-agents"),
        ("stale-pin",paths,old_agents,old_agents,prev,snap,"pin"),
        ("wrong-source-pin",paths,old_agents,agents.replace(token(NEW),token("0"*40)),prev,snap,"pin"),
        ("unrelated-guidance-edit",paths,old_agents,agents+b"\nother guidance",prev,snap,"other-agent-guidance"),
    ]
    # Mutate a separate existing canonical Git/CodeRabbit URL; changing any
    # unrelated rule pin must fail even when its SHA differs from OLD.
    other = re.search(
        rb"https://github\.com/altsun/agent-ops/blob/[0-9a-f]{40}/catalog/rules/core/(?:git|coderabbit)\.md",
        agents,
    )
    require(other is not None,"missing independent other-rule pin witness")
    wrong_other = re.sub(rb"/blob/[0-9a-f]{40}/",b"/blob/"+b"0"*40+b"/",other.group(),count=1)
    controls.append(("wrong-other-rule-pin",paths,old_agents,agents.replace(other.group(),wrong_other,1),
                     prev,snap,"other-agent-guidance"))
    if SNAPSHOT:
        controls.extend([
            ("drifted-old-snapshot",paths,old_agents,agents,prev+b"\n",snap,"old-snapshot"),
            ("wrong-new-snapshot",paths,old_agents,agents,prev,snap+b"\n","snapshot"),
            ("stale-snapshot",paths,old_agents,agents,prev,prev,"snapshot"),
        ])
    else:
        controls.append(("unexpected-snapshot",paths,old_agents,agents,prev,b"unexpected","unexpected-snapshot"))
    for name,p,o,a,old,new,want in controls:
        require(check(p,o,a,old,new)==want,"negative control: "+name)
    return {"worlds":worlds,"admitted":admitted,"fp":fp,"fn":fn,
            "negative":len(controls),"controls":[x[0] for x in controls]}


def main():
    require(__debug__,"Adoption checker requires assertions enabled")
    require(len(sys.argv)<=2,"expected --staged or exact candidate")
    staged=len(sys.argv)==2 and sys.argv[1]=="--staged"
    rev="" if staged else (sys.argv[1] if len(sys.argv)==2 else "HEAD")
    if staged:
        require(git("rev-parse","HEAD").decode().strip()==BASE,"staged base mismatch")
        diff=git("diff","--cached","--name-only","-z",BASE)
    else:
        require(git("rev-parse",rev+"^").decode().strip()==BASE,"candidate base mismatch")
        diff=git("diff","--name-only","-z",BASE,rev)
    paths=set(filter(None,diff.decode().split("\0")))
    for path in (RECEIPT+"/README.md",RECEIPT+"/check.py"):
        require(get(BASE,path) is None,"historical evidence path exists")
    for path in EXPECTED:
        entry=git("ls-files","--stage","-z","--",path) if staged else git("ls-tree","-z",rev,"--",path)
        require(entry.startswith(b"100644 ") and entry.count(b"\0")==1,"candidate path mode mismatch")
        if path in ("AGENTS.md",PIN_PATH):
            require(git("ls-tree","-z",BASE,"--",path).startswith(b"100644 "),"base path mode mismatch")
    old_agents,agents=get(BASE,"AGENTS.md"),get(rev,"AGENTS.md")
    prev,snap=get(BASE,PIN_PATH),get(rev,PIN_PATH)
    result=verify(paths,old_agents,agents,prev,snap)
    result.update({"status":"PASS","base":BASE,"source":NEW,"source_blob":NEW_BLOB,
                   "prior_source":OLD,"snapshot_blob":oid(snap),"agent_blob":oid(agents),
                   "changed_paths":sorted(paths),"limits":"local identity only; verify canonical source externally"})
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    main()
