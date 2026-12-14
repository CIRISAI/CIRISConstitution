#!/usr/bin/env python3
"""formal_plan.py: which jobs of .github/workflows/formal.yml a run starts, and how many run at once.

Lanes. The jobs run in LANES, one job of a lane at a time, so a run holds at most len(LANES) runners. A job waits for
the job before it in its lane and then runs whatever that job's result was. Where the plan itself does not pass, every
job runs and the run does not pass, so a fault in this file leaves nothing unchecked and is seen. A last job passes
only when every job the plan started passed, so a run passes only when they did.

Which jobs. A manual run and a push to main start every job, and so does a run that has no base. Any other run starts
the jobs of ALWAYS, and each other job when one of its inputs differs from the base. A job's inputs are the files under
its directories, the files at the top of formal/ that its steps and scripts name, its own steps in the workflow, and
what the workflow sets for every job. Its directories are the directories under formal/ that its steps name, and every
directory that the files in them name or link to. A job is in ALWAYS when its steps read tables and tools outside
formal/, so that no list of directories bounds what it reads. This file, the plan job and the last job are inputs of
no job: --check holds them, and the consistency workflow runs --check on every push.

The base. A run is compared with a commit on which a push or a manual run of this workflow passed. Every job has
passed on inputs identical to that commit's: a run leaves a job out only when its inputs are those of such a commit,
and a run passes only when every job it started passed. A push is compared with the newest such commit of its branch,
and of main where its branch has none. A pull request is compared with the newest such commit of its head branch,
where that is a branch of this repository, and else of its base branch. What is compared is the tree the run checks
out, which for a pull request is the merged tree. A run that a later push cancelled, or that did not pass, is never a
base, so its jobs stay owed to the next run. A run of a pull request is never a base.

What is not an input. The tools a job installs (the JDK, the Lean installer, the runner's image) are not in the tree. A
change in one of them is met by the next run that starts the job, and by every push to main and every manual run.
Before a release is cut, a manual run on the head of its branch starts every job.

  python3 tools/formal_plan.py --plan        print `run=,<id>,<id>,` for $GITHUB_OUTPUT, from the event in the environment
  python3 tools/formal_plan.py --settle      from $NEEDS, the results of a run's jobs: every job the plan started passed
  python3 tools/formal_plan.py --write       set each job's `needs:` and `if:` lines in the workflow from LANES
  python3 tools/formal_plan.py --check       the workflow is the one --write gives, every job is in one lane, the plan
                                             job and the last job are as this file expects, and no job outside ALWAYS
                                             names a path outside formal/ in its steps or its scripts
  python3 tools/formal_plan.py --self-test   planted runs start the jobs expected, and planted faults are refused
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOW = ".github/workflows/formal.yml"
SELF = "tools/formal_plan.py"
PLAN = "plan"          # the first job: it decides which jobs start
SETTLED = "settled"    # the last job: it passes only when every job the plan started passed
SPECIAL = (PLAN, SETTLED)

# A job in ALWAYS starts on every run.
ALWAYS = ("reciprocity", "cutover", "lean-axioms")

# One job of a lane runs at a time. The first lane is the longest job alone; each other lane starts with a short job.
LANES = (
    ("tlc",),
    ("reciprocity", "authority", "membership"),
    ("cutover", "guarantees", "self_roster", "mesh_life"),
    ("lean-axioms", "census_ballot", "consent", "suite_churn"),
    ("onion_layers", "receipt_gate", "root_placement", "retirement", "halt", "mesh", "cewp_node", "two_path", "roster",
     "mls_commit", "withdraws", "benefit_capacity"),
)

PLAN_RUN = f'run: python3 {SELF} --check && python3 {SELF} --plan >> "$GITHUB_OUTPUT"'
SETTLE_RUN = f"run: python3 {SELF} --settle"
# What the workflow may hold outside its jobs without being an input of every job.
NEUTRAL = ("name", "on", "permissions", "concurrency", "jobs")
JOB = re.compile(r"^  ([A-Za-z0-9_-]+):\s*$")
LANE_LINE = re.compile(r"^    (needs|if):")
NAME = r"[A-Za-z0-9_][A-Za-z0-9_.-]*"


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as f:
        return f.read()


def git(*args):
    return subprocess.run(("git", "-C", ROOT) + args, capture_output=True, text=True)


def root_entries():
    """The tracked entries at the top of the repository other than formal/: (the directories, the files)."""
    dirs = set(git("ls-tree", "-d", "--name-only", "HEAD").stdout.split())
    every = set(git("ls-tree", "--name-only", "HEAD").stdout.split())
    return sorted(dirs - {"formal"}), sorted(every - dirs)


ROOT_DIRS, ROOT_FILES = root_entries()


class Malformed(Exception):
    """The workflow is not in the shape this file reads."""


def job_blocks(text):
    """The jobs of the workflow, in order: (the lines, id -> (first line index, last line index exclusive))."""
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if re.match(r"^jobs:\s*(#.*)?$", l)), None)
    if start is None: raise Malformed("the workflow has no `jobs:` line")
    heads = [(i, JOB.match(l).group(1)) for i, l in enumerate(lines) if i > start and JOB.match(l)]
    if not heads: raise Malformed("the workflow has no job")
    return lines, {name: (i, heads[k + 1][0] if k + 1 < len(heads) else len(lines)) for k, (i, name) in enumerate(heads)}


def formal_named(text):
    """What a text names under formal/, by `formal/<name>` or by `../<name>` from any depth: (directories, files at
    the top of formal/). Naming too many only starts a job more often."""
    names = {n.rstrip(".") for n in re.findall(r"formal/(%s)" % NAME, text) + re.findall(r"\.\./(%s)" % NAME, text)}
    at = lambda n: os.path.join(ROOT, "formal", n)
    return {n for n in names if os.path.isdir(at(n))}, {n for n in names if os.path.isfile(at(n))}


def outside_named(text):
    """The ways a text reaches out of formal/, as phrases; empty when it does not. A top directory of the repository
    is named where it starts a path, follows `../` or follows a shell variable. A top file is named after `../../`."""
    dirs = "|".join(re.escape(d) for d in ROOT_DIRS)
    found = {f"names {m}/" for m in re.findall(r"(?<![A-Za-z0-9_./-])(?:\./)?(%s)/" % dirs, text)}
    found |= {f"names {m}/ by `../`" for m in re.findall(r"(?<=\.\./)(%s)(?![A-Za-z0-9_.-])" % dirs, text)}
    found |= {f"names {m}/ under a variable" for m in re.findall(r"\$\{?\w+\}?\"?/(%s)(?![A-Za-z0-9_-])" % dirs, text)}
    found |= {f"names {m} at the top of the repository" for m in re.findall(r"\.\./\.\./(%s)" % NAME, text)
              if m.rstrip(".") in ROOT_FILES}
    if re.search(r"rev-parse|--show-toplevel|GITHUB_WORKSPACE", text): found.add("finds the top of the repository at run time")
    if re.search(r"(?<![A-Za-z0-9_.-])\.\./\.\.(?![/A-Za-z0-9_.-])", text): found.add("leaves formal/ by `../..`")
    return sorted(found)


def script_reach(d, python):
    """What the files under formal/<d> name or link to: (directories under formal/, files at the top of formal/, ways
    out of formal/). Every model, configuration and script is read for the directories it names, a comment included.
    Only a script can read a file at run time, so only a shell script, and a Python file where the job runs Python or
    a shell script of the directory names one, is read for files and for ways out. A link counts as its target."""
    texts, formal, files, outside = [], set(), set(), set()
    for root, dirnames, filenames in os.walk(os.path.join(ROOT, "formal", d)):
        for fn in sorted(dirnames + filenames):
            full = os.path.join(root, fn)
            path = os.path.relpath(full, ROOT)
            if os.path.islink(full):
                target = os.path.relpath(os.path.realpath(full), ROOT)
                parts = target.split(os.sep)
                if parts[0] == "formal" and len(parts) > 2: formal.add(parts[1])
                elif parts[0] == "formal" and len(parts) == 2: files.add(parts[1])
                else: outside.add(f"{path} links to {target}")
            elif fn in filenames and fn.endswith((".sh", ".py", ".tla", ".cfg", ".lean")):
                texts.append((path, read(path)))
    python = python or any(p.endswith(".sh") and re.search(r"python|\.py\b", t) for p, t in texts)
    for path, t in texts:
        if path.endswith(".py") and not python: continue
        named_dirs, named_files = formal_named(t)
        formal |= named_dirs
        if not path.endswith((".sh", ".py")): continue
        files |= named_files
        outside.update(f"{path} {o}" for o in outside_named(t))
        if path.endswith(".py") and re.search(r"sys\.path|__file__|getcwd|\.cwd\(", t): outside.add(f"{path} resolves paths at run time")
    return formal - {d}, files, outside


def inputs(text=None):
    """For each job outside ALWAYS: (its directories, closed over what their files name or link to; the files at the
    top of formal/ that its steps and scripts name; the ways it reaches out of formal/)."""
    lines, blocks = job_blocks(read(WORKFLOW) if text is None else text)
    out = {}
    for name, (a, b) in blocks.items():
        if name in SPECIAL or name in ALWAYS: continue
        block = "\n".join(lines[a:b])
        named_dirs, files = formal_named(block)
        seen, todo = set(), sorted(named_dirs)
        outside = {f"its steps {o}" for o in outside_named(block)}
        if re.search(r"uses:\s*\./", block): outside.add("its steps use an action of this repository")
        if re.search(r"^    strategy:|\$\{\{\s*matrix\.", block, re.M): outside.add("it is a matrix job, whose directories are not named in its steps")
        while todo:
            d = todo.pop()
            if d in seen: continue
            seen.add(d)
            formal, f, o = script_reach(d, "python" in block)
            files |= f
            outside |= o
            todo.extend(sorted(formal - seen))
        out[name] = (seen, files, outside)
    return out


def for_every_job(text):
    """What the workflow sets outside its jobs that reaches every job: every top-level block but those of NEUTRAL,
    without comments and blank lines."""
    lines, blocks = job_blocks(text)
    out, keep = [], False
    for l in lines[:min(a for a, _ in blocks.values())]:
        if not l.strip() or l.lstrip().startswith("#"): continue
        if not l.startswith((" ", "\t")): keep = re.split(r"[:\s]", l.strip("'\""), 1)[0].strip("'\"") not in NEUTRAL
        if keep: out.append(l.rstrip())
    return out


def own_steps(text):
    """Each job's own text, without the `needs:` and `if:` lines this file writes."""
    lines, blocks = job_blocks(text)
    return {n: "\n".join(l for l in lines[a:b] if not LANE_LINE.match(l)).rstrip() for n, (a, b) in blocks.items() if n not in SPECIAL}


def steps_changed_since(old_text, new_text):
    """The jobs of the new workflow whose own steps are not those of the old one. None, which starts every job, when
    the old one cannot be read or what the workflow sets for every job differs."""
    if old_text is None: return None
    try:
        if for_every_job(old_text) != for_every_job(new_text): return None
        old, new = own_steps(old_text), own_steps(new_text)
    except Malformed: return None
    return sorted(n for n in new if old.get(n) != new[n])


def jobs_for(changed, ins, every, steps_changed=()):
    """The jobs a run starts. `changed` is the changed paths, or None for every job. `ins` is inputs(), `every` is
    every job of the workflow, and `steps_changed` is the jobs whose own steps changed, or None when that is not known."""
    if changed is None or steps_changed is None: return list(every)
    run = set(ALWAYS) | set(steps_changed)
    for name, (dirs, files, _) in ins.items():
        if any(p.startswith(f"formal/{d}/") for p in changed for d in dirs) or any(f"formal/{f}" in changed for f in files): run.add(name)
    return [j for j in every if j in run]


def wanted_lines(name):
    if name == SETTLED:
        return [f"    needs: [{', '.join((PLAN,) + tuple(n for lane in LANES for n in lane))}]", "    if: ${{ !cancelled() }}"]
    lane = next(l for l in LANES if name in l)
    i = lane.index(name)
    needs = f"    needs: [{PLAN}]" if i == 0 else f"    needs: [{PLAN}, {lane[i - 1]}]"
    return [needs, "    if: ${{ !cancelled() && (needs.%s.result != 'success' || contains(needs.%s.outputs.run, ',%s,')) }}" % (PLAN, PLAN, name)]


def apply(text):
    """The workflow with each job's `needs:` and `if:` set from LANES, directly under its `name:` line."""
    lines, blocks = job_blocks(text)
    out = list(lines[:min(a for a, _ in blocks.values())])
    for name, (a, b) in blocks.items():
        block = lines[a:b]
        if name != PLAN:
            block = [l for l in block if not LANE_LINE.match(l)]
            while block and not block[-1].strip(): block.pop()               # one blank line between jobs
            block.append("")
            at = next((i for i, l in enumerate(block) if re.match(r"^    name:", l)), None)
            if at is None: raise Malformed(f"job {name} has no `name:` line")
            block[at + 1:at + 1] = wanted_lines(name)
        out.extend(block)
    return "\n".join(out)


def check(text=None):
    """Every fault found, as a list of sentences."""
    text = read(WORKFLOW) if text is None else text
    try: lines, blocks = job_blocks(text)
    except Malformed as e: return [str(e)]
    errs = []
    jobs = [n for n in blocks if n not in SPECIAL]
    laned = [n for lane in LANES for n in lane]
    block = lambda n: lines[blocks[n][0]:blocks[n][1]]
    for n in SPECIAL:
        if n not in blocks: errs.append(f"the workflow has no `{n}` job")
    for n in jobs:
        if laned.count(n) != 1: errs.append(f"job {n} is in {laned.count(n)} lanes of LANES, and must be in one")
    for n in blocks:
        if n != PLAN and not any(re.match(r"^    name:", l) for l in block(n)): errs.append(f"job {n} has no `name:` line")
    for n in laned:
        if n not in blocks: errs.append(f"LANES names {n}, which is not a job of the workflow")
    for n in ALWAYS:
        if n not in blocks: errs.append(f"ALWAYS names {n}, which is not a job of the workflow")
    if errs: return errs
    if apply(text) != text: errs.append(f"{WORKFLOW} is not what `{SELF} --write` gives: a job's `needs:` or `if:` line differs from LANES")
    for n in blocks:
        for i, l in enumerate(block(n)[:-1]):
            if LANE_LINE.match(l) and re.match(r"^     +\S", block(n)[i + 1]):
                errs.append(f"job {n} has a `needs:` or `if:` that runs over more than one line, which `--write` does not replace")
    for n, (dirs, _, outside) in sorted(inputs(text).items()):
        if not dirs: errs.append(f"job {n} names no directory under formal/, so no change would start it: add it to ALWAYS")
        for o in sorted(outside): errs.append(f"job {n} is outside ALWAYS and can read outside formal/ ({o}): add it to ALWAYS")
    head = "\n".join(lines[:min(a for a, _ in blocks.values())])
    if not re.search(r"^  actions: read\s*$", head, re.M): errs.append("the workflow does not grant `actions: read`, which the plan needs to find the last run that passed")
    if not re.search(r"^  contents: read\s*$", head, re.M): errs.append("the workflow does not grant `contents: read`, which every job needs to check the tree out")
    push = re.search(r"^  push:\n((?:    .*\n|\s*\n)+)", head + "\n", re.M)
    for path in ("formal/**", WORKFLOW):
        if not push or not re.search(r"^      - '?%s'?\s*$" % re.escape(path), push.group(1), re.M): errs.append(f"a push that changes {path} does not start the workflow")
    if re.search(r"continue-on-error", text): errs.append("a job or a step has `continue-on-error`, so a run could pass where it failed")
    if re.search(r"(:|-)\s+[&*][A-Za-z_][\w-]*\s*$|<<\s*:", text, re.M): errs.append("the workflow uses a YAML anchor, so one job's text is not all of what it runs")
    if next(iter(blocks)) != PLAN: errs.append(f"`{PLAN}` is not the first job of the workflow")
    plan = block(PLAN)
    if any(LANE_LINE.match(l) for l in plan): errs.append(f"the `{PLAN}` job has a `needs:` or an `if:`, so it would not always run first")
    step_runs = lambda b: [l.strip() for l in b if re.match(r"^        run:", l)]
    if step_runs(plan) != [PLAN_RUN] or "run: ${{ steps.plan.outputs.run }}" not in "\n".join(plan) or not any(l.strip() == "id: plan" for l in plan):
        errs.append(f"the `{PLAN}` job does not run exactly `{PLAN_RUN[5:]}` and give its `run` output to the other jobs")
    settled = block(SETTLED)
    if step_runs(settled) != [SETTLE_RUN] or "NEEDS: ${{ toJSON(needs) }}" not in "\n".join(settled):
        errs.append(f"the `{SETTLED}` job does not run exactly `{SETTLE_RUN[5:]}` over the results of the other jobs")
    return errs


# ---- the plan of one run -----------------------------------------------------------------------------------
def have(commit):
    """True when the commit is here, fetching it alone when it is not."""
    if not commit or set(commit) == {"0"}: return False
    if git("cat-file", "-e", commit + "^{commit}").returncode == 0: return True
    return git("fetch", "--no-tags", "--depth=1", "origin", commit).returncode == 0


def changed_since(base):
    """The paths that differ between `base` and the checked-out commit, or None when `base` cannot be had."""
    if not have(base): return None
    d = git("-c", "core.quotepath=off", "diff", "-z", "--name-only", "--no-renames", base, "HEAD")
    return None if d.returncode != 0 else [p for p in d.stdout.split("\0") if p]


def last_passed(repo, branch, token):
    """The head of the newest run of this workflow on `branch` that passed, on a push or a manual run."""
    url = (f"https://api.github.com/repos/{repo}/actions/workflows/{os.path.basename(WORKFLOW)}/runs"
           f"?branch={urllib.parse.quote(branch)}&status=success&per_page=50")
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                               "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        runs = json.load(r).get("workflow_runs", [])
    runs = [r for r in runs if r.get("event") in ("push", "workflow_dispatch") and r.get("head_branch") == branch and r.get("conclusion") == "success"]
    return max(runs, key=lambda r: r.get("run_started_at") or r.get("created_at") or "")["head_sha"] if runs else None


def decide(event_name, ref, event, repo, find_passed):
    """What a run is compared with: ("every", None, why) or ("base", <commit>, why)."""
    if event_name == "workflow_dispatch": return "every", None, "a manual run starts every job"
    if event_name == "pull_request":
        pr = event.get("pull_request") or {}
        head, base = pr.get("head") or {}, pr.get("base") or {}
        same = (head.get("repo") or {}).get("full_name") == repo
        branches, what = [b for b in (head.get("ref") if same else None, base.get("ref")) if b], "a pull request is"
    elif event_name == "push" and ref.startswith("refs/heads/"):
        branch = ref[len("refs/heads/"):]
        if branch == "main": return "every", None, "a push to main starts every job"
        branches, what = [branch, "main"], "a push is"
    else:
        return "every", None, (f"a push to {ref} starts every job" if event_name == "push" else f"event {event_name or '(none)'} starts every job")
    branches = list(dict.fromkeys(branches))
    for b in branches:
        try: commit = find_passed(b)
        except Exception as e:                                           # no answer is no base
            return "every", None, f"the runs of {b} could not be read ({type(e).__name__}), so every job starts"
        if commit: return "base", commit, f"{what} compared with {commit[:8]}, the newest commit of {b} on which a push or a manual run passed"
    return "every", None, f"no run has passed on {' or '.join(branches) or 'a branch this run names'}, so every job starts"


def plan():
    event = {}
    if os.environ.get("GITHUB_EVENT_PATH") and os.path.exists(os.environ["GITHUB_EVENT_PATH"]):
        with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f: event = json.load(f)
    repo, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
    kind, base, why = decide(os.environ.get("GITHUB_EVENT_NAME", ""), os.environ.get("GITHUB_REF", ""), event, repo,
                             lambda branch: last_passed(repo, branch, token))
    text = read(WORKFLOW)
    _, blocks = job_blocks(text)
    every = [n for n in blocks if n not in SPECIAL]
    changed, steps = None, ()
    if kind == "base":
        changed = changed_since(base)
        if changed is None: why = f"the commit to compare with ({base[:8]}) cannot be had, so every job starts"
        elif WORKFLOW in changed:
            old = git("show", f"{base}:{WORKFLOW}")
            steps = steps_changed_since(old.stdout if old.returncode == 0 else None, text)
            if steps is None: why += "; what the workflow sets for every job differs, or the earlier workflow cannot be read, so every job starts"
    run = jobs_for(changed, inputs(text), every, steps)
    print(f"formal plan: {why}.", file=sys.stderr)
    if changed: print("formal plan: changed: " + " ".join(changed[:40]) + (" ..." if len(changed) > 40 else ""), file=sys.stderr)
    if steps: print("formal plan: jobs whose own steps changed: " + " ".join(steps), file=sys.stderr)
    print(f"formal plan: {len(run)} of {len(every)} jobs start: {' '.join(run)}", file=sys.stderr)
    print("run=," + "".join(j + "," for j in run))


def settle(needs):
    """Every fault in a run's results. `needs` is the `needs` context of the last job: for each job its result, and
    for the plan its `run` output. A job the plan started passed; the plan passed; every job of LANES is among them."""
    errs = []
    plan_job = needs.get(PLAN) or {}
    if plan_job.get("result") != "success": return [f"the plan did not pass ({plan_job.get('result')}), so every job ran and the run does not pass"]
    started = [j for j in ((plan_job.get("outputs") or {}).get("run") or "").split(",") if j]
    for j in started:
        got = (needs.get(j) or {}).get("result")
        if got != "success": errs.append(f"job {j} was started by the plan and ended {got}")
    for j in (n for lane in LANES for n in lane):
        if j not in needs: errs.append(f"job {j} is not among the jobs the last job waits for")
    for j in ALWAYS:
        if j not in started: errs.append(f"job {j} starts on every run and the plan did not start it")
    return errs


# ---- self-test ---------------------------------------------------------------------------------------------
def self_test():
    text = read(WORKFLOW)
    _, blocks = job_blocks(text)
    every = [n for n in blocks if n not in SPECIAL]
    ins = inputs(text)
    bad = []
    reads = lambda d: tuple(j for j, (dirs, _, _) in ins.items() if d in dirs)   # the jobs outside ALWAYS that read formal/<d>
    for d, job in (("trust_root", "tlc"), ("accord_halt", "halt"), ("accord_halt", "cewp_node"), ("two_path", "two_path")):
        if job not in reads(d): bad.append(f"job {job} is not started by a change under formal/{d}")
    if len(reads("mesh_life")) != 1: bad.append(f"a change under formal/mesh_life starts {reads('mesh_life')}, expected mesh_life alone")
    kinds = 0
    for job, (dirs, _, _) in sorted(ins.items()):                         # one real file of each kind under each directory starts its job
        for d in sorted(dirs):
            seen = {}
            for root, _, files in os.walk(os.path.join(ROOT, "formal", d)):
                for fn in sorted(files): seen.setdefault(os.path.splitext(fn)[1], os.path.relpath(os.path.join(root, fn), ROOT))
            for path in seen.values():
                kinds += 1
                if job not in jobs_for([path], ins, every): bad.append(f"a change to {path} does not start {job}")
    with_env = text.replace("\njobs:\n", "\nenv:\n  TLC_XMX: 512m\n\njobs:\n", 1)
    with_defaults = text.replace("\njobs:\n", "\ndefaults:\n  run:\n    shell: sh\n\njobs:\n", 1)
    with_comment = text.replace("\njobs:\n", "\n# a note\n\njobs:\n", 1)
    with_trigger = text.replace("      - 'formal/**'\n", "      - 'formal/**'\n      - 'manifests/**'\n", 1)
    runs = [
        ("a push that changes only the screen model", jobs_for(["formal/screen/screen.py", "manifests/ui_primitives.json"], ins, every), ALWAYS),
        ("a push that changes only prose and tables", jobs_for(["constitution/part_4_composition_governance.md", "CHANGELOG.md"], ins, every), ALWAYS),
        ("a run whose tree is the base's", jobs_for([], ins, every), ALWAYS),
        ("a push that changes the trust root model", jobs_for(["formal/trust_root/TrustRoot.tla"], ins, every), ALWAYS + reads("trust_root")),
        ("a push that changes the halt model and a note", jobs_for(["formal/accord_halt/AccordHalt.tla", "formal/README.md"], ins, every), ALWAYS + reads("accord_halt")),
        ("a push that changes a generated two-path instance", jobs_for(["formal/two_path/generated/INSTANCES.txt"], ins, every), ALWAYS + reads("two_path")),
        ("a path that only starts with a job's directory name", jobs_for(["formal/trust_root_notes/x.tla"], ins, every), ALWAYS),
        ("a path with a name outside ASCII under a job's directory", jobs_for(["formal/trust_root/Grüße.cfg"], ins, every), ALWAYS + reads("trust_root")),
        ("a push that changes this file and the lines it writes", jobs_for([SELF, WORKFLOW], ins, every, steps_changed_since(text, text)), ALWAYS),
        ("a push that changes one job's own steps",
         jobs_for([WORKFLOW], ins, every, steps_changed_since(text, text.replace("./run.sh", "./run.sh --more", 1))), ALWAYS + ("tlc",)),
        ("a push that changes only the lane lines",
         jobs_for([WORKFLOW], ins, every, steps_changed_since("\n".join(l for l in text.split("\n") if not LANE_LINE.match(l)), text)), ALWAYS),
        ("a push that changes only a comment and a trigger of the workflow",
         jobs_for([WORKFLOW], ins, every, steps_changed_since(text, with_trigger.replace("\njobs:\n", "\n# a note\n\njobs:\n", 1))), ALWAYS),
        ("a push that sets a variable for every job", jobs_for([WORKFLOW], ins, every, steps_changed_since(text, with_env)), every),
        ("a push that sets a shell for every job", jobs_for([WORKFLOW], ins, every, steps_changed_since(text, with_defaults)), every),
        ("a push that takes a variable for every job away", jobs_for([WORKFLOW], ins, every, steps_changed_since(with_env, text)), every),
        ("a push that changes the workflow when the earlier one cannot be read", jobs_for([WORKFLOW], ins, every, steps_changed_since(None, text)), every),
        ("a push that changes the workflow when the earlier one has no jobs", jobs_for([WORKFLOW], ins, every, steps_changed_since("on: push\n", text)), every),
        ("a run whose base is not known", jobs_for(None, ins, every), every),
    ]
    for planted in (with_env, with_defaults, with_comment, with_trigger):
        if planted == text: bad.append("a planted workflow was not planted: the text it replaces is not in the workflow")
    for what, got, want in runs:
        if sorted(got) != sorted(want): bad.append(f"{what}: started {sorted(got)}, expected {sorted(want)}")

    A, B, M = "a" * 40, "b" * 40, "c" * 40

    def d(event_name, ref, event, passed=None, fail=()):
        passed = {"rc24": A, "main": M} if passed is None else passed
        def find_passed(branch):
            if branch in fail: raise OSError("no network")
            return passed.get(branch)
        return decide(event_name, ref, event, "o/r", find_passed)[:2]

    def pr(full, ref, base="rc24"): return {"pull_request": {"base": {"sha": B, "ref": base}, "head": {"ref": ref, "repo": {"full_name": full}}}}
    cases = [
        ("a manual run", d("workflow_dispatch", "refs/heads/rc24", {}), ("every", None)),
        ("a push to main", d("push", "refs/heads/main", {}), ("every", None)),
        ("a push of a tag", d("push", "refs/tags/v1", {}), ("every", None)),
        ("a push to an rc branch", d("push", "refs/heads/rc24", {}), ("base", A)),
        ("the first push to a branch on which no run passed", d("push", "refs/heads/rc25", {}), ("base", M)),
        ("a push with no run that passed anywhere", d("push", "refs/heads/rc24", {}, passed={}), ("every", None)),
        ("a push when the runs cannot be read", d("push", "refs/heads/rc24", {}, fail=("rc24",)), ("every", None)),
        ("a pull request from an rc branch of this repository", d("pull_request", "refs/pull/1/merge", pr("o/r", "rc24", "main")), ("base", A)),
        ("a pull request from an rc branch on which no run passed", d("pull_request", "refs/pull/1/merge", pr("o/r", "rc24", "main"), passed={"main": M}), ("base", M)),
        ("a pull request from a branch whose pushes start no run", d("pull_request", "refs/pull/1/merge", pr("o/r", "rc24/lanes")), ("base", A)),
        ("a pull request from another branch of this repository", d("pull_request", "refs/pull/1/merge", pr("o/r", "csd-cards")), ("base", A)),
        ("a pull request from a fork whose branch has the name of one here", d("pull_request", "refs/pull/1/merge", pr("x/r", "main")), ("base", A)),
        ("a pull request where no run passed on either branch", d("pull_request", "refs/pull/1/merge", pr("o/r", "csd-cards"), passed={}), ("every", None)),
        ("a pull request when the runs cannot be read", d("pull_request", "refs/pull/1/merge", pr("o/r", "csd-cards"), fail=("csd-cards",)), ("every", None)),
        ("a pull request that names no branch", d("pull_request", "refs/pull/1/merge", {"pull_request": {}}), ("every", None)),
        ("an event this file does not know", d("schedule", "refs/heads/rc24", {}), ("every", None)),
        ("no event at all", d("", "", {}), ("every", None)),
    ]
    for what, got, want in cases:
        if got != want: bad.append(f"{what}: decided {got}, expected {want}")

    mls = "        run: bash formal/mls_commit/run_tlc.sh"
    planted = {                                                          # each must be refused by check()
        "a job with no lane condition": text.replace(wanted_lines("mesh")[1] + "\n", "", 1),
        "a job that waits for the wrong job": text.replace(wanted_lines("membership")[0], f"    needs: [{PLAN}]", 1),
        "a job whose lane lines run over several lines": text.replace(wanted_lines("mesh")[1] + "\n", wanted_lines("mesh")[1] + "\n      - plan\n", 1),
        "a job that LANES does not name": text.rstrip("\n") + "\n\n  stray:\n    name: A job in no lane\n    runs-on: ubuntu-latest\n    steps:\n      - run: 'true'\n",
        "a model job whose steps read a tool outside formal/": text.replace(mls, "        run: python3 tools/kx_check.py && bash formal/mls_commit/run_tlc.sh", 1),
        "a model job whose steps change to a directory outside formal/": text.replace(mls, "        run: (cd ../../tools && ls) && bash formal/mls_commit/run_tlc.sh", 1),
        "a model job whose steps read a file at the top of the repository": text.replace(mls, "        run: cat ../../VERSION && bash formal/mls_commit/run_tlc.sh", 1),
        "a model job whose steps find the top of the repository at run time":
            text.replace(mls, "        run: cat \"$(git rev-parse --show-toplevel)/VERSION\" && bash formal/mls_commit/run_tlc.sh", 1),
        "a model job whose steps run a script that reads outside formal/":
            text.replace(mls, "        run: python3 formal/screen/check_screen.py && bash formal/mls_commit/run_tlc.sh", 1),
        "a model job that uses an action of this repository": text.replace(mls, "        uses: ./.github/actions/tlc", 1),
        "a model job with a matrix": text.replace(mls, "        run: bash formal/${{ matrix.dir }}/run_tlc.sh", 1),
        "a step that may fail without failing its job": text.replace(mls, "        continue-on-error: true\n" + mls, 1),
        "a workflow with a YAML anchor": text.replace(mls, mls + "\n        env: &shared\n          A: b", 1),
        "a workflow that cannot read its own runs": text.replace("  actions: read\n", "", 1),
        "a workflow that a change under formal/ does not start": text.replace("      - 'formal/**'\n", "", 1),
        "a plan job that gives no output": text.replace("run: ${{ steps.plan.outputs.run }}", "run: ''", 1),
        "a plan job that cannot fail": text.replace(PLAN_RUN, PLAN_RUN + " || true", 1),
        "a plan job that is not first": text.replace(f"  {PLAN}:\n", f"  early:\n    name: Early\n    runs-on: ubuntu-latest\n    steps:\n      - run: 'true'\n\n  {PLAN}:\n", 1),
        "a plan job with a condition": text.replace(f"  {PLAN}:\n", f"  {PLAN}:\n    if: github.event_name == 'push'\n", 1),
        "a last job that cannot fail": text.replace(SETTLE_RUN, SETTLE_RUN + " || true", 1),
        "a last job with no name": "\n".join(l for l in text.split("\n") if "Settled" not in l),
        "a workflow with no jobs": text.split("\njobs:\n")[0] + "\n",
    }
    for what, t in planted.items():
        if t == text: bad.append(f"planted fault not planted ({what}): the text it replaces is not in the workflow")
        elif not check(t): bad.append(f"planted fault not refused: {what}")
    reach = [                                                           # (a text, whether it reaches out of formal/)
        ("python3 tools/kx_check.py", True), ("cat manifests/x.json", True), ("cd ../../tools", True), ("cat ../../VERSION", True),
        ("R=$(git rev-parse --show-toplevel)", True), ('cat "$R"/manifests/x.json', True), ("cd ../.. && ls", True),
        ("cat ./.github/workflows/formal.yml", True), ("ls ${GITHUB_WORKSPACE}/x", True),
        ("java -cp ../../mesh_net/tla2tools.jar", False), ("bash formal/mls_commit/run_tlc.sh", False), ("cd ../trust_root && ./run.sh", False),
        ("see https://example.org/docs/tools/x", False), ("cat generated/manifests/x", False),
    ]
    for t, out in reach:
        if bool(outside_named(t)) != out: bad.append(f"`{t}` is read as {'reaching' if not out else 'not reaching'} out of formal/")
    if formal_named("grep -q T8 ../INVARIANTS.tsv && test -s formal/STATE_TABLE.tsv")[1] != {"INVARIANTS.tsv", "STATE_TABLE.tsv"}:
        bad.append("a file at the top of formal/ that a script names is not read as an input")

    def results(run, **ended):
        n = {j: {"result": ended.get(j.replace("-", "_"), "success" if j in run else "skipped"), "outputs": {}} for lane in LANES for j in lane}
        n[PLAN] = {"result": ended.get("plan", "success"), "outputs": {"run": "," + "".join(j + "," for j in run)}}
        return n
    settled = [
        ("a run whose started jobs all passed", settle(results(ALWAYS + ("tlc",))), False),
        ("a run of every job, all passed", settle(results(tuple(every))), False),
        ("a started job that did not pass", settle(results(ALWAYS + ("tlc",), tlc="failure")), True),
        ("a started job that did not start", settle(results(ALWAYS + ("mesh",), mesh="skipped")), True),
        ("a started job that was cancelled", settle(results(ALWAYS, reciprocity="cancelled")), True),
        ("a plan that did not pass", settle(results(tuple(every), plan="failure")), True),
        ("a plan that started no job", settle(results(())), True),
        ("a last job that does not wait for a job", settle({k: v for k, v in results(ALWAYS).items() if k != "mesh_life"}), True),
    ]
    for what, errs, refused in settled:
        if bool(errs) != refused: bad.append(f"{what}: {'not refused' if refused else 'refused: ' + '; '.join(errs)}")
    return bad, len(runs) + len(cases) + kinds, len(planted) + sum(o for _, o in reach) + sum(r for _, _, r in settled)


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--plan": return plan()
    if arg == "--settle":
        errs = settle(json.loads(os.environ.get("NEEDS") or "{}"))
        for e in errs: print("FAIL " + e)
        if errs: sys.exit(1)
        print("formal plan: every job the plan started passed")
        return
    if arg == "--write":
        text = read(WORKFLOW)
        new = apply(text)
        if new != text:
            with open(os.path.join(ROOT, WORKFLOW), "w", encoding="utf-8") as f: f.write(new)
        print(f"formal plan: {'wrote' if new != text else 'no change to'} {WORKFLOW}")
        return
    if arg == "--self-test":
        bad, n, planted = self_test()
        for b in bad: print("FAIL " + b)
        if bad: sys.exit(1)
        print(f"formal plan self-test: {n} planted runs start the jobs expected, {planted} planted faults refused")
        return
    if arg == "--check":
        errs = check()
        for e in errs: print("FAIL " + e)
        if errs: sys.exit(1)
        ins = inputs()
        print(f"formal plan: {sum(len(l) for l in LANES)} jobs in {len(LANES)} lanes, at most {len(LANES)} at once; "
              f"{len(ALWAYS)} start on every run, {len(ins)} start when one of their inputs changes "
              f"({len(set().union(*(d for d, _, _ in ins.values())))} directories in all)")
        return
    print(__doc__)
    sys.exit(2)


if __name__ == "__main__":
    main()
