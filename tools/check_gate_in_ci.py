#!/usr/bin/env python3
"""
check_gate_in_ci.py — every step of the local gate is also run by a workflow.

tools/gates.sh is what a commit passes on the machine it is written on; .github/workflows/*.yml is what
a push passes. A check that is in the first and in no workflow guards nothing for anybody else. This
reads both and exits 1 when a gate step runs a script that no workflow runs.

A gate step is known by the script it runs, by its path in the repository, and by whether it is that
script's self-test (`--self-test`). A workflow runs a script when a command of one of its steps starts
it, read against that step's `working-directory`, or when a shell script that such a command starts
does (one level, read against the repository root and against the shell script's own folder). Other
flags are not compared: a workflow may run `--check` where the gate regenerates, or a larger bound.

  python3 tools/check_gate_in_ci.py              # check
  python3 tools/check_gate_in_ci.py --self-test  # four planted breaks, each of which must be reported
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = "tools/gates.sh"
WORKFLOWS = ".github/workflows/*.yml"

SCRIPT = re.compile(r"(?<![\w./-])((?:\.\.?/)*\w[\w./-]*\.(?:py|sh))(?![\w-])")
STARTERS = ("python3", "python", "bash", "sh")
LEAD = re.compile(r"^(?:(?:- )?run:\s*[|>]?[+-]?\s*|(?:do|then|else|if|while|until|time|sudo|exec|!)\s+|\w+=\$\(\s*|\$\(\s*|\w+=\S*\s+)")


def commands(text):
    """The commands of a block of shell, one for each line and each side of && || ; |."""
    for seg in re.split(r"\n|&&|\|\||;|\|", text):
        seg = seg.strip()
        while True:
            cut = LEAD.sub("", seg, count=1)
            if cut == seg:
                break
            seg = cut
        if seg and not seg.startswith("#"):
            yield seg


def started(text, folders, exists):
    """(script, is_self_test) for each command of `text` that starts a script found under one of `folders`."""
    out = []
    for cmd in commands(text):
        words = cmd.split()
        m = SCRIPT.search(cmd)
        if not m:
            continue
        runs = words[0] in STARTERS or cmd.startswith(m.group(1))
        if not runs:
            continue
        for folder in folders:
            path = os.path.normpath(os.path.join(folder, m.group(1)))
            if exists(path):
                out.append((path, "--self-test" in words))
                break
    return out


def gate_steps(text, exists):
    """[(line, (script, is_self_test) or None)] for each `run …` line of the gate."""
    steps = []
    for line in text.split("\n"):
        if line.startswith("run "):
            got = started(line[4:], ["."], exists)
            steps.append((line[4:].strip(), got[0] if got else None))
    return steps


def workflow_steps(text):
    """The text of each step of a workflow, with its `name:` lines taken out."""
    steps, cur = [], None
    for line in text.split("\n"):
        if re.match(r"^      - ", line):
            cur = [line]
            steps.append(cur)
        elif cur is not None:
            if re.match(r"^ {2,4}\S", line):
                cur = None
            else:
                cur.append(line)
    return ["\n".join(x for x in st if not re.match(r"^\s*(?:- )?name:", x)) for st in steps]


def ci_runs(workflows, exists, read):
    """Every (script, is_self_test) the workflows start, shell scripts opened one level."""
    runs = set()
    for text in workflows:
        for step in workflow_steps(text):
            m = re.search(r"working-directory:\s*(\S+)", step)
            for script, st in started(step, [m.group(1) if m else "."], exists):
                runs.add((script, st))
                if script.endswith(".sh"):
                    runs.update(started(read(script), [".", os.path.dirname(script)], exists))
    return runs


def missing(gate_text, workflows, exists, read):
    """The gate steps no workflow runs, as their lines."""
    runs = ci_runs(workflows, exists, read)
    out = []
    for line, step in gate_steps(gate_text, exists):
        if step is None or step not in runs:
            out.append(line)
    return out


def repo_exists(path):
    return os.path.isfile(os.path.join(ROOT, path))


def repo_read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def self_test():
    files = {
        "tools/a.py": "", "tools/b.py": "", "formal/m/check.py": "", "formal/n/run.sh": "python3 -I inner.py\n",
        "formal/n/inner.py": "", "tools/gates.sh": "",
    }
    exists, read = (lambda p: p in files), (lambda p: files[p])
    gate = "\n".join([
        "run python3 tools/a.py",
        "run python3 tools/a.py --self-test",
        "run python3 -I formal/m/check.py --bound 5",
        "run python3 -I formal/n/inner.py",
    ])
    wf = "\n".join([
        "jobs:",
        "  one:",
        "    steps:",
        "      - name: a, python3 tools/b.py is named here and not run",
        "        run: python3 tools/a.py --self-test && python3 tools/a.py --check",
        "      - name: m, from another folder",
        "        working-directory: formal/x",
        "        run: |",
        "          python3 -I ../m/check.py",
        "      - name: n, through its script",
        "        run: bash formal/n/run.sh",
    ])
    bad = []
    if missing(gate, [wf], exists, read):
        bad.append(f"a gate whose every step a workflow runs is reported: {missing(gate, [wf], exists, read)}")
    plants = [
        ("a step is taken out of the workflow", gate, wf.replace("          python3 -I ../m/check.py", "          true"),
         "python3 -I formal/m/check.py --bound 5"),
        ("a workflow runs the script and not its self-test", gate, wf.replace("python3 tools/a.py --self-test && ", ""),
         "python3 tools/a.py --self-test"),
        ("a script a workflow only names", gate + "\nrun python3 tools/b.py", wf, "python3 tools/b.py"),
        ("a gate step whose script is in no workflow", gate + "\nrun bash tools/gates.sh", wf, "bash tools/gates.sh"),
    ]
    for what, g, w, want in plants:
        got = missing(g, [w], exists, read)
        if got != [want]:
            bad.append(f"planted break not reported as expected ({what}): {got}")
    if bad:
        for b in bad:
            print("FAIL", b)
        return 1
    print(f"check_gate_in_ci self-test: a covered gate passes, {len(plants)} of {len(plants)} planted breaks reported")
    return 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    workflows = [repo_read(os.path.relpath(p, ROOT)) for p in sorted(glob.glob(os.path.join(ROOT, WORKFLOWS)))]
    gate = repo_read(GATE)
    steps = gate_steps(gate, repo_exists)
    out = missing(gate, workflows, repo_exists, repo_read)
    for line in out:
        print(f"FAIL {GATE} runs this and no workflow does: {line}")
    if out:
        return 1
    print(f"gate in CI: {len(steps)} gate steps, each run by a workflow ({len(workflows)} workflows, "
          f"{len(ci_runs(workflows, repo_exists, repo_read))} scripts started)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
