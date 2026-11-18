#!/usr/bin/env python3
"""
check_key_of_iss.py: runs key_of_iss.py, the Python twin of KeyOfIss.tla, over every world the spec reaches.

Sections, each compared with key_of_iss_expected.tsv:
    property   each invariant holds in every world, and each planted break makes its own invariant fail in one.
    verdict    per world (chain, occ), for every set of held statement groups (no bundle), the answer for each
               statement with no bundle named: one letter per statement, y (a key of iss), n (kid_not_of_iss) or w
               (Waiting). An implementation replays these rows to compare its reader with the model (CIRISVerify:
               tests/edition2_key_of_iss_model.rs).
    count      the size of the run.

    python3 -I check_key_of_iss.py           compare with key_of_iss_expected.tsv; exit 1 on a difference or an uncaught plant
    python3 -I check_key_of_iss.py --write   write key_of_iss_expected.tsv
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import key_of_iss as M  # noqa: E402

EXPECTED = os.path.join(HERE, "key_of_iss_expected.tsv")
PLANTS = ("nopossession", "rivalunchecked", "onekeybinding", "no_c", "noseatend", "noguard", "noevict", "eagerno")
WORLDS = ("chain", "occ")


def holds(prop):
    """The property holds in every world of every world kind."""
    for w in WORLDS:
        M.WORLD[0] = w
        if not all(prop(H, stolen) for H, stolen in M.worlds()):
            return False
    return True


def run():
    lines = []
    for name, text, prop, plants in M.PROPERTIES:
        M.MUT.clear()
        ok = holds(prop)
        caught = []
        for p in plants:
            M.MUT.clear()
            M.MUT.add(p)
            caught.append(f"{p}={'caught' if not holds(prop) else 'MISSED'}")
        M.MUT.clear()
        lines.append("\t".join(("property", f"{name} {text}", "holds" if ok else "FAILS", " ".join(caught) or "-")))
    listed = {p for *_, plants in M.PROPERTIES for p in plants}
    assert listed == set(PLANTS), listed
    counts = []
    for w in WORLDS:
        M.WORLD[0] = w
        ents = tuple(M.cat())
        reps = tuple((k, i) for k in M.KEYS[w] for i in M.IDS)
        lines.append("\t".join(("verdict", w, "entries", " ".join(ents), "statements", " ".join(f"{k}/{i}" for k, i in reps))))
        for mask in range(1 << len(ents)):
            H = frozenset(e for j, e in enumerate(ents) if mask >> j & 1)
            letters = "".join(M.verdict(H, (k, i, M.NONE))[0] for k, i in reps)
            lines.append("\t".join(("verdict", w, " ".join(sorted(H)) or "-", letters)))
        counts.append(("count", f"worlds {w}", str(sum(1 for _ in M.worlds()))))
        counts.append(("count", f"verdict rows {w}", str(1 << len(ents))))
    lines += ["\t".join(c) for c in counts]
    return lines


def main():
    lines = run()
    text = "\n".join(lines) + "\n"
    bad = [line for line in lines if line.startswith("property") and ("FAILS" in line or "MISSED" in line)]
    if "--write" in sys.argv:
        with open(EXPECTED, "w") as f:
            f.write(text)
        print(f"wrote {EXPECTED}: {len(lines)} lines")
    else:
        want = open(EXPECTED).read() if os.path.exists(EXPECTED) else ""
        if want != text:
            diff = [(a, b) for a, b in zip(want.splitlines(), lines) if a != b][:10]
            print("XX differs from key_of_iss_expected.tsv:", *diff, sep="\n  ")
            sys.exit(1)
    for line in lines:
        if not line.startswith("verdict"):
            print(line)
    if bad:
        print("XX", *bad, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
