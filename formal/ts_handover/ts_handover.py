#!/usr/bin/env python3
"""A Transparency Service hands its place to another (CC 3.2 T6, the handover).

  python3 -I ts_handover.py            every check

The world. A lineage whose head in force names three services A, B, C, so two Receipts make a head receipted. X and
W are services the charter does not name. Head R is at position 1. P and Q are two heads at position 2, each a
successor of R and neither of the other: the fork T6 exists to expose.

The rows. A Receipt (s, h): service s registered head h. A handover (y, s, h): service y registered, in its own log,
the Receipt of s for head h, and issued a Receipt over it. A handover exists only over a Receipt that exists.

The rule (RULE below is the text's reading; each switch is a wrong reading and must fail a check).
  * A handover passes its signer's place to the service it names, for the head it names and every later position.
    The place is walked link by link, so the service that took a place may hand it on.
  * A place counts once for a head, whoever fills it, and one service fills one place.
  * A handover is its signer's own registration of the head it names.
  * After its handover a service issues no Receipt for a later position of that lineage.
  * Two handovers of one service for one lineage pass its place to nobody for a reader that holds both.
  * A service that is not independent of the lineage fills no place.

Safety, checked over every world of the bounded model: where P and Q are each receipted for the reader that holds its
rows, the rows the two readers hold together name a service by two acts of its own, and every service so named broke
a rule. Named means one of: two heads off one line, two handovers, a Receipt later than its own handover.

Churn, checked by cases: a service that hands over and goes silent is replaced with no act of the holders; a service
that stops without a handover is not.
"""
import sys
from itertools import combinations, product

NAMED = ("A", "B", "C")
CANDS = ("X", "W")
ALL = NAMED + CANDS
HEADS = ("R", "P", "Q")
POS = {"R": 1, "P": 2, "Q": 2}
LINES = {"R": {"p", "q"}, "P": {"p"}, "Q": {"q"}}
QUORUM = 2

RULE = dict(
    handover=True,        # False: a place passes with no act of the service that held it (any unnamed service fills it)
    stop=True,            # False: a service keeps issuing Receipts for later positions after its handover
    observes=True,        # False: a handover is not its signer's registration of the head it names
    place_once=True,      # False: the outgoing and the incoming service both count for one head
    independent=True,     # False: a service bound to the lineage fills a place
)


def one_line(heads):
    ls = {"p", "q"}
    for h in heads:
        ls &= LINES[h]
    return bool(ls)


def subsets(xs, most=None):
    xs = list(xs)
    for r in range(len(xs) + 1 if most is None else min(most, len(xs)) + 1):
        yield from (frozenset(c) for c in combinations(xs, r))


def place_holder(rule, y, head, hos):
    """The service that holds y's place for `head`, reading the handovers `hos` (a set of (from, to, head))."""
    cur, seen = y, {y}
    while True:
        mine = [(t, h) for (f, t, h) in hos if f == cur]
        if len(mine) > 1:
            return None
        if not mine or POS[mine[0][1]] > POS[head]:
            return cur
        cur = mine[0][0]
        if cur in seen:
            return None
        seen.add(cur)


def counted(rule, head, rec, hos, bound=frozenset()):
    """(count, signers) of `head` for a reader that holds the Receipts for it and the handovers `hos`."""
    signers, count = set(), 0
    for y in NAMED:
        fills = []
        if not rule["handover"]:
            fills = [y] + list(CANDS)
        else:
            s = place_holder(rule, y, head, hos)
            if s is not None:
                fills = [s]
            if not rule["place_once"] and y not in fills:
                fills.append(y)
        got = [s for s in fills if head in rec[s] and not (rule["independent"] and s in bound)]
        got = [s for s in got if s not in signers]
        if not got:
            continue
        if rule["place_once"]:
            got = got[:1]
        signers.update(got)
        count += len(got)
    return count, signers


def named_by_rows(rule, shown_rec, hos):
    """Services the rows name by two acts of their own. shown_rec: s -> heads whose Receipt of s a reader holds."""
    out = set()
    for s in ALL:
        seen = set(shown_rec.get(s, ()))
        mine = [(t, h) for (f, t, h) in hos if f == s]
        if rule["observes"]:
            seen |= {h for (_, h) in mine}
        if not one_line(seen):
            out.add(s)
        if len(mine) > 1:
            out.add(s)
        if rule["stop"] and any(POS[r] > POS[h] for (_, h) in mine for r in shown_rec.get(s, ())):
            out.add(s)
    return out


def honest_acts(rule, s, rec_of):
    """Every (receipts, handovers) an honest service s may sign, given the Receipts the others issued."""
    for rec in (frozenset(), frozenset("R"), frozenset("RP"), frozenset("RQ"), frozenset("P"), frozenset("Q")):
        yield rec, frozenset()
        for t in CANDS:
            if t == s:
                continue
            for h in HEADS:
                if h not in rec_of(t) or not one_line(rec | {h}):
                    continue
                if rule["stop"] and any(POS[r] > POS[h] for r in rec):
                    continue
                yield rec, frozenset({(s, t, h)})


def any_acts(s, rec_of):
    rows = [(s, t, h) for t in CANDS if t != s for h in HEADS if h in rec_of(t)]
    for rec in subsets(HEADS):
        for hos in subsets(rows, most=2):
            yield rec, hos


def safety(rule):
    """The first world that breaks safety, or None."""
    for bad in (None,) + ALL:
        cand_recs = {}
        for c in CANDS:
            cand_recs[c] = list(subsets(HEADS)) if bad == c else \
                [frozenset(), frozenset("R"), frozenset("RP"), frozenset("RQ"), frozenset("P"), frozenset("Q")]
        for rx, rw in product(cand_recs["X"], cand_recs["W"]):
            crec = {"X": rx, "W": rw}
            rec_of = lambda t: crec.get(t, frozenset())
            opts = {}
            for s in ALL:
                acts = any_acts(s, rec_of) if s == bad else honest_acts(rule, s, rec_of)
                acts = [(r, h) for (r, h) in acts if s in NAMED or r == crec[s]]
                opts[s] = acts
            for acts in product(*(opts[s] for s in ALL)):
                rec = {s: a[0] for s, a in zip(ALL, acts)}
                if sum("P" in rec[s] for s in ALL) < QUORUM or sum("Q" in rec[s] for s in ALL) < QUORUM:
                    continue
                allho = frozenset().union(*(a[1] for a in acts))
                for hp in subsets(allho):
                    np_, sp = counted(rule, "P", rec, hp)
                    if np_ < QUORUM:
                        continue
                    for hq in subsets(allho):
                        nq, sq = counted(rule, "Q", rec, hq)
                        if nq < QUORUM:
                            continue
                        shown = {s: set() for s in ALL}
                        for s in sp:
                            shown[s].add("P")
                        for s in sq:
                            shown[s].add("Q")
                        for (_, t, h) in hp | hq:
                            shown[t].add(h)
                        named = named_by_rows(rule, shown, hp | hq)
                        if not named or any(s != bad for s in named):
                            return dict(dishonest=bad, receipts={s: "".join(sorted(rec[s])) for s in ALL},
                                        p_reader=sorted(hp), q_reader=sorted(hq), named=sorted(named))
    return None


def R_(**kw):
    rec = {s: frozenset() for s in ALL}
    rec.update({k: frozenset(v) for k, v in kw.items()})
    return rec


CASES = [
    # name, receipts, handovers the reader holds, bound services, head, expected receipted
    ("three named services, two sign", R_(A="RP", B="RP"), [], [], "P", True),
    ("one named service signs alone", R_(A="RP"), [], [], "P", False),
    ("C hands to X and goes silent, B is gone: A and X receipt the head",
     R_(A="RP", C="R", X="RP"), [("C", "X", "R")], [], "P", True),
    ("the same without the handover held: X fills nothing",
     R_(A="RP", C="R", X="RP"), [], [], "P", False),
    ("B and C stop with no handover: an unnamed service replaces neither",
     R_(A="RP", X="RP", W="RP"), [], [], "P", False),
    ("a chain: C hands to X, X hands to W, and W fills C's place",
     R_(A="RP", C="R", X="R", W="RP"), [("C", "X", "R"), ("X", "W", "R")], [], "P", True),
    ("the chain with its first link missing: W fills nothing",
     R_(A="RP", C="R", X="R", W="RP"), [("X", "W", "R")], [], "P", False),
    ("C and its successor both sign one head: the place counts once",
     R_(C="RP", X="RP"), [("C", "X", "P")], [], "P", False),
    ("a handover at a later position leaves the earlier head to the outgoing service",
     R_(A="R", C="RP", X="P"), [("C", "X", "P")], [], "R", True),
    ("two handovers of one service, both held: its place passes to nobody",
     R_(A="RP", C="R", X="RP", W="RP"), [("C", "X", "R"), ("C", "W", "R")], [], "P", False),
    ("B and C both hand to X: X fills one place",
     R_(B="R", C="R", X="RP"), [("B", "X", "R"), ("C", "X", "R")], [], "P", False),
    ("the incoming service is bound to a holder of the lineage: it fills no place",
     R_(A="RP", C="R", X="RP"), [("C", "X", "R")], ["X"], "P", False),
]

PLANTS = [
    ("handover", "a place passes with no act of the service that held it"),
    ("stop", "a service keeps signing after its handover"),
    ("observes", "a handover is not its signer's registration of the head"),
    ("place_once", "the outgoing and the incoming service both count"),
]


def main():
    ok = True
    for name, rec, hos, bound, head, want in CASES:
        n, _ = counted(RULE, head, rec, frozenset(hos), frozenset(bound))
        got = n >= QUORUM
        if got != want:
            ok = False
            print(f"FAIL case: {name}: receipted={got}, expected {want}")
    print(f"cases: {len(CASES)}")
    w = safety(RULE)
    if w:
        ok = False
        print("FAIL safety under the rule:", w)
    else:
        print("safety: holds in every world")
    caught = 0
    for key, what in PLANTS:
        rule = dict(RULE, **{key: False})
        broke = safety(rule) is not None
        if not broke:
            for name, rec, hos, bound, head, want in CASES:
                if (counted(rule, head, rec, frozenset(hos), frozenset(bound))[0] >= QUORUM) != want:
                    broke = True
                    break
        if broke:
            caught += 1
        else:
            ok = False
            print(f"FAIL plant not caught: {key}: {what}")
    rule = dict(RULE, independent=False)
    if all((counted(rule, h, r, frozenset(ho), frozenset(b))[0] >= QUORUM) == want for _, r, ho, b, h, want in CASES):
        ok = False
        print("FAIL plant not caught: independent")
    else:
        caught += 1
    print(f"plants caught: {caught}/{len(PLANTS) + 1}")
    print("RESULT:", "ok" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
