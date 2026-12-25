#!/usr/bin/env python3
"""Every registered family has one answer to the lock (CC 4.5.13: a community with no duty holder).

formal/derivation/lock_reach.tsv is read against the registry, the placement table and the text.
A family registered without an answer fails here, and so does a principle the text does not state.

    python3 -I tools/check_lock_reach.py
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VALUES = ("free", "exempt", "door", "stopped", "by_act")
TEXT_EXEMPT = ("ballot:moderator", "ballot:moderator_acceptance", "ballot:moderator_decline",
               "ballot:moderation_action", "objection:{state}")
PRINCIPLE = re.compile(r"^(P[123]) \(([^)]+)\)")


def rows(text):
    return [ln.split("\t") for ln in text.splitlines() if ln.strip() and not ln.startswith("#")][1:]


def problems(table, families, allowed, text):
    out, seen = [], {}
    low = text.lower()
    for r in table:
        if len(r) != 4:
            out.append("a row of %d cells: %s" % (len(r), r[:1]))
            continue
        f, v, basis, ask = r
        if f in seen:
            out.append("two rows: " + f)
        seen[f] = v
        if f not in families:
            out.append("not registered: " + f)
        if v not in VALUES:
            out.append("%s: no value %r" % (f, v))
        if not basis.strip():
            out.append(f + ": no basis")
        if ask.strip():
            out.append(f + ": a question is still open")
        if v == "by_act":
            parts = [x.split("=") for x in basis.split("; ")]
            if len(parts) < 2 or any(len(x) != 2 or not x[0].strip() or x[1] not in VALUES[:4] for x in parts):
                out.append(f + ": by_act is `label=value; label=value`")
        m = PRINCIPLE.match(basis)
        if m and m.group(2).lower() not in low:
            out.append("%s: the text does not state %s, %r" % (f, m.group(1), m.group(2)))
        if v == "free" and "targeted_room" in allowed.get(f, ()) and not m:
            out.append(f + ": free in a room, and no principle named")
        if v == "door" and "targeted_room" not in allowed.get(f, ()):
            out.append(f + ": a post, and never placed in a room")
    out += ["no answer to the lock: " + f for f in families if f not in seen]
    out += ["the text exempts it: " + f for f in TEXT_EXEMPT if seen.get(f) != "exempt"]
    if "`community_locked`" not in text:
        out.append("the text does not name `community_locked`")
    return out


def main():
    reg = json.load(open(os.path.join(ROOT, "manifests", "namespace_registry.json"), encoding="utf-8"))
    fams = [f["prefix"] for f in reg["families"]]
    pl = csv.DictReader(open(os.path.join(ROOT, "manifests", "family_placement.tsv"), encoding="utf-8"), delimiter="\t")
    allowed = {r["family"]: r["placement"].split("|") for r in pl}
    text = open(os.path.join(ROOT, "constitution", "part_4_composition_governance.md"), encoding="utf-8").read()
    table = rows(open(os.path.join(ROOT, "formal", "derivation", "lock_reach.tsv"), encoding="utf-8").read())
    bad = problems(table, fams, allowed, text)
    first = next(r for r in table if r[1] == "free")
    swap = lambda fam, fn: [fn(r) if r[0] == fam else r for r in table]
    plants = {
        "a family with no row": (table[1:], fams, text),
        "a new family registered": (table, fams + ["new:family"], text),
        "a family twice": (table + [table[0]], fams, text),
        "a value of its own": ([[first[0], "maybe"] + first[2:]] + [r for r in table if r is not first], fams, text),
        "a post that is never in a room": (swap("community:listing", lambda r: [r[0], "door"] + r[2:]), fams, text),
        "a by_act without values": ([[r[0], r[1], "it depends", r[3]] if r[1] == "by_act" else r for r in table], fams, text),
        "free in a room without a principle": (swap("custody:{kind}", lambda r: [r[0], r[1], "no act", r[3]]), fams, text),
        "a ballot stopped": (swap("ballot:moderator", lambda r: [r[0], "stopped"] + r[2:]), fams, text),
        "a principle the text lost": (table, fams, text.replace("A signal of harm is never stopped", "")),
        "an open question": (swap(first[0], lambda r: r[:3] + ["what does the text say?"]), fams, text),
        "the reason unnamed": (table, fams, text.replace("`community_locked`", "")),
    }
    caught = sum(bool(problems(t, f, allowed, x)) for t, f, x in plants.values())
    for b in bad:
        print("  " + b)
    count = {v: sum(r[1] == v for r in table if len(r) > 1) for v in VALUES}
    ok = not bad and caught == len(plants)
    print("lock reach: %s: %d families, %s; %d of %d planted breaks caught" % (
        "ok" if ok else "%d problems" % len(bad), len(fams),
        ", ".join("%d %s" % (count[v], v) for v in VALUES), caught, len(plants)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
