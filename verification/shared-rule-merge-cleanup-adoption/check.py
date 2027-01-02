"""Offline exact Phase 1 policy-section adoption; no Git mutation or live authority."""
import hashlib
import itertools
import json
import os
import re
import tempfile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "47a2ebe0b25b84e7a590abaa7e22ce7a8e07fc33"
SOURCE = "320b1385ca3cde6140c07b17b60bebab3d491efb"
SOURCE_BLOB = "d7c3cc5ebf3db68f9d466c8846d085e8c331758b"
SOURCE_SHA256 = "ad552438bec7f1661040a639dfbf916ac9dcbb29dc763d37a4eb8e6f9c490212"
EXCERPT_SHA256 = "d854889acd1f950a5a92544c06860fb3f37f5723a807c17528c554b3b6b932ed"
BASE_AGENTS = "52a5ba1ae6c3b228cd4b131b3ef7ad77ea5408c1"
SNAPSHOT = ".agents/rules/shared/merge-cleanup-governance.md"
PROOF = "verification/shared-rule-merge-cleanup-adoption"
CANONICAL = PROOF + "/canonical-git.md"
MODIFIED = {"AGENTS.md", "verification/secret-scan/scan.py",
            "verification/secret-scan/check.py", "verification/secret-scan/README.md"}
PATHS = MODIFIED | {SNAPSHOT, CANONICAL, PROOF + "/check.py", PROOF + "/README.md"}
START = b"## Merge commits (required)\n"
NEXT = b"## Source code provenance\n"
APPEND = b"""\n## Shared merge-commit and post-merge governance (Phase 1)

Read and follow [the shared merge and cleanup governance sections](.agents/rules/shared/merge-cleanup-governance.md).
This adoption is limited to merge-commit governance and read-only cleanup
preview. Preserve all real refs and worktrees; **no operational cleanup,
automatic branch deletion, cleanup task, executor or hook installation**.
Phase 2 remains HOLD under Agent Ops #309; overall #288 remains open.
Repository merge settings and protected-branch rules require separate
authorized, verified changes; this file does not make or authorize them.
All existing attribution, verification and independent review rules remain in effect.
The new pinned sections supersede only merge-commit and post-merge cleanup
guidance in the historical full git snapshot. Retain that snapshot and all
other existing rules byte-for-byte; the older cleanup eligibility is not
operational authority in Phase 1.

Pinned canonical sections: [Merge commits](https://github.com/altsun/agent-ops/blob/320b1385ca3cde6140c07b17b60bebab3d491efb/catalog/rules/core/git.md#merge-commits-required)
and [Post-merge cleanup](https://github.com/altsun/agent-ops/blob/320b1385ca3cde6140c07b17b60bebab3d491efb/catalog/rules/core/git.md#post-merge-cleanup).
See the [offline adoption evidence](verification/shared-rule-merge-cleanup-adoption/README.md).
"""


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def get(rev, path):
    return git("show", rev + ":" + path)


def oid(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def extract(raw):
    lines = raw.splitlines(keepends=True)
    if lines.count(START) != 1 or lines.count(NEXT) != 1:
        return None
    start, end = lines.index(START), lines.index(NEXT)
    if start >= end:
        return None
    if end-start < 2 or lines[end-1] != b"\n" or lines[end-2] == b"\n":
        return None
    return b"".join(lines[start:end-1])


def check(paths, previous, agents, canonical, snapshot, additions):
    if paths != PATHS:
        return "paths"
    if oid(previous) != BASE_AGENTS:
        return "old-agents"
    if agents != previous + APPEND:
        return "agents"
    if oid(canonical) != SOURCE_BLOB or digest(canonical) != SOURCE_SHA256:
        return "canonical"
    if snapshot != extract(canonical) or digest(snapshot) != EXCERPT_SHA256:
        return "snapshot"
    if additions != PATHS - MODIFIED:
        return "historical-path"
    return "PASS"


def exercise(values):
    paths, old, agents, canon, snap, additions = values
    controls = [
        ("extra-path", (paths | {"unrelated"}, old, agents, canon, snap, additions), "paths"),
        ("missing-path", (paths - {SNAPSHOT}, old, agents, canon, snap, additions), "paths"),
        ("historical-agents", (paths, old+b"\n", old+b"\n"+APPEND, canon, snap, additions), "old-agents"),
        ("missing-pin", (paths, old, old, canon, snap, additions), "agents"),
        ("wrong-pin", (paths, old, agents.replace(SOURCE.encode(), b"0"*40), canon, snap, additions), "agents"),
        ("other-guidance", (paths, old, agents+b"\n", canon, snap, additions), "agents"),
        ("source-outside-excerpt", (paths, old, agents, b"X"+canon, snap, additions), "canonical"),
        ("truncated-source", (paths, old, agents, canon[:-1], snap, additions), "canonical"),
        ("phase2-removed", (paths, old, agents, canon, snap.replace(b"Phase 2", b"Phase X"), additions), "snapshot"),
        ("excerpt-boundary", (paths, old, agents, canon, snap+NEXT, additions), "snapshot"),
        ("existing-evidence", (paths, old, agents, canon, snap, additions-{CANONICAL}), "historical-path"),
    ]
    require(check(*values) == "PASS", "positive exact adoption")
    # Literal independently enumerated identity oracle: one valid world,
    # each bit corresponds to a separate attributable input perturbation.
    worlds = admitted = fp = fn = 0
    for bits in itertools.product((False, True), repeat=6):
        p = paths if bits[0] else paths | {"unrelated"}
        o = old if bits[1] else old+b"\n"
        a = o+APPEND if bits[2] else o+APPEND+b"\n"
        c = canon if bits[3] else b"X"+canon
        s = snap if bits[4] else snap+NEXT
        n = additions if bits[5] else additions-{CANONICAL}
        expected = bits == (True, True, True, True, True, True)
        actual = check(p, o, a, c, s, n) == "PASS"
        worlds += 1
        admitted += int(actual)
        fp += int(actual and not expected)
        fn += int(expected and not actual)
    require((worlds, admitted, fp, fn) == (64, 1, 0, 0), "finite oracle")
    for name, args, expected in controls:
        require(check(*args) == expected, "negative: "+name)
    # Independent literal safety witnesses in the authentic excerpt:
    # these do not substitute for the canonical byte identity gate.
    witnesses = [
        b"MUST allow merge commits and disable\nsquash/rebase merges",
        b"Platform automatic branch deletion MUST remain disabled in Phase 1:",
        b"**Phase 1 (#288): read-only preview and governance only.**",
        b"Retain all real\ncandidate refs and worktrees under this workflow",
        b"ELIGIBLE is a decision, not authority.",
        b"Operational cleanup is a separate Phase 2 gate (#309).",
        b"Legacy squash/rebase without ancestry: LEGACY_NON_ANCESTOR/HOLD.",
    ]
    for literal in witnesses:
        require(snap.count(literal) == 1, "missing/duplicate safety witness")
    # Actual predicate-omission mutants: evaluate modified check source in a
    # fresh function namespace and require the matching reason-specific
    # counterexample to become an erroneous accept (non-vacuous mutant).
    src = Path(__file__).read_text(encoding="utf-8")
    mutants = [
        ("if paths != PATHS:", "extra-path"),
        ("if oid(previous) != BASE_AGENTS:", "historical-agents"),
        ("if agents != previous + APPEND:", "wrong-pin"),
        ("if oid(canonical) != SOURCE_BLOB or digest(canonical) != SOURCE_SHA256:", "source-outside-excerpt"),
        ("if snapshot != extract(canonical) or digest(snapshot) != EXCERPT_SHA256:", "phase2-removed"),
        ('if additions != PATHS - MODIFIED:', "existing-evidence"),
    ]
    for predicate, case in mutants:
        # Exactly the real guard line, not its quoted mutant description.
        line = "\n    "+predicate+"\n"
        require(src.count(line) == 1, "mutation target identity")
        variant = src.replace(line, "\n    if False:\n", 1)
        scope = {"__name__": "offline_mutant", "__file__": __file__}
        exec(compile(variant, "<offline-mutant>", "exec"), scope)
        args = next(args for name, args, _ in controls if name == case)
        require(scope["check"](*values) == "PASS", "mutant rejects positive")
        require(scope["check"](*args) == "PASS", "surviving/non-vacuous mutant: "+case)
    # Marker parser controls distinct from digest identity.
    require(extract(canon) == snap, "exact extraction")
    for wrong in (canon.replace(START, b""), canon+START, canon+NEXT, NEXT+canon.replace(NEXT, b"")):
        require(extract(wrong) is None, "invalid section boundary")
    return {"worlds": worlds, "admitted": admitted, "fp": fp, "fn": fn,
            "positive_safety_witnesses": len(witnesses), "negative": len(controls)+4,
            "mutants_killed": len(mutants)}


def entries(reader, rev):
    if rev == "":
        raw = reader("ls-files", "--stage", "-z", "--", *sorted(PATHS))
    else:
        raw = reader("ls-tree", "-z", rev, "--", *sorted(PATHS))
    rows = []
    for item in raw.split(b"\0"):
        if not item:
            continue
        meta, path = item.split(b"\t", 1)
        parts = meta.decode("ascii").split(" ")
        if rev == "":
            mode, oid_value, stage = parts
            kind = "blob" if mode in {"100644", "100755", "120000"} else "other"
        else:
            mode, kind, oid_value = parts
            stage = "0"
        rows.append((path.decode("utf-8"), mode, kind, stage, oid_value))
    return rows


def observe(reader, rev):
    parents = None if rev == "" else reader("show", "-s", "--format=%P", rev).decode().split()
    return entries(reader, rev), parents


def check_metadata(rows, parents, staged):
    names = [row[0] for row in rows]
    if len(names) != len(PATHS) or set(names) != PATHS:
        return "entry-membership"
    if any(row[1] != "100644" or row[2] != "blob" for row in rows):
        return "entry-mode"
    if any(row[3] != "0" for row in rows):
        return "entry-stage"
    if any(re.fullmatch(r"[0-9a-f]{40}", row[4]) is None for row in rows):
        return "entry-oid"
    if (staged and parents is not None) or (not staged and parents != [BASE]):
        return "parents"
    return "PASS"


def git_fixtures(source_rows):
    # Only the disposable fixture writes Git objects/index; the source object
    # store is an alternate for read-only exact-identity lookup. No checkout,
    # actual symlink, branch, tag, hook, provider, or remote is involved.
    objects = git("rev-parse", "--path-format=absolute", "--git-path", "objects").decode().strip()
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_TERMINAL_PROMPT": "0", "GIT_AUTHOR_NAME": "Synthetic fixture",
                "GIT_AUTHOR_EMAIL": "fixture@example.invalid", "GIT_COMMITTER_NAME": "Synthetic fixture",
                "GIT_COMMITTER_EMAIL": "fixture@example.invalid"})
    witnesses = {}
    with tempfile.TemporaryDirectory(prefix="du-phase1-git-fixture-") as directory:
        def fixture(*args, data=None):
            return subprocess.check_output(["git", "-C", directory, *args], input=data, env=env)

        fixture("init", "--quiet", "--template=")
        (Path(directory)/".git"/"objects"/"info"/"alternates").write_bytes(
            objects.encode("utf-8")+b"\n"
        )
        fixture("read-tree", BASE)
        oids = {path: oid_value for path, _, _, _, oid_value in source_rows}

        def stage(path, mode):
            fixture("update-index", "--add", "--cacheinfo", mode+","+oids[path]+","+path)

        for path in sorted(PATHS):
            stage(path, "100644")

        def commit(*parents):
            tree = fixture("write-tree").decode().strip()
            args = ["commit-tree", tree]
            for parent in parents:
                args.extend(["-p", parent])
            return fixture(*args, data=b"Synthetic identity fixture\n").decode().strip()

        def verdict(rev, expected, name):
            rows, parents = observe(fixture, rev)
            staged = rev == ""
            require(check_metadata(rows, parents, staged) == expected, "actual Git: "+name)
            if expected != "PASS":
                witnesses[name] = (rows, parents, staged)
            return rows, parents, staged

        pos = verdict("", "PASS", "staged-ordinary")
        verdict(commit(BASE), "PASS", "committed-ordinary")
        for path in sorted(PATHS):
            for mode in ("120000", "100755"):
                stage(path, mode)
                verdict("", "entry-mode", "staged-"+mode+"-"+path)
                verdict(commit(BASE), "entry-mode", "committed-"+mode+"-"+path)
                stage(path, "100644")

        # One actual single-stage nonzero entry (no unmerged filesystem data).
        chosen = SNAPSHOT
        index_info = (f"0 {'0'*40}\t{chosen}\n"
                      f"100644 {oids[chosen]} 1\t{chosen}\n").encode()
        fixture("update-index", "--index-info", data=index_info)
        verdict("", "entry-stage", "nonzero-stage")
        fixture("read-tree", BASE)
        for path in sorted(PATHS):
            stage(path, "100644")
        previous = fixture("rev-parse", BASE+"^1").decode().strip()
        verdict(commit(BASE, previous), "parents", "two-parents")
        verdict(commit(previous), "parents", "wrong-parent")
        verdict(commit(), "parents", "no-parent")
        # Actual missing index path demonstrates exact membership independent
        # of the six existing content predicates.
        fixture("update-index", "--index-info", data=(f"0 {'0'*40}\t{SNAPSHOT}\n").encode())
        verdict("", "entry-membership", "missing-entry")

    src = Path(__file__).read_text(encoding="utf-8")
    mutants = [
        ("if len(names) != len(PATHS) or set(names) != PATHS:", "missing-entry"),
        ('if any(row[1] != "100644" or row[2] != "blob" for row in rows):',
         "staged-120000-"+SNAPSHOT),
        ('if any(row[3] != "0" for row in rows):', "nonzero-stage"),
        ("if (staged and parents is not None) or (not staged and parents != [BASE]):",
         "two-parents"),
    ]
    for predicate, case in mutants:
        line = "\n    "+predicate+"\n"
        require(src.count(line) == 1, "metadata mutation target")
        scope = {"__name__": "offline_metadata_mutant", "__file__": __file__}
        exec(compile(src.replace(line, "\n    if False:\n", 1), "<metadata-mutant>", "exec"), scope)
        require(scope["check_metadata"](*pos) == "PASS", "metadata mutant positive")
        require(scope["check_metadata"](*witnesses[case]) == "PASS", "metadata mutant witness")
    return {"actual_git_positive": 2, "actual_git_negative": len(witnesses),
            "metadata_mutants_killed": len(mutants)}


def main():
    require(len(sys.argv) == 2, "usage: check.py --staged | exact-candidate")
    staged = sys.argv[1] == "--staged"
    rev = "" if staged else sys.argv[1]
    if staged:
        require(git("rev-parse", "HEAD").decode().strip() == BASE, "staged base")
        paths_raw = git("diff", "--cached", "--name-only", "-z", BASE)
    else:
        require(rev == "HEAD" or re.fullmatch(r"[0-9a-f]{40}", rev) is not None,
                "expected exact commit")
        rev = git("rev-parse", "--verify", rev+"^{commit}").decode().strip()
        paths_raw = git("diff", "--name-only", "-z", BASE, rev)
    rows, parents = observe(git, rev)
    require(check_metadata(rows, parents, staged) == "PASS", "candidate mode/parent mismatch")
    paths = set(filter(None, paths_raw.decode().split("\0")))
    additions = {p for p in PATHS - MODIFIED if not git("ls-tree", "-z", BASE, "--", p)}
    vals = (paths, get(BASE, "AGENTS.md"), get(rev, "AGENTS.md"),
            get(rev, CANONICAL), get(rev, SNAPSHOT), additions)
    result = exercise(vals)
    result.update(git_fixtures(rows))
    result.update({"status": "PASS", "base": BASE, "source": SOURCE, "source_blob": SOURCE_BLOB,
                   "source_sha256": SOURCE_SHA256, "excerpt_sha256": EXCERPT_SHA256,
                   "snapshot_blob": oid(vals[4]), "agents_blob": oid(vals[2]),
                   "paths": sorted(paths), "authority": "NONE"})
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
