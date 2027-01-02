"""Exact scoped source secret scan design. Actual scan only on admitted main push."""
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import sys
import tarfile
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import event

ROOT=Path(__file__).resolve().parents[2]
ARCHIVE_SHA="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
ARCHIVE_BYTES=8230402
MAX_FILES=64
MAX_FILE=100000
MAX_TOTAL=4*1024*1024
MAX_LOG=8192
MAX_FINDINGS=100000
SOURCE=frozenset({
    ".agents/rules/shared/merge-cleanup-governance.md",
    ".github/merge-gate/check.py",
    ".github/merge-gate/profile.v1.json",
    ".github/verification/contributors-reader-pilot/central-template.yml.example",
    ".github/verification/contributors-reader-pilot/check.py",
    ".github/verification/contributors-reader-v2/check.py",
    ".github/verification/contributors-readme-enrollment/check.py",
    ".github/verification/pages-policy.mjs",
    ".github/verification/shared-rule-onboarding.py",
    ".github/workflows/contributors-reader-pilot.yml",
    ".github/workflows/merge-gate-trigger.yml",
    ".github/workflows/pages.yml",
    ".github/workflows/secret-scan.yml",
    "css/style.css",
    "index.html",
    "js/app.js",
    "js/github.js",
    "js/manifests.js",
    "js/pr.js",
    "js/registry.js",
    "js/scan.js",
    "js/semver.js",
    "test/smoke.mjs",
    "verification/contributor-recognition-20261229/check.py",
    "verification/issue-attribution/check.py",
    "verification/secret-scan/check.py",
    "verification/secret-scan/event.py",
    "verification/secret-scan/scan.py",
    "verification/shared-rule-contributor-hold-adoption/check.py",
    "verification/shared-rule-merge-cleanup-adoption/README.md",
    "verification/shared-rule-merge-cleanup-adoption/canonical-git.md",
    "verification/shared-rule-merge-cleanup-adoption/check.py",
    "verification/shared-rule-review-comment-adoption/check.py",
})
EXCLUDED=frozenset({
    ".agents/rules/shared/coderabbit.md",
    ".agents/rules/shared/git.md",
    ".agents/rules/shared/issue-attribution.md",
    ".agents/rules/shared/verification.md",
    ".github/verification/contributors-reader-pilot/README.md",
    ".github/verification/contributors-reader-pilot/evidence.json",
    ".github/verification/contributors-reader-v2/README.md",
    ".github/verification/contributors-reader-v2/evidence.json",
    ".github/verification/contributors-readme-enrollment/README.md",
    ".github/verification/contributors-readme-enrollment/evidence.json",
    ".github/verification/pages-policy.md",
    ".github/verification/shared-rule-onboarding.md",
    ".nojekyll",
    "AGENTS.md",
    "README.md",
    "verification/contributor-recognition-20261229/README.md",
    "verification/issue-attribution/README.md",
    "verification/secret-scan/README.md",
    "verification/shared-rule-contributor-hold-adoption/README.md",
    "verification/shared-rule-review-comment-adoption/README.md",
})
PATH=re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\Z")
TREE=re.compile(rb"100644 blob ([0-9a-f]{40}) +([0-9]+)\t(.+)\Z")
SCANNED=re.compile(r"(?:[0-9]{1,2}:[0-9]{2}:[0-9]{2}|[0-9]{1,2}:[0-9]{2}(?:AM|PM)) +INF scanned ~([0-9]{1,9}) bytes \([0-9.]+ [A-Za-z]+\) in [0-9a-z.µ]+\Z")
PREFIX=r"(?:[0-9]{1,2}:[0-9]{2}:[0-9]{2}|[0-9]{1,2}:[0-9]{2}(?:AM|PM)) +"
CLEAN=re.compile(PREFIX+r"INF no leaks found\Z")
FOUND=re.compile(PREFIX+r"WRN leaks found: ([0-9]{1,6})\Z")

def require(ok):
    if not ok:raise ValueError("bounded evidence")

def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args],stderr=subprocess.DEVNULL,timeout=10)

def oid(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw,usedforsecurity=False).hexdigest()

def sensitive(path):
    # Deny credential/data/metadata names before even considering enrollment.
    for part in path.casefold().split("/"):
        if part.startswith((".env",".git.",".gitleaks",".ssh",".cache",".secrets")) or part in (".git",".venv"):
            return True
        if set(re.split(r"[-_.]",part)) & {"credential","credentials","key","keys","cache","data","export","exports","backup","backups","token","tokens","pem","p12","pfx","kdbx"}:
            return True
    return False

def path_kind(path):
    if not isinstance(path,str) or len(path)>240 or PATH.fullmatch(path) is None:
        return "HOLD"
    if any(x in ("",".","..") for x in path.split("/")) or sensitive(path):return "HOLD"
    if path in SOURCE:return "source"
    if path in EXCLUDED:return "excluded"
    return "HOLD"

def inventory(raw):
    require(raw.endswith(b"\0"))
    rows=[];excluded=0;seen=set()
    for row in raw[:-1].split(b"\0"):
        m=TREE.fullmatch(row);require(m is not None)
        blob,size_bytes,path_bytes=m.groups()
        path=path_bytes.decode("ascii");size=int(size_bytes)
        require(path.casefold() not in seen);seen.add(path.casefold())
        kind=path_kind(path);require(kind!="HOLD")
        if kind=="excluded":excluded+=1
        else:
            require(0<size<=MAX_FILE)
            rows.append((path,blob.decode(),size))
    require(0<len(rows)<=MAX_FILES and sum(r[2] for r in rows)<=MAX_TOTAL)
    return rows,excluded

def complete_inventory(raw):
    # inventory rejects every unexpected or colliding row. The reverse
    # direction is also mandatory: every reviewed source and exclusion
    # must be present, including zero-length excluded sentinel files.
    rows,excluded=inventory(raw)
    require({r[0] for r in rows}==SOURCE)
    require(excluded==len(EXCLUDED))
    return rows,excluded


def classify_diagnostic(rc,expected,stdout,stderr,count):
    # Fixed reasons only; classification is no weaker than the prior contract.
    if type(rc) is not int or type(expected) is not int or not 0<expected<=MAX_FILE:
        return "HOLD",0,"receipt_type"
    if not all(type(v) is bytes for v in (stdout,stderr,count)):
        return "HOLD",0,"receipt_type"
    if stdout or len(stderr)>MAX_LOG or len(count)>16:return "HOLD",0,"output_shape"
    if rc not in (0,23):return "HOLD",0,"scanner_exit"
    try:
        lines=stderr.decode("utf-8").splitlines()
        if len(lines)!=2:return "HOLD",0,"log_line_count"
        measured=SCANNED.fullmatch(lines[0])
        if not measured:return "HOLD",0,"byte_grammar"
        if int(measured.group(1))!=expected:return "HOLD",0,"byte_mismatch"
        if re.fullmatch(rb"(?:0|[1-9][0-9]{0,5})\n",count) is None:return "HOLD",0,"count_grammar"
        n=int(count)
        if n>MAX_FINDINGS:return "HOLD",0,"count_bound"
        if rc==0 and n==0 and CLEAN.fullmatch(lines[1]):return "NO_MATCHES",0,"complete"
        found=FOUND.fullmatch(lines[1])
        if rc==23 and 0<n<=MAX_FINDINGS and found and int(found.group(1))==n:return "FINDINGS",n,"complete"
    except (UnicodeError,ValueError):return "HOLD",0,"log_encoding"
    return "HOLD",0,"result_mismatch"


def classify(rc,expected,stdout,stderr,count):
    return classify_diagnostic(rc,expected,stdout,stderr,count)[:2]


class ScanFailure(ValueError):
    def __init__(self,reason):
        self.reason=reason
        super().__init__("bounded scan diagnostic")


def diagnostic_summary(outcomes):
    allowed={"complete","receipt_type","output_shape","scanner_exit","log_line_count","byte_grammar",
             "byte_mismatch","count_grammar","count_bound","log_encoding","result_mismatch",
             "namespace_launch","network_guard","marker_invalid","executable_launch","count_missing",
             "count_bound","timeout","output_cap","cleanup","process_failure","preflight"}
    counts={}
    for row in outcomes:
        reason=row[2] if len(row)==3 and row[2] in allowed else "process_failure"
        counts[reason]=counts.get(reason,0)+1
    return counts

def scoped_summary(total,excluded,rows):
    good=[r for r in rows if r[0] in ("NO_MATCHES","FINDINGS")]
    findings=sum(r[1] for r in good)
    if len(rows)!=total or len(good)!=total or findings>MAX_FINDINGS:
        return "HOLD",len(good),min(findings,MAX_FINDINGS)
    return ("FINDINGS" if findings else "SCOPED_NO_MATCHES"),len(good),findings

def exact_source(head):
    require(event.valid_sha(head) and git("rev-parse","HEAD").decode().strip()==head)
    return complete_inventory(git("ls-tree","-rlz",head))

def stage(head,rows,dest):
    for path,blob,size in rows:
        raw=git("show",head+":"+path)
        require(len(raw)==size and oid(raw)==blob)
        text=raw.decode("utf-8")
        require(not any(ord(c)<32 and c not in "\r\n\t" for c in text))
        target=dest/path
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as fd:fd.write(raw)
        target.chmod(0o400)
    verify_stage(rows,dest)

def verify_stage(rows,dest):
    require({p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}=={r[0] for r in rows})
    for path,blob,size in rows:
        target=dest/path;require(not target.is_symlink() and target.is_file())
        raw=target.read_bytes();require(len(raw)==size and oid(raw)==blob)

def extract_binary(archive,dest):
    require(archive.stat().st_size==ARCHIVE_BYTES)
    with archive.open("rb") as fd:
        require(hashlib.file_digest(fd,"sha256").hexdigest()==ARCHIVE_SHA)
        fd.seek(0)
        with tarfile.open(fileobj=fd,mode="r:gz") as bundle:
            matches=[m for m in bundle if m.name=="gitleaks"]
            require(len(matches)==1 and matches[0].isfile() and 0<matches[0].size<=64*1024*1024)
            member=bundle.extractfile(matches[0]);require(member is not None)
            raw=member.read(64*1024*1024+1)
            require(len(raw)==matches[0].size)
    with dest.open("xb") as fd:fd.write(raw)
    dest.chmod(0o500)

def bounded_process(args,env,cwd,seconds=8):
    # Linux-only execution; no trace/debug, retained log file or artifact.
    # Kill the process group on timeout or an output cap breach.
    p=subprocess.Popen(args,env=env,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    sel=selectors.DefaultSelector();parts={p.stdout:bytearray(),p.stderr:bytearray()}
    completed=False
    try:
        for fd in parts:sel.register(fd,selectors.EVENT_READ)
        deadline=time.monotonic()+seconds
        while sel.get_map():
            remaining=deadline-time.monotonic()
            if remaining<=0:raise ScanFailure("timeout")
            for key,_ in sel.select(remaining):
                data=os.read(key.fileobj.fileno(),4096)
                if not data:sel.unregister(key.fileobj)
                else:
                    parts[key.fileobj].extend(data)
                    if len(parts[key.fileobj])>MAX_LOG:raise ScanFailure("output_cap")
        try:rc=p.wait(timeout=max(.1,deadline-time.monotonic()))
        except subprocess.TimeoutExpired:raise ScanFailure("timeout") from None
        completed=True
        return rc,bytes(parts[p.stdout]),bytes(parts[p.stderr])
    finally:
        if not completed:
            # Do not poll/reap the leader before signaling its owned session
            # group: the leader may exit while a descendant retains a pipe.
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            try:p.wait(timeout=2)
            except (OSError,subprocess.SubprocessError):raise ScanFailure("cleanup") from None
        sel.close()
        p.stdout.close();p.stderr.close()

def receipt_outcome(rc,size,stdout,stderr,count,marker):
    if marker==b"entered\n":return "HOLD",0,"network_guard"
    if marker==b"":return "HOLD",0,"namespace_launch"
    if marker!=b"entered\npassed\n":return "HOLD",0,"marker_invalid"
    if rc in (126,127):return "HOLD",0,"executable_launch"
    if rc not in (0,23):return "HOLD",0,"scanner_exit"
    if count is None:return "HOLD",0,"count_missing"
    return classify_diagnostic(rc,size,stdout,stderr,count)


def scan_one(path,size,binary,scratch,template,empty):
    count=scratch/"count.txt";marker=scratch/"probe.txt"
    try:
        for target in (count,marker):
            if target.exists() or target.is_symlink():target.unlink()
        env={"PATH":"/usr/bin:/bin","HOME":str(empty),"TMPDIR":str(scratch),
             "LANG":"C","LC_ALL":"C","HOST_NET_NS":os.readlink("/proc/self/ns/net")}
    except OSError:return "HOLD",0,"preflight"
    guard='printf "entered\\n" > "$1" && test "$(readlink /proc/self/ns/net)" != "$HOST_NET_NS" && test "$(awk -F: \'NR>2{gsub(/[[:space:]]/,"",$1); print $1}\' /proc/net/dev)" = lo && printf "passed\\n" >> "$1" && shift && exec "$@"'
    args=["unshare","--user","--map-root-user","--net","--fork","--kill-child=SIGKILL",
          "/bin/sh","-c",guard,"net-guard",str(marker),str(binary),"dir",str(path),
          "--exit-code","23","--redact=100","--no-banner","--no-color","--log-level","info",
          "--ignore-gitleaks-allow","--gitleaks-ignore-path",str(empty),"--max-decode-depth","0",
          "--max-archive-depth","0","--report-format","template","--report-template",str(template),
          "--report-path",str(count)]
    try:
        rc,stdout,stderr=bounded_process(args,env,empty)
        if marker.is_symlink() or (marker.exists() and (not marker.is_file() or marker.stat().st_size>16)):
            return "HOLD",0,"marker_invalid"
        observed=marker.read_bytes() if marker.is_file() else b""
        if count.is_symlink() or (count.exists() and (not count.is_file() or count.stat().st_size>16)):
            return "HOLD",0,"count_bound"
        raw=count.read_bytes() if count.is_file() else None
        return receipt_outcome(rc,size,stdout,stderr,raw,observed)
    except ScanFailure as exc:return "HOLD",0,exc.reason
    except (OSError,ValueError,subprocess.SubprocessError):return "HOLD",0,"process_failure"

def main():
    try:
        require(len(sys.argv) in (2,3) and sys.argv[1] in ("preview","report"))
        head=os.environ.get("GITHUB_SHA");event.admission("report",head)
        rows,excluded=exact_source(head)
        if sys.argv[1]=="preview":
            require(len(sys.argv)==2)
            print(json.dumps({"status":"PREVIEW_ONLY","commit":head,"scoped_files":len(rows),
                              "scoped_bytes":sum(r[2] for r in rows),"excluded":excluded}))
            return 0
        require(len(sys.argv)==3 and sys.platform=="linux")
        with tempfile.TemporaryDirectory(prefix="scoped-secrets-",dir=os.environ["RUNNER_TEMP"]) as tmp:
            scratch=Path(tmp);source=scratch/"source";empty=scratch/"empty"
            source.mkdir();empty.mkdir();binary=scratch/"gitleaks";template=scratch/"count.tmpl"
            template.write_bytes(b"{{len .}}\n")
            stage(head,rows,source)
            extract_binary(Path(sys.argv[2]),binary)
            outcomes=[scan_one(source/p,s,binary,scratch,template,empty) for p,_,s in rows]
            verify_stage(rows,source)
            require(git("rev-parse","HEAD").decode().strip()==head)
            status,measured,findings=scoped_summary(len(rows),excluded,outcomes)
            print(json.dumps({"status":status,"commit":head,"scoped_files":len(rows),
                              "measured_files":measured,"excluded":excluded,"findings":findings,
                              "archive_sha256":ARCHIVE_SHA,"diagnostics":diagnostic_summary(outcomes)}))
            return 0 if status=="SCOPED_NO_MATCHES" else 2
    except (OSError,ValueError,KeyError,UnicodeError,subprocess.SubprocessError,tarfile.TarError):
        print("HOLD (source, scanner or coverage evidence unavailable)")
        return 2

if __name__=="__main__":sys.exit(main())
