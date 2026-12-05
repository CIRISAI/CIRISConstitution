#!/usr/bin/env python3
"""
check_body_voice.py: a member is not the body's voice (CC 2.7.5), read by the kernel's seat model in place
(formal/vendor/kernel/seat.py, through kernel_path).

The text: "Where a body places a duty, the body is one party, and its consent is a count of its members'
signatures on the row. One voice is not a count. A member is not the body's voice, so the bound voice that ends
the relation alone is the body, never one of its members. A count once met is final: no member's later row lowers
it, and only the holder's own withdrawal or a cut ends the duty."

The world: three duty holders found a room (f1, f2, f3); K is admitted by a counted row (f1 signs, f2 and K
cosign) and given a duty by the duty holders' count (f1 signs, f2 cosigns), and accepts. Then one of the rows
below; each case is read in every arrival order of its rows.

The plant: seat.py's clause that keeps the key that signed a counted row (or the conferrer of a duty seat among
equals) from ending it alone, `o["conf"] != "group" and not eq(o)`, is replaced by `True` in a copy of the module
loaded in memory; the vendored file is not touched. Under it, the member that signed the row ends the seat alone,
and the run must show a case whose answer changes.

    python3 -I check_body_voice.py      exit 1 on any difference or an uncaught plant
"""
import importlib.util
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import kernel_path  # noqa: E402,F401   the kernel's models, in place (formal/vendor/kernel)
import seat as ST  # noqa: E402

CLAUSE = 'o["conf"] != "group" and not eq(o)'


def planted():
    src = open(ST.__file__, encoding="utf-8").read()
    assert src.count(CLAUSE) == 1, "the clause the plant replaces is not in seat.py exactly once"
    spec = importlib.util.spec_from_loader("seat_planted", loader=None)
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = ST.__file__
    exec(compile(src.replace(CLAUSE, "True"), ST.__file__ + " (planted)", "exec"), mod.__dict__)
    return mod


def base(M):
    g = M.offer("g", "f1", ("f1", "f2", "f3"), "duty", "@", "self", cosigners=("f2", "f3"))
    return [
        g,
        M.offer("mk", "f1", "K", "member", "g", "group", ("g",), head=("g",), policy="community_invite", cosigners=("f2", "K")),
        M.offer("d", "f1", "K", "duty", "g", "group", ("mk",), head=("mk",), policy="duty_confer", counted="duty", cosigners=("f2",)),
        M.accept("ak", "K", "d"),
    ]


CASES = [   # name, extra rows (by module), the seat asked, the answer
    ("the member who signed the counted duty row withdraws it alone: the duty stands",
     lambda M: [M.withdraw("w1", "f1", "d", names=("ak",))], "duty", True),
    ("a member who cosigned the counted duty row withdraws it alone: the duty stands",
     lambda M: [M.withdraw("w2", "f2", "d", names=("ak",))], "duty", True),
    ("the member who signed the counted admission withdraws it alone: the member seat stands",
     lambda M: [M.withdraw("w3", "f1", "mk", names=("ak",))], "member", True),
    ("the holder withdraws the duty: it ends", lambda M: [M.withdraw("wk", "K", "d", names=("ak",))], "duty", False),
    ("nothing more: the duty stands", lambda M: [], "duty", True),
]


def answer(M, name):
    _, extra, scope, _ = next(c for c in CASES if c[0] == name)
    rows = base(M) + extra(M)
    got = set()
    for order in itertools.permutations(rows[1:]):
        S = M.CK.arrive([rows[0]] + list(order), M.seat_rule)
        got.add(M.Seats(S).stands("K", scope, "g"))
    return got


def main():
    P = planted()
    ok, caught = True, []
    for name, _, _, want in CASES:
        got = answer(ST, name)
        good = got == {want}
        ok = ok and good
        print("%s %s: %s" % ("ok " if good else "XX ", name, sorted(got)))
        if answer(P, name) != {want}:
            caught.append(name)
    for name in caught:
        print("plant member_as_body changes: %s" % name)
    print("plant member_as_body %s" % ("caught" if caught else "NOT CAUGHT"))
    ok = ok and bool(caught)
    print("RESULT: %s" % ("ok" if ok else "NOT OK"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
