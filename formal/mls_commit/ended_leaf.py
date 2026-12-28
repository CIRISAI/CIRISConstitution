#!/usr/bin/env python3
"""A Commit of a leaf that has ended (CC 5.1): the rule, enumerated over every set of rows a reader may hold.

The rule of two Commits on one epoch (MlsCommit.tla beside this file) reads a Commit at the roster head it
names: it stands only where it realises every removal concluded in the past of that head, and only where every
Commit it names stands. Read so, a leaf that has ended names an older head and its Commit stands. This file
models the paragraph of CC 5.1 that closes that. RULE.md maps each sentence to its check and its planted break.

A Commit's LINE (here `lineage`) is the Commits it names and those they name.

The rule modelled here:
  0. An END of a leaf is a row: the removal or resignation of its member, the removal or revocation of its
     device's key, or the withdrawal of its vouch. A reader holds it or does not. A leaf may have several:
     a device that leaves withdraws its vouch as well, later, and somebody seated again may be removed again.
  1. A Commit LACKS an end of its sender's leaf where that end is held and is not in the Commit's own past.
     A Commit is STALE where it lacks one. A Commit's past holds the past of every Commit it names.
  1b. A Commit that has an end of its sender's leaf in its past stands only where a return of that leaf after
     that end is in its past too. Otherwise it does not stand, nothing built on it stands, and it realises
     nothing: a leaf cannot name its own end, take itself out and so settle what it sent.
  2. A REALISER of an end is a Commit that has the end in its past (so by today's rule its tree does not carry
     the leaf) and is not itself stale. It is read from the Commit's past and tree, never from which Commit
     took the leaf out: a later Commit of another member realises every end in its past.
  3. An end is ACTIVE where some realiser of it stands by today's rules.
  4. The question is asked per LEAF, not per end row. A stale Commit is SETTLED where it is in the line of a
     realiser, in S, of ANY end it lacks. The set S is the largest set of Commits such that each stands by
     today's rules, names only Commits of S, and, where it is stale and an end it lacks is active, is settled.
  5. A Commit of S WAITS where a stale Commit of its lineage is not settled (so none of the ends it lacks is
     active). It STANDS otherwise. A Commit outside S does not stand.
  6. Only a standing Commit spends a KeyPackage or gives a NEW key; a key derived before stays in use. A waiting
     Commit is still on its line: a member on it stays, and the member that realises the end extends the line
     it is on. The HEADS are the standing Commits that no standing Commit names; the TIPS are the Commits of S
     that no Commit of S names. A waiting Commit is never a head and may be a tip.
A leaf is one device's leaf, so a stolen phone whose key its owner ended is the same case as a member removed.
Every world here is one group: a realiser realises an end in its own group (one room, one gen, one call) only.
  7. A READER'S START. For a reader that has a start, a Commit's line ends at that start: the Commits a start
     names are not asked, and a Commit whose tree the reader does not hold does not stand for it. So a start
     whose sender's leaf has not ended stands for that reader, whatever waits beneath it, and a realiser the
     reader sends above it has the stale Commit in its line for every reader that reads the whole line. A start
     is a Commit, and clauses 1 to 6 read it: one that an ended leaf sent waits, is settled or does not stand.
     Which Commit is a start is given to each world; the four cases that decide it are the kernel's commit model's.

Run: python3 -I formal/mls_commit/ended_leaf.py   (prints one line per check; exits non-zero if any fails)
"""
import sys
from itertools import combinations

G = "g"


class World:
    """leaves0: the leaves at the group's first epoch. ends: end row -> leaf (a leaf may have several).
    backs: row -> the end rows it undoes (the leaf is seated again). commits: name -> dict(prev, further,
    sender, past, removes, adds, kps)."""

    def __init__(self, leaves0, ends, commits, backs=None):
        self.L0, self.E = frozenset(leaves0), dict(ends)
        self.B = {k: frozenset(v) for k, v in (backs or {}).items()}
        self.C = {}
        for n, c in commits.items():
            d = dict(prev=G, further=(), sender=None, past=(), removes=(), adds=(), kps=())
            d.update(c)
            for k in ("further", "past", "removes", "adds", "kps"): d[k] = frozenset(d[k])
            self.C[n] = d
        self.ends_of = {}
        for x, leaf in self.E.items(): self.ends_of.setdefault(leaf, set()).add(x)
        self._lin, self._lv, self._past = {}, {}, {}
        self.starts, self.blind = frozenset(), frozenset()

    def reader(self, starts=(), blind=(), plant=None):
        """Read as a reader whose starts are `starts` and who holds no tree for the Commits of `blind` (clause 7).
        The planted `start_line_read_on` reads the line on beneath a start."""
        self.starts = frozenset() if plant == "start_line_read_on" else frozenset(starts)
        self.blind = frozenset(blind)
        self._lin = {}
        return self

    def links(self, c):
        """The Commits a Commit's line is read through: those it names, and none at a start of the reader."""
        return set() if c in self.starts else self.names(c)

    def past(self, c):
        """The end and return rows in the Commit's causal past: those it states and those of every Commit it names."""
        if c == G: return frozenset()
        if c not in self._past:
            s = set(self.C[c]["past"])
            for p in self.names(c): s |= self.past(p)
            self._past[c] = frozenset(s)
        return self._past[c]

    def names(self, c): return {self.C[c]["prev"]} | set(self.C[c]["further"])

    def lineage(self, c):
        if c == G: return frozenset()
        if c not in self._lin:
            s = {c}
            for p in self.links(c): s |= self.lineage(p)
            self._lin[c] = frozenset(s)
        return self._lin[c]

    def leaves(self, c):
        if c == G: return self.L0
        if c not in self._lv:
            s = set()
            for p in self.names(c): s |= self.leaves(p)
            self._lv[c] = frozenset((s | self.C[c]["adds"]) - self.C[c]["removes"])
        return self._lv[c]

    def out(self, past):
        """The leaves that an end row of `past` ends, where no row of `past` undoes that end."""
        undone = set()
        for x in past:
            if x in self.B: undone |= self.B[x]
        return {self.E[x] for x in past if x in self.E and x not in undone}

    def realises(self, c, plant=None):
        """Today's rule 4, the committer is a leaf of the tree it extends, and (clause 1b) the committer's own
        leaf is not ended in the Commit's own past. The planted `self_realise` leaves clause 1b out."""
        d = self.C[c]
        if not (plant == "self_realise" or d["sender"] not in self.out(self.past(c))): return False
        return not (self.leaves(c) & self.out(self.past(c))) and d["sender"] in self.leaves(d["prev"])

    def struct(self, held, plant=None):
        """Standing by today's rules, and clause 1b, over the Commits held."""
        S, more = set(), True
        while more:
            more = False
            for c in held:
                if c in S or c in self.blind or not self.realises(c, plant): continue
                if all(p == G or p in S for p in self.links(c)):
                    S.add(c); more = True
        return S

    def lacks(self, c, ends, plant=None):
        """The held ends of the sender's leaf that the Commit does not have in its past. The planted `start_exempt`
        reads no end against a start."""
        if plant == "start_exempt" and c in self.starts: return frozenset()
        mine = self.ends_of.get(self.C[c]["sender"], set()) & set(ends)
        if plant == "no_past": return frozenset(mine)        # cuts every Commit of an ended leaf
        return frozenset(mine - self.past(c))

    def realiser(self, r, x, ends, plant=None):
        if x not in self.past(r): return False
        return plant == "no_clean" or not self.lacks(r, ends, plant)

    def settled(self, c, L, S, ends, plant, active):
        """Clause 4. The planted `per_row` asks for a realiser of EVERY end the Commit lacks (the rule as first
        written); `exists_striker` lets it fall where some realiser of such an end does not have it."""
        if plant == "exists_striker":
            return not any(self.realiser(r, x, ends, plant) and c not in self.lineage(r) for r in S for x in L & active)
        over = lambda x: any(self.realiser(r, x, ends, plant) and c in self.lineage(r) for r in S)
        return all(over(x) for x in L & active) if plant == "per_row" else any(over(x) for x in L)

    def verdict(self, held, ends, plant=None):
        """-> (S, stands, waits, heads, spent, tips). `held`: Commits held; `ends`: end rows held."""
        St = self.struct(held, plant)
        if plant == "today":
            heads = {c for c in St if not any(c in self.links(d) for d in St)}
            return St, set(St), set(), heads, self.spent(St), heads
        active = {x for x in ends if x in self.E and any(self.realiser(r, x, ends, plant) for r in St)}
        if plant == "strike_all": active = {x for x in ends if x in self.E}
        S = set(St)
        while True:
            T = set()
            for c in S:
                if not all(p == G or p in S for p in self.links(c)): continue
                L = self.lacks(c, ends, plant)
                if L & active and not self.settled(c, L, S, ends, plant, active): continue
                T.add(c)
            if T == S: break
            S = T

        def unsettled(w):
            L = self.lacks(w, ends, plant)
            if not L: return False
            if plant == "per_row": return bool(L - active)
            return not (L & active)                          # in S, so settled wherever an end it lacks is active
        waits = {c for c in S if any(unsettled(w) for w in self.lineage(c))}
        stands = S - waits
        heads = {c for c in stands if not any(c in self.links(d) for d in stands)}
        tips = {c for c in S if not any(c in self.links(d) for d in S)}
        return S, stands, waits, heads, self.spent(stands), tips

    def spent(self, stands):
        out = set()
        for c in stands: out |= self.C[c]["kps"]
        return out

    def consistent_sets(self, held, ends):
        """Every set T of structurally standing Commits in which each member meets clause 4 with respect to T."""
        St = sorted(self.struct(held))
        active = {x for x in ends if x in self.E and any(self.realiser(r, x, ends) for r in St)}
        out = []
        for k in range(len(St) + 1):
            for T in combinations(St, k):
                T = set(T); ok = True
                for c in T:
                    if not all(p == G or p in T for p in self.links(c)): ok = False; break
                    L = self.lacks(c, ends)
                    if L & active and not self.settled(c, L, T, ends, None, active): ok = False; break
                if ok: out.append(frozenset(T))
        return out


def subsets(xs):
    xs = sorted(xs)
    for k in range(len(xs) + 1):
        for s in combinations(xs, k): yield set(s)


RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("ok   " if ok else "FAIL ") + name + (("  [" + detail + "]") if detail and not ok else ""))


def expect_fail(name, ok):
    """A planted break: the property must NOT hold under it."""
    RESULTS.append((name, not ok))
    print(("ok   " if not ok else "FAIL ") + name + ("" if not ok else "  [the plant was not caught]"))


# ---------------------------------------------------------------------------------------------------------
# A. D is out for good. d made the line's first Commit while seated (p0); a realises d's end (r); d then
#    commits beside it (x1, spending a KeyPackage), on its own branch (x2), "decides" the fork for itself (xd),
#    and forks again from the root (x0). Then it names its own end and takes itself out: beside the realiser
#    (xs), and as a Commit that names both branches (xt). Naming r puts d's end in the past of xd and xt.
A = World({"a", "b", "d"}, {"Ed": "d"}, {
    "p0": dict(sender="d"),
    "p1": dict(prev="p0", sender="a"),
    "r":  dict(prev="p1", sender="a", past={"Ed"}, removes={"d"}),
    "x1": dict(prev="p1", sender="d", kps={"k1"}),
    "x2": dict(prev="x1", sender="d"),
    "xd": dict(prev="x2", further={"r"}, sender="d"),
    "x0": dict(sender="d"),
    "xs": dict(prev="x1", sender="d", past={"Ed"}, removes={"d"}),
    "xt": dict(prev="x2", further={"r"}, sender="d", removes={"d"}),
})
ROGUE = {"x1", "x2", "xd", "x0", "xs", "xt"}


def prop_out_for_good(W, rogue, realiser, end, plant=None):
    """Wherever the end and a standing realiser are held, no rogue Commit is in S, is a head or spends anything."""
    for H in subsets(W.C):
        if realiser not in W.struct(H): continue
        S, stands, waits, heads, spent, tips = W.verdict(H, {end}, plant)
        if (S | heads | tips) & rogue or spent & {"k1"}: return False
    return True


def prop_no_self_realiser(W, end, plant=None):
    """Whatever is held, a Commit that has its own sender's end in its past, with no return, is not in S."""
    for H in subsets(W.C):
        S = W.verdict(H, {end}, plant)[0]
        if any(W.C[c]["sender"] in W.out(W.past(c)) for c in S): return False
    return True


check("A1 once d's end is realised, nothing d sends beside or after it stands, is a head or spends a KeyPackage",
      prop_out_for_good(A, ROGUE, "r", "Ed"))
expect_fail("A1 plant `today` (the rule as shipped): d's Commit is a head and spends", prop_out_for_good(A, ROGUE, "r", "Ed", "today"))
expect_fail("A1 plant `self_realise` (a leaf may name its own end and take itself out): d settles what it sent, and it spends",
            prop_out_for_good(A, ROGUE, "r", "Ed", "self_realise"))
check("A5 a Commit that has its own sender's end in its past, and no return of that leaf, never stands", prop_no_self_realiser(A, "Ed"))
expect_fail("A5 plant `self_realise`: such a Commit stands", prop_no_self_realiser(A, "Ed", "self_realise"))


def prop_history_kept(W, plant=None):
    """d's Commit from while it was seated stands once the realiser above it is held."""
    S, stands, waits, heads, spent, tips = W.verdict({"p0", "p1", "r"}, {"Ed"}, plant)
    return {"p0", "p1", "r"} <= stands and heads == {"r"} == tips


check("A2 d's earlier Commit stands as history beneath the realiser, and the realiser is the one head", prop_history_kept(A))


def prop_window(W, plant=None):
    """Edge's B, the Kernel's trap: the end is held and nobody has realised it. The line d made WAITS: it is in S,
    its tip is a head to extend, and it spends nothing. Nobody is told the line does not stand."""
    S, stands, waits, heads, spent, tips = W.verdict({"p0", "p1", "x1"}, {"Ed"}, plant)
    return {"p0", "p1", "x1"} <= S and {"p0", "p1", "x1"} <= waits and not spent and tips == {"x1"} and not heads


check("A3 before anybody realises the end, the line d made waits: its tip can be extended, there is no head, nothing is spent", prop_window(A))
expect_fail("A3 plant `strike_all` (my first wording): the line everybody is on stops standing", prop_window(A, "strike_all"))
expect_fail("A3 plant `today`: d's Commit in the window spends its KeyPackage",
            (lambda v: not v[4])(A.verdict({"p0", "p1", "x1"}, {"Ed"}, "today")))

check("A4 a reader that does not hold the end reads every Commit as today",
      all(A.verdict(H, set())[1] == A.struct(H) for H in subsets(A.C)))

# ---------------------------------------------------------------------------------------------------------
# B. The one who comes back (Edge's A). d is removed, the removal is realised, d is seated again (Bd) and
#    added, and then commits. Its new Commit has the removal in its past.
B = World({"a", "b", "d"}, {"Ed": "d"}, {
    "p0":   dict(sender="a"),
    "r":    dict(prev="p0", sender="a", past={"Ed"}, removes={"d"}),
    "radd": dict(prev="r", sender="a", past={"Ed", "Bd"}, adds={"d"}),
    "cb":   dict(prev="radd", sender="d", past={"Ed", "Bd"}),
}, backs={"Bd": {"Ed"}})


def prop_returner(W, plant=None):
    S, stands, waits, heads, spent, tips = W.verdict(set(W.C), {"Ed"}, plant)
    return "cb" in stands and heads == {"cb"}


check("B1 somebody removed and let in again commits above the realiser, and that Commit stands", prop_returner(B))
expect_fail("B1 plant `no_past` (cut every Commit of a leaf that once ended): the one who came back never commits again",
            prop_returner(B, "no_past"))

# ---------------------------------------------------------------------------------------------------------
# C. Two realisers, one of them over d's stale Commit. b had applied d's Commit before it held the end, and
#    realises above it; a realises on the line without it. Both stand, as two branches.
C = World({"a", "b", "d"}, {"Ed": "d"}, {
    "p1": dict(sender="a"),
    "x1": dict(prev="p1", sender="d"),
    "rz": dict(prev="x1", sender="b", past={"Ed"}, removes={"d"}),
    "r":  dict(prev="p1", sender="a", past={"Ed"}, removes={"d"}),
})


v = C.verdict({"p1", "x1"}, {"Ed"})
check("C0 d commits on a member's line before anybody realises the end: the member's Commit stays the head, d's waits above it",
      v[3] == {"p1"} and v[2] == {"x1"} and v[5] == {"x1"})


def prop_two_branches(W, plant=None):
    S, stands, waits, heads, spent, tips = W.verdict(set(W.C), {"Ed"}, plant)
    return heads == {"rz", "r"} and {"x1", "rz", "r", "p1"} <= stands


check("C1 two members realise the end, one above d's Commit: both lines stand, two branches to decide as today", prop_two_branches(C))
expect_fail("C1 plant `exists_striker` (a Commit falls where SOME realiser lacks it): the line above d's Commit falls",
            prop_two_branches(C, "exists_striker"))

# ---------------------------------------------------------------------------------------------------------
# D. The sleeping phone (Edge's B, second half). d let f in (c1, c2) while seated. b, asleep since p0, realises
#    the end there (rP). f, on the later line, realises it there (r2).
D = World({"a", "b", "d"}, {"Ed": "d"}, {
    "p0": dict(sender="a"),
    "c1": dict(prev="p0", sender="d", adds={"f"}, kps={"kf"}),
    "c2": dict(prev="c1", sender="d"),
    "rP": dict(prev="p0", sender="b", past={"Ed"}, removes={"d"}),
    "r2": dict(prev="c2", sender="f", past={"Ed"}, removes={"d"}),
})
v = D.verdict({"p0", "c1", "c2"}, {"Ed"})
check("D1 the end is held and nobody has realised it: the line d let f in on waits, and nobody leaves it",
      {"c1", "c2"} <= v[2] and v[5] == {"c2"} and v[3] == {"p0"})
v = D.verdict({"p0", "c1", "c2", "rP"}, {"Ed"})
check("D2 a phone realises the end at the older Commit: d's later Commits do not stand, f's start with them",
      not ({"c1", "c2"} & v[0]) and v[3] == {"rP"} and "kf" not in v[4])
v = D.verdict(set(D.C), {"Ed"})
check("D3 a device on the later line realises the end there: that line stands again, beside the other",
      {"c1", "c2", "r2", "rP"} <= v[1] and v[3] == {"rP", "r2"} and "kf" in v[4])

# ---------------------------------------------------------------------------------------------------------
# E. Two ended devices, each with the other's end in its past and not its own (ends of two key rosters are
#    not on one line). pe is e's Commit from while it was seated, on the line everybody is on. xd is sent by
#    d's ended device from the root: it has e's end in its past and removes e.
E = World({"a", "d", "e"}, {"Ed": "d", "Ee": "e"}, {
    "pe": dict(sender="e"),
    "p2": dict(prev="pe", sender="a"),
    "xd": dict(sender="d", past={"Ee"}, removes={"e"}),
    "xe": dict(sender="e", past={"Ed"}, removes={"d"}),
})


def prop_only_a_member_cuts(W, ends, plant=None):
    """Whatever falls, falls because a Commit of a leaf that has NOT ended realised an end: for each Commit that
    stands by today's rules and is not in S, its lineage holds a stale Commit, and a Commit that is not stale
    has one of the ends it lacks in its past."""
    for H in subsets(W.C):
        St = W.struct(H); S = W.verdict(H, ends, plant)[0]
        for c in St - S:
            if not any(any(x in W.past(r) and not W.lacks(r, ends) for r in St for x in W.lacks(w, ends))
                       for w in W.lineage(c)): return False
    return True


check("E1 only a Commit of a leaf that has not ended cuts anything: two ended devices strike nothing with each other's ends",
      prop_only_a_member_cuts(E, {"Ed", "Ee"}))
expect_fail("E1 plant `no_clean` (any Commit with the end in its past realises it): an ended device strikes the line everybody is on",
            prop_only_a_member_cuts(E, {"Ed", "Ee"}, "no_clean"))
for W, nm, ends in ((A, "A", {"Ed"}), (C, "C", {"Ed"}), (D, "D", {"Ed"})):
    check("E1 the same in world " + nm, prop_only_a_member_cuts(W, ends))
v = E.verdict(set(E.C), {"Ed", "Ee"})
check("E2 with both ends held and no member left to realise them, the two devices' Commits wait and nothing falls",
      v[0] == set(E.C) and {"pe", "p2", "xd", "xe"} <= v[2] and not v[4])

# ---------------------------------------------------------------------------------------------------------
# F. Everybody who could commit has ended. Nothing realises anything, and every Commit waits for good: the
#    group is dead and the room needs a successor group.
F = World({"d", "e"}, {"Ed": "d", "Ee": "e"}, {
    "c1": dict(sender="d"),
    "c2": dict(prev="c1", sender="e"),
    "c3": dict(prev="c2", sender="d", past={"Ee"}, removes={"e"}),
})
v = F.verdict(set(F.C), {"Ed", "Ee"})
check("F1 every leaf has ended: nothing is realised, every Commit waits, nothing is spent",
      v[0] == set(F.C) and v[2] == set(F.C) and not v[1] and not v[4])

# ---------------------------------------------------------------------------------------------------------
# X. Edge's case: x is removed, y realises that, then y is removed as well. y's Commit lacks y's own end, so it
#    no longer counts as a realiser. z's next Commit takes out only y, since x's leaf is long gone, and it has
#    both ends in its past: it realises both.
X = World({"x", "y", "z"}, {"Ex": "x", "Ey": "y"}, {
    "px": dict(sender="x"),
    "ry": dict(prev="px", sender="y", past={"Ex"}, removes={"x"}),
    "rz": dict(prev="ry", sender="z", past={"Ex", "Ey"}, removes={"y"}),
})
v = X.verdict({"px", "ry"}, {"Ex", "Ey"})
check("X1 the member that realised x's end has ended too: x's old Commit and that Commit wait, and nothing falls",
      v[0] == {"px", "ry"} and v[2] == {"px", "ry"} and not v[3])
v = X.verdict(set(X.C), {"Ex", "Ey"})
check("X2 the next member's Commit has both ends in its past and takes out only y: it realises both, and the whole line stands",
      v[1] == {"px", "ry", "rz"} and v[3] == {"rz"})
v = X.verdict({"px", "ry"}, {"Ex"})
check("X3 a reader that holds only x's end reads y's Commit as the realiser, and the line stands",
      v[1] == {"px", "ry"} and v[3] == {"ry"})

# ---------------------------------------------------------------------------------------------------------
# T. Two ends of one leaf, the second late (Edge). d leaves (Er), a realises it (r), b commits on (n). Then d's
#    withdrawal of its vouch (Ev) arrives, which d may send whenever it likes. x is a Commit d sends beside.
T = World({"a", "b", "d"}, {"Er": "d", "Ev": "d"}, {
    "p0": dict(sender="d"),
    "p1": dict(prev="p0", sender="a"),
    "r":  dict(prev="p1", sender="a", past={"Er"}, removes={"d"}),
    "n":  dict(prev="r", sender="b", past={"Er"}),
    "x":  dict(prev="p1", sender="d"),
})
LINE = {"p0", "p1", "r", "n"}


def prop_late_end(W, plant=None):
    """The line stands before the second end arrives and after, with the same head, and d's Commit beside it is out."""
    for ends in ({"Er"}, {"Er", "Ev"}):
        for H in (set(LINE), set(W.C)):
            S, stands, waits, heads, spent, tips = W.verdict(H, ends, plant)
            if not (LINE <= stands and heads == {"n"} == tips and "x" not in S): return False
    return True


check("T1 a second end of a leaf that arrives after the first was realised changes nothing: the line stands, same head", prop_late_end(T))
expect_fail("T1 plant `per_row` (the rule asked per end row, as first written): the late row makes the whole line wait, no head",
            prop_late_end(T, "per_row"))

# R. Removed, seated again, removed again. E1 is realised (r1), d is added again (radd, Bd undoes E1) and commits
#    (cb). Then E2. r2 realises it. xa is sent by d beside r2; xo is sent by d from the old place.
R2 = World({"a", "b", "d"}, {"E1": "d", "E2": "d"}, {
    "p0":   dict(sender="d"),
    "r1":   dict(prev="p0", sender="a", past={"E1"}, removes={"d"}),
    "radd": dict(prev="r1", sender="a", past={"E1", "Bd"}, adds={"d"}),
    "cb":   dict(prev="radd", sender="d", past={"E1", "Bd"}),
    "r2":   dict(prev="cb", sender="a", past={"E1", "Bd", "E2"}, removes={"d"}),
    "xa":   dict(prev="cb", sender="d", past={"E1", "Bd"}),
    "xo":   dict(sender="d"),
    "xr":   dict(prev="cb", sender="d", past={"E1", "Bd", "E2"}, removes={"d"}),
}, backs={"Bd": {"E1"}})


def prop_removed_again(W, plant=None):
    old = {"p0", "r1", "radd"}
    v = W.verdict(old | {"cb", "xr"}, {"E1", "E2"}, plant) # the second removal is held, nobody has realised it
    if not (old <= v[1] and v[2] == {"cb"} and v[3] == {"radd"} and v[5] == {"cb"}): return False
    v = W.verdict(set(W.C), {"E1", "E2"}, plant)             # realised: the line stands, what d sends beside is out
    return old | {"cb", "r2"} <= v[1] and v[3] == {"r2"} and not ({"xa", "xo", "xr"} & v[0])


check("R1 removed again after coming back: the line up to the return stands, only what they sent since waits, and later is out",
      prop_removed_again(R2))
expect_fail("R1 plant `per_row`: the second removal makes the first line wait as well", prop_removed_again(R2, "per_row"))
v = R2.verdict({"p0", "r1", "radd", "cb"}, {"E1"})
check("R2 before the second removal the one who came back commits, and it stands", {"p0", "r1", "radd", "cb"} <= v[1] and v[3] == {"cb"})

# ---------------------------------------------------------------------------------------------------------
# G. One answer for one set of rows: in every world and for every set held, the sets that meet clause 4 have a
#    largest member, and it is the set the iteration finds.
def prop_unique(W, all_ends):
    for H in subsets(W.C):
        for ends in subsets(all_ends):
            cs = W.consistent_sets(H, ends)
            U = frozenset().union(*cs) if cs else frozenset()
            if U not in cs or U != frozenset(W.verdict(H, ends)[0]): return False
    return True


for W, nm, ends in ((A, "A", {"Ed"}), (B, "B", {"Ed"}), (C, "C", {"Ed"}), (D, "D", {"Ed"}), (E, "E", {"Ed", "Ee"}), (F, "F", {"Ed", "Ee"}),
                    (X, "X", {"Ex", "Ey"}), (T, "T", {"Er", "Ev"}), (R2, "R", {"E1", "E2"})):
    check("G1 the largest consistent set exists and is the one computed, for every set of rows held (world %s)" % nm, prop_unique(W, ends))


def fixpoints_exists_striker(W, held, ends):
    """Under the planted reading the answer is a fixed point of a rule that is not monotone: count them."""
    St = sorted(W.struct(held)); n = 0
    for k in range(len(St) + 1):
        for T in combinations(St, k):
            T = set(T)
            F_T = {c for c in St if all(p == G or p in T for p in W.links(c)) and not any(
                W.realiser(r, x, ends) and c not in W.lineage(r) for r in T for x in W.lacks(c, ends))}
            n += (F_T == T)
    return n


# two ended leaves on two branches, each branch realised by a member that lacked the other end
H2 = World({"a", "b", "d", "e"}, {"Ed": "d", "Ee": "e"}, {
    "cd": dict(sender="d"),
    "ce": dict(sender="e"),
    "r1": dict(prev="ce", sender="a", past={"Ed"}, removes={"d"}),
    "r2": dict(prev="cd", sender="b", past={"Ee"}, removes={"e"}),
})
check("G2 plant `exists_striker` has more than one answer for one set of rows (two ended leaves, two branches)",
      fixpoints_exists_striker(H2, set(H2.C), {"Ed", "Ee"}) != 1)
check("G1 the same world under the rule: one answer", prop_unique(H2, {"Ed", "Ee"}))
v = H2.verdict(set(H2.C), {"Ed", "Ee"})
check("G3 that world under the rule: each branch holds a Commit the other end cuts, so neither stands until a member realises the missing end on it",
      v[0] == set() )
H2.C["r1b"] = dict(prev="r1", further=frozenset(), sender="a", past=frozenset({"Ed", "Ee"}), removes=frozenset({"e"}), adds=frozenset(), kps=frozenset())
H2._lin.clear(); H2._lv.clear()
v = H2.verdict(set(H2.C), {"Ed", "Ee"})
check("G4 a member realises the missing end on its branch: that branch stands, the other still does not",
      {"ce", "r1", "r1b"} <= v[1] and not ({"cd", "r2"} & v[0]) and v[3] == {"r1b"})

# ---------------------------------------------------------------------------------------------------------
# J. A reader's start. d's device has ended (Ed). p0 is d's Commit from while it was seated. A member in good
#    standing lets j in on top of it (w), and j holds no tree beneath its start. Or the ended device itself
#    lets j in (q). The end is realised on the start by a member (r, rq) or by j itself (jr), or elsewhere (r0).
J = World({"a", "d"}, {"Ed": "d"}, {
    "p0": dict(sender="d"),
    "w":  dict(prev="p0", sender="a", adds={"j"}, kps={"kw"}),
    "r":  dict(prev="w", sender="a", past={"Ed"}, removes={"d"}),
    "jr": dict(prev="w", sender="j", past={"Ed"}, removes={"d"}),
    "r0": dict(sender="a", past={"Ed"}, removes={"d"}),
    "q":  dict(sender="d", adds={"j"}, kps={"kq"}),
    "rq": dict(prev="q", sender="a", past={"Ed"}, removes={"d"}),
})


def joiner(start, held, plant=None):
    """What j reads: its start is `start`, and it holds no tree for d's Commit beneath it."""
    return J.reader({start}, {"p0"}, plant).verdict(set(held), {"Ed"}, plant)


def member(held, plant=None):
    """What a member that holds every tree reads."""
    return J.reader().verdict(set(held), {"Ed"}, plant)


def prop_start_stands(plant=None):
    """A start whose sender's leaf has not ended stands for its reader, though d's Commit beneath it waits."""
    S, stands, waits, heads, spent, tips = joiner("w", {"p0", "w"}, plant)
    return stands == {"w"} and heads == {"w"} and not waits


check("J1 a member in good standing lets j in above the ended device's Commit: j's start stands for j", prop_start_stands())
expect_fail("J1 plant `start_line_read_on` (the line is read on beneath the start): j's start waits on a Commit j cannot read",
            prop_start_stands("start_line_read_on"))
v = member({"p0", "w"})
check("J2 the same rows for a member that reads the whole line: the line waits, its tip is the Commit that let j in",
      v[2] == {"p0", "w"} and not v[3] and v[5] == {"w"} and not v[4])
v = joiner("w", {"p0", "w", "r"})
check("J3 a member realises the end on j's start: j goes on there", {"w", "r"} <= v[1] and v[3] == {"r"})
v, m = joiner("w", {"p0", "w", "r0"}), member({"p0", "w", "r0"})
check("J4 the end is realised elsewhere: j's start still stands for j, beside the other branch, and for a member it does not stand",
      v[3] == {"w", "r0"} and m[3] == {"r0"} and not ({"p0", "w"} & m[0]))
v, m = joiner("w", {"p0", "w", "r0", "jr"}), member({"p0", "w", "r0", "jr"})
check("J5 j realises the end on its start: its line stands for j, and for every member the stale Commit beneath is history",
      v[3] == {"jr", "r0"} and m[3] == {"jr", "r0"} and {"p0", "w", "jr"} <= m[1])


def prop_stale_start(plant=None):
    """A start that the ended leaf sent waits; it stands under a realiser that has it in its line; it does not
    stand where the end is realised only elsewhere, and its KeyPackage is spent only where it stands."""
    S, stands, waits, heads, spent, tips = joiner("q", {"q"}, plant)
    if not (waits == {"q"} and not stands and not heads and tips == {"q"} and not spent): return False
    S, stands, waits, heads, spent, tips = joiner("q", {"q", "rq"}, plant)
    if not ({"q", "rq"} <= stands and heads == {"rq"} and "kq" in spent): return False
    S, stands, waits, heads, spent, tips = joiner("q", {"q", "r0"}, plant)
    return "q" not in S and heads == {"r0"} and "kq" not in spent


check("J6 the ended device itself lets j in: j's start waits, stands once the end is realised on it, and is out where it is realised elsewhere",
      prop_stale_start())
expect_fail("J6 plant `start_exempt` (no end is read against a start): the ended device's Commit stands for the reader it let in",
            prop_stale_start("start_exempt"))


def prop_unique_from(start):
    J.reader({start}, {"p0"})
    return prop_unique(J, {"Ed"})


check("G1 one answer for one set of rows, for a reader that starts above the ended device's Commit", prop_unique_from("w"))
check("G1 one answer for one set of rows, for a reader that the ended device let in", prop_unique_from("q"))
J.reader()
check("G1 one answer for one set of rows, for a member that reads the whole line (world J)", prop_unique(J, {"Ed"}))

bad = [n for n, ok in RESULTS if not ok]
print("RESULT", "ok" if not bad else "FAIL", "%d checks, %d failed" % (len(RESULTS), len(bad)))
sys.exit(1 if bad else 0)
