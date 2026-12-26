#!/usr/bin/env python3
"""A household whose member lost every key: the lone admission, and the floor of two voices on a removal.

The rules (CC 3.3.4 "A member whose keys are lost", CC 3.1.3.2 "The rule", CC 4.5.13 "The floor of two voices"):
  * a removal of a person from a family concludes on no fewer than two voices, the person removed not among them,
    save a founder's removal under `founder_only`;
  * a member admits a person alone after the family's window, with the person's own acceptance, unless one other
    member objects before the landing; under `founder_only` only a founder opens it; a proposal whose proposer's seat
    ends before the landing falls; the lone admission ends no seat.

The lone admission's counts are read from the policy table's row `family_lone_admit` (manifests/governance_policy.json),
so the thresholds are the table's and not this file's. Every world inside the bound is enumerated, and each answer is
checked against the expected answer written beside it. A planted break (PLANT) changes one rule, and --check asserts
that each one changes an expected answer.

  python3 formal/family_recovery/family_recovery.py            prints the table
  python3 formal/family_recovery/family_recovery.py --check    asserts the findings and the plants
"""
import itertools, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROW = next(r for r in (lambda f: f if isinstance(f, list) else list(f.values()))(
    json.load(open(os.path.join(ROOT, "manifests", "governance_policy.json")))["families"]) if r["family"] == "family_lone_admit")
PLANT = set()
PROTOCOLS = ("majority", "unanimous", "founder_only")


def need(rule, others):
    """Voices a rule of the row asks, over `others` members."""
    k = rule["kind"]
    if k == "one_of_n": return 1
    if k == "fraction": return others if rule["num"] >= rule["den"] else rule["num"] * others // rule["den"] + 1
    raise ValueError(k)


def lone_admit(n, protocol, founders, proposer, accepted, objectors, elapsed, proposer_seated):
    """-> 'admitted' | 'refused' | 'pending' | 'nothing'. Members are 0..n-1; objectors is a set of members other than the proposer."""
    if protocol == "founder_only" and proposer not in founders and "any_member_opens" not in PLANT:
        return "nothing"                                    # only a founder opens it
    if not proposer_seated and "proposer_gone_lands" not in PLANT:
        return "nothing"                                    # the proposer's seat ended before the landing: it falls
    if not accepted and "no_acceptance" not in PLANT:
        return "nothing"                                    # the person's own row is the second consent
    others = n - 1
    stop = need(ROW["cancel_rule"], others) if "majority_stops" not in PLANT else others // 2 + 1
    if len(objectors) >= stop and others > 0:
        return "refused"
    if not elapsed and "no_window" not in PLANT:
        return "pending"
    return "admitted"


def removal(n, protocol, founders, signers, target):
    """A counted removal of one person: do the signers conclude it? The target is not counted over and is no voice."""
    voices = set(signers) - {target}
    base = n - 1
    if protocol == "founder_only":
        return bool(voices & set(founders))                 # a founder removes alone: the family chose that
    floor = 2 if "no_floor" not in PLANT else 1
    count = base // 2 + 1 if protocol == "majority" else base
    return len(voices) >= max(count, floor)


def seats_after_lone_admit(n):
    """The seats once the lone admission has landed: nobody's seat ends by it."""
    return n + 1 if "admission_ends_old_seat" not in PLANT else n


CASES = [
    # (name, call, expected)
    ("two members, the other key lost and silent: admitted after the window",
     lambda: lone_admit(2, "majority", {0}, 0, True, set(), True, True), "admitted"),
    ("two members, the old key objects: refused",
     lambda: lone_admit(2, "majority", {0}, 0, True, {1}, True, True), "refused"),
    ("two members, the window still open: pending",
     lambda: lone_admit(2, "unanimous", {0}, 0, True, set(), False, True), "pending"),
    ("two members, the person never accepted: nothing",
     lambda: lone_admit(2, "majority", {0}, 0, False, set(), True, True), "nothing"),
    ("four members, one objection of three: refused",
     lambda: lone_admit(4, "majority", {0}, 0, True, {2}, True, True), "refused"),
    ("four members under unanimous, nobody objects: admitted after the window",
     lambda: lone_admit(4, "unanimous", {0}, 0, True, set(), True, True), "admitted"),
    ("founder_only, a plain member proposes: nothing",
     lambda: lone_admit(3, "founder_only", {0}, 1, True, set(), True, True), "nothing"),
    ("founder_only, a founder proposes, nobody objects: admitted",
     lambda: lone_admit(3, "founder_only", {0}, 0, True, set(), True, True), "admitted"),
    ("the proposer left before the landing: it falls",
     lambda: lone_admit(3, "majority", {0}, 0, True, set(), True, False), "nothing"),
    ("a family of one: its member admits after the window",
     lambda: lone_admit(1, "majority", {0}, 0, True, set(), True, True), "admitted"),
    ("the lone admission ends no seat: two members become three",
     lambda: seats_after_lone_admit(2), 3),
    ("two members, majority: one alone removes nobody",
     lambda: removal(2, "majority", {0}, {0}, 1), False),
    ("two members, unanimous: one alone removes nobody",
     lambda: removal(2, "unanimous", {0}, {0}, 1), False),
    ("two members: a plain member alone does not remove the founder",
     lambda: removal(2, "majority", {0}, {1}, 0), False),
    ("three members after a lone admission: the two living members remove the lost seat",
     lambda: removal(3, "majority", {0}, {0, 2}, 1), True),
    ("three members: the target's own signature is no voice",
     lambda: removal(3, "majority", {0}, {0, 1}, 1), False),
    ("founder_only: a founder removes alone",
     lambda: removal(3, "founder_only", {0}, {0}, 2), True),
    ("founder_only: a plain member removes nobody",
     lambda: removal(3, "founder_only", {0}, {1}, 2), False),
    ("four members, unanimous: all three others remove",
     lambda: removal(4, "unanimous", {0}, {0, 1, 2}, 3), True),
]

PLANTS = {
    "majority_stops": "four members, one objection of three: refused",
    "no_window": "two members, the window still open: pending",
    "no_acceptance": "two members, the person never accepted: nothing",
    "any_member_opens": "founder_only, a plain member proposes: nothing",
    "proposer_gone_lands": "the proposer left before the landing: it falls",
    "admission_ends_old_seat": "the lone admission ends no seat: two members become three",
    "no_floor": "two members, majority: one alone removes nobody",
}


def sweep():
    """Every world of up to four members: what holds everywhere."""
    seen = 0
    for n in range(1, 5):
        for protocol in PROTOCOLS:
            for proposer in range(n):
                others = [m for m in range(n) if m != proposer]
                for k in range(len(others) + 1):
                    for objectors in itertools.combinations(others, k):
                        for accepted, elapsed, seated in itertools.product((False, True), repeat=3):
                            v = lone_admit(n, protocol, {0}, proposer, accepted, set(objectors), elapsed, seated)
                            seen += 1
                            if v == "admitted":
                                assert accepted and elapsed and seated and not objectors, (n, protocol, proposer, objectors)
                                assert protocol != "founder_only" or proposer == 0
                            if objectors and accepted and seated and (protocol != "founder_only" or proposer == 0):
                                assert v == "refused"                      # one objection always stops it
            for target in range(n):
                for k in range(n + 1):
                    for signers in itertools.combinations(range(n), k):
                        if removal(n, protocol, {0}, set(signers), target):
                            voices = set(signers) - {target}
                            assert len(voices) >= 2 or (protocol == "founder_only" and 0 in voices), (n, protocol, signers, target)
                        seen += 1
    return seen


def run():
    return [(name, f(), want) for name, f, want in CASES]


def main():
    out = run()
    for name, got, want in out:
        print("%-9s %s" % ("ok" if got == want else "WRONG", name) + ("" if got == want else "  (got %r, want %r)" % (got, want)))
    bad = [o for o in out if o[1] != o[2]]
    worlds = sweep()
    print("row family_lone_admit: stopped by %s over the others, window %d s; %d cases, %d worlds swept" % (
        ROW["cancel_rule"]["kind"], ROW["window_secs"], len(out), worlds))
    if "--check" in sys.argv:
        assert not bad, bad
        assert ROW["cancel_rule"]["kind"] == "one_of_n" and ROW["cancel_over"] == "others" and ROW["window_secs"] == 259200
        caught = 0
        for plant, case in PLANTS.items():
            PLANT.add(plant)
            got = next(g for n, g, w in run() if n == case); want = next(w for n, g, w in out if n == case)
            PLANT.discard(plant)
            assert got != want, "plant %s changes nothing" % plant
            caught += 1
        print("check: ok, %d of %d planted breaks caught" % (caught, len(PLANTS)))


if __name__ == "__main__":
    main()
