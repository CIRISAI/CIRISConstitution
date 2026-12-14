#!/usr/bin/env python3
"""ci_once.py: whether a pull request's run of a workflow repeats the run a push started on the same tree.

A run of a pull request checks the merged tree. Where that tree is the tree of the pull request's head, and a push of
that head started a run of the same workflow that was not cancelled, the push's run checks the same tree and its
result stands on the same commit, so the pull request's run is left out. In every other case it runs: the base has
moved past the head, the head is another repository's, no push started a run (a push made with the workflow's own
token starts none), the push's run was cancelled, or the answer cannot be had.

  python3 tools/ci_once.py <workflow file>   print `run=true` or `run=false` for $GITHUB_OUTPUT, and why on stderr
  python3 tools/ci_once.py --self-test       planted events get the answers expected
"""
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args):
    return subprocess.run(("git", "-C", ROOT) + args, capture_output=True, text=True)


def same_tree(head_sha):
    """True when the checked-out commit and `head_sha` have one tree; None when `head_sha` cannot be had."""
    if git("cat-file", "-e", head_sha + "^{commit}").returncode != 0 and git("fetch", "--no-tags", "--depth=1", "origin", head_sha).returncode != 0:
        return None
    here, there = git("rev-parse", "HEAD^{tree}"), git("rev-parse", head_sha + "^{tree}")
    if here.returncode != 0 or there.returncode != 0: return None
    return here.stdout.strip() == there.stdout.strip()


def push_run(repo, workflow, head_sha, token):
    """True when a push of `head_sha` started a run of the workflow that was not cancelled."""
    url = (f"https://api.github.com/repos/{repo}/actions/workflows/{urllib.parse.quote(workflow)}/runs"
           f"?head_sha={urllib.parse.quote(head_sha)}&event=push&per_page=20")
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                               "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        runs = json.load(r).get("workflow_runs", [])
    return any(r.get("event") == "push" and r.get("head_sha") == head_sha and r.get("conclusion") not in ("cancelled", "skipped", "stale")
               for r in runs)


def decide(event_name, event, repo, tree_is_heads, pushed):
    """(whether the run goes on, why). `tree_is_heads` and `pushed` take the head commit and answer as the two
    functions above do; either may raise."""
    if event_name != "pull_request": return True, f"a run of {event_name or 'no event'} is no pull request's"
    head = (event.get("pull_request") or {}).get("head") or {}
    sha = head.get("sha")
    if (head.get("repo") or {}).get("full_name") != repo: return True, "the head is another repository's, so no push here ran it"
    if not sha: return True, "the pull request names no head commit"
    try:
        same = tree_is_heads(sha)
        if same is None: return True, "the head commit cannot be had"
        if not same: return True, "the merged tree is not the head's tree, so no push ran it"
        if not pushed(sha): return True, "no push of the head started a run that still stands"
    except Exception as e:                                               # no answer is no leave
        return True, f"the answer could not be had ({type(e).__name__})"
    return False, f"the merged tree is the tree of {sha[:8]}, which a push ran"


def self_test():
    pr = lambda full="o/r", sha="a" * 40: {"pull_request": {"head": {"sha": sha, "repo": {"full_name": full}}}}
    yes, no, unknown = (lambda s: True), (lambda s: False), (lambda s: None)
    def boom(s): raise OSError("no network")
    cases = [
        ("a push", decide("push", {}, "o/r", yes, yes), True),
        ("a manual run", decide("workflow_dispatch", {}, "o/r", yes, yes), True),
        ("no event", decide("", {}, "o/r", yes, yes), True),
        ("a pull request whose tree a push ran", decide("pull_request", pr(), "o/r", yes, yes), False),
        ("a pull request whose base moved past its head", decide("pull_request", pr(), "o/r", no, yes), True),
        ("a pull request whose head no push ran", decide("pull_request", pr(), "o/r", yes, no), True),
        ("a pull request from another repository", decide("pull_request", pr("x/r"), "o/r", yes, yes), True),
        ("a pull request from a repository that is gone", decide("pull_request", {"pull_request": {"head": {"sha": "a" * 40, "repo": None}}}, "o/r", yes, yes), True),
        ("a pull request that names no head", decide("pull_request", pr(sha=None), "o/r", yes, yes), True),
        ("a pull request whose head cannot be had", decide("pull_request", pr(), "o/r", unknown, yes), True),
        ("a pull request when the trees cannot be read", decide("pull_request", pr(), "o/r", boom, yes), True),
        ("a pull request when the runs cannot be read", decide("pull_request", pr(), "o/r", yes, boom), True),
        ("a pull request event with nothing in it", decide("pull_request", {}, "o/r", yes, yes), True),
    ]
    return [f"{what}: decided {got[0]}, expected {want}" for what, got, want in cases if got[0] != want], len(cases)


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--self-test":
        bad, n = self_test()
        for b in bad: print("FAIL " + b)
        if bad: sys.exit(1)
        print(f"ci once self-test: {n} planted events get the answers expected")
        return
    if not arg or arg.startswith("-"):
        print(__doc__)
        sys.exit(2)
    event = {}
    if os.environ.get("GITHUB_EVENT_PATH") and os.path.exists(os.environ["GITHUB_EVENT_PATH"]):
        with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f: event = json.load(f)
    repo, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
    run, why = decide(os.environ.get("GITHUB_EVENT_NAME", ""), event, repo, same_tree, lambda sha: push_run(repo, arg, sha, token))
    print(f"ci once: {'this run goes on' if run else 'this run is left out'}: {why}.", file=sys.stderr)
    print(f"run={'true' if run else 'false'}")


if __name__ == "__main__":
    main()
