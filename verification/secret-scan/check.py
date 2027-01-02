"""Independent bounded scoped secret receipt oracle, synthetic only."""
import copy
import hashlib
import itertools
import json
from pathlib import Path
import sys
import textwrap

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import event
import scan
A,B,C="a"*40,"b"*40,"c"*40
WF_SHA="bbc8585492608cfbcbaf9a6b1580ab6a7afbb31115551dfdbff5b155ca8582bc"
SCAN_SHA="4603fb4b2cf1641016234ab156ca7f48d2481f0571443194b6ea9f39d7ee257a"


def require(ok,label):
    if not ok:raise AssertionError(label)

def meta():
    return {"full_name":event.REPO,"id":1385635242,"owner":{"login":"altsun","id":23631165},
            "default_branch":"main","visibility":"public","private":False,"fork":False,
            "archived":False,"disabled":False}

def event_world(mode,bits):
    e={"GITHUB_REPOSITORY":event.REPO,"GITHUB_REPOSITORY_ID":"1385635242",
       "GITHUB_REPOSITORY_OWNER":"altsun","GITHUB_REPOSITORY_OWNER_ID":"23631165",
       "GITHUB_EVENT_NAME":"push" if mode=="report" else "pull_request",
       "GITHUB_REF":"refs/heads/main" if mode=="report" else "refs/pull/7/merge",
       "GITHUB_SHA":A}
    p={"repository":meta()}
    if mode=="report":p.update(ref="refs/heads/main",after=A,before=B,forced=False,deleted=False,created=False)
    else:p.update(number=7,action="synchronize",pull_request={"head":{"repo":meta(),"sha":A},
                         "base":{"repo":meta(),"sha":B,"ref":"main"}})
    if not bits[0]:e["GITHUB_REPOSITORY"]="outside/repo"
    if not bits[1]:p["repository"]["private"]=0
    if not bits[2]:p["repository"]["fork"]=True
    if not bits[3]:p["repository"]["id"]=False
    if not bits[4]:p["repository"]["visibility"]="private"
    if not bits[5]:p["repository"]["default_branch"]="other"
    if not bits[6]:e["GITHUB_EVENT_NAME"]="workflow_dispatch"
    if not bits[7]:e["GITHUB_REF"]="refs/heads/other"
    if not bits[8]:
        if mode=="report":p["forced"]=True
        else:p["pull_request"]["head"]["repo"]["full_name"]="outside/repo"
    if not bits[9]:
        if mode=="report":p["deleted"]=True
        else:p["pull_request"]["base"]["ref"]="other"
    if not bits[10]:
        if mode=="report":p["after"]=C
        else:p["pull_request"]["head"]["sha"]=C
    return e,p,A

def event_check(wf):
    body=textwrap.dedent(wf.decode().split("# BEGIN_PRECHECKOUT\n",1)[1].split("          # END_PRECHECKOUT",1)[0])
    require(body.strip()==(HERE/"event.py").read_text(encoding="utf-8").strip(),"exact embedded gate")
    ns={"__name__":"preflight","__file__":str(HERE/"event.py")}
    exec(compile(body,"preflight","exec"),ns)
    worlds=admitted=fp=fn=0
    for mode,bits in itertools.product(("report","fixture"),itertools.product((False,True),repeat=11)):
        args=event_world(mode,bits)
        actual=event.admitted(mode,*args)=="PASS";want=bits==(True,)*11
        require(ns["admitted"](mode,*args)==event.admitted(mode,*args),"precheck parity")
        worlds+=1;admitted+=actual;fp+=actual and not want;fn+=want and not actual
    require((worlds,admitted,fp,fn)==(4096,2,0,0),"event oracle")
    controls=0
    for flag in ("private","fork","archived","disabled"):
        for invalid in (True,0,None,"false"):
            e,p,h=event_world("report",(True,)*11);p["repository"][flag]=invalid
            require(event.admitted("report",e,p,h)=="repository","typed flag");controls+=1
        e,p,h=event_world("report",(True,)*11);del p["repository"][flag]
        require(event.admitted("report",e,p,h)=="repository","missing flag");controls+=1
    for flag in ("forced","deleted","created"):
        for invalid in (True,0,None):
            e,p,h=event_world("report",(True,)*11);p[flag]=invalid
            require(event.admitted("report",e,p,h)=="transition","transition");controls+=1
    try:json.loads('{"unused":NaN}',parse_constant=event.reject_constant)
    except ValueError:controls+=1
    else:raise AssertionError("non-JSON constant")
    return worlds,admitted,fp,fn,controls

def path_check():
    positives=("index.html","js/app.js","css/style.css","test/smoke.mjs",
               ".github/workflows/pages.yml",".github/verification/contributors-reader-pilot/check.py",
               ".github/verification/contributors-reader-pilot/central-template.yml.example","verification/issue-attribution/check.py")
    exclusions=("README.md","AGENTS.md",".nojekyll",".agents/rules/shared/git.md",
                ".github/verification/contributors-reader-pilot/evidence.json",".github/verification/contributors-reader-pilot/README.md",
                "verification/issue-attribution/README.md")
    negatives=("js/../a.js","../index.html","js/.gitleaks.js","js/foo.bin","js/sub/sub.js",
               ".env","private-data.json","js/a.js/","a\\b.js","js/ñ.js",".git/test.js",
               "verification/p/evidence.json","docs/private.md","verification/.env.py","verification/.env/local.py",
               "js/.env.js",".github/workflows/.env.yml","verification/.GIT/config.py",
               "verification/.cache/data.py","verification/key.pem.py","verification/user-export.py",
               "verification/new-safe.py","js/new.js","JS/app.js","verification/new/README.md")
    for path in positives:require(scan.path_kind(path)=="source","source path")
    for path in exclusions:require(scan.path_kind(path)=="excluded","explicit exclusion")
    for path in negatives:require(scan.path_kind(path)=="HOLD","unknown path")
    def row(path,mode="100644",typ="blob",size=12):
        return f"{mode} {typ} {'b'*40} {size}\t{path}\0".encode()
    rows,excluded=scan.inventory(row("js/app.js")+row("README.md",size=0))
    require(rows==[("js/app.js","b"*40,12)] and excluded==1,"scope positive")
    bad=(row("js/app.js",mode="120000"),row("js/app.js",mode="160000",typ="commit"),
         row("js/app.js",size=0),row("js/app.js",size=100001),row("js/app.js")+row("js/App.js"),
         row("js/app.js")+row(".env"),row("README.md"),row("js/app.js")[:-1])
    for value in bad:
        try:scan.inventory(value)
        except ValueError:pass
        else:raise AssertionError("metadata omission/hazard")
    return len(positives),len(exclusions),len(negatives)+len(bad)


def merge_gate_scope_check():
    # Literal independent contract from issue #23's three explicitly reviewed
    # tracked filenames, not from scan.SOURCE or extension-derived admission.
    reviewed=(".github/merge-gate/check.py",
              ".github/merge-gate/profile.v1.json",
              ".github/workflows/merge-gate-trigger.yml")
    states=("absent","regular","empty","oversize","symlink","wrong_case")
    extras=("none","unknown_doc","unknown_source","unknown_workflow","sensitive")
    extra_path={"unknown_doc":".github/merge-gate/NATIVE-ENFORCEMENT.md",
                "unknown_source":".github/merge-gate/new.py",
                "unknown_workflow":".github/workflows/merge-gate-extra.yml",
                "sensitive":".github/merge-gate/.env"}
    def row(path,size=12,mode="100644"):
        return f"{mode} blob {'b'*40} {size}\t{path}\0".encode()
    def worlds():
        for kinds in itertools.product(states,repeat=3):
            for extra in extras:
                raw=row("index.html")+row("README.md",size=0)
                paths={"index.html"}
                for path,state in zip(reviewed,kinds):
                    if state=="regular":
                        raw+=row(path);paths.add(path)
                    elif state=="empty":raw+=row(path,size=0)
                    elif state=="oversize":raw+=row(path,size=100001)
                    elif state=="symlink":raw+=row(path,mode="120000")
                    elif state=="wrong_case":raw+=row(path.upper())
                if extra!="none":raw+=row(extra_path[extra])
                valid=extra=="none" and all(x in ("absent","regular") for x in kinds)
                yield raw,valid,paths,kinds,extra
    def compare(inventory):
        total=admitted=fp=fn=wrong_scope=0
        for raw,want,paths,kinds,extra in worlds():
            total+=1
            try:rows,excluded=inventory(raw)
            except ValueError:
                fn+=want
                continue
            admitted+=1
            fp+=not want
            if want and ({path for path,_,_ in rows}!=paths or len(rows)!=len(paths) or excluded!=1):
                wrong_scope+=1
        return total,admitted,fp,fn,wrong_scope
    actual=compare(scan.inventory)
    require(actual==(1080,8,0,0,0),"merge gate exact-path oracle")
    # Reject the old omitted-path implementation and any change that would
    # classify a newly admitted source/config row as merely excluded.
    source=(HERE/"scan.py").read_text(encoding="utf-8")
    mutants=[]
    for path in reviewed:
        anchor=f'    "{path}",\n'
        require(source.count(anchor)==1,"unique scope mutation")
        omitted=source.replace(anchor,"")
        mutants.append(omitted)
        mutants.append(omitted.replace("EXCLUDED=frozenset({\n",
                                        "EXCLUDED=frozenset({\n"+anchor))
    anchor="if path in SOURCE:return"
    require(source.count(anchor)==1,"prefix mutation")
    mutants.extend((
        source.replace(anchor,'if path in SOURCE or path.startswith(".github/merge-gate/"):return'),
        source.replace(anchor,'if path in SOURCE or path.startswith(".github/workflows/merge-gate"):return'),
    ))
    results=[]
    for mutant in mutants:
        ns={"__name__":"scope_mutant","__file__":str(HERE/"scan.py")}
        exec(compile(mutant,"scope_mutant","exec"),ns)
        result=compare(ns["inventory"])
        require(any(result[2:]),"mutant must disagree with exact scope oracle")
        results.append(result[2:])
    # Actual checkout metadata integration (no git show/staging), not merely
    # invented rows. This regression must execute at the reviewed PR HEAD too.
    head=scan.git("rev-parse","HEAD").decode().strip()
    rows,excluded=scan.exact_source(head)
    require((len(rows),excluded)==(33,20),"exact tracked metadata census")
    require(set(reviewed)<={path for path,_,_ in rows},"actual new paths included")
    return {"merge_gate_scope_worlds":actual[0],"merge_gate_scope_admitted":actual[1],
            "merge_gate_scope_FP":actual[2],"merge_gate_scope_FN":actual[3],
            "merge_gate_scope_wrong_scope":actual[4],
            "merge_gate_scope_mutants":len(results),"merge_gate_scope_mutant_metrics":results,
            "actual_metadata_scope":[len(rows),excluded]}



def governance_scope_check():
    # The four new public paths are literal reviewed source identities. Even
    # the canonical/Markdown evidence is scanned, not added to EXCLUDED.
    paths=(".agents/rules/shared/merge-cleanup-governance.md",
           "verification/shared-rule-merge-cleanup-adoption/README.md",
           "verification/shared-rule-merge-cleanup-adoption/canonical-git.md",
           "verification/shared-rule-merge-cleanup-adoption/check.py")
    states=("absent","regular","empty","oversize","symlink","wrong_case")
    extras=(None,".agents/rules/shared/other.md",
            "verification/shared-rule-merge-cleanup-adoption/other.py",
            "verification/shared-rule-merge-cleanup-adoption/other.md",
            "verification/shared-rule-merge-cleanup-adoption/.env")
    source=(HERE/"scan.py").read_text(encoding="utf-8")
    original=source
    anchors=[f'    "{path}",\n' for path in paths]
    for line in anchors:
        require(original.count(line)==1,"exact new source row")
        original=original.replace(line,"",1)
    # Removing only the four literal enrollment rows reproduces the prior
    # normalized wrapper hash: no hidden scanner logic, exclusion, mode,
    # byte/budget limit, receipt, isolation, command or flag changes.
    require(hashlib.sha256(original.encode()).hexdigest()==
            "72695c770f737291a4d06dc8f4c7790f8e3e206192312adb4d4bfb260608efac",
            "scope-only scanner wrapper delta")
    def row(path,size=12,mode="100644"):
        return f"{mode} blob {'b'*40} {size}\t{path}\0".encode()
    def worlds():
        for kinds,extra in itertools.product(itertools.product(states,repeat=4),extras):
            raw=row("index.html")+row("README.md",size=0)
            expected={"index.html"}
            for path,state in zip(paths,kinds):
                if state=="regular":raw+=row(path);expected.add(path)
                elif state=="empty":raw+=row(path,size=0)
                elif state=="oversize":raw+=row(path,size=100001)
                elif state=="symlink":raw+=row(path,mode="120000")
                elif state=="wrong_case":raw+=row(path.upper())
            if extra is not None:raw+=row(extra)
            yield raw,extra is None and all(x in ("absent","regular") for x in kinds),expected
    def compare(inv):
        worlds_count=admitted=fp=fn_count=wrong=0
        for raw,want,expected in worlds():
            worlds_count+=1
            try: rows,excluded=inv(raw)
            except ValueError:
                fn_count+=want
                continue
            admitted+=1
            fp+=not want
            if want and ({r[0] for r in rows}!=expected or len(rows)!=len(expected) or excluded!=1):
                wrong+=1
        return worlds_count,admitted,fp,fn_count,wrong
    actual=compare(scan.inventory)
    require(actual==(6480,16,0,0,0),"governance exact scope oracle")
    mutants=[]
    for line in anchors:
        omitted=source.replace(line,"",1)
        mutants.extend((omitted,omitted.replace("EXCLUDED=frozenset({\n",
                                               "EXCLUDED=frozenset({\n"+line,1)))
    prefix="if path in SOURCE:return"
    require(source.count(prefix)==1,"exact prefix mutation anchor")
    mutants.extend((source.replace(prefix,'if path in SOURCE or path.startswith(".agents/rules/shared/"):return'),
                    source.replace(prefix,'if path in SOURCE or path.startswith("verification/shared-rule-merge-cleanup-adoption/"):return')))
    metrics=[]
    for mutant in mutants:
        ns={"__name__":"governance_scope_mutant","__file__":str(HERE/"scan.py")}
        exec(compile(mutant,"governance_scope_mutant","exec"),ns)
        result=compare(ns["inventory"])
        require(any(result[2:]),"governance scope omission/exclusion/broadening mutant")
        metrics.append(result[2:])
    head=scan.git("rev-parse","HEAD").decode().strip()
    rows,excluded=scan.exact_source(head)
    require((len(rows),excluded)==(33,20) and set(paths)<={r[0] for r in rows},
            "exact complete tracked governance scope")
    return {"phase1_scope_worlds":actual[0],"phase1_scope_admitted":actual[1],
            "phase1_scope_FP":actual[2],"phase1_scope_FN":actual[3],
            "phase1_scope_wrong_scope":actual[4],"phase1_scope_mutants":len(metrics),
            "phase1_scope_mutant_metrics":metrics,"phase1_source_delta_only":True}


def complete_scope_omission_check():
    # Independent omission oracle: the actual tracked metadata census is
    # the known-answer complete fixture. Any removed row means incomplete
    # coverage irrespective of its implementation category.
    head=scan.git("rev-parse","HEAD").decode().strip()
    raw=scan.git("ls-tree","-rlz",head)
    require(raw.endswith(b"\0"),"actual complete metadata fixture")
    entries=raw[:-1].split(b"\0")
    require(len(entries)==53 and len(set(entries))==53,"unique actual metadata rows")
    def worlds():
        for n in range(3):
            for omitted in itertools.combinations(range(53),n):
                yield b"\0".join(row for i,row in enumerate(entries) if i not in omitted)+b"\0",not omitted
    def compare(fn):
        total=admitted=fp=fn_count=0
        for candidate,want in worlds():
            total+=1
            try:rows,excluded=fn(candidate)
            except ValueError:
                fn_count+=want
                continue
            admitted+=1;fp+=not want
            if want:require((len(rows),excluded)==(33,20),"actual complete metadata census")
        return total,admitted,fp,fn_count
    actual=compare(scan.complete_inventory)
    require(actual==(1432,1,0,0),"complete inventory omission oracle")
    src=(HERE/"scan.py").read_text(encoding="utf-8")
    metrics=[]
    for guard in ('require({r[0] for r in rows}==SOURCE)','require(excluded==len(EXCLUDED))'):
        require(src.count(guard)==1,"complete inventory mutation anchor")
        ns={"__name__":"complete_mutant","__file__":str(HERE/"scan.py")}
        exec(compile(src.replace(guard,"require(True)"),"complete_mutant","exec"),ns)
        result=compare(ns["complete_inventory"])
        require(result[2]>0 and result[3]==0,"omission mutant must admit incomplete inventory")
        metrics.append(result[2])
    return {"complete_scope_worlds":actual[0],"complete_scope_admitted":actual[1],
            "complete_scope_FP":actual[2],"complete_scope_FN":actual[3],
            "complete_scope_omission_mutants":len(metrics),"complete_scope_mutant_FP":metrics}


def disposable_scope_check():
    import subprocess
    import tempfile
    from unittest.mock import patch
    def run(root,*args):
        return subprocess.check_output(["git","-C",str(root),*args],stderr=subprocess.DEVNULL,timeout=10)
    with tempfile.TemporaryDirectory(prefix="synthetic-scope-") as tmp:
        repo=Path(tmp);run(repo,"init","--template=")
        empty=repo/"empty-attributes";empty.write_bytes(b"")
        def commit(path,parent=None):
            target=repo/path;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text("synthetic fixture only\n",encoding="utf-8")
            run(repo,"-c","core.attributesFile="+str(empty),"add","--",path)
            tree=run(repo,"write-tree").decode().strip()
            cmd=["-c","user.name=synthetic","-c","user.email=synthetic@example.invalid",
                 "-c","commit.gpgsign=false","commit-tree",tree,"-m","synthetic only"]
            if parent:cmd+=["-p",parent]
            head=run(repo,*cmd).decode().strip()
            run(repo,"update-ref","HEAD",head)
            return head,run(repo,"ls-tree","-rlz",head)
        positive,raw=commit("js/app.js")
        original=scan.git
        calls=[]
        def tracked(*args):
            calls.append(args[0])
            require(args[0]!="show","blob read before scope admission")
            return original(*args)
        with patch.object(scan,"ROOT",repo),patch.object(scan,"git",side_effect=tracked),patch.object(
                scan,"SOURCE",frozenset({"js/app.js"})),patch.object(scan,"EXCLUDED",frozenset()):
            rows,excluded=scan.exact_source(positive)
            require(len(rows)==1 and rows[0][0]=="js/app.js" and excluded==0,"actual known tree")
            with patch.object(scan,"SOURCE",frozenset({"js/app.js","verification/secret-scan/scan.py"})):
                try:scan.exact_source(positive)
                except ValueError:pass
                else:raise AssertionError("actual missing expected source")
            with patch.object(scan,"EXCLUDED",frozenset({"README.md"})):
                try:scan.exact_source(positive)
                except ValueError:pass
                else:raise AssertionError("actual missing expected exclusion")
            bad,raw=commit("verification/new-safe.py",positive)
            try:scan.exact_source(bad)
            except ValueError:pass
            else:raise AssertionError("future source scope")
            require("show" not in calls,"unknown tree read")
        # Actual tree omission mutant restores extension-based admission.
        src=(HERE/"scan.py").read_text(encoding="utf-8")
        old="if path in SOURCE:return"
        require(src.count(old)==1,"source whitelist mutation")
        ns={"__name__":"mutant","__file__":str(HERE/"scan.py")}
        exec(compile(src.replace(old,'if path in SOURCE or path.endswith(".py"):return'),
                     str(HERE/"scan.py"),"exec"),ns)
        rows,_=ns["inventory"](raw)
        require(any(p=="verification/new-safe.py" for p,_,_ in rows),"whitelist omission")
        # Even hypothetical mistaken enrollment of a sensitive path is HOLD.
        run(repo,"read-tree",positive)
        sensitive_head,sensitive_tree=commit("verification/.env.py",bad)
        with patch.object(scan,"ROOT",repo),patch.object(scan,"git",side_effect=tracked),patch.object(
                scan,"SOURCE",scan.SOURCE|{"verification/.env.py"}):
            try:scan.exact_source(sensitive_head)
            except ValueError:pass
            else:raise AssertionError("sensitive mistaken enrollment")
            require("show" not in calls,"sensitive tree read")
        old="or sensitive(path)"
        require(src.count(old)==1,"sensitive mutation")
        ns={"__name__":"mutant","__file__":str(HERE/"scan.py")}
        exec(compile(src.replace(old,"or False"),str(HERE/"scan.py"),"exec"),ns)
        ns["SOURCE"]=ns["SOURCE"]|{"verification/.env.py"}
        rows,_=ns["inventory"](sensitive_tree)
        require(any(p=="verification/.env.py" for p,_,_ in rows),"sensitive omission")
    return {"synthetic_git_positive":1,"synthetic_git_hold":4,"scope_source_mutants":2,"source_blob_reads":0}


def group_cleanup_check():
    # Linux only; use inert Python descendants, not scanner or real source.
    if sys.platform!="linux":
        return {"owned_group_cases":0,"owned_group_not_run":"Linux-only pipes and process group"}
    import os
    import signal
    import tempfile
    import time
    marker_code=("import os,subprocess,sys; "
                 "p=subprocess.Popen([sys.executable,'-c',sys.argv[2]]); "
                 "open(sys.argv[1],'w').write(str(p.pid)+' '+str(os.getpgrp()))")
    states=[]
    with tempfile.TemporaryDirectory(prefix="synthetic-group-") as tmp:
        root=Path(tmp)
        for index,child in enumerate(("import time;time.sleep(30)",
                                      "import sys,time;time.sleep(.2);sys.stdout.write('x'*9000);sys.stdout.flush();time.sleep(30)")):
            marker=root/str(index)
            env={"PATH":"/usr/bin:/bin","HOME":tmp,"LANG":"C","LC_ALL":"C"}
            try:
                scan.bounded_process([sys.executable,"-c",marker_code,str(marker),child],env,root,seconds=1.5)
            except ValueError:pass
            else:raise AssertionError("descendant pipe not terminated")
            require(marker.is_file(),"actual child marker")
            pid,group=map(int,marker.read_text().split())
            deadline=time.monotonic()+2
            state="unknown"
            while time.monotonic()<deadline:
                try:fields=Path(f"/proc/{pid}/stat").read_text().split(") ",1)[1].split()
                except (FileNotFoundError,ProcessLookupError):state="gone";break
                if fields[0]=="Z":state="terminated-zombie";break
                if int(fields[2])!=group:state="gone";break
                time.sleep(.03)
            if state=="unknown":
                # If the witness fails, terminate only our verified inert child.
                try:
                    fields=Path(f"/proc/{pid}/stat").read_text().split(") ",1)[1].split()
                    cmd=Path(f"/proc/{pid}/cmdline").read_bytes()
                    if int(fields[2])==group and child.encode() in cmd:os.kill(pid,signal.SIGKILL)
                except (FileNotFoundError,ProcessLookupError):pass
                raise AssertionError("owned synthetic descendant still live")
            states.append(state)
    return {"owned_group_cases":len(states),"owned_group_terminated":len(states),
            "owned_group_reaping_not_claimed":True}


def receipt_world(found,bits):
    count=2 if found else 0
    rc=23 if found else 0
    stdout=b"";expected=12
    log=f"12:34PM INF scanned ~12 bytes (12 bytes) in 2ms\n12:34PM "+("WRN leaks found: 2" if found else "INF no leaks found")+"\n"
    raw=(str(count)+"\n").encode()
    if not bits[0]:rc=1
    if not bits[1]:log=log.replace("~12 bytes","~11 bytes")
    if not bits[2]:log+="12:34PM WRN partial scan completed\n"
    if not bits[3]:raw=b"1\n" if found else b"2\n"
    if not bits[4]:stdout=b"unexpected"
    if not bits[5]:log=log.replace("leaks found","unexpected")
    return rc,expected,stdout,log.encode(),raw

def receipt_check():
    worlds=admitted=fp=fn=0
    for found,bits in itertools.product((False,True),itertools.product((False,True),repeat=6)):
        status,count=scan.classify(*receipt_world(found,bits));actual=status!="HOLD";want=bits==(True,)*6
        worlds+=1;admitted+=actual;fp+=actual and not want;fn+=want and not actual
        if actual:require((status,count)==(("FINDINGS",2) if found else ("NO_MATCHES",0)),"status")
    require((worlds,admitted,fp,fn)==(128,2,0,0),"receipt oracle")
    src=(HERE/"scan.py").read_text(encoding="utf-8")
    cases=[
        ("int(measured.group(1))!=expected","False",False,1),
        ("if stdout or len(stderr)>MAX_LOG","if len(stderr)>MAX_LOG",False,4),
        ("int(found.group(1))==n","True",True,3),
        ("rc==0 and n==0","n==0",False,0),
    ]
    for old,new,found,axis in cases:
        require(src.count(old)==1,"mutation")
        bits=[True]*6;bits[axis]=False;args=receipt_world(found,bits)
        if old=="rc==0 and n==0":args=(23,*args[1:])
        require(scan.classify(*args)[0]=="HOLD","counterexample")
        ns={"__name__":"mutant","__file__":str(HERE/"scan.py")}
        exec(compile(src.replace(old,new),str(HERE/"scan.py"),"exec"),ns)
        require(ns["classify"](*args)[0]!="HOLD","source mutant")
    for rows,want in [
        ([("NO_MATCHES",0),("NO_MATCHES",0)],"SCOPED_NO_MATCHES"),
        ([("FINDINGS",2),("NO_MATCHES",0)],"FINDINGS"),
        ([("FINDINGS",2),("HOLD",0)],"HOLD"),
        ([("NO_MATCHES",0)],"HOLD"),
    ]:
        status,measured,findings=scan.scoped_summary(2,1,rows)
        require(status==want,"aggregate omission")
        if rows[0][0]=="FINDINGS":require(findings==2,"observed findings retained")
    return worlds,admitted,fp,fn,len(cases)

def diagnostics_check():
    import tempfile
    from unittest.mock import patch
    good=b"12:34PM INF scanned ~12 bytes (12 bytes) in 2ms\n12:34PM INF no leaks found\n"
    marker=b"entered\npassed\n"
    cases=[
        (0,b"",good,b"0\n",marker,"complete"),
        (1,b"",b"dummy",None,b"","namespace_launch"),
        (1,b"",b"dummy",None,b"entered\n","network_guard"),
        (0,b"",good,b"0\n",b"dummy","marker_invalid"),
        (126,b"",b"dummy",None,marker,"executable_launch"),
        (1,b"",b"dummy",None,marker,"scanner_exit"),
        (0,b"",good,None,marker,"count_missing"),
        (0,b"dummy",good,b"0\n",marker,"output_shape"),
        (0,b"",good+b"dummy\n",b"0\n",marker,"log_line_count"),
        (0,b"",good.replace(b"scanned",b"dummy"),b"0\n",marker,"byte_grammar"),
        (0,b"",good.replace(b"~12",b"~11"),b"0\n",marker,"byte_mismatch"),
        (0,b"",good,b"dummy",marker,"count_grammar"),
        (0,b"",good,b"100001\n",marker,"count_bound"),
        (0,b"",b"\xff",b"0\n",marker,"log_encoding"),
        (0,b"",good,b"1\n",marker,"result_mismatch")]
    fp=fn=0
    for rc,out,err,count,probe,want in cases:
        status,n,reason=scan.receipt_outcome(rc,12,out,err,count,probe)
        require(reason==want,"literal diagnostic")
        accepted=status!="HOLD";expected=want=="complete"
        fp+=accepted and not expected;fn+=expected and not accepted
    require((fp,fn)==(0,0),"diagnostic FP/FN")
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        for reason in ("timeout","output_cap","cleanup"):
            with patch.object(scan.os,"readlink",return_value="dummy"),patch.object(
                    scan,"bounded_process",side_effect=scan.ScanFailure(reason)):
                require(scan.scan_one(root/"dummy",12,root/"inert",root,root/"template",root)==("HOLD",0,reason),"process reason")
        def run(*args):
            (root/"probe.txt").write_bytes(marker)
            (root/"count.txt").write_bytes(b"0\n")
            return 0,b"",good
        with patch.object(scan.os,"readlink",return_value="dummy"),patch.object(scan,"bounded_process",side_effect=run):
            require(scan.scan_one(root/"dummy",12,root/"inert",root,root/"template",root)==("NO_MATCHES",0,"complete"),"mock marker positive")
    src=(HERE/"scan.py").read_text(encoding="utf-8")
    mutations=[('if marker==b"":','if False:',1),
        ('if marker==b"entered\\n":','if False:',2),
        ('if not measured:return "HOLD",0,"byte_grammar"','if not measured:return "HOLD",0,"process_failure"',9),
        ('if rc in (126,127):','if False:',4)]
    for old,new,case in mutations:
        require(src.count(old)==1,"diagnostic mutant anchor")
        ns={"__name__":"mutant","__file__":str(HERE/"scan.py")}
        exec(compile(src.replace(old,new),"mutant","exec"),ns)
        rc,out,err,count,probe,want=cases[case]
        require(ns["receipt_outcome"](rc,12,out,err,count,probe)[2]!=want,"diagnostic mutant")
    return {"diagnostic_controls":len(cases)+4,"diagnostic_mutants":4,"diagnostic_FP":fp,"diagnostic_FN":fn}


def main():
    wf=(scan.ROOT/".github/workflows/secret-scan.yml").read_bytes().replace(b"\r\n",b"\n")
    source=(HERE/"scan.py").read_bytes().replace(b"\r\n",b"\n")
    require(hashlib.sha256(wf).hexdigest()==WF_SHA and hashlib.sha256(source).hexdigest()==SCAN_SHA,"exact wiring")
    wires=[wf.replace(b"contents: read",b"contents: write"),wf.replace(b"fetch-depth: 1",b"fetch-depth: 0"),wf+b"  workflow_dispatch:\n"]
    require(all(hashlib.sha256(x).hexdigest()!=WF_SHA for x in wires),"workflow mutation")
    controls=[source.replace(b'"--net",',b'"--mount",'),source.replace(b'"--redact=100"',b'"--redact=0"'),
              source.replace(b'b"{{len .}}',b'b"{{.}}'),source.replace(b'--ignore-gitleaks-allow',b'--verbose')]
    require(all(hashlib.sha256(x).hexdigest()!=SCAN_SHA for x in controls),"scanner wiring mutation")
    print(json.dumps({"event":event_check(wf),"path":path_check(),"receipt":receipt_check(),
                      **merge_gate_scope_check(),**governance_scope_check(),**complete_scope_omission_check(),**disposable_scope_check(),**group_cleanup_check(),**diagnostics_check(),
                      "wire_negatives":len(wires)+len(controls),"aggregation_controls":4,
                      "scanner_invocations":0,"scope":"synthetic only"},sort_keys=True))
if __name__=="__main__":main()
