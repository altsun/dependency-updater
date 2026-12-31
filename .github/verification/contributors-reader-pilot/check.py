"""Independent literal verifier for exact pinned, dormant-until-merge caller."""
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
import yaml

ROOT=Path(__file__).resolve().parents[3]
HERE=".github/verification/contributors-reader-pilot/"
WORKFLOW=".github/workflows/contributors-reader-pilot.yml"
TEMPLATE=HERE+"central-template.yml.example"
PIN="e78d4afa5bad00c66084618d3064b1e4378ebb45"
BASE="9ce20594959f20af929b9d8e1d837dc500035428"
EXPECTED_ADDITIONS={WORKFLOW,TEMPLATE,HERE+"check.py",HERE+"README.md",HERE+"evidence.json"}
TEMPLATE_BLOB="95f7682375d4ad239c5f871029b8f40cceb1d923"
TEMPLATE_SHA256="785e2a66f49ff03614abfeab18a2642862be27efff9b7fb5d4bca249cb7033d2"
WORKFLOW_SHA256="aad95dee8df0d8ab031872371dfacdcb8f1bb65ab9d07931139d131538cda8d4"
PLACEHOLDER=b"__REVIEWED_CENTRAL_COMMIT_SHA__"
CONFIRM="approved-one-read-only-observation"
REPO="altsun/dependency-updater"
# Independent normative conditions; parse actual supported exact syntax below.
CONDITIONS={"github.repository":REPO,"github.repository_id":1385635242,
    "github.repository_owner_id":23631165,"github.actor":"altsun",
    "github.triggering_actor":"altsun","github.ref":"refs/heads/main",
    "github.run_attempt":1,"inputs.confirm":CONFIRM}


class Hold(ValueError):
    pass


def need(ok,why):
    if not ok:raise Hold(why)


def git_bytes(path):
    # Read staged/current-index Git blob exact bytes, no command or route from
    # workflow content; proof applies to index/authorized revision.
    raw=subprocess.check_output(["git","-C",str(ROOT),"show",":"+path])
    work=(ROOT/path).read_bytes()
    # CRLF checkout conversion only; never normalize the Git blob or mixed text.
    if b"\r" in work:
        need(b"\r" not in work.replace(b"\r\n",b"") and b"\n" not in work.replace(b"\r\n",b""),"working_tree_line_endings")
        work=work.replace(b"\r\n",b"\n")
    need(raw==work,"index_worktree_drift")
    return raw


def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def exact(template,workflow):
    need(blob(template)==TEMPLATE_BLOB and hashlib.sha256(template).hexdigest()==TEMPLATE_SHA256,"central_template_identity")
    need(template.count(PLACEHOLDER)==4 and workflow==template.replace(PLACEHOLDER,PIN.encode())
         and PLACEHOLDER not in workflow and hashlib.sha256(workflow).hexdigest()==WORKFLOW_SHA256,"central_pin_and_bytes")


class Strict(yaml.BaseLoader):
    pass


def mapping(loader,node):
    out={}
    for key,value in node.value:
        k=loader.construct_object(key)
        need(type(k) is str and k not in out,"duplicate_yaml_key")
        out[k]=loader.construct_object(value)
    return out


Strict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)


def parse_if(text):
    # Deliberately narrow grammar; every predicate exactly once, no OR,
    # functions, expression interpolation, dynamic binding or omitted guards.
    need(type(text) is str,"admission")
    clauses=text.split(" && ")
    got={}
    for clause in clauses:
        m=re.fullmatch(r"([a-z_.]+) == (?:'([A-Za-z0-9_./-]+)'|([1-9][0-9]*))",clause)
        need(m is not None,"admission")
        key=m.group(1)
        need(key not in got,"admission")
        got[key]=m.group(2) if m.group(2) is not None else int(m.group(3))
    need(got==CONDITIONS and len(clauses)==8,"admission")
    return got


def shape(raw):
    doc=yaml.load(raw,Loader=Strict)
    need(type(doc) is dict and set(doc)=={"name","on","permissions","concurrency","jobs"}
         and doc["name"]=="contributors-reader-pilot","top_level")
    need(doc["on"]=={"workflow_dispatch":{"inputs":{"confirm":{
        "description":"Owner-approved one read-only observation; no writer.",
        "required":"true","type":"string"}}}},"manual_only")
    need(doc["permissions"]=={"contents":"read","pull-requests":"read"},"read_permissions")
    need(doc["concurrency"]=={"group":"contributors-reader-pilot-single-repo","cancel-in-progress":"false"},
         "concurrency")
    need(set(doc["jobs"])=={"observe"},"single_job")
    job=doc["jobs"]["observe"]
    need(set(job)=={"if","runs-on","timeout-minutes","steps"} and job["runs-on"]=="ubuntu-latest"
         and job["timeout-minutes"]=="3" and len(job["steps"])==3,"bounded_job")
    parsed=parse_if(job["if"])
    checkout,pre,observe=job["steps"]
    need(set(checkout)=={"name","uses","with"} and checkout["uses"]=="actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
         and checkout["with"]=={"repository":"altsun/agent-ops","ref":PIN,"path":"pilot-source",
                                "persist-credentials":"false","fetch-depth":"1"},"checkout_pin")
    debug='test -z "${RUNNER_DEBUG:-}${ACTIONS_STEP_DEBUG:-}${ACTIONS_RUNNER_DEBUG:-}"'
    pin='test "$(git -C pilot-source rev-parse HEAD)" = "'+PIN+'"'
    clean='test "$(git -C pilot-source status --porcelain)" = ""'
    before=["set -euo pipefail",debug,pin,clean]
    need(set(pre)=={"name","shell","run"} and pre["shell"]=="bash" and pre["run"]=="\n".join(before)+"\n","preflight")
    # Exact private shell-builtin stdin seam, independently specify literal
    # forwarding order/grouping; no extra shell/argv/env/logging allowed.
    groups=[
        "GITHUB_ACTIONS RUNNER_ENVIRONMENT",
        "GITHUB_EVENT_NAME GITHUB_REPOSITORY",
        "GITHUB_REPOSITORY_ID GITHUB_REPOSITORY_OWNER",
        "GITHUB_REPOSITORY_OWNER_ID GITHUB_ACTOR",
        "GITHUB_ACTOR_ID GITHUB_TRIGGERING_ACTOR",
        "GITHUB_REF GITHUB_REF_TYPE GITHUB_WORKFLOW_REF",
        "GITHUB_RUN_ATTEMPT GITHUB_SERVER_URL",
        "GITHUB_API_URL GITHUB_SHA GITHUB_WORKFLOW_SHA",
        "GITHUB_RUN_ID PILOT_CONFIRM",
    ]
    slash=" "+chr(92)
    after=["set -euo pipefail","set +x",debug,pin,clean,
           "printf '%s' \"$PILOT_READ_TOKEN\" | env -i"+slash]
    for group in groups:
        after.append("  "+" ".join(k+'="$'+k+'"' for k in group.split())+slash)
    after.extend(['  PILOT_CENTRAL_SHA="'+PIN+'"'+slash,
                  "  /usr/bin/python3 -I -B pilot-source/scripts/run-contributors-reader-pilot.py --manual"])
    need(set(observe)=={"name","shell","env","run"} and observe["shell"]=="bash"
         and observe["env"]=={"PILOT_READ_TOKEN":"${{ github.token }}","PILOT_CONFIRM":"${{ inputs.confirm }}"}
         and observe["run"]=="\n".join(after)+"\n","token_seam")
    return parsed


def entries(base):
    args=["ls-tree","-r","-z",BASE] if base else ["ls-files","--stage","-z"]
    raw=subprocess.check_output(["git","-C",str(ROOT),*args])
    out={}
    for part in raw.split(b"\0"):
        if not part:continue
        left,path=part.split(b"\t",1)
        v=left.decode("ascii").split()
        name=path.decode("utf-8")
        need(name not in out and len(v)==3,"tree_identity")
        if base:
            mode,kind,sha=v
            need(kind=="blob","tree_kind")
        else:
            mode,sha,stage=v
            need(stage=="0","index_stage")
        out[name]=(mode,sha)
    return out


def scope(original,candidate):
    need(set(candidate)==set(original)|EXPECTED_ADDITIONS and not (set(original)&EXPECTED_ADDITIONS),"exact_scope")
    need(all(candidate[k]==v for k,v in original.items()),"prior_blob_drift")
    need(all(candidate[k][0]=="100644" for k in EXPECTED_ADDITIONS),"added_mode")
    return len(original)


def check():
    original,candidate=entries(True),entries(False)
    original_count=scope(original,candidate)
    for path in EXPECTED_ADDITIONS:
        f=ROOT/path
        need(not f.is_symlink() and f.is_file() and f.resolve().is_relative_to(ROOT),"ordinary_added_file")
    need(not subprocess.check_output(["git","-C",str(ROOT),"ls-files","--others","--exclude-standard","-z"]),"untracked_scope")
    scope_negatives=0
    for case,why in (("extra","exact_scope"),("missing","exact_scope"),("rules","prior_blob_drift"),("mode","added_mode")):
        bad=dict(candidate)
        if case=="extra":bad["synthetic-unrelated.txt"]=("100644","b"*40)
        elif case=="missing":del bad["AGENTS.md"]
        elif case=="rules":bad[".agents/rules/shared/verification.md"]=("100644","b"*40)
        else:bad[WORKFLOW]=("100755",bad[WORKFLOW][1])
        try:scope(original,bad)
        except Hold as exc:need(str(exc)==why,"wrong_scope_negative")
        else:raise Hold("scope_negative_survived")
        scope_negatives+=1
    template=git_bytes(TEMPLATE)
    workflow=git_bytes(WORKFLOW)
    exact(template,workflow)
    condition=shape(workflow)
    # Independent policy oracle: one admitted event and exact all-eight
    # facts. Evaluate the real parsed predicate on each bounded observation.
    other={"github.repository":"altsun/forklens","github.repository_id":1,
           "github.repository_owner_id":1,"github.actor":"other",
           "github.triggering_actor":"other","github.ref":"refs/heads/other",
           "github.run_attempt":2,"inputs.confirm":"no"}
    worlds=admitted=fp=fn=0
    for event in ("workflow_dispatch","schedule"):
        for flags in itertools.product((False,True),repeat=8):
            observed={k:other[k] if bit else value for (k,value),bit in zip(CONDITIONS.items(),flags)}
            expected=event=="workflow_dispatch" and not any(flags)
            got=event=="workflow_dispatch" and all(type(observed[k]) is type(v) and observed[k]==v for k,v in condition.items())
            fp+=int(got and not expected);fn+=int(expected and not got);admitted+=int(got);worlds+=1
    need(worlds==512 and admitted==1 and fp==fn==0,"bounded_admission_oracle")
    text=workflow.decode("utf-8")
    # Mutate actual YAML source and pass through semantic structure checker
    # separately from byte identity, so negatives target their own invariant.
    cases=[
        ("workflow_dispatch:","schedule:","manual_only"),
        ("contents: read","contents: write","read_permissions"),
        ("pull-requests: read","pull-requests: write","read_permissions"),
        ("contents: read","contents: read\n  contents: write","duplicate_yaml_key"),
        ("cancel-in-progress: false","cancel-in-progress: true","concurrency"),
        ("timeout-minutes: 3","timeout-minutes: 30","bounded_job"),
        ("github.actor == 'altsun' &&\n      ","","admission"),
        ("github.triggering_actor == 'altsun' &&\n      ","","admission"),
        ("github.repository_id == 1385635242","github.repository_id == 1","admission"),
        ("github.repository_owner_id == 23631165","github.repository_owner_id == 1","admission"),
        ("github.ref == 'refs/heads/main'","github.ref == 'refs/heads/other'","admission"),
        ("github.run_attempt == 1","github.run_attempt == 2","admission"),
        ("inputs.confirm == '"+CONFIRM+"'","inputs.confirm == 'yes'","admission"),
        ("required: true","required: false","manual_only"),
        ("persist-credentials: false","persist-credentials: true","checkout_pin"),
        ("ref: "+PIN,"ref: main","checkout_pin"),
        ('          test "$(git -C pilot-source rev-parse HEAD)" = "'+PIN+'"\n',"","preflight"),
        ('          test "$(git -C pilot-source status --porcelain)" = ""\n',"","preflight"),
        ('          test -z "${RUNNER_DEBUG:-}${ACTIONS_STEP_DEBUG:-}${ACTIONS_RUNNER_DEBUG:-}"\n',"","preflight"),
        ('          set +x\n','          set +x\n          echo "$PILOT_READ_TOKEN"\n',"token_seam"),
        ('          set +x\n','          set -x\n',"token_seam"),
        ('GITHUB_REPOSITORY_ID="$GITHUB_REPOSITORY_ID"','GITHUB_REPOSITORY_ID="$GITHUB_REPOSITORY_OWNER_ID"',"token_seam"),
        (' --manual\n',' --manual "$PILOT_READ_TOKEN"\n',"token_seam"),
        (' | env -i',' | env',"token_seam"),
        ('PILOT_CENTRAL_SHA="'+PIN+'"','PILOT_CENTRAL_SHA="main"',"token_seam"),
    ]
    killed=0
    for old,new,why in cases:
        need(text.count(old) in (1,2),"mutation_anchor")
        try:shape(text.replace(old,new).encode())
        except Hold as exc:need(str(exc)==why,"wrong_mutant_reason")
        else:raise Hold("semantic_mutant_survived")
        killed+=1
    for t,w,why in ((template+b"#tamper\n",workflow,"central_template_identity"),
                    (template,workflow.replace(PIN.encode(),b"a"*40,1),"central_pin_and_bytes"),
                    (template,workflow+b"#tamper\n","central_pin_and_bytes")):
        try:exact(t,w)
        except Hold as exc:need(str(exc)==why,"wrong_byte_negative")
        else:raise Hold("byte_negative_survived")
    print(json.dumps({"worlds":worlds,"admitted":admitted,"FP":fp,"FN":fn,
          "workflow_mutants_killed":killed,"byte_negatives":3,"scope_negatives":scope_negatives,"prior_blobs_unchanged":original_count,"survivors":0,
          "template_blob":blob(template),"workflow_blob":blob(workflow),
          "central_pin":PIN,"actual_provider_calls":0,"actual_credentials":False,
          "workflow_installed_remotely":False},sort_keys=True))


if __name__=="__main__":
    try:check()
    except (Hold,OSError,ValueError,TypeError,KeyError,AttributeError,yaml.YAMLError,subprocess.CalledProcessError):
        print("HOLD: offline pinned reader pilot verification failed",file=sys.stderr)
        sys.exit(1)
