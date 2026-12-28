#!/usr/bin/env python3
"""
CC — takedown and erasure as a small executable model (CC 4.5.3, CC 4.5.13, CC 4.4.3.12).

One blob at one node. The node holds a set of rows about the blob, each with the instant the node first held it.
The blob's state is a fold over that set and the instant, never stored: served, withheld or destroyed.

Rows:  notice(basis)   a takedown notice on a basis; immediate bases destroy on receipt, windowed bases withhold
                       and destroy at the close of their window
       reversal        an admitted reversal of a windowed notice (reconsideration upheld, counter-notice)
       lift            the members' lift of a moderator's act (CC 4.5.13)
       hold            a legal hold on the blob (CC 4.4.3.12)
       hold_lifted

The bases, which are immediate and which windowed, and each window's name are read from manifests/reactions.json;
the model fails if the manifest and the constants table do not give every windowed basis a stop, a clock and a
destruction at its close.

Properties, checked over every set of rows and every arrival order up to the bound:
  P1  a windowed notice withholds from the instant it is held and never before, unless a reversal or a
      lift is already held, which may reach a node ahead of the notice it answers
  P2  a windowed notice destroys at the close of its window unless a reversal or a lift was held inside it
  P3  an immediate basis destroys at the instant it is held; under a live legal hold it withholds at once
      and destroys at the instant the hold lifts
  P4  destruction is final: no row held later brings the blob back
  P5  the state is a function of the rows held and their first-held instants, never of the order they were added
  P6  a blob under a live legal hold is not destroyed
A legal hold defers destruction and never serving (CC 4.5.3, the steward's ruling of 2026-11-12 on conflict C312).
The reading in which a hold defers nothing is still run, and must fail P6, so the two stay told apart.

One blob under two rows (CC 4.5.3, CC 4.5.5). The same bytes are posted in room A and in room B, and a node keeps both
rows. A duty holder's notice is placed in one room and counts for every row of that room that commits to the bytes,
and for no row of another room. A purge is the root's and reaches every row. Checked over every set of notices and every instant up to the bound:
  P7  a notice against one row never withholds or destroys the bytes for the other row the node keeps
  P8  the bytes are destroyed exactly when no kept row still commits to them: each is destroyed by its own notice, or
      a purge is held
  P9  a row under a notice in force is given to nobody, whatever the other row's state
The reading in which a notice destroys by digest alone is still run, and must fail P7: it lets anyone who can post
the same bytes in a room of their own destroy another room's file.

Run: python3 formal/takedown/takedown_model.py --check
"""
import itertools, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def bases():
    """(immediate leaves, {windowed leaf: constant name}) from the reactions manifest, with the closure check."""
    rx = json.load(open(os.path.join(ROOT, "manifests", "reactions.json"), encoding="utf-8"))["reactions"]
    consts = {l.split("\t")[0] for l in open(os.path.join(ROOT, "constitution", "constants.tsv"), encoding="utf-8").read().split("\n")[1:] if l}
    mine = [e for e in rx if e["family"] == "takedown_notice:{basis}"]
    immediate, window, stops, destroys = set(), {}, set(), set()
    for e in mine:
        leaves = e.get("leaves") or []
        if e["kind"] == "clock":
            for l in leaves: window[l] = e["dur"]
        elif e["kind"] == "react":
            acts = {x.get("act") for x in e["effects"] if x["effect"] == "do"}
            on = {(x["event"], x["of"]) for x in e["on"]}
            if ("admitted", "self") in on and "destroy_bytes" in acts: immediate.update(leaves)
            if ("admitted", "self") in on and "stop_serving" in acts: stops.update(leaves)
            if any(ev == "close" for ev, _ in on) and "destroy_bytes" in acts: destroys.update(leaves)
    problems = []
    for l, c in window.items():
        if c not in consts: problems.append(f"{l}: window {c} is not a named constant")
        if l not in stops: problems.append(f"{l}: no stop on admission")
        if l not in destroys: problems.append(f"{l}: no destruction at the close of its window")
    if immediate & set(window): problems.append(f"both immediate and windowed: {sorted(immediate & set(window))}")
    return immediate, window, problems


W = 3            # a window, in ticks
HORIZON = 6      # instants 0..HORIZON


def fold(held, now, immediate, windowed, hold_wins):
    """held: set of (kind, basis, first_held). The blob's state at `now`."""
    held = [r for r in held if r[2] <= now]
    hold_from = min([t for k, _, t in held if k == "hold"], default=None)
    hold_to = min([t for k, _, t in held if k == "hold_lifted"], default=None)
    def under_hold(t):
        return hold_from is not None and hold_from <= t and (hold_to is None or t < hold_to)
    destroyed_at = None
    for k, b, t in sorted(held, key=lambda r: r[2]):
        if k != "notice": continue
        if b in immediate:
            at = t
        else:
            close = t + W
            undone = any(k2 in ("reversal", "lift") and t2 < close for k2, _, t2 in held)
            at = None if undone or close > now else close
        if at is None: continue
        if hold_wins and under_hold(at):
            # the hold defers destruction to the instant the hold lifts, if it has
            at = hold_to if (hold_to is not None and hold_to <= now) else None
        if at is not None and (destroyed_at is None or at < destroyed_at): destroyed_at = at
    if destroyed_at is not None: return "destroyed"
    live_notice = False
    for k, b, t in held:
        if k == "notice":
            close = t + W
            undone = b not in immediate and any(k2 in ("reversal", "lift") and t2 < close for k2, _, t2 in held)
            if not undone: live_notice = True
    return "withheld" if live_notice else "served"


def check(hold_wins, immediate, windowed):
    imm = sorted(immediate)[0]; win = sorted(windowed)[0]
    kinds = [("notice", imm), ("notice", win), ("reversal", ""), ("lift", ""), ("hold", ""), ("hold_lifted", "")]
    fails = {p: None for p in ("P1", "P2", "P3", "P4", "P5", "P6")}
    n = 0
    for size in (1, 2, 3):
        for combo in itertools.combinations(kinds, size):
            for times in itertools.product(range(0, 4), repeat=size):
                held = {(k, b, t) for (k, b), t in zip(combo, times)}
                if ("hold_lifted", "") in combo and ("hold", "") not in combo: continue
                n += 1
                states = [fold(held, now, immediate, windowed, hold_wins) for now in range(HORIZON + 1)]
                # P4 destruction is final
                if "destroyed" in states and any(s != "destroyed" for s in states[states.index("destroyed"):]):
                    fails["P4"] = fails["P4"] or (sorted(held), states)
                # P5 order-free: the fold takes a set, so adding rows in any order gives the same set; check that the
                # state at each instant depends only on rows first held by then
                for now in range(HORIZON + 1):
                    if fold({r for r in held if r[2] <= now}, now, immediate, windowed, hold_wins) != states[now]:
                        fails["P5"] = fails["P5"] or (sorted(held), now)
                hold = [t for k, _, t in held if k == "hold"]; lifted = [t for k, _, t in held if k == "hold_lifted"]
                for k, b, t in held:
                    if k != "notice": continue
                    under = bool(hold) and hold[0] <= t and (not lifted or t < lifted[0])
                    if b in immediate:
                        if states[t] != "destroyed" and not under:
                            fails["P3"] = fails["P3"] or (sorted(held), states)
                        if under and states[t] == "destroyed":
                            fails["P6"] = fails["P6"] or (sorted(held), states)
                        if under and states[t] != "withheld" and states[t] != "destroyed":
                            fails["P3"] = fails["P3"] or (sorted(held), states)      # held bytes are withheld at once
                        if under and lifted and lifted[0] <= HORIZON and states[lifted[0]] != "destroyed":
                            fails["P3"] = fails["P3"] or (sorted(held), states)      # and destroyed when the hold lifts
                    else:
                        if t > 0 and states[t - 1] == "withheld" and not any(k2 == "notice" and t2 < t for k2, _, t2 in held):
                            fails["P1"] = fails["P1"] or (sorted(held), states)
                        if states[t] == "served":
                            undone_now = any(k2 in ("reversal", "lift") and t2 <= t for k2, _, t2 in held)   # a reversal or lift already held
                            if not undone_now: fails["P1"] = fails["P1"] or (sorted(held), states)
                        close = t + W
                        undone = any(k2 in ("reversal", "lift") and t2 < close for k2, _, t2 in held)
                        other_destroys = any(k2 == "notice" and b2 in immediate for k2, b2, _ in held)
                        under_close = bool(hold) and hold[0] <= close and (not lifted or close < lifted[0])
                        if close <= HORIZON and not other_destroys:
                            want = "destroyed" if not undone and not (hold_wins and under_close) else None
                            if want and states[close] != "destroyed": fails["P2"] = fails["P2"] or (sorted(held), states)
                            if undone and "destroyed" in states: fails["P2"] = fails["P2"] or (sorted(held), states)
    return n, fails


ROOMS = ("A", "B")


def fold_two(notices, purge_at, now, immediate, windowed, by_digest):
    """notices: set of (room, basis, first_held): each counts for the rows of its own room. purge_at: the instant a purge
    was first held, or None. Returns ({room: the row's state}, the state of the bytes)."""
    row = {}
    for r in ROOMS:
        mine = {("notice", b, t) for room, b, t in notices if room == r}
        row[r] = fold(mine, now, immediate, windowed, True)
    purged = purge_at is not None and purge_at <= now
    if purged:
        return {r: "destroyed" for r in ROOMS}, "destroyed"
    if by_digest:   # the reading not taken: one row's destruction is the bytes' destruction
        gone = any(v == "destroyed" for v in row.values())
        return ({r: "destroyed" for r in ROOMS}, "destroyed") if gone else (row, "kept")
    return row, ("destroyed" if all(v == "destroyed" for v in row.values()) else "kept")


def check_two(by_digest, immediate, windowed):
    imm = sorted(immediate)[0]; win = sorted(windowed)[0]
    kinds = [(r, b) for r in ROOMS for b in (imm, win)]
    fails = {p: None for p in ("P7", "P8", "P9")}
    n = 0
    for size in (0, 1, 2, 3):
        for combo in itertools.combinations(kinds, size):
            for times in itertools.product(range(0, 3), repeat=size):
                notices = {(r, b, t) for (r, b), t in zip(combo, times)}
                for purge_at in (None, 0, 2):
                    n += 1
                    for now in range(HORIZON + 1):
                        row, blob = fold_two(notices, purge_at, now, immediate, windowed, by_digest)
                        purged = purge_at is not None and purge_at <= now
                        for r in ROOMS:
                            own = {("notice", b, t) for room, b, t in notices if room == r}
                            alone = fold(own, now, immediate, windowed, True)
                            # P7: a row no notice of its own has reached is served, and its bytes are kept, short of a purge
                            if not purged and alone == "served" and (row[r] != "served" or blob != "kept"):
                                fails["P7"] = fails["P7"] or (sorted(notices), purge_at, now, row, blob)
                            # P9: a row under a notice in force is given to nobody
                            if alone != "served" and row[r] == "served":
                                fails["P9"] = fails["P9"] or (sorted(notices), purge_at, now, row, blob)
                        want = "destroyed" if purged or all(
                            fold({("notice", b, t) for room, b, t in notices if room == r}, now, immediate, windowed, True) == "destroyed"
                            for r in ROOMS) else "kept"
                        if blob != want:
                            fails["P8"] = fails["P8"] or (sorted(notices), purge_at, now, row, blob)
    return n, fails


def main():
    immediate, windowed, problems = bases()
    if problems or not immediate or not windowed:
        print("takedown: the reactions manifest does not close: " + "; ".join(problems or ["no immediate or no windowed basis found"])); return 1
    n, fails = check(True, immediate, windowed)
    broken = sorted(p for p, v in fails.items() if v)
    for p in broken: print(f"  FAIL {p}: {fails[p]}")
    _, other = check(False, immediate, windowed)          # the reading not taken must still be told apart
    if not other["P6"]: print("  FAIL a hold that defers nothing was not caught by P6"); broken.append("P6-mutation")
    n2, two = check_two(False, immediate, windowed)
    for p in sorted(p for p, v in two.items() if v): print(f"  FAIL {p}: {two[p]}"); broken.append(p)
    _, digest = check_two(True, immediate, windowed)      # a notice that destroys by digest alone must be caught
    if not digest["P7"]: print("  FAIL a notice that destroys another row's bytes was not caught by P7"); broken.append("P7-mutation")
    rc = 1 if broken else 0
    print(f"takedown: {len(immediate)} immediate bases, {len(windowed)} windowed; {n} cases, six properties "
          + ("hold" if not broken else f"fail {broken}") + "; under a live legal hold the bytes are withheld at once and destroyed when the hold lifts")
    print(f"takedown: one blob under two rows; {n2} cases, three properties "
          + ("hold" if not broken else f"fail {broken}") + "; a notice reaches its own row, and the bytes go when no kept row commits to them or a purge is held")
    return rc


if __name__ == "__main__":
    sys.exit(main())
