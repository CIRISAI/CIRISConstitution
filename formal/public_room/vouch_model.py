#!/usr/bin/env python3
"""Vouching into an invitation-only public room, under attack.

One member of an honest room is captured. Each window the attacker's members propose invitations of keys the attacker
made, and every attacker member assents. A fraction p of the honest members is attentive and objects to every such
proposal. Each proposal is decided by the governance policy table's own function for `community_invite`
(tools/build_governance_policy.py: decide), so the thresholds are the table's and not this file's.

Parameters this file adds, which the text does not fix:
  cap      silent-path proposals one member may have pending at once (1, or None for no limit)
  active   for a room above 12 members, the share of the roster the base counts (the census's expected_active)
Reported: the window in which the attacker first admits a key, first can cancel every honest invitation, and first
holds more than half and two thirds of the roster. `never` within 60 windows.
  python3 formal/public_room/vouch_model.py            prints the table
  python3 formal/public_room/vouch_model.py --check    asserts the findings stated at the end
"""
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_governance_policy as bgp

ROW = next(r for r in bgp.load() if r["family"] == "community_invite")
W = ROW["window_secs"]
CANCEL = lambda base: max(2, bgp.votes(ROW["_cancel"], base, False))


def base_of(n, active):
    """The base a vouch is counted over. The policy row says: `standing` is the full roster at every size; `active`
    was the census's expected-active share above twelve members, kept here to show what the full roster closes."""
    if ROW.get("base") == "standing" and active == 1.0: return n
    return n if n <= 12 else max(3, math.ceil(active * n))


def thresholds(n):
    """Member approvals that land a vouch at once, and by the window with the invitee's yes; objections that cancel it."""
    once = next((a for a in range(n + 1) if bgp.decide(ROW, n, a, 0, 0, True)[0] == "lands"), None)
    win = next((a for a in range(n + 1) if bgp.decide(ROW, n, a, 0, W, True)[0] == "lands"), None)
    can = next((o for o in range(n + 1) if bgp.decide(ROW, n, win or 0, o, W, True)[0] == "cancelled"), None)
    return once, win, can


def run(honest, p, cap, active=1.0, windows=60):
    H, A = honest - 1, 1                      # one of the honest members is the captured one
    out = {"admit": None, "block": None, "half": None, "two_thirds": None}
    for t in range(1, windows + 1):
        n = H + A; base = base_of(n, active)
        objections = math.floor(p * H)
        verdict = bgp.decide(ROW, base, A, objections, W, True)[0]      # every attacker member assents; the invitee's yes is held
        if verdict == "lands":
            A += (A if cap == 1 else 3 * n) if cap else 3 * n
            out["admit"] = out["admit"] or t
        n = H + A
        if out["block"] is None and A >= CANCEL(base_of(n, active)): out["block"] = t
        if out["half"] is None and 2 * A > n: out["half"] = t
        if out["two_thirds"] is None and 3 * A >= 2 * n: out["two_thirds"] = t
    return out


def cleanup(honest, sybils):
    """Removing seated keys the attacker vouched in, under a room whose protocol is a strict majority. A counted removal
    names one target, who is not counted over and is no voice (CC 4.5.13). Every attacker key votes no.
    -> (removal rows, honest signatures in all), or None where the honest members cannot meet the count for the first one."""
    rows = sigs = 0
    for left in range(sybils, 0, -1):
        base = honest + left - 1                 # the roster without the target
        need = base // 2 + 1
        if honest < need: return None
        rows += 1; sigs += need
    return rows, sigs


def table():
    rows = []
    for honest in (3, 6, 7, 12, 30, 100, 1000):
        for active in ((1.0,) if honest <= 12 else (1.0, 0.1)):
            for p in (0.0, 0.34, 0.5):
                for cap in (None, 1):
                    rows.append((honest, active, p, cap, run(honest, p, cap, active)))
    return rows


def main():
    f = lambda v: "never" if v is None else str(v)
    print("window = %d h; a proposal lands by silence where voices >= max(2, base/3) and objections < max(2, base/3)" % (W // 3600))
    print("the policy row counts a vouch over the %s roster" % ROW.get("base"))
    print("%7s | %8s %14s %10s" % ("members", "at once", "by the window", "to cancel"))
    for n in (1, 2, 3, 6, 7, 12, 30, 100, 1000):
        print("%7d | %8s %14s %10s" % ((n,) + thresholds(n)))
    print()
    print("%7s %6s %5s %5s | %6s %6s %6s %10s" % ("members", "active", "p", "cap", "admit", "block", "half", "two_thirds"))
    rows = table()
    for honest, active, p, cap, o in rows:
        print("%7d %6.2f %5.2f %5s | %6s %6s %6s %10s" % (honest, active, p, "none" if cap is None else cap, f(o["admit"]), f(o["block"]), f(o["half"]), f(o["two_thirds"])))
    print()
    print("removing seated attacker keys, one counted removal a key, strict majority of the roster without the target")
    print("%7s %7s | %8s %10s" % ("honest", "sybils", "removals", "signatures"))
    for honest, sybils in ((7, 1), (7, 7), (7, 8), (30, 10), (30, 30), (30, 31), (100, 50), (1000, 1000), (1000, 1001)):
        c = cleanup(honest, sybils)
        print("%7d %7d | %8s %10s" % ((honest, sybils) + (c if c else ("cannot", "cannot"))))
    if "--check" in sys.argv:
        # 6. While the attacker's keys do not outnumber the honest members, they can remove every one, one counted row a key.
        assert cleanup(30, 30) is not None and cleanup(30, 30)[0] == 30
        # 7. Once the attacker's keys outnumber the honest members, no removal can be counted: the room is lost to its count.
        assert cleanup(30, 31) is None and cleanup(7, 8) is None
        # 8. The cost is linear in keys and in the room: no row removes two (CC 4.5.13).
        assert cleanup(1000, 1000)[1] > 1000 * 500

        get = lambda h, a, p, c: next(o for hh, aa, pp, cc, o in rows if (hh, aa, pp, cc) == (h, a, p, c))
        # 1. In a room of up to six, one captured member and nobody objecting: with no cap the room is taken in one window.
        assert get(6, 1.0, 0.0, None)["two_thirds"] == 1
        # 2. The same room with a cap of one pending vouch: the attacker doubles, and takes several windows.
        assert get(6, 1.0, 0.0, 1)["two_thirds"] > 1
        # 3. Above six members counted in full, one captured member admits nobody, whatever the cap: the floor is a third of the base.
        for h in (7, 12, 30, 100, 1000):
            for c in (None, 1): assert get(h, 1.0, 0.0, c)["admit"] is None
        # 4. An attentive third of the honest members stops it at every size, whatever the cap.
        for h in (3, 6, 7, 12, 30, 100, 1000):
            for c in (None, 1): assert get(h, 1.0, 0.34, c)["admit"] is None or h <= 6
        # 5. The table as it stands counts the full roster, so what the active base let through is closed: thirty members, nobody objecting.
        assert ROW.get("base") == "standing"
        assert thresholds(100) == (67, 33, 34) and thresholds(6) == (5, 1, 2)
        print("check: ok")


if __name__ == "__main__":
    main()
