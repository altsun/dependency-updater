"""Offline exact-tree onboarding receipt; no network, scanner or deployment."""
import hashlib
from pathlib import Path
import subprocess
import sys

BASE = "8e33646b1e361046f5208022957181b3fe34543e"
BASE_TREE = "76ff3e423be89beba96f6db1f584add35a6040f7"
SOURCE = "3ed63a542d6690522f759a8c5f4a240a244da6f9"
# Independently observed GitHub tree entries at BASE, not computed from the candidate.
BASELINE = {
    ".github/verification/pages-policy.md": ("100644", "a176db849d253d69af400e4cdd718e95a2204939"),
    ".github/verification/pages-policy.mjs": ("100644", "83e29e11fd9072e6e60758e3c2c697b379ab791f"),
    ".github/workflows/pages.yml": ("100644", "29a1199c0d959a6e9a7d6b52e9a5b90d1e5401b6"),
    ".nojekyll": ("100644", "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"),
    "README.md": ("100644", "631dc5da7cc8edd4c926fa970b470669bcc42b66"),
    "css/style.css": ("100644", "ab565820c9435490e9817ccc861a9fdf9f851c68"),
    "index.html": ("100644", "49a61c74fa4c262b8b37767cdf97e09751c56bde"),
    "js/app.js": ("100644", "7c3b51db92df518d2ecb4aa1f6f518094e352d6e"),
    "js/github.js": ("100644", "51e66fe87e7f4dc38704d598a2c2bd4bd2065140"),
    "js/manifests.js": ("100644", "e3b82fb3dc8366e913aad0b1c173991fd973b2fa"),
    "js/pr.js": ("100644", "5dd3f5635934567ec968c8135cd070ecf6263b42"),
    "js/registry.js": ("100644", "221e080de048446972e05967f8efe2322ca70237"),
    "js/scan.js": ("100644", "cf3606323d4bc6e6ad90274f5833b740ca223f1e"),
    "js/semver.js": ("100644", "c27820d680e392646fb13db614cf7ad6ccdf8185"),
    "test/smoke.mjs": ("100644", "47d0b68b6742d555f685ab4f7bc81a0a7b5f2ab7"),
}
# Canonical source blob identifiers observed independently at SOURCE.
RULES = {
    ".agents/rules/shared/git.md": "824be46b8f8ad0997c9d0325e20ae84d50b31d66",
    ".agents/rules/shared/verification.md": "342cb5bcf6cf8a1dd880ba7d22f8315dfdc7f65a",
    ".agents/rules/shared/coderabbit.md": "fc791c55484508a66a5d84005f76d93110f7b585",
}
ADDED = set(RULES) | {
    "AGENTS.md",
    ".github/verification/shared-rule-onboarding.py",
    ".github/verification/shared-rule-onboarding.md",
}
EXPECTED = set(BASELINE) | ADDED


class CheckError(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise CheckError(reason)


def blob(data):
    return hashlib.sha1(
        f"blob {len(data)}\0".encode("ascii") + data,
        usedforsecurity=False,
    ).hexdigest()


def validate(entries, data):
    require(not (EXPECTED - set(entries)), "missing-path")
    require(not (set(entries) - EXPECTED), "unexpected-path")
    require(set(data) == EXPECTED, "working-copy-scope")
    for name in sorted(EXPECTED):
        mode, oid = entries[name]
        require(mode == BASELINE.get(name, ("100644", ""))[0], "mode:" + name)
        require(blob(data[name]) == oid, "working-copy-blob:" + name)
        if name in BASELINE:
            require((mode, oid) == BASELINE[name], "base-blob:" + name)
        if name in RULES:
            require(oid == RULES[name], "rule-blob:" + name)
    guide = data["AGENTS.md"].decode("utf-8")
    links = set()
    for path in sorted(RULES):
        kind = Path(path).stem
        canonical = f"https://github.com/altsun/agent-ops/blob/{SOURCE}/catalog/rules/core/{kind}.md"
        links.add(canonical)
        require(f"({path})" in guide, "local-link:" + kind)
        require(f"({canonical})" in guide, "source-link:" + kind)
    # All canonical links must be explicit and correspond to exactly this pinned set.
    observed = {part.split(")", 1)[0] for part in guide.split("(")
                if part.startswith("https://github.com/altsun/agent-ops/blob/")}
    require(observed == links, "source-link-set")


def read_index(root):
    output = subprocess.run(
        ["git", "ls-files", "--stage", "-z"], cwd=root, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout
    entries = {}
    for part in output.split(b"\0"):
        if not part:
            continue
        meta, path = part.split(b"\t", 1)
        mode, oid, stage = meta.decode("ascii").split(" ")
        name = path.decode("utf-8")
        require(stage == "0" and name not in entries, "index-conflict")
        entries[name] = (mode, oid)
    require(not (EXPECTED - set(entries)), "missing-path")
    require(not (set(entries) - EXPECTED), "unexpected-path")
    data = {}
    for name in sorted(EXPECTED):
        path = root / name
        require(not path.is_symlink() and path.is_file() and path.resolve().is_relative_to(root),
                "ordinary-file:" + name)
        data[name] = path.read_bytes()
    return entries, data


def negative_controls(entries, data):
    # Fixed known-invalid cases, selected from the policy requirements, not
    # from the validator's observed outputs. Each must reach its named guard.
    controls = []
    def changed(name, content, reason):
        e, d = dict(entries), dict(data)
        d[name] = content
        e[name] = (e[name][0], blob(content))
        controls.append((e, d, reason))

    changed("js/app.js", data["js/app.js"] + b" ", "base-blob:js/app.js")
    changed(".github/workflows/pages.yml", data[".github/workflows/pages.yml"] + b" ",
            "base-blob:.github/workflows/pages.yml")
    for path in sorted(RULES):
        changed(path, data[path] + b" ", "rule-blob:" + path)
    guide = data["AGENTS.md"]
    source_pin = (f"https://github.com/altsun/agent-ops/blob/{SOURCE}/catalog/rules/core/git.md").encode()
    changed("AGENTS.md", guide.replace(source_pin, source_pin.replace(SOURCE.encode(), b"0"*40)),
            "source-link:git")
    changed("AGENTS.md", guide.replace(b"(.agents/rules/shared/git.md)", b"(missing.md)"),
            "local-link:git")
    e, d = dict(entries), dict(data)
    del e[".agents/rules/shared/git.md"]; del d[".agents/rules/shared/git.md"]
    controls.append((e, d, "missing-path"))
    e, d = dict(entries), dict(data)
    e["unexpected.txt"] = ("100644", blob(b"synthetic")); d["unexpected.txt"] = b"synthetic"
    controls.append((e, d, "unexpected-path"))
    e, d = dict(entries), dict(data)
    e["AGENTS.md"] = ("100755", e["AGENTS.md"][1])
    controls.append((e, d, "mode:AGENTS.md"))
    e, d = dict(entries), dict(data)
    d["AGENTS.md"] += b" "
    controls.append((e, d, "working-copy-blob:AGENTS.md"))
    for e, d, expected_reason in controls:
        require(e != entries or d != data, "vacuous-control")
        try:
            validate(e, d)
        except CheckError as exc:
            require(str(exc) == expected_reason, "wrong-control-reason")
        else:
            raise CheckError("negative-control-accepted")
    return len(controls)


def main():
    root = Path(__file__).resolve().parents[2]
    entries, data = read_index(root)
    validate(entries, data)
    count = negative_controls(entries, data)
    print(f"PASS: {len(BASELINE)} baseline blobs unchanged, {len(RULES)} exact canonical snapshots, "
          f"{len(ADDED)} allowed new paths; 1 valid case, {count} reason-specific negative controls; "
          "FP=0 FN=0 on this finite known-answer set.")
    print(f"base={BASE} tree={BASE_TREE} source={SOURCE}; no remote, scanner or deploy.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (CheckError, OSError, UnicodeError, subprocess.CalledProcessError) as exc:
        print("HOLD: " + str(exc), file=sys.stderr)
        sys.exit(1)
