"""Exact event gate; no checkout or scanner effects."""
import json
import os
from pathlib import Path
import re
import sys

REPO = "altsun/dependency-updater"
SHA = re.compile(r"[0-9a-f]{40}\Z")

def valid_sha(value):
    return type(value) is str and SHA.fullmatch(value) is not None and value != "0"*40


def identity(meta):
    return (type(meta) is dict and meta.get("full_name") == REPO
            and type(meta.get("id")) is int and meta["id"] == 1385635242
            and meta.get("default_branch") == "main"
            and meta.get("visibility", "public") == "public"
            and type(meta.get("owner")) is dict and meta["owner"].get("login") == "altsun"
            and type(meta["owner"].get("id")) is int and meta["owner"]["id"] == 23631165
            and all(meta.get(k) is False for k in ("private", "fork", "archived", "disabled")))


def admitted(mode, env, payload, head):
    if type(payload) is not dict or not identity(payload.get("repository")):
        return "repository"
    if env.get("GITHUB_REPOSITORY") != REPO or env.get("GITHUB_REPOSITORY_OWNER") != "altsun" or env.get("GITHUB_REPOSITORY_ID") != "1385635242" or env.get("GITHUB_REPOSITORY_OWNER_ID") != "23631165":
        return "repository"
    if not valid_sha(head):
        return "head"
    if mode == "report":
        if env.get("GITHUB_EVENT_NAME") != "push":
            return "event"
        if env.get("GITHUB_REF") != "refs/heads/main" or payload.get("ref") != "refs/heads/main":
            return "ref"
        if not all(payload.get(k) is False for k in ("forced", "deleted", "created")):
            return "transition"
        if not valid_sha(payload.get("before")) or payload["before"] == head:
            return "transition"
        if env.get("GITHUB_SHA") != head or payload.get("after") != head:
            return "head"
    elif mode == "fixture":
        if env.get("GITHUB_EVENT_NAME") != "pull_request" or payload.get("action") not in (
                "opened", "synchronize", "reopened"):
            return "event"
        pr = payload.get("pull_request")
        if type(pr) is not dict or type(payload.get("number")) is not int or payload["number"] <= 0:
            return "pr"
        if env.get("GITHUB_REF") != f"refs/pull/{payload['number']}/merge":
            return "ref"
        left, right = pr.get("head"), pr.get("base")
        if type(left) is not dict or type(right) is not dict:
            return "pr"
        if not identity(left.get("repo")) or not identity(right.get("repo")) or right.get("ref") != "main":
            return "pr"
        if left.get("sha") != head or not valid_sha(right.get("sha")):
            return "head"
    else:
        return "event"
    return "PASS"


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate")
        obj[key] = value
    return obj


def reject_constant(value):
    raise ValueError("non-JSON constant")


def admission(mode, head):
    if any(os.environ.get(key) for key in ("RUNNER_DEBUG","ACTIONS_STEP_DEBUG","ACTIONS_RUNNER_DEBUG")):
        raise ValueError("debug disabled required")
    with Path(os.environ["GITHUB_EVENT_PATH"]).open("rb") as fd:
        raw=fd.read(4*1024*1024+1)
    if not 0<len(raw)<=4*1024*1024:
        raise ValueError("event size")
    payload=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=reject_constant)
    if admitted(mode,os.environ,payload,head)!="PASS":
        raise ValueError("context")


def main():
    try:
        mode=sys.argv[1]
        if mode not in ("report","fixture") or len(sys.argv)!=3:
            raise ValueError("mode")
        admission(mode,sys.argv[2])
    except (ValueError,OSError,KeyError,IndexError,RecursionError):
        print("HOLD (event identity unavailable)")
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
