#!/usr/bin/env python3
"""
key_of_iss.py: step 8 of the verification order (CC 2.6.1.8, CC 2.6.1.7), the Python twin of KeyOfIss.tla.

A statement's key is a key of its `iss` (a) as the thumbprint inside `iss`, (b) by a rotation chain of held records
to the genesis key, (c) as the key the bundle in force of an accord lineage seats for `iss`, or (d) as the key an
`identity:occurrence` of `iss` binds. What the reader does not hold (a named row, the bundle named, a voice of a held
row) answers Waiting; No is fixed by bytes held. The worlds, rows, voices and plants are KeyOfIss.tla's, one for one;
check_key_of_iss.py runs them.
"""
import sys

sys.dont_write_bytecode = True

NONE = None
IDS = ("I", "J")
GEN = {"I": "G", "J": "S"}
ID_TYPE = {"I": "user", "J": "user"}
MACHINE = {"A"}
OWNER_KEYS = {"I": {"G", "K1", "K2", "R", "D"}, "J": {"S"}}
ADV_OWN = {"S", "X"}
MUT = set()   # planted breaks: nopossession rivalunchecked onekeybinding no_c noseatend noguard noevict eagerno
WORLD = ["chain"]


def rec(k, iss, at, until, tgt):
    return {"kind": "rec", "k": k, "iss": iss, "at": at, "until": until, "tgt": tgt}


def occ(k, iss):
    return {"kind": "occ", "k": k, "iss": iss, "at": 0, "until": 4, "tgt": NONE}


ROW = {
    "RG": rec("G", "I", 0, 2, NONE),        # I's genesis record, ending at 2
    "RK1": rec("K1", "I", 1, 4, "RG"),      # rotation G -> K1, inside RG
    "RK2": rec("K2", "I", 2, 4, "RK1"),     # rotation K1 -> K2, inside RK1
    "RoS": rec("S", "I", 1, 3, "RG"),       # the owner names S's key
    "RS": rec("S", "J", 0, 4, NONE),        # J's genesis record
    "RfSI": rec("S", "I", 0, 4, NONE),      # S claims I with no chain
    "RfSrot": rec("S", "I", 1, 4, "RG"),    # S claims a rotation from G
    "RXG": rec("X", "I", 1, 4, "RG"),       # a fork of G to X, while G is live
    "RXGend": rec("X", "I", 2, 4, "RG"),    # ... at exactly RG's valid_until
    "RXGlate": rec("X", "I", 3, 4, "RG"),   # ... after RG has ended
    "RXK2": rec("X", "I", 3, 4, "RK2"),     # a rotation of K2 to X
    "OD": occ("D", "I"),                    # I's second device
    "OA": occ("A", "I"),                    # I's own agent key, as I's occurrence
    "OS": occ("S", "I"),                    # the owner binds S's key
    "OX": occ("X", "I"),                    # X bound under I
    "EvD": {"kind": "ev", "k": NONE, "iss": "I", "at": 1, "until": 4, "tgt": "OD"},   # I evicts D
}
assert all(r["until"] > r["at"] for r in ROW.values())   # the end rule: valid_until later than asserted_at


def E(row, sigs):
    return {"row": row, "sigs": frozenset(sigs)}


CATS = {
    "chain": {
        "rG": E("RG", {"G"}), "rK1n": E("RK1", {"K1"}), "rK1o": E("RK1", {"G"}), "rK2": E("RK2", {"K2", "K1"}),
        "oS": E("RoS", {"G"}), "rS": E("RS", {"S"}), "fS_I": E("RfSI", {"S"}), "fS_rot": E("RfSrot", {"S"}),
        "fX_G": E("RXG", {"X", "G"}), "fX_Gend": E("RXGend", {"X", "G"}), "fX_Glate": E("RXGlate", {"X", "G"}),
        "fX_K2": E("RXK2", {"X", "K2"}),
    },
    "occ": {
        "rG": E("RG", {"G"}), "rS": E("RS", {"S"}), "oD_i": E("OD", {"G"}), "oD_p": E("OD", {"D"}),
        "oA": E("OA", {"G", "A"}), "oSocc": E("OS", {"G"}), "fXocc": E("OX", {"X", "G"}), "fXS": E("OX", {"X", "S"}),
        "evD": E("EvD", {"G"}),
    },
}
HONEST = {"chain": ("rG", "rK1n", "rK1o", "rK2", "oS"), "occ": ("rG", "oD_i", "oD_p", "oA", "evD")}
KEYS = {"chain": ("G", "K1", "K2", "R", "S", "X"), "occ": ("G", "D", "A", "S", "X")}
STEALABLE = {"chain": ("G", "K2"), "occ": ("G",)}

# The accord lineage, each bundle counted: B1 seats I at G, B2 recovers I to R, B3 removes I.
BUN = {"B1": {"prev": NONE, "seat": "G"}, "B2": {"prev": "B1", "seat": "R"}, "B3": {"prev": "B2", "seat": NONE}}


def cat():
    return CATS[WORLD[0]]


def bundles():
    return tuple(BUN) if WORLD[0] == "chain" else ()


def stmts():
    return tuple((k, i, b) for k in KEYS[WORLD[0]] for i in IDS for b in bundles() + (NONE,))


def best(vs):
    vs = set(vs)
    return "yes" if "yes" in vs else "wait" if "wait" in vs else "no"


def held_rows(H):
    C = cat()
    return {C[e]["row"] for e in H if e in C}


def voices(H, r):
    C = cat()
    return frozenset().union(*(C[e]["sigs"] for e in H if e in C and C[e]["row"] == r))


def covers(p, t):
    return p["at"] <= t < p["until"]   # half-open: asserted_at <= t < valid_until


def missing():
    return "no" if "eagerno" in MUT else "wait"


def possessed(H, r):
    return ROW[r]["k"] in voices(H, r) or "nopossession" in MUT


def rival(H, pk, k):
    rows = held_rows(H)
    for q in rows:
        c = ROW[q]
        if c["kind"] != "rec" or c["tgt"] is NONE or c["k"] in (pk, k):
            continue
        v = voices(H, q)
        if c["k"] not in v or pk not in v or c["tgt"] not in rows or ROW[c["tgt"]]["k"] != pk:
            continue
        if "rivalunchecked" in MUT or (pk in voices(H, c["tgt"]) and covers(ROW[c["tgt"]], c["at"])):
            return True
    return False


def chain(H, k, i, d):
    """(a) and (b): is k a key of i over the held rows, at most d links back?"""
    if k == GEN[i]:
        return "yes"
    if d == 0:
        return "no"
    rows = held_rows(H)
    out = []
    for r in rows:
        c = ROW[r]
        if c["kind"] != "rec" or c["k"] != k or c["iss"] != i:
            continue
        if c["tgt"] is NONE:
            out.append("no")                                  # a first record of another key
        elif c["tgt"] not in rows:
            out.append("wait")                                # the named record
        else:
            p = ROW[c["tgt"]]
            if not (p["iss"] == i and covers(p, c["at"])):
                out.append("no")                              # fixed by the named record's bytes
            elif p["k"] not in voices(H, c["tgt"]) or not possessed(H, r) or p["k"] not in voices(H, r):
                out.append(missing())                         # a voice not held
            elif rival(H, p["k"], k):
                out.append("no")
            else:
                out.append(chain(H, p["k"], i, d - 1))
    return best(out)


def placed(H, b):
    return b in H and (BUN[b]["prev"] is NONE or placed(H, BUN[b]["prev"]))


def in_force(H):
    P = [b for b in BUN if placed(H, b)]
    tips = [b for b in P if not any(BUN[b2]["prev"] == b for b2 in P)]
    return tips[0] if tips else NONE


def seat(H, s):
    kid, iss, bun = s
    if "no_c" in MUT or bun is NONE or iss != "I":
        return "no"
    if not placed(H, bun):
        return "wait"
    if BUN[bun]["seat"] == kid and ("noseatend" in MUT or BUN[in_force(H)]["seat"] == kid):
        return "yes"
    return "no"


def evicted(H, r):
    return any(ROW[q]["kind"] == "ev" and ROW[q]["tgt"] == r and
               any(chain(H, v, ROW[q]["iss"], 3) == "yes" for v in voices(H, q)) for q in held_rows(H))


def occurrence(H, k, i):
    out = []
    for r in held_rows(H):
        c = ROW[r]
        if c["kind"] != "occ" or c["k"] != k or c["iss"] != i:
            continue
        if k in MACHINE and ID_TYPE[i] in ("user", "accord_holder") and "noguard" not in MUT:
            out.append("no")
        elif evicted(H, r) and "noevict" not in MUT:
            out.append("no")
        elif "yes" not in {chain(H, v, i, 3) for v in voices(H, r) - {k}} or not possessed(H, r):
            out.append(missing())
        else:
            out.append("yes")
    return best(out)


def verdict(H, s):
    return best((chain(H, s[0], s[1], 3), seat(H, s), occurrence(H, s[0], s[1])))


def binding_reads(b):
    return BUN[b]["seat"] is NONE or "onekeybinding" not in MUT or BUN[b]["seat"] == GEN["I"]


def live_at(k, t):
    return any(ROW[r]["k"] == k and covers(ROW[r], t) for r in ("RG", "RK1", "RK2"))


def inert(H):
    C = cat()
    return {e for e in H if e in C and all(not live_at(k, ROW[C[e]["row"]]["at"]) for k in C[e]["sigs"])}


def full(H):
    return frozenset(H) | set(HONEST[WORLD[0]]) | set(bundles())


def has_row(H, k, i):
    return any(ROW[r]["k"] == k and ROW[r]["iss"] == i for r in held_rows(H))


# ---- the invariants, as KeyOfIss.tla states them -------------------------------------------------------------
def no_foreign_key(H, stolen):
    return all(s[0] in OWNER_KEYS[s[1]] or stolen & OWNER_KEYS[s[1]] for s in stmts() if verdict(H, s) == "yes")


def stranger_monotone(H, stolen):
    H0 = H - inert(H)
    return all(verdict(H, s) == "yes" for s in stmts() if verdict(H0, s) == "yes")


def wait_resolves(H, stolen):
    F = full(H)
    return all(verdict(F, s) != "wait" for s in stmts() if s[0] in OWNER_KEYS[s[1]])


def no_is_final(H, stolen):
    F = full(H)
    return all(verdict(F, s) == "no" for s in stmts()
               if s[0] in OWNER_KEYS[s[1]] and has_row(H, s[0], s[1]) and verdict(H, s) == "no")


def seat_ends(H, stolen):
    f = in_force(H)
    return f is NONE or all(BUN[f]["seat"] == s[0] for s in stmts() if seat(H, s) == "yes")


def placed_key_binds(H, stolen):
    f = in_force(H)
    if f is NONE or BUN[f]["seat"] is NONE:
        return True
    return binding_reads(f) and verdict(H, (BUN[f]["seat"], "I", f)) == "yes"


def own_chain_stands(H, stolen):
    if WORLD[0] != "chain" or not ({"rG", "rK1n", "rK1o", "rK2"} <= H and not stolen):
        return True
    return all(verdict(H, (k, "I", NONE)) == "yes" for k in ("G", "K1", "K2"))


def no_machine_as_person(H, stolen):
    return all(verdict(H, s) != "yes" for s in stmts()
               if s[0] in MACHINE and ID_TYPE[s[1]] in ("user", "accord_holder"))


def eviction_ends(H, stolen):
    return not ({"evD", "rG"} <= H) or verdict(H, ("D", "I", NONE)) != "yes"


PROPERTIES = (
    ("NoForeignKey", "a key reads as an identity's only if its owner holds it, or a thief of one of its keys made it",
     no_foreign_key, ("nopossession",)),
    ("StrangerMonotone", "statements by no key of the identity live at their instant never take a Yes away",
     stranger_monotone, ("rivalunchecked",)),
    ("WaitResolves", "once the owner's and the accord's rows are held, no owner key waits", wait_resolves, ()),
    ("NoIsFinal", "once a row binding an owner key is held, its No is fixed by bytes held", no_is_final, ("eagerno",)),
    ("SeatEnds", "a seat by bundle stands only while the bundle in force seats that key", seat_ends, ("noseatend",)),
    ("PlacedKeyBinds", "the key the bundle in force places reads as the seat's, for its binding and its statements",
     placed_key_binds, ("onekeybinding", "no_c")),
    ("OwnChainStands", "without a theft, the owner's chain stands once its records are held", own_chain_stands, ()),
    ("NoMachineAsPerson", "a machine's key never reads as a person's", no_machine_as_person, ("noguard",)),
    ("EvictionEnds", "an evicted occurrence's key no longer reads as the identity's", eviction_ends, ("noevict",)),
)


def worlds():
    """Every (held, stolen) the TLA+ spec reaches in the current world: any rows the owner or the accord delivered,
    and any statement group the adversary can sign with its own keys and those it stole."""
    C = cat()
    items = tuple(C) + bundles()
    deliverable = set(HONEST[WORLD[0]]) | {"rS"} | set(bundles())
    st = STEALABLE[WORLD[0]]
    for smask in range(1 << len(st)):
        stolen = frozenset(k for j, k in enumerate(st) if smask >> j & 1)
        adv = ADV_OWN | stolen
        for mask in range(1 << len(items)):
            H = frozenset(x for j, x in enumerate(items) if mask >> j & 1)
            if all(x in deliverable or C[x]["sigs"] <= adv for x in H):
                yield H, stolen
