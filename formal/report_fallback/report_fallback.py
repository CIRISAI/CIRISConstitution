#!/usr/bin/env python3
"""A report in a room whose moderators are absent, read by one node once the fallback's window has closed.

The rules (CC 4.5.13 "How the fallback closes", CC 2.7.3, CC 2.6.1.7):
  * a moderator's decision answers the report, and the fallback does not run;
  * one ballot counts for each person; a person's disagreeing ballots, and a vote by a key off the roster, are no
    counted vote;
  * `for` carries by a strict majority of those who voted, with two voices or more: the item is kept;
  * where votes were counted and `for` does not carry, the item is gated behind consent, and one counted vote is enough;
  * where no vote was counted and no decision answers the report, it is undefended and the tombstone is written;
  * an answer that waits for a row its reader does not hold is no counted vote and no decision. A report is not
    undefended while the reader holds such an answer, unwithdrawn, by a key its held rows make a key of a person
    seated at the head the report names, and for a decision of a holder of `moderate`. With no counted vote the
    report then has no outcome: no tombstone is written and no gate is set. A row by any other key makes no wait.

One node reads one report. The persons: A with two keys (a, a2) and B (b) are members, M (m) holds `moderate`, Z (z)
has no seat, and no held row links the key u to anybody. Each key casts at most one ballot, which has concluded or
waits and may be withdrawn. m and b may each sign a decision.

The expected answers are written first. A sweep then reads every world of those rows against seven properties. Each
switch of RULE is a planted break, and --check asserts that a written case or the sweep catches each one.

  python3 formal/report_fallback/report_fallback.py            prints the table
  python3 formal/report_fallback/report_fallback.py --check    asserts the cases, the sweep and the plants
"""
import itertools, sys

RULE = dict(wait="seated",           # seated | never | any_key    whose held answer keeps a report from reading as undefended
            wait_sets="nothing",     # nothing | gate              what a held answer sets while it waits
            wait_scope="undefended", # undefended | all            which reading waits for it
            withdrawn="no_wait",     # no_wait | still_waits       a waiting answer its signer withdrew
            one_vote="gates",        # gates | floor               one counted vote, below the floor of two
            disagree="none",         # none | both                 a person's disagreeing ballots
            off_roster="uncounted",  # uncounted | counted         a ballot by a key the roster does not seat
            decision_by="moderator") # moderator | any_member      whose decision answers a report
BREAKS = [("wait", "never"), ("wait", "any_key"), ("wait_sets", "gate"), ("wait_scope", "all"), ("withdrawn", "still_waits"),
          ("one_vote", "floor"), ("disagree", "both"), ("off_roster", "counted"), ("decision_by", "any_member")]

PERSON = {"a": "A", "a2": "A", "b": "B", "m": "M", "z": "Z", "u": None}
SEATED = {"A", "B", "M"}
VOTERS = ("a", "a2", "b", "z", "u")
# a ballot: (choice, state, withdrawn) with state c (concluded) or w (waits); a decision: (state, withdrawn)
BALLOTS = (None, ("for", "c", False), ("against", "c", False), ("for", "w", False), ("against", "w", False), ("for", "w", True), ("for", "c", True))
DECISIONS = (None, ("c", False), ("w", False), ("w", True))


def read(landed, votes, dec):
    """-> open | answered | kept | gated | none | undefended.  votes: key -> ballot; dec: key -> decision."""
    if not landed: return "open"                                   # the window is read from its landing, and no clock closes it
    decides = {"m"} | ({"b"} if RULE["decision_by"] == "any_member" else set())
    if any(d and d[0] == "c" and not d[1] for k, d in dec.items() if k in decides): return "answered"
    def live(x): return x is not None and (not x[-1] or RULE["withdrawn"] == "still_waits")
    held = any(live(v) and v[1] == "w" and (PERSON[k] in SEATED or RULE["wait"] == "any_key") for k, v in votes.items()) \
        or any(live(d) and d[0] == "w" and (k in decides or RULE["wait"] == "any_key") for k, d in dec.items())
    held = held and RULE["wait"] != "never"
    if held and RULE["wait_scope"] == "all": return "none"
    cast = {}
    for k, v in votes.items():
        if v is None or v[1] != "c" or v[2]: continue
        p = PERSON[k]
        if p in SEATED or (p is not None and RULE["off_roster"] == "counted"): cast.setdefault(p, []).append(v[0])
    yes = no = 0
    for p, cs in cast.items():
        if len(set(cs)) > 1 and RULE["disagree"] == "none": continue       # disagreeing ballots are no ballot
        for c in (set(cs) if RULE["disagree"] == "none" else cs):
            if c == "for": yes += 1
            else: no += 1
    n = yes + no
    if n and not (RULE["one_vote"] == "floor" and n < 2):
        return "kept" if n >= 2 and yes > no else "gated"
    if held: return "gated" if RULE["wait_sets"] == "gate" else "none"
    return "undefended"


def W(landed=True, dec=None, **votes):
    v = {k: None for k in VOTERS}; v.update(votes); d = {"m": None, "b": None}; d.update(dec or {}); return landed, v, d
F, G = ("for", "c", False), ("against", "c", False); FW, GW = ("for", "w", False), ("against", "w", False); FWX = ("for", "w", True)
# The expected answers, written before the function above.
CASES = [
 ("nobody answers", W(), "undefended"),
 ("the window has not closed", W(landed=False), "open"),
 ("the moderator's decision", W(dec={"m": ("c", False)}), "answered"),
 ("the moderator's decision waits", W(dec={"m": ("w", False)}), "none"),
 ("a member's ballot waits", W(b=FW), "none"),
 ("one member votes for", W(b=F), "gated"),
 ("two members vote for", W(a=F, b=F), "kept"),
 ("two members vote against", W(a=G, b=G), "gated"),
 ("one for and one against", W(a=F, b=G), "gated"),
 ("an outsider's ballot waits", W(z=FW), "undefended"),
 ("a ballot by a key no held row links to anybody waits", W(u=FW), "undefended"),
 ("an outsider's ballot", W(z=F), "undefended"),
 ("a member's waiting ballot, withdrawn", W(b=FWX), "undefended"),
 ("the moderator's waiting decision, withdrawn", W(dec={"m": ("w", True)}), "undefended"),
 ("one person's two keys vote both ways", W(a=F, a2=G), "undefended"),
 ("one person's two keys agree", W(a=F, a2=F), "gated"),
 ("a waiting ballot beside two against", W(a=G, b=G, a2=FW), "gated"),
 ("a waiting ballot beside two for", W(a=F, b=F, a2=GW), "kept"),
 ("a member who holds no duty signs a decision that waits", W(dec={"b": ("w", False)}), "undefended"),
 ("a member who holds no duty signs a decision", W(dec={"b": ("c", False)}), "undefended"),
 ("the moderator's decision waits beside one counted vote", W(dec={"m": ("w", False)}, b=F), "gated"),
 ("the moderator's decision waits and the window has not closed", W(landed=False, dec={"m": ("w", False)}), "open"),
 ("one key of a person votes for and their other key's ballot waits", W(a=F, a2=GW), "gated"),
]


def worlds():
    for landed in (True, False):
        for vs in itertools.product(BALLOTS, repeat=len(VOTERS)):
            for dm in DECISIONS:
                for db in (None, ("c", False), ("w", False)):
                    yield landed, dict(zip(VOTERS, vs)), {"m": dm, "b": db}


def sweep():
    """Seven properties over every world. Returns (the first failures, the number of worlds)."""
    bad, n = [], 0
    def fail(name, w): bad.append(name) if name not in bad else None
    for landed, votes, dec in worlds():
        n += 1; got = read(landed, votes, dec)
        waits = any(v and v[1] == "w" and not v[2] and PERSON[k] in SEATED for k, v in votes.items()) or bool(dec["m"] and dec["m"] == ("w", False))
        said = {}
        for k, v in votes.items():
            if v and v[1] == "c" and not v[2] and PERSON[k] in SEATED: said.setdefault(PERSON[k], set()).add(v[0])
        counted = any(len(c) == 1 for c in said.values())            # a person's disagreeing ballots are no counted vote
        if not landed:
            if got != "open": fail("P1 nothing is read before the landing", 0)
            continue
        if waits and got == "undefended": fail("P2 no report is undefended while a seated key's answer is held", 0)
        bare = read(landed, {k: (None if v and v[1] == "w" else v) for k, v in votes.items()}, {k: (None if d and d[0] == "w" else d) for k, d in dec.items()})
        if got != bare and not (waits and bare == "undefended" and got == "none"): fail("P3 a waiting answer changes only the undefended reading", 0)
        strangers = read(landed, {k: (v if PERSON[k] in SEATED else None) for k, v in votes.items()}, {"m": dec["m"], "b": None})
        if got != strangers: fail("P4 no row of a key without the seat or the duty changes the reading", 0)
        if got == "none" and (counted or not waits): fail("P5 no outcome only with no counted vote and a held answer", 0)
        if dec["m"] == ("c", False) and got != "answered": fail("P6 a moderator's decision answers the report", 0)
        if got == "kept" and sum(1 for c in said.values() if c == {"for"}) < 2: fail("P7 nothing is kept on fewer than two voices", 0)
    return bad, n


def run():
    bad = [f"{n}: {read(*w)}, expected {want}" for n, w, want in CASES if read(*w) != want]
    sw, n = sweep()
    return bad, sw, n


def main():
    check = "--check" in sys.argv
    bad, sw, n = run()
    for name, w, want in CASES: print(f"  {read(*w):10s} {name}")
    print(f"{len(CASES)} written answers: {'ok' if not bad else bad}")
    print(f"{n} worlds, seven properties: {'ok' if not sw else sw}")
    caught = idle = by_sweep = 0
    for k, v in BREAKS:
        was = RULE[k]; RULE[k] = v; b, s, _ = run(); RULE[k] = was
        if b or s: caught += 1; by_sweep += bool(s)
        else: idle += 1
        print(f"  planted {k}={v}: {'caught' if b or s else 'NOT CAUGHT'} ({len(b)} written answers change{', and the sweep fails ' + s[0].split()[0] if s else ''})")
    print(f"{caught} of {len(BREAKS)} planted breaks caught, {by_sweep} of them by the sweep as well")
    if check and (bad or sw or idle or not n): sys.exit(1)


if __name__ == "__main__":
    main()
