#!/usr/bin/env python3
"""
CC 3.3.6.4 — the head a row of a person's device list names, and the reader's line over that list, checked.

Every `identity:occurrence` (a bind) and `identity:occurrence_revocation` (an eviction) names in `refs.head` the last
landed row of the list its signer stood on, and in `refs.further_heads` each other change in force it holds. The
first bind of a new identity names the genesis key's own record. This file reads those rows with no clock, in two
layers.

The count, one answer for every reader:
  landed    a change lands where every row it names is held, every head it names has landed, and a strict majority
            of the list at those heads signed it; a bind carries the bound key's own statement besides. The list at
            heads is the genesis key, plus every bind that landed, less every eviction that landed and that no
            later bind of the key has in its past, reachable from them.
  wait      a row waits while a row it names is not held.
  no change a bind of a key seated at its heads changes nothing; an eviction of a key not on the list removes nothing.
  own past  a change whose own past holds a later change, built on a head it names and landed, lands for no reader.
  never empty  evictions at one head that together would leave the list with no key conclude nothing.

The reader's line, each reader's own:
  kept      an acknowledgement keeps the row acknowledged and each change in its past; nothing kept is void.
  sibling   a change that names only heads in the past of a kept change in force, and is not in that change's
            past, is a sibling, void for that reader; so is a change that names a void change as a head. A kept
            row that is not in force puts nothing behind it.
  beside    no sibling: a change at the kept change's own head whose count two or more keys met.
  named     no sibling: a change that a later change has in its past with the kept change, where the later change
            lands by its count over the list read without it, without every other sibling of the kept change, and
            without what is built on one.
  fold      a reader's list is the fold of every change in force for it; with no acknowledgement that is the fold
            of the tips.

Not modelled here. The one-day path of CC 3.3.6.4 (formal/two_path, formal/self_roster/SelfRoster.tla): every
change in this file lands by its count. The order of one reader's own acknowledgements: CC 2.7.8 has a later
acknowledgement keep only what the reader did not already hold void, and this file reads each acknowledgement as
the reader's first.

Facts checked, each with a plant that must fail it; then the cases of the reference kernel's model of the reader's
line that land by the count, each with the list that model states; then every subset of a pool, every reader.

Run: python3 -I formal/self_roster/heads.py --check
"""
import itertools
import sys

GEN = "G"                      # the genesis key's own record; the genesis key is g
MUT = set()


def row(rid, kind, key, head, signers, further=(), proof=True, saw=()):
    """`head`: refs.head. `further`: refs.further_heads. `saw`: rows it names elsewhere, so they are in its past and
    it is counted over none of them. `proof`: an eviction carries the proof of its signers (CC 2.6.1.7)."""
    return {"id": rid, "kind": kind, "key": key, "head": head, "further": frozenset(further), "signers": frozenset(signers),
            "proof": proof, "saw": frozenset(saw)}


def door(r):
    """The row alone: an eviction that carries no proof of its signers is Invalid. The plant keeps it, to be judged
    as rows arrive."""
    if r["kind"] == "evict" and not r["proof"]:
        return "waiting" if "evict_waits" in MUT else "invalid"
    return "kept"


class Reader:
    """One reader: the rows it holds and the changes it has acknowledged.

    Two layers. `landed` is the same for every reader: a change's count over the list as its own past has it.
    `void` is the reader's own: its line, drawn by what it acknowledged."""

    def __init__(self, rows, ack=()):
        self.rows = {r["id"]: r for r in rows}
        self.ack = frozenset(a for a in ack if a in self.rows)
        self.memo, self.busy, self.vmemo = {}, set(), {}
        self.line = frozenset(i for a in self.ack for i in self.past(a) if i != GEN and self.concluded(i))

    def heads(self, r):
        return {r["head"]} | set(r["further"])

    def concluded(self, rid):
        """Held, valid at the door, waiting on nothing, and built on changes that landed: a change or a proposal."""
        r = self.rows.get(rid)
        return (r is not None and door(r) == "kept" and all(n == GEN or n in self.rows for n in self.heads(r) | r["saw"])
                and all(self.landed(h) for h in self.heads(r)))

    def past(self, rid):
        """rid and every row it names, transitively (the genesis record included)."""
        out, todo = set(), [rid]
        while todo:
            x = todo.pop()
            if x in out: continue
            out.add(x)
            if x != GEN and x in self.rows: todo += list(self.heads(self.rows[x]) | self.rows[x]["saw"])
        return out

    def reach(self, heads):
        out = set()
        for h in heads: out |= self.past(h)
        return out

    def built_on(self, rid):
        """rid and every row held that has it in its past."""
        return frozenset(i for i in self.rows if rid in self.past(i))

    # ---- the count: one answer for every reader -------------------------------------------------------------
    def roster_at(self, heads, drop=frozenset()):
        """The list at these heads as their own past has it: the genesis key, plus every bind that landed, less every
        eviction that landed and that no later bind of the key has in its past. Rows in `drop` are not read."""
        heads = set(heads) - drop
        if "union_of_rosters" in MUT and len(heads) > 1:
            out = set()
            for h in heads: out |= self._fold(self.past(h) - drop, drop)
            return out
        return self._fold(self.reach(heads) - drop, drop)

    def _fold(self, ids, drop=frozenset(), ok=None):
        ok = ok or (lambda i: self.landed(i, drop))
        live = [i for i in ids if i != GEN and i in self.rows and (ok(i) or
                ("count_unlanded" in MUT and self.rows[i]["kind"] == "evict"))]
        out = {"g"}
        for i in live:
            if self.rows[i]["kind"] == "bind": out.add(self.rows[i]["key"])
        for i in live:
            r = self.rows[i]
            if r["kind"] != "evict": continue
            again = any(self.rows[j]["kind"] == "bind" and self.rows[j]["key"] == r["key"] and i in self.past(j) and j != i
                        for j in live)
            if not again: out.discard(r["key"])
        return out

    def voices(self, r, drop=frozenset()):
        roster = self.roster_at(self.heads(r), drop)
        return r["signers"] & roster, roster

    def landed(self, rid, drop=frozenset()):
        """The change is held, passes the door, waits on nothing, and a strict majority of the list at its heads signed
        it; a bind of a key seated there is no change. Read without the rows in `drop`."""
        if rid == GEN: return True
        key = (rid, drop)
        if key in self.memo: return self.memo[key]
        if key in self.busy: return False
        self.busy.add(key)
        try:
            ok = self._landed(rid, drop)
        finally:
            self.busy.discard(key)
        self.memo[key] = ok
        return ok

    def _landed(self, rid, drop, final=False):
        r = self.rows.get(rid)
        if r is None or door(r) != "kept": return False
        if any(n != GEN and n not in self.rows for n in self.heads(r) | r["saw"]): return False      # waits
        hs = self.heads(r) - drop
        if not hs or not all(self.landed(h, drop) for h in hs): return False         # built on a change that has not landed
        if "own_past_ignored" not in MUT:
            # its own past holds a later change, built on a head it names and landed: void for every reader
            for c in self.past(rid) - {rid} - {GEN} - drop:
                if c in self.rows and not any(c in self.past(h) for h in hs) and any(h in self.past(c) - {c} for h in hs) \
                        and self.landed(c, drop):
                    return False
        voters, roster = self.voices(r, drop)
        if 2 * len(voters) <= len(roster): return False
        if r["kind"] == "bind" and r["key"] not in r["signers"]: return False        # the bound key's own statement
        if r["kind"] == "bind": return r["key"] not in roster         # a bind of a key seated there changes nothing
        if "empty_list_stands" in MUT or final: return True
        # never empty: evictions at one head that together would leave the list with no key conclude nothing
        gone = {self.rows[q]["key"] for q in self.rows if self.rows[q]["kind"] == "evict"
                and self.heads(self.rows[q]) - drop == hs and self._landed(q, drop, final=True)}
        return bool(roster - gone)

    # ---- the reader's line ----------------------------------------------------------------------------------
    def older(self, heads, than):
        """Every one of `heads` is strictly in the past of one of `than`."""
        return bool(heads) and all(any(h != t and h in self.past(t) for t in than) for h in heads)

    def met_beside(self, rid, c):
        """It stands beside c by itself: at c's own head, a list of two or more keys there, its count met."""
        r = self.rows[rid]
        if "beside_void" in MUT or not self.landed(rid): return False
        if not (self.heads(r) <= self.heads(self.rows[c]) or "older_head_spared" in MUT): return False
        return len(self.roster_at(self.heads(r))) >= 2 or "beside_one_key" in MUT

    def beside_void(self, q, c):
        """q is beside c, names only heads in c's past, and does not stand there by itself."""
        if q == c or q in self.past(c) or c in self.past(q): return False
        return self.older(self.heads(self.rows[q]), [c]) and not self.met_beside(q, c)

    def spared(self, rid, c):
        """Beside: see met_beside. Named: a later change has both in its past and lands by its count over the list read
        without this change, without every other change void beside c, and without what is built on one."""
        if self.met_beside(rid, c): return True
        if "named_unread" in MUT: return False
        void = {rid} | ({q for q in self.rows if self.beside_void(q, c)} if "sibling_voices" not in MUT else set())
        on = frozenset(x for x in self.rows if x in void or void & self.past(x))
        for d in self.rows:
            if d in (rid, c) or rid not in self.past(d) or c not in self.past(d): continue
            if "named_own_voice" in MUT:
                if self.landed(d): return True
                continue
            if self.heads(self.rows[d]) - on and self.landed(d, on - {d}): return True
        return False

    def behind(self, rid, c):
        """Change rid is behind change c of the reader's line."""
        if c == rid or rid in self.past(c): return False
        hs = self.heads(self.rows[rid])
        if "line_any_row" in MUT or self.landed(c):
            return self.older(hs, [c]) and not self.spared(rid, c)
        # a row of the line that is not in force puts nothing behind it; the plant reads the line of a room there
        return "open_proposal_draws" in MUT and self.older(hs, self.heads(self.rows[c]))

    def void(self, rid):
        """Void for this reader: behind a change of its line, or built on a change that is."""
        if rid == GEN or rid not in self.rows: return False
        if rid in self.vmemo: return self.vmemo[rid]
        self.vmemo[rid] = False
        out = False
        if "ignore_ack" not in MUT and not (rid in self.line and "line_not_kept" not in MUT):
            out = ("void_head_reads" not in MUT and any(h != GEN and h in self.rows and self.void(h) for h in self.heads(self.rows[rid]))) \
                or any(self.behind(rid, c) for c in self.line)
        self.vmemo[rid] = out
        return out

    def stands(self, rid):
        """In force for this reader."""
        return rid == GEN or (self.landed(rid) and not self.void(rid))

    # ---- what the reader holds ------------------------------------------------------------------------------
    def roster(self):
        if "union_of_rosters" in MUT or "tips_common_only" in MUT:
            live = [i for i in self.rows if self.stands(i)] + [GEN]
            named = set()
            for i in live:
                if i != GEN: named |= self.past(i) - {i}
            out = None
            for t in (i for i in live if i not in named):
                x = self._fold(self.past(t), ok=self.stands)
                out = x if out is None else (out | x if "union_of_rosters" in MUT else out & x)
            return out
        return self._fold(set(self.rows), ok=self.stands)


def live(order, start=()):
    """A reader whose node acknowledges each change once it is in force for it, as the rows arrive."""
    held, ack = [], set(start)
    for r in order:
        held.append(r)
        while True:
            rd = Reader(held, ack)
            new = [r["id"] for r in held if r["id"] not in ack and rd.stands(r["id"])]      # in the order they arrived
            if not new: break
            ack.add(new[0])
    return frozenset(Reader(held, ack).roster())


def arrivals(rows):
    """Every order in which the rows can arrive, each after the rows it names."""
    ids = {r["id"] for r in rows}
    need = {r["id"]: {n for n in {r["head"]} | r["further"] | r["saw"] if n in ids} for r in rows}
    by = {r["id"]: r for r in rows}

    def go(done):
        if len(done) == len(rows):
            yield [by[i] for i in done]; return
        for i in by:
            if i not in done and need[i] <= set(done): yield from go(done + [i])
    yield from go([])


def landed_in_arrival(rows, ack, refuse_missing):
    """One node judging rows as they arrive. Waiting: a row whose head is missing is kept and judged again; the
    plant refuses it for good."""
    held = []
    for r in rows:
        if refuse_missing and any(h != GEN and h not in {x["id"] for x in held} for h in {r["head"]} | r["further"]):
            continue
        held.append(r)
    rd = Reader(held, ack)
    return frozenset(i for i in rd.rows if rd.stands(i))


def bind(rid, key, signers, heads, saw=()):
    return row(rid, "bind", key, heads[0], set(signers) | {key}, further=heads[1:], saw=saw)


def evict(rid, key, signers, heads, proof=True, saw=()):
    return row(rid, "evict", key, heads[0], signers, further=heads[1:], proof=proof, saw=saw)


# ---------------------------------------------------------------- the worlds
B1 = bind("B1", "d1", "g", (GEN,))                       # the owner binds d1 on the genesis head
T = bind("T", "x", "g", (GEN,))                          # a thief, holding g, binds x on the genesis head
TM = evict("TM", "d1", ("g", "x"), ("T", "B1"))          # and names both heads, to evict d1 by g and x
U = bind("U", "xu", ("g", "x"), ("T",))                  # the thief's second key, on top of the first
B2 = bind("B2", "d2", ("g", "d1"), ("B1",))
E2 = evict("E2", "d2", ("g", "d1"), ("B2",))             # d2 evicted
S3 = bind("S3", "d3", ("g", "d1"), ("B2",))              # beside it, a change that still lists d2
M = bind("M", "d4", ("g", "d1", "d3"), ("E2", "S3"))     # a later change that names both
B3 = bind("B3", "d3", ("g", "d1"), ("B2",))
B4 = bind("B4", "d4", ("g", "d1", "d2"), ("B3",))
S4 = bind("S4", "d4", ("g", "d1"), ("B2",))              # beside B3 at B2
X5 = bind("X5", "d5", ("g", "d1", "d2"), ("B3",))
M6 = bind("M6", "d6", ("g", "d1", "d2", "d3"), ("X5", "S4"))
POOL = [B1, T, TM, B2, E2, S3, M]


def with_plant(name, f):
    MUT.add(name)
    try:
        return f()
    finally:
        MUT.discard(name)


def held(rows, ack=()):
    return Reader(rows, ack).roster()


def facts():
    out = []

    def add(text, f, *plants):
        """plants: (name, what it is) pairs; each must fail the fact."""
        ok = f()
        out.append((text, ok, "; ".join(t for _, t in plants) or None, all(not with_plant(p, f) for p, _ in plants)))

    # ---- the sibling
    add("sibling: a stolen genesis key's bind on the genesis head is void for a reader that acknowledged d1's bind, and "
        "so is its eviction of d1, which names a void head; the roster stays g and d1",
        lambda: (lambda rd: rd.void("T") and rd.void("TM") and rd.roster() == {"g", "d1"})(Reader([B1, T, TM], {"B1"})),
        ("ignore_ack", "a reader that ignores its acknowledgement"), ("beside_one_key", "a change one key carried stands beside an acknowledged one"))
    add("fold of the tips: a reader that acknowledged nothing reads the thief's bind as one tip among several, and its "
        "roster is the fold of the tips: g, d1 and x (the residual of CC 2.7.9)",
        lambda: held([B1, T]) == {"g", "d1", "x"},
        ("tips_common_only", "the roster as the keys common to the tips"))
    add("built on a void change: the thief's second key, added on top of the first by g and x, is void with it",
        lambda: (lambda rd: rd.landed("U") and rd.void("U") and rd.roster() == {"g", "d1"})(Reader([B1, T, U], {"B1"})),
        ("void_head_reads", "a change built on a void change counts by its own count"))
    NC = bind("NC", "g", (), (GEN,))                                 # a bind of the key already seated
    P0 = bind("P0", "y", ("x",), (GEN,))                             # a proposal signed by no key of the list
    add("in force: an acknowledged row that is no change in force draws no such line: a bind of a seated key, and a "
        "proposal whose count is not met; d1's bind beside each stands",
        lambda: all((lambda rd: not rd.landed(n["id"]) and rd.roster() == {"g", "d1"})(Reader([n, B1], {n["id"]})) for n in (NC, P0)),
        ("line_any_row", "any acknowledged row draws the line"))

    PW = bind("PW", "y", ("d3",), ("B3",))                           # d3's own proposal at the newest head: one of four
    add("not in force: a proposal that is open puts nothing behind it; a device that acknowledged its own open proposal at "
        "the newest head still holds the addition two keys carried beside the head below",
        lambda: (lambda rd: not rd.landed("PW") and "PW" in rd.line and rd.roster() == {"g", "d1", "d2", "d3", "d4"})(
            Reader([B1, B2, B3, S4, PW], {"PW"})),
        ("open_proposal_draws", "a proposal that is not in force puts older heads behind it"))

    # ---- no sibling: beside, at the same head
    add("beside: a change whose count two or more keys met stands beside an acknowledged change at the same head; an "
        "addition beside a removal, whichever the reader acknowledged",
        lambda: all(held([B1, B2, E2, S3], {a}) == {"g", "d1", "d3"} for a in ("E2", "S3")),
        ("beside_void", "no change stands beside an acknowledged one"))
    OLD = bind("OLD", "z", ("g", "d1"), ("B1",))                     # two keys, at the head where the list had two
    add("an older head: a change two keys carried at a head older than the acknowledged change's is void; signed again "
        "at the newer head it lands",
        lambda: (lambda rd: rd.landed("OLD") and rd.void("OLD") and rd.roster() == {"g", "d1", "d2", "d3", "d4"})(
            Reader([B1, B2, B3, B4, OLD], {"B4"}))
        and "z" in held([B1, B2, B3, B4, OLD, bind("NEW", "z", ("g", "d1", "d2"), ("B4",))], {"B4"}),
        ("older_head_spared", "two keys carry a change past any acknowledged head"))

    # ---- no sibling: named by a later change
    K = bind("K", "k", ("g", "d1"), ("B1", "T"))                     # g and d1 name the thief's bind as a further head
    add("named: a later change that has the sibling and the acknowledged change in its past, its count met over the list "
        "read without the sibling, makes it no sibling: once g and d1 name the thief's bind, x is on the list",
        lambda: (lambda rd: not rd.void("T") and rd.roster() == {"g", "d1", "x", "k"})(Reader([B1, T, K], {"B1"})),
        ("named_unread", "a later change that names a sibling frees nothing"))
    KT = bind("KT", "k", ("g", "x"), ("B1", "T"))                    # g and the thief's own key name both heads
    add("named, its own voice: the sibling's key gives no voice to the change that names it; g and x naming both heads free nothing",
        lambda: (lambda rd: rd.void("T") and rd.void("KT") and rd.roster() == {"g", "d1"})(Reader([B1, T, KT], {"B1"})),
        ("named_own_voice", "the later change is counted with the sibling in it"))
    T2 = bind("T2", "x2", "g", (GEN,))                               # a second key the stolen genesis key binds alone
    M3 = bind("M3", "km", ("g", "x", "x2"), ("B1", "T", "T2"))       # g and both of them name every head
    add("named, two siblings: two changes void beside the kept one give each other no voice; g and the two keys it bound "
        "alone, naming every head, free neither",
        lambda: (lambda rd: rd.void("T") and rd.void("T2") and rd.void("M3") and rd.roster() == {"g", "d1"})(
            Reader([B1, T, T2, M3], {"B1"})),
        ("sibling_voices", "only the sibling asked about is left out of the later change's count"))
    RX = evict("RX", "x", ("g", "d1"), ("B1", "T"))                  # the owner removes the thief's key, naming its bind
    RU = evict("RU", "x", ("g", "d1"), ("B1",))                      # the same removal, the thief's bind left unnamed
    add("what an eviction leaves unnamed: an eviction that names a sibling void for its signer brings it into force with "
        "what is built on it, here the thief's own eviction of d1; left unnamed, the sibling stays void",
        lambda: held([B1, T, TM, RX], {"B1"}) == {"g"} and held([B1, T, TM, RU], {"B1"}) == {"g", "d1"},
        ("named_unread", "a later change that names a sibling frees nothing"))

    # ---- the line keeps what the reader acknowledged
    add("the reader's own line: a change the reader acknowledged, and each change in its past, is void behind no other; "
        "a reader that acknowledged the thief's bind and d2's holds all four keys",
        lambda: held([B1, T, B2], {"T", "B2"}) == {"g", "d1", "d2", "x"},
        ("line_not_kept", "an acknowledged change is void behind another acknowledged one"))

    # ---- the count
    LATE = bind("LATE", "w", ("g", "d1"), ("B1",), saw=("B2",))      # counted at B1, with the later B2 in its past
    add("its own past: a change counted at an older head whose own past holds a later change that landed is void for every reader",
        lambda: all(not Reader([B1, B2, LATE], a).landed("LATE") for a in ((), ("B1",), ("B2",), ("LATE",))),
        ("own_past_ignored", "a change is read at the head it names whatever its past holds"))
    add("revive: a later change that names a tip that evicted d2 and a tip that still lists it does not list d2",
        lambda: (lambda rd: rd.stands("M") and "d2" not in rd.roster_at({"E2", "S3"}) and "d2" not in rd.roster())(
            Reader([B1, B2, E2, S3, M])),
        ("union_of_rosters", "the roster at heads as the union of each head's roster"))
    EG = evict("EG", "g", ("g",), (GEN,))
    add("never empty: an eviction that would leave the list with no key concludes nothing",
        lambda: (lambda rd: not rd.landed("EG") and rd.roster() == {"g"})(Reader([EG])),
        ("empty_list_stands", "a removal of the last key stands"))

    def unlanded():
        miss = evict("EX", "d1", ("g",), ("HX",))                    # names a head the reader does not hold
        alien = evict("EY", "d1", ("z", "g"), ("B1",))               # z is no key of the list at B1
        rd = Reader([B1, miss, alien])
        return not rd.landed("EX") and not rd.landed("EY") and "d1" in rd.roster()

    add("unconcluded: an eviction naming a head the reader lacks, or signed off the list, has not landed and d1 stands",
        unlanded, ("count_unlanded", "a fold that counts every held eviction, landed or not"))

    def carried():
        bare = evict("E2n", "d2", ("g", "d1"), ("B2",), proof=False)
        with_proof, without = Reader([B1, B2, E2]), Reader([B1, B2, bare])
        return (with_proof.stands("E2") and "d2" not in with_proof.roster()
                and door(bare) == "invalid" and not without.stands("E2n") and "d2" in without.roster())

    add("carried: an eviction carrying its signers' proof lands at once; one without it is Invalid at the door",
        carried, ("evict_waits", "a door that keeps an eviction with no proof, to wait"))

    def wait(refuse):
        rows = [B1, B2, E2, S3, M]
        return len({landed_in_arrival(list(p), (), refuse) for p in itertools.permutations(rows)}) == 1

    out.append(("wait: a row naming a head not yet held waits; the rows in force are the same in all 120 arrival orders",
                wait(False), "a node that refuses a row whose head it lacks", not wait(True)))

    # ---- a reader that acknowledges as changes arrive
    def live_all():
        a = {live(o) for o in arrivals([B1, B2, B3, S4])}
        b = {live(o) for o in arrivals([B1, B2, B3, S4, X5, M6])}
        c = {live(o) for o in arrivals([B1, T])}
        return (a == {frozenset({"g", "d1", "d2", "d3", "d4"})} and b == {frozenset({"g", "d1", "d2", "d3", "d4", "d5", "d6"})}
                and c == {frozenset({"g", "d1"}), frozenset({"g", "x"})})

    add("as they arrive: a reader that acknowledges each change once it is in force reads one list in every arrival order "
        "where two or more keys carried each change and a later change names both ends; of two changes one key carried at "
        "one head it keeps the first it saw",
        live_all, ("beside_void", "no change stands beside an acknowledged one"), ("named_unread", "a later change that names a sibling frees nothing"))

    # ---- the reference kernel's cases that land by the count
    plants = ("ignore_ack", "beside_void", "beside_one_key", "named_own_voice", "line_not_kept", "line_any_row", "void_head_reads")
    out.append((f"the reference kernel's cases of the reader's line that land by the count: {len(KERNEL)} cases, each list as it states",
                not kernel_cases(), f"each of {len(plants)} plants above", all(with_plant(p, kernel_cases) for p in plants)))

    # ---- every subset of the pool, every reader
    def over_all():
        bad, n = [], 0
        for k in range(len(POOL) + 1):
            for sub in itertools.combinations(POOL, k):
                ids = [r["id"] for r in sub]
                for ack in [()] + [(i,) for i in ids] + list(itertools.combinations(ids, 2)):
                    rd = Reader(sub, ack)
                    if not all(rd.landed(a) for a in ack): continue  # a reader acknowledges only changes that landed
                    n += 1
                    got = rd.roster()
                    for r in sub:
                        if r["kind"] == "evict" and rd.stands(r["id"]) and r["key"] in got and not any(
                                x["kind"] == "bind" and x["key"] == r["key"] and r["id"] in rd.past(x["id"]) and rd.stands(x["id"]) for x in sub):
                            bad.append(("an evicted key is listed", ids, ack, r["id"]))
                    for i in rd.line:
                        if rd.landed(i) and not rd.stands(i): bad.append(("a change of the reader's own line is void", ids, ack, i))
                    for p in itertools.islice(itertools.permutations(sub), 6):
                        if Reader(list(p), ack).roster() != got:
                            bad.append(("not a function of the set", ids, ack, None)); break
        return n, bad

    n, bad = over_all()
    _, bad_u = with_plant("union_of_rosters", over_all)
    _, bad_m = with_plant("line_not_kept", over_all)
    out.append((f"over all: {n} (subset, reader) pairs of the pool of {len(POOL)} rows, a reader that acknowledged none, one or two "
                "changes; no key is listed that an eviction in force removed, every landed change of the reader's own line is in "
                "force for it, and the list is a function of the set", not bad,
                "the union of the tips' lists; an acknowledged change void behind another",
                any(b[0] == "an evicted key is listed" for b in bad_u) and any(b[0].startswith("a change of the reader") for b in bad_m)))
    return out


# The cases of the reference kernel's model of the reader's line (its check_self_line) that land by the count, in this
# file's rows: (name, rows, the changes the reader acknowledged, the roster the kernel's model states).
def _k():
    S = GEN
    b2 = bind("b2", "k2", ("g",), (S,))
    t3 = bind("t3", "t", ("g",), (S,))
    b3 = bind("b3", "k3", ("g", "k2"), ("b2",))
    b4 = bind("b4", "k4", ("g", "k2"), ("b2",))
    w5 = bind("w5", "k5", ("k2", "k3"), ("b3",))
    w6 = bind("w6", "k6", ("g", "k2"), ("b3",))
    ev = evict("ev", "k2", ("g", "t"), ("b2", "t3"))
    ev2 = evict("ev2", "k2", ("g", "t"), ("t3",))
    rt = evict("rt", "t", ("g", "k2"), ("b2", "t3"))
    rm = evict("rm", "k2", ("g", "k3"), ("b3",))
    p = bind("p", "t", ("k2",), ("b3",))
    pe = evict("pe", "g", ("k2",), ("b3",))
    p2 = bind("p2", "t", ("k2", "k3"), ("b3",))
    rm2 = evict("rm2", "k2", ("g", "k3", "t"), ("p2",))
    q1 = bind("q1", "u1", ("k2",), ("b3",)); q2 = bind("q2", "u2", ("k2",), ("q1",)); q3 = bind("q3", "u3", ("k2",), ("q2",))
    d = bind("d", "kd", ("g", "k2"), ("b3",)); f = bind("f", "kf", ("g", "k2"), ("b3",))
    ev3 = evict("ev3", "k3", ("g", "k2"), ("b3",))
    out = [
        ("g alone seats t beside k2's bind: a reader with no acknowledgement holds both", [b2, t3], (), "g k2 t"),
        ("a contact that acknowledged k2's bind: the sibling t is void", [b2, t3], ("b2",), "g k2"),
        ("g and t remove k2 at both heads: void for the contact", [b2, t3, ev], ("b2",), "g k2"),
        ("... a reader with no acknowledgement still reads the removal", [b2, t3, ev], (), "g t"),
        ("g and t remove k2 at t's own head alone: void for the contact", [b2, t3, ev2], ("b2",), "g k2"),
        ("g and k2 remove t: the contact holds g and k2", [b2, t3, rt], ("b2",), "g k2"),
        ("k3 added above b2, t at the founding head: void for the contact", [b2, b3, t3], ("b2",), "g k2 k3"),
        ("two additions at one head by one pair, the reader acknowledged the first: both are in", [b2, b3, b4], ("b3",), "g k2 k3 k4"),
        ("... and a reader that acknowledged neither holds both", [b2, b3, b4], (), "g k2 k3 k4"),
        ("additions by different pairs at one head, the reader acknowledged one: both are in", [b2, b3, w5, w6], ("w5",), "g k2 k3 k5 k6"),
        ("the removal beside an unapproved proposal that the node acknowledged: the proposal draws no line", [b2, b3, p, rm], ("p",), "g k3"),
        ("the removal beside an unapproved removal of the first key, acknowledged: no line", [b2, b3, pe, rm], ("pe",), "g k3"),
        ("beside an approved change, acknowledged, at its own head: the removal two keys carry stands", [b2, b3, p2, rm], ("p2",), "g k3 t"),
        ("a row that adds a key already on the list, acknowledged, draws no line", [bind("nc", "g", (), (S,)), b2], ("nc",), "g k2"),
        ("one key's change and the one beside it, the reader marked both itself: both stay", [b2, t3], ("b2", "t3"), "g k2 t"),
        ("... signed again at the newer head with a majority there, it lands", [b2, b3, p2, rm2], ("p2",), "g k3 t"),
        ("a chain of three unapproved proposals of one key, the last acknowledged: the removal stands", [b2, b3, q1, q2, q3, rm], ("q3",), "g k3"),
        ("the thief's key t at the founding head, then u on top of it: a reader with no acknowledgement holds both",
         [b2, t3, bind("u", "tu", ("g", "t"), ("t3",))], (), "g k2 t tu"),
        ("k2 and k3 added on two chains from the founding row", [b2, b3, bind("b2x", "k2", ("g",), (S,)), bind("b3x", "k3", ("g", "k2"), ("b2x",))], (), "g k2 k3"),
        ("two additions at one head by different pairs: both in for a reader that acknowledged nothing", [b2, b3, w5, w6], (), "g k2 k3 k5 k6"),
        ("two changes at one head, both acknowledged: both stay in", [b2, b3, b4], ("b3", "b4"), "g k2 k3 k4"),
        ("two removals at one head whose voters remove each other: both stand", [b2, b3, evict("ra", "k2", ("g", "k3"), ("b3",)),
                                                                              evict("rb", "g", ("k2", "k3"), ("b3",))], (), "k3"),
        ("an addition voted by g and the removed k2, beside the removal of k2: it stands", [b2, b3, rm, bind("d", "kd", ("g", "k2"), ("b3",))], (), "g k3 kd"),
        ("an addition voted by g and k3, beside the removal of k2: it stands", [b2, b3, rm, bind("d", "kd", ("g", "k3"), ("b3",))], (), "g k3 kd"),
    ]
    for nm, x, y, want in (("two additions", d, f, "g k2 k3 kd kf"), ("an addition and the removal of k3", d, ev3, "g k2 kd")):
        for w, marks in (("none", ()), ("the first", (x["id"],)), ("the second", (y["id"],)), ("both", (x["id"], y["id"]))):
            out.append((f"{nm} at one head, the reader marked {w}", [b2, b3, x, y], marks, want))
    return out


KERNEL = _k()


def kernel_cases():
    """The names of the cases whose roster differs from the one stated."""
    bad = []
    for name, rows, ack, want in KERNEL:
        got = " ".join(sorted(Reader(rows, ack).roster()))
        if got != want: bad.append(f"{name}: {got}, stated {want}")
    return bad


def main():
    fail = 0
    for fact, ok, plant, caught in facts():
        line = f"  {'holds ' if ok else 'FAILS '} {fact}"
        if plant: line += f"\n         plant: {plant}: {'caught' if caught else 'NOT CAUGHT'}"
        print(line)
        fail += (not ok) + (not caught)
    if fail:
        for b in kernel_cases(): print("  DIFFERENT:", b)
    print(f"self-roster heads: {'every fact holds and every plant is caught' if not fail else f'{fail} FAIL'}")
    return 1 if (fail and "--check" in sys.argv) else 0


if __name__ == "__main__":
    sys.exit(main())
