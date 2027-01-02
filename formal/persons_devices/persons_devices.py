#!/usr/bin/env python3
"""Persons and devices: the rules of CC 2.6.1.7, 3.3.6.4, 4.4.3.30 and 4.5.4 as a function of the rows held.

Every answer below is computed from a set of held rows and the reader's own acknowledgements, and from nothing else:
no clock, no order of arrival. The expected answers were written first (TABLE, STORIES); the rules are then run
against them, against every closed subset of each world, and against a thief who holds one key and signs what it likes.
  python3 -I persons_devices.py            every check
Switches in RULE pick a reading; each wrong reading is a plant and must fail something.
"""
import itertools, sys
from dataclasses import dataclass, field

RULE = dict(seating="held",        # held | past      where the link from key to person is read
            end="reach",           # reach | ignore | drop      an unreached act: no authority | still authority | (reached too) none
            line="strict",         # strict | siblings | none   a key roster's line for a reader that acknowledged a change
            inforce=True,          # only a successor in force puts anything behind it
            adds="voices",         # voices | neither | both    two concurrent additions at one head
            life="cited",          # cited | any | never        what of the target's is a sign of life
            fall=False,            # a change on a landing that does not stand is out whatever its count; off: it is counted over the roster as that head then reads
            target_no=False,       # the target's own no counts toward refusing its eviction
            iss=False,             # a key on two persons' lists speaks for the one its statement names (True) or for neither
            revoke="stands",       # stands | voids    what the key put on the list before it revoked itself
            base="past",           # past | held | all   a revoked key leaves the base: where the change has the revocation in its past | at once | never
            kept=True,             # a yes once given is not withdrawn, and a no that names it came after it
            citelist="own",         # a cited row that is itself a row of the list is in the past
            unheld=True,           # a trusted or a cited row is not waited for and is in no past
            empty=True,            # evictions that together leave the list at their head with nobody conclude nothing
            alone=True,            # a change one key landed alone follows the reach of that key's counted removal
            beside="same",         # none | same | any   a change two live keys carried stands beside an acknowledged one: never | at the same head | at any older head
            taken="none",          # none | other | all   an acknowledged removal takes a voice of a change beside it: never | at another head | at any
            further="count",       # a count is over the further heads too: those that landed by a count | all | none (False)
            outrun=True,           # a change whose own past holds a counted change on the head it names is void for all
            merge=True,            # an acknowledged change that names both settles it
            undone=False,          # a removal that was undone still bars its victim's landings
            gone=True,             # a key signs no landing after its own removal
            both=True,             # one key that says yes and no says nothing
            own=True,              # only the key's own revocation is one
            acks=True,             # an acknowledged change is put behind nothing
            signer=True,           # an answer on a device list is withdrawn by the key that signed it, not by any device
            each=True,             # each removal is read by itself
            again=False,           # the first key may be added back
            ack=True,              # an act this reader acknowledged stays as it was read
            twice=True,            # a row adding a key its head already seats is no change
            founding="own",        # own | all | none  what one signer's withdrawal of a founding record ends
            had="beside",          # beside | past | all    what a removal ends: a place given before it or beside it | before it only | the key, whatever the list gave it
            unplaced=True,         # a removal of a key its own line never placed is a change like any other; off: it concludes nothing
            seat="given",          # given | now | never | records   whose a seat is that names a further device: read at the row that gives it | by the list as it stands |
                                   #   a removal before that row is not read | a record the key signs later decides
            silent="past",         # past | held   a seat's row with no first record of its key: the list makes it a person's where that row's past has the add | where the reader holds one
            name=True,             # the name of a list's first key is the person's own name
            met=True,              # a count that is met stands against the asker's own withdrawal
            asker=True,            # a request on a list is taken back by the key that made it, not by any device
            selfname="steps",      # steps | held | past   a row that names its signing key itself: its own by a record of its own behind it, else the person's by the add behind
                                   #   it, else by what the reader holds in the same order | any record of its own held decides | with no add behind it it is the key's own
            early=True,            # a record a key signs as itself while a list holds it, as its own past shows, begins no name
            alone1="signature",    # signature | key | never | founding   a room's count that one person's voice met: it stands where one of that person's
                                   #   signatures on the row stands | where the ended key's does, whoever else of theirs signed | it is read as any count |
                                   #   and the founding record is read so too
            word=True)             # an add that has the key's own word in its past, that it is a machine's, places no person's key

@dataclass(frozen=True)
class R:
    id: str; kind: str; by: str                       # by: the signing key
    who: str = "P"; key: str = ""                     # the person; the key a change is about
    head: str = ""; on: str = ""; held: str = ""      # on: the proposal answered or landed
    refs: frozenset = frozenset(); co: frozenset = frozenset()   # co: further signers of a proposal
    tt: frozenset = frozenset(); cite: str = ""; t: int = 0; what: str = "landed"; fh: frozenset = frozenset()   # fh: further heads

def rowset(*rs): return {r.id: r for r in rs}

class V:
    """A reader's view: W the world, H the ids held, A the changes this reader has acknowledged."""
    def __init__(s, W, H, A=()):
        s.W = W; s.A = frozenset(A); s.m = {}; s.p = {}
        # a row waits while a row it names is not held (trusted_through and a held row's cited row are named, the first waits for nothing)
        H = set(H)
        while True:
            drop = {i for i in H if any(d not in H for d in s.direct(W[i]))}
            if not drop: break
            H -= drop
        s.H = H
    def direct(s, r): return {x for x in (r.head, r.on, r.held, "" if RULE["unheld"] else r.cite) if x} | set(r.refs) | set(r.fh) | (set() if RULE["unheld"] else set(r.tt))
    def onlist(s, i): return i in s.W and (s.W[i].kind in ("gen", "bind", "evict", "held", "land", "yes", "no"))   # a row of the list itself: it travels with the list
    def past(s, i):
        if i not in s.p:
            out = set()
            for d in s.direct(s.W[i]): out |= {d} | s.past(d)
            s.p[i] = out
        return s.p[i]
    def rows(s, *k): return [s.W[i] for i in s.H if s.W[i].kind in k]
    def change(s, h):                                  # the change a head stands for: itself, or the proposal a landing landed
        r = s.W[h]; return r.on if r.kind == "land" else h
    # ---- the roster at a head
    def roster_at(s, h):
        reach = {h} | s.past(h); return s.fold([s.W[i] for i in reach if i in s.H], s.W[s.change(h)].who)
    def roster_on(s, c):                               # the roster at the set of heads a change names
        r = s.W[c]; hs = {r.head} | {h for h in r.fh if RULE["further"] == "all" or RULE["further"] and h in s.W and s.byc(h, r.head)}; reach = set(hs)
        for h in hs: reach |= s.past(h)
        return s.fold([s.W[i] for i in reach if i in s.H], s.W[s.change(r.head)].who)
    def byc(s, h, head):                               # a further head and all it is built on, down to the change's own head, landed by their counts
        base = {s.change(head)} | s.past(head); k = s.change(h)
        return all(s.W[x].kind == "gen" or x in base or s.counted(x) for x in [k] + s.chain(k))
    def fold(s, rows, who):
        ch = [r for r in rows if r.kind in ("gen", "bind", "evict") and r.who == who and (r.kind == "gen" or s.inforce(r.id))]
        out = set()
        for b in ch:
            if b.kind == "evict": continue
            if any(e.kind == "evict" and e.key == b.key and e.id not in s.past(b.id) for e in ch): continue
            out.add(b.key)
        return out
    def roster(s, who): return s.fold([s.W[i] for i in s.H], who)
    # ---- the count
    def withdrawn(s, i): return any(w.on == i and (w.by == s.W[i].by or not RULE["signer"]) for w in s.rows("wd"))
    def unsays(s, a, kinds): return RULE["both"] and any(x.on == a.on and x.by == a.by and not s.withdrawn(x.id) and not (RULE["kept"] and a.kind == "yes" and a.id in s.past(x.id)) for x in s.rows(kinds))
    def revs(s): return [v for v in s.rows("rev") if v.by == v.key or not RULE["own"]]
    def voices(s, c):
        r = s.W[c]; n = s.base(c)
        wd = [w for w in s.rows("wd") if w.on == c and w.by == r.by]
        v = ({r.by} | set(r.co)) & n
        for a in s.rows("yes"):
            if a.on == c and a.by in n and (RULE["kept"] or not s.withdrawn(a.id)) and not s.unsays(a, "no") and not any(w.id in s.past(a.id) for w in wd): v.add(a.by)
        return v, n
    def base(s, c):
        n = s.roster_on(c)
        if RULE["base"] == "all": return n
        return n - {v.key for v in s.revs() if RULE["base"] == "held" or v.id in s.past(c)}
    def counted(s, c): v, n = s.voices(c); return 2 * len(v) > len(n)
    def noes(s, c, skip=None):
        r = s.W[c]; n = s.base(c); out = set()
        for a in s.rows("no"):
            if a.on != c or a.by not in n or a.by == r.by or s.withdrawn(a.id) or s.unsays(a, "yes"): continue
            if skip and skip in s.past(a.id): continue           # an answer that names the landing came after it
            if r.kind == "evict" and a.by == r.key and not RULE["target_no"]: continue
            out.add(a.by)
        return out
    def refused(s, c, skip=None):
        r = s.W[c]; oth = s.base(c) - {r.by} - ({r.key} if r.kind == "evict" and not RULE["target_no"] else set())
        return bool(oth) and 2 * len(s.noes(c, skip)) > len(oth)
    def life(s, c, h, skip):
        r = s.W[c]
        if r.kind != "evict" or RULE["life"] == "never": return False
        cited = s.W[s.W[h].cite] if s.W[h].cite in s.H else None   # not held: only an objection or a row naming the request is a sign of life
        for x in (s.W[i] for i in s.H):
            if x.by != r.key or x.kind == "gen" or skip in s.past(x.id): continue
            if c in s.past(x.id): return True
            if x.id in s.past(c): continue
            if RULE["citelist"] == "all" and x.id not in s.past(h) and s.onlist(x.id): return True
            if RULE["citelist"] == "own" and x.id not in s.past(h) and x.kind == "land" and s.W[x.on].kind == "evict" and s.W[x.on].key == r.by: return True
            if s.W[h].cite and cited is None: continue
            if RULE["life"] == "any" or cited is None or x.t > cited.t: return True
        return False
    def stands(s, l):
        L = s.W[l]; c = L.on; r = s.W[c]
        if L.by not in s.roster_on(c) or s.W[L.held].by != L.by or s.W[L.held].on != c: return False
        if RULE["gone"] and any(s.W[i].kind == "land" and i != l and s.W[s.W[i].on].kind == "evict" and s.W[s.W[i].on].key == L.by and (RULE["undone"] or s.offlist(l)) for i in s.past(l)): return False
        if any(w.on == c and (w.by == r.by or not RULE["asker"]) and l not in s.past(w.id) for w in s.rows("wd")): return False
        if RULE["alone"] and not s.counted(c) and any(s.unreached(e, l) for e in s.rows("evict") if e.who == r.who and e.key == L.by): return False
        return not s.refused(c, l) and not s.life(c, L.held, l)
    def offlist(s, l):                                 # the landing's signer is not on the roster as the landing's own past reads it
        sub = {k: s.W[k] for k in s.past(l) if k in s.W}
        return s.W[l].by not in V(sub, sub).roster(s.W[s.W[l].on].who)
    def unreached(s, e, l):                            # a counted removal beside the landing, neither in the other's past
        if e.head not in s.H or l in s.past(e.id) | set(e.tt) or any(l in s.past(q) for q in e.tt if q in s.W) or e.id in s.past(l): return False
        return s.counted(e.id)
    def lone(s, c): return any(L.on == c and s.stands(L.id) for L in s.rows("land"))
    # ---- in force
    def inforce(s, c):
        if c in s.m: return s.m[c]
        s.m[c] = False                                   # least reading while it is worked out
        s.m[c] = s.meets(c) and not s.behind(c) and not s.crossed(c)
        return s.m[c]
    def headok(s, c):
        h = s.W[c].head; H = s.W[h]
        if H.kind == "gen": return True
        if H.kind == "land": return (s.stands(h) or not RULE["fall"]) and s.W[H.on].head in s.H and s.headok(H.on) and not s.behind(H.on)
        return s.inforce(h)
    def meets(s, c):
        r = s.W[c]
        if r.head not in s.H or not s.headok(c): return False
        if r.by not in s.base(c): return False
        if RULE["outrun"] and s.outrun(c): return False
        if not RULE["met"] and any(w.on == c and w.by == r.by for w in s.rows("wd")): return False
        if RULE["revoke"] == "voids" and any(v.key in ({r.by} | set(r.co)) and not v.t for v in s.revs()): return False
        if r.kind == "bind" and not RULE["again"] and any(g.who == r.who and g.key == r.key for g in s.rows("gen")): return False
        if r.kind == "bind" and r.key not in ({r.by} | set(r.co)): return False          # the new key's own signature
        if r.kind == "bind" and RULE["twice"] and r.key in s.roster_on(c): return False   # a key already on the list: no change of it
        if r.kind == "bind":
            v, n = s.voices(c); return 2 * len(v & n) > len(n) or s.lone(c)
        if not RULE["unplaced"] and r.key not in s.roster_on(c): return False
        if RULE["empty"] and s.base(c) <= {r.key} | {d.key for d in s.rows("evict") if d.who == r.who and d.head == r.head and c not in s.past(d.id) and s.counted(d.id)}: return False
        return s.counted(c) or s.lone(c)
    def chain(s, c):                                   # the changes a change is built on, head by head
        out = []; h = s.W[c].head
        while h in s.W: k = s.change(h); out.append(k); h = s.W[k].head
        return out
    def outrun(s, c):                                  # its own past holds a counted change built on the head it names
        hc = s.change(s.W[c].head); who = s.W[c].who
        later = [x for x in s.past(c) if x in s.W and x != hc and s.W[x].kind in ("bind", "evict") and s.W[x].who == who and hc in s.chain(x)]
        if not later: return False
        sub = {k: s.W[k] for k in s.past(c) if k in s.W}; v = V(sub, sub)
        return any(v.counted(x) and v.inforce(x) for x in later)
    def behind(s, c):
        if RULE["line"] == "none" or (RULE["acks"] and c in s.A): return False
        r = s.W[c]; hc = s.change(r.head)
        for a in s.A:
            if a == c or a not in s.H or s.W[a].kind not in ("bind", "evict") or a in s.past(c) or c in s.past(a) or s.W[a].who != r.who: continue
            if RULE["inforce"] and not s.meets(a): continue
            ha = s.change(s.W[a].head)
            strictly = hc != ha and hc in s.past(a) and hc in ({ha} | s.past(ha))
            if RULE["line"] == "siblings" and strictly: return True
            if RULE["line"] == "strict" and (hc in s.past(a)):
                if RULE["beside"] != "none" and (RULE["beside"] == "any" or hc == ha) and s.carried(c): continue
                if RULE["merge"] and any(m in s.H and {a, c} <= s.past(m) and s.meets(m) for m in s.A): continue
                return True
        return False
    def carried(s, c):                                 # two keys or more met its count
        v, n = s.voices(c)
        if RULE["taken"] != "none": v = v - {s.W[a].key for a in s.A if a in s.H and a != c and s.W[a].kind == "evict" and s.meets(a) and (RULE["taken"] == "all" or s.W[a].head != s.W[c].head)}
        return len(v) >= 2 and 2 * len(v) > len(n)
    def crossed(s, c):
        r = s.W[c]
        if r.kind != "bind" or RULE["adds"] == "both": return False
        if RULE["adds"] == "voices" and s.counted(c): return False     # an addition its head's majority approved stands by itself; only one-day ones cancel
        for d in s.rows("bind"):
            if d.id == c or d.who != r.who or d.key == r.key or s.change(d.head) != s.change(r.head): continue
            if d.id in s.past(c) or c in s.past(d.id) or not s.meets(d.id) or s.behind(d.id): continue
            return True
        return False
    def passes(s, e, a, seats):                        # each removal by itself: it reaches the row, or the row names a later place
        good = s.past(e.id) | set(e.tt) | {i for q in e.tt if q in s.W for i in s.past(q)}
        return (a in good and RULE["end"] != "drop") or any(e.id in s.past(b.id) and b.id in s.past(a) for b in seats)
    def ends(s, e, places):                            # the removal ends a place its key has on the list: one given before it or beside it, and none given after it
        return RULE["had"] == "all" or any(b.id in s.past(e.id) or RULE["had"] == "beside" and e.id not in s.past(b.id) for b in places)
    # ---- what an act is worth: person | author (no authority) | wait | none
    def act(s, a):
        x = s.W[a]
        if a not in s.H: return "wait"
        who, k = x.who, x.by
        begun = [r for r in s.rows("gen", "bind") if r.key == k and (r.kind == "bind" or r in s.names(k))]; lists = [w for w in {r.who for r in s.rows("gen", "bind")} if any(r.who == w for r in begun)]
        if not RULE["iss"]: lists = [w for w in lists if not any(e.who == w and e.key == k and e.id in s.past(a) and s.inforce(e.id) for e in s.rows("evict"))] or lists   # a list whose removal of the key is in the act's past holds it no longer there
        if who != k and not RULE["iss"] and len(lists) > 1: return "none"
        if who == k:                                     # signed under the key's own name: its own, the one list's it is on, or nobody's
            lists = [w for w in lists if w != k]; behind = any(b.key == k and b.who != k and s.inforce(b.id) and b.id in s.past(a) for b in s.rows("bind"))
            named = s.names(k, True); there = any(x.id in s.past(a) for x in named)
            if len(lists) > 1 or lists and (there or named and not (behind and RULE["selfname"] != "held") or RULE["selfname"] == "past" and not behind): return "none"
            if lists: who = lists[0]
        seats = places = [r for r in s.rows("gen", "bind") if r.who == who and r.key == k and (r.kind == "gen" or s.inforce(r.id))]
        if RULE["seating"] == "past": seats = [r for r in seats if r.id in s.past(a)]
        if not seats: return "wait"
        for v in s.revs():
            if v.key == k and x.t >= v.t: return "none"          # t = 0: it states no moment, and every act of the key is void
        ends = [e for e in s.rows("evict") if e.who == who and e.key == k and s.inforce(e.id) and s.ends(e, places)]
        if RULE["end"] == "ignore" or (RULE["ack"] and a in s.A): return "person"
        def passes(e): return s.passes(e, a, seats)
        if RULE["each"]: return "person" if all(map(passes, ends)) else "author"
        return "person" if not ends or any(all(e.id in s.past(b.id) for e in ends) and b.id in s.past(a) for b in seats) \
            or all(a in s.past(e.id) | set(e.tt) for e in ends) else "author"

    # ---- a room's seat: `seen` is the past of the counted row it is read on, that row included
    def names(s, k, rows=False):                       # the first records that begin a name of the key's own: none that calls it a person's and was signed while another's list held it;
                                                       # for a row it signs under its own name, no other either (the word behind a seat's row gives that seat its kind)
        def taken(x): return any(b.key == k and b.who != x.who and b.id in s.past(x.id) and s.inforce(b.id) and not s.over(b, s.past(x.id)) for b in s.rows("bind"))
        return [x for x in s.rows("gen") if x.key == k and not (RULE["early"] and (rows or x.what != "agent") and taken(x))]
    def over(s, b, among):                             # the place b is over: a removal among those rows ends it
        return any(e.key == b.key and e.who == b.who and e.id in among and s.inforce(e.id) and s.ends(e, [b]) for e in s.rows("evict"))
    def whose(s, g, seen):
        """Whose the seat g is. First its kind. First records of the key in the past of the seat's row decide: a machine's (marked *) where every one
        says so. With none there, a person's where that past has the add that gave the key a person's place, and no removal that ends it. Else the
        first records held, in the same way. Then, for a person's seat, whose: the name's own by such a record in that past; else the person's whose
        list placed the key, where no removal in that past ends the place; else the name's own. None: no reader counts it."""
        k = s.W[g].key; back = s.past(g); first = s.names(k)
        def machine(rs): return bool(rs) and all(x.what == "agent" for x in rs)
        def own(rs): return next(x.who for x in rs if x.what != "agent")
        places = [b for b in s.rows("bind") if b.key == k and s.inforce(b.id) and not (RULE["word"] and any(x.id in s.past(b.id) and x.what == "agent" for x in first))]
        if not RULE["name"]: places = places + first; first = []
        there = [x for x in first if x.id in back]
        if RULE["seat"] == "records" and first: return k + "*" if machine(first) else own(first)
        if there: return k + "*" if machine(there) else own(there)
        among = set() if RULE["seat"] == "never" else seen if RULE["seat"] == "now" else back
        placed = [b for b in places if not s.over(b, among)]
        if machine(first) and not any(RULE["silent"] == "held" or b.id in back for b in placed): return k + "*"
        if placed:
            mine = {b.who for b in placed if b.id in seen}
            return mine.pop() if len(mine) == 1 else k                # no row of the counted row's past links the two: a seat of its own there
        if first: return own(first)
        return k if not RULE["name"] or RULE["seat"] == "now" else None
    def voice(s, g, x, seen):                          # whether key x, signing the counted row, is the voice of the seat g there
        p = s.whose(g, seen); on = {b.who for b in s.names(x) + s.rows("bind") if b.key == x and b.id in seen and (b.kind == "gen" or s.inforce(b.id)) and not s.over(b, seen)}
        return p is not None and (on == {p} or not on and x == p)
    def members(s, seen): return {w for w in (s.whose(g.id, seen) for g in s.rows("seat") if g.id in seen) if w and w[-1] != "*"}    # a machine's seat is in no base

    # ---- a room's own roster, along one line of admissions: who its founding record seats, and whom each count lets in
    def of(s, k): return next((b.who for b in s.rows("gen", "bind") if b.key == k and (b.kind == "gen" or s.inforce(b.id))), k)
    def signed(s, w): return {s.W[w].by} | set(s.W[w].co) | {x.by for x in s.rows("say") if x.on == w}    # a further signature on a row is a row here
    def whole(s, k, w):                                # the signature of k on the row w keeps its authority
        pl = [b for b in s.rows("gen", "bind") if b.key == k and (b.kind == "gen" or s.inforce(b.id))]
        return all(s.passes(e, w, pl) for e in s.rows("evict") if e.key == k and s.inforce(e.id) and s.ends(e, pl))
    def heard(s, k, w): return not any(e.key == k and s.inforce(e.id) and e.id in s.past(w) for e in s.rows("evict"))    # a voice on a count: its key's end is read in the row's past alone
    def kept(s, w): return any(w == a or w in s.past(a) for a in s.A if a in s.H)        # the reader acknowledged it, or a head built on it
    def room(s, w):
        """The members at the row w of a room, or None where w does not count."""
        r = s.W[w]
        if w not in s.H: return None
        if r.kind == "found":
            m = {s.of(k) for k in s.signed(w) if s.heard(k, w)}
            return m if RULE["alone1"] != "founding" or len(m) > 1 or any(s.whole(k, w) for k in s.signed(w)) or s.kept(w) else None
        base = s.room(r.head)
        if base is None: return None
        ks = {k for k in s.signed(w) if s.heard(k, w) and s.of(k) in base and s.of(k) != r.key}; v = {s.of(k) for k in ks}
        if 2 * len(v) <= len(base) and r.what != "day" or len(v) < (1 if r.what == "day" else min(2, len(base))): return None
        if len(v) == 1 and RULE["alone1"] != "never" and not s.kept(w):
            if not (all if RULE["alone1"] == "key" else any)(s.whole(k, w) for k in ks): return None
        return base | {r.key}
    def roomies(s):                                    # the members on the longest line that counts, from the one founding record
        best = set()
        for r in s.rows("found", "adm"): best = max(best, s.room(r.id) or set(), key=len)
        return best

def seated(listed, signed, withdrew, of=lambda k: k):
    """A founding record: who holds a seat by it. `of` gives the person a key speaks for."""
    s = {of(k) for k in signed} & set(listed); w = {of(k) for k in withdrew}
    if RULE["founding"] == "all": return s if not w else set()
    if RULE["founding"] == "none": return s
    return s - w

def closed(W):
    """Every set of rows a reader can hold, as the view keeps it."""
    ids = list(W); seen = set()
    for n in range(len(ids) + 1):
        for c in itertools.combinations(ids, n):
            h = frozenset(V(W, c).H)
            if h not in seen: seen.add(h); yield h

G = R("G", "gen", "a", key="a"); B = R("B", "bind", "a", key="b", head="G", co=frozenset({"b"}))
def act(i="X", by="b", who="P", refs=(), t=5): return R(i, "act", by, who, refs=frozenset(refs), t=t)
def evict(i="E", by="a", key="b", head="B", co=(), tt=(), refs=()): return R(i, "evict", by, key=key, head=head, co=frozenset(co), tt=frozenset(tt), refs=frozenset(refs))
def one_day(c, by, cite="", n=""): return [R("h" + c + n, "held", by, on=c, cite=cite), R("l" + c + n, "land", by, on=c, held="h" + c + n)]

# 1. The table, written before any run: (name, rows, reader's acknowledgements, act, expected)
BB = R("B2", "bind", "a", key="b", head="E", co=frozenset({"b"}))
Q = [R("GQ", "gen", "q", "Q", "q"), R("BQ", "bind", "q", "Q", "b", head="GQ", co=frozenset({"b"}))]
TABLE = [
 ("1 one device", [G, act(by="a")], "person"),
 ("2 first of two", [G, B, act(by="a")], "person"),
 ("3 second of two", [G, B, act()], "person"),
 ("3w second, its place on the list not held", [G, act()], "wait"),
 ("4 removed, the act after", [G, B, evict(co="b"), act(refs=["E"])], "author"),
 ("5 the first removed, the act after", [G, B, evict(by="b", key="a", co="a"), act(by="a", refs=["E"])], "author"),
 ("6 the first removed, the second acts", [G, B, evict(by="b", key="a", co="a"), act(by="b")], "person"),
 ("7 the first revoked itself, the second acts", [G, B, R("V", "rev", "a", key="a", t=3), act(by="b")], "person"),
 ("7a the first revoked itself, its act before", [G, B, R("V", "rev", "a", key="a", t=9), act(by="a", t=5)], "person"),
 ("7b the first revoked itself, its act after", [G, B, R("V", "rev", "a", key="a", t=3), act(by="a", t=5)], "none"),
 ("8 the act in the removal's past", [G, B, act(), evict(co="b", refs=["X"])], "person"),
 ("8t the act named by the removal", [G, B, act(), evict(co="b", tt=["X"])], "person"),
 ("8b the act neither", [G, B, act(), evict(co="b")], "author"),
 ("9 removed, added back, the act names it", [G, B, evict(co="b"), BB, act(refs=["B2"])], "person"),
 ("9n added back, the act does not name it", [G, B, evict(co="b"), BB, act()], "author"),
 ("11 on two lists, signs as P: neither", [G, B] + Q + [act()], "none"),
 ("11q on two lists, signs as Q: neither", [G, B] + Q + [act(who="Q")], "none"),
 ("15 removed in a day, silent", [G, B, evict()] + one_day("E", "a") + [act(refs=["lE"])], "author"),
 ("16 removed in a day, then objected", [G, B, evict()] + one_day("E", "a") + [R("N", "no", "b", on="E"), act()], "person"),
 ("17b two persons' lists, the act made after the removal from the other", [G, B] + Q + [R("EQ", "evict", "q", "Q", "b", head="BQ", co=frozenset("b")), act(refs=["EQ"])], "person"),
 ("17 two persons' lists, removed from the other", [G, B] + Q + [R("EQ", "evict", "q", "Q", "b", head="BQ", co=frozenset("b")), act()], "none"),
]
E2 = evict("E2", head="B2", co="b", refs=["X"])
TABLE += [("9b removed, added back, acts, removed again by one who saw it", [G, B, evict(co="b"), BB, act(refs=["B2"]), E2], "person"),
          ("9c the same, the second remover had not seen it", [G, B, evict(co="b"), BB, act(refs=["B2"]), evict("E2", head="B2", co="b")], "author"),
          ("9d it acts before the first, and both reach it", [G, B, act(), evict(co="b", refs=["X"]), BB, evict("E2", head="B2", co="b")], "person")]
def add(i, by, key, head, co=()): return R(i, "bind", by, key=key, head=head, co=frozenset({key}) | frozenset(co))
C3 = add("C", "a", "c", "B", "b")
# 2. The stories: (name, rows, acknowledgements, expected roster)
STORIES = [
 ("lost first device, silent", [G, B, evict(by="b", key="a")] + one_day("E", "b"), (), "b"),
 ("lost second device, silent", [G, B, evict()] + one_day("E", "a"), (), "a"),
 ("lost, with an old post nobody named", [G, B, act(t=2), evict()] + one_day("E", "a"), (), "ab"),
 ("lost, the held row cites the old post", [G, B, act(t=2), evict()] + one_day("E", "a", "X"), (), "a"),
 ("a later post comes in", [G, B, act("X", t=2), act("Y", t=3), evict()] + one_day("E", "a", "X"), (), "ab"),
 ("and the wait is run again", [G, B, act("X", t=2), act("Y", t=3), evict()] + one_day("E", "a", "X") + one_day("E", "a", "Y", "2"), (), "a"),
 ("in use by a thief who objects", [G, B, evict(), R("N", "no", "b", on="E")] + one_day("E", "a"), (), "ab"),
 ("the pair agrees at once", [G, B, evict(), R("Yb", "yes", "b", on="E")], (), "a"),
 ("no, taken back, then yes", [G, B, evict(), R("N", "no", "b", on="E"), R("W", "wd", "b", on="N"), R("Yb", "yes", "b", on="E")], (), "a"),
 ("the asker withdrew, then a yes", [G, B, evict(), R("W", "wd", "a", on="E"), R("Yb", "yes", "b", on="E", refs=frozenset({"W"}))], (), "ab"),
 ("a thief's own device, the owner objects", [G, B, add("T", "a", "t", "B")] + one_day("T", "a") + [R("N", "no", "b", on="T")], (), "ab"),
 ("three devices, one objection", [G, B, C3, add("T", "a", "t", "C")] + one_day("T", "a") + [R("N", "no", "b", on="T")], (), "abct"),
 ("three devices, both object", [G, B, C3, add("T", "a", "t", "C")] + one_day("T", "a") + [R("N", "no", "b", on="T"), R("M", "no", "c", on="T")], (), "abc"),
 ("a bind at the first head beside B, B acknowledged", [G, B, add("T", "a", "t", "G")], ("B",), "ab"),
 ("an open proposal puts nothing behind it", [G, B, C3, evict("O", "b", "a", "C"), evict("E", "a", "b", "C", "c")], ("O",), "ac"),
 ("two additions, each by a majority", [G, B, C3, add("D", "a", "d", "C", "b"), add("F", "b", "f", "C", "c")], (), "abcdf"),
 ("two additions, one key behind both, a day each", [G, B, C3, add("D", "a", "d", "C"), add("F", "a", "f", "C")] + one_day("D", "a") + one_day("F", "a"), (), "abc"),
 ("a new device on a removal, the removal contested", [G, B, evict()] + one_day("E", "a") + [add("D", "a", "d", "lE"), R("N", "no", "b", on="E")], (), "ab"),
]
STORIES += [
 ("three devices, the third objects to a removal", [G, B, C3, evict(head="C")] + one_day("E", "a") + [R("N", "no", "c", on="E")], (), "abc"),
 ("a one-day addition beside a majority's", [G, B, C3, add("D", "a", "d", "C", "b"), add("T", "c", "t", "C")] + one_day("T", "c"), (), "abcd"),
 ("a device two of three added on a removal, the removal contested", [G, B, C3, evict(key="c", head="C")] + one_day("E", "a") + [add("D", "a", "d", "lE", "b"), R("N", "no", "c", on="E")], (), "abcd"),
 ("a device one of two added on a removal, the removal contested", [G, B, evict()] + one_day("E", "a") + [add("D", "a", "d", "lE"), R("N", "no", "b", on="E")], (), "ab"),
]
STORIES += [
 ("the first revokes itself and states no moment", [G, B, R("V", "rev", "a", key="a")], (), "ab"),
 ("and the second adds a phone, citing it", [G, B, R("V", "rev", "a", key="a"), R("D", "bind", "b", key="d", head="B", co=frozenset("d"), refs=frozenset({"V"}))], (), "abd"),
 ("a revocation beside a change two of three approved", [G, B, C3, add("D", "a", "d", "C", "b"), R("V", "rev", "a", key="a")], (), "abcd"),
 ("a thief revokes its own key beside its own one-day addition", [G, B, C3, add("T", "a", "t", "C"), R("V", "rev", "a", key="a")] + one_day("T", "a") + [R("N", "no", "b", on="T"), R("M", "no", "c", on="T")], (), "abc"),
]
TABLE += [
 ("7c the first revoked itself with no moment, the second acts", [G, B, R("V", "rev", "a", key="a"), act(by="b")], "person"),
 ("7d the first revoked itself with no moment, its own act", [G, B, R("V", "rev", "a", key="a"), act(by="a")], "none"),
]
STORIES += [("the first removed, then added back by count", [G, B, evict(by="b", key="a", co="a"), R("B3", "bind", "b", key="a", head="E", co=frozenset("a"))], (), "b")]
TABLE += [("3a a row older than the second device's place, the second signs it", [G, act(by="b"), R("B", "bind", "a", key="b", head="G", co=frozenset("b"), refs=frozenset({"X"}))], "person"),
          ("3b the same, the place stands beside the row", [G, B, act(refs=["G"])], "person")]
TABLE += [("11a on two lists, signs under its own name", [G, B] + Q + [act(who="b")], "none"),
          ("11b it had an identity of its own, and signs under it", [G, B, R("GB", "gen", "b", "b", "b"), act(who="b")], "none"),
          ("11c on one list, signs under its own name", [G, B, act(who="b")], "person"),
          ("19 somebody else revokes it", [G, B, R("V", "rev", "z", key="b"), act()], "person")]
# A second phone that signs under its own name, as releases before 2026-12-18 had it do. GA, GB: a first record the phone signed as itself.
def me(*refs): return act(who="b", refs=refs)
def name(*refs, i="GB"): return R(i, "gen", "b", "b", "b", refs=frozenset(refs))
AG = R("AG", "gen", "m", "m", "m", what="agent")
BN = R("B", "bind", "a", key="b", head="G", co=frozenset("b"), refs=frozenset({"GB"}))
TABLE += [
 ("11d under its own name, the list behind the row", [G, B, me("B")], "person"),
 ("11e the same, and it signs a record of its own beside", [G, B, name(), me("B")], "person"),
 ("11l the same, it calls itself an agent's after it was added", [G, B, R("GB", "gen", "b", "b", "b", refs=frozenset({"B"}), what="agent"), me("B", "GB")], "person"),
 ("11m an agent's key that its owner listed with its record, under its own name", [G, AG, R("LM", "bind", "a", key="m", head="G", co=frozenset("m"), refs=frozenset({"AG"})), act(by="m", who="m", refs=["LM"])], "none"),
 ("11f the same, and that record is signed after it was added", [G, B, name("B"), me("B", "GB")], "person"),
 ("11g it had a name of its own before it was added", [G, name(), BN, me("B")], "none"),
 ("11h no list behind the row, and it has no record of its own", [G, B, me()], "person"),
 ("11i no list behind the row, its own record there", [G, B, name(), me("GB")], "none"),
 ("11j neither behind the row, both held", [G, B, name(), me()], "none"),
 ("11k the list behind the row, then taken off it", [G, B, me("B"), evict(co="b")], "author"),
]
# A removal of a key that the list has not placed, or has placed on a line the removal does not name.
E0 = evict("E0", head="G"); B0 = add("B0", "a", "b", "E0"); EG = evict("E0", head="G"); BG = add("BG", "a", "b", "G")
TABLE += [("9h removed before the list ever had it, then added on that removal; the act names neither", [G, E0, B0, act()], "person"),
          ("9i the same, added beside the removal", [G, EG, BG, act()], "author"),
          ("9j the same, and the act names the removal alone", [G, E0, B0, act(refs=["E0"])], "person"),
          ("9k a third device, added on the removal of the second, signs a row that names neither", [G, B, evict(co="b"), add("D", "a", "d", "E"), act(by="d")], "person")]
STORIES += [("a device removed before it was added, then added on that", [G, E0, B0], (), "ab"), ("a device removed and added beside each other", [G, EG, BG], (), "a")]
# The asker takes a request back: before its count, after it, and beside or after a landing by the day.
def back(on, *refs, by="a"): return R("W", "wd", by, on=on, refs=frozenset(refs))
AD = add("D", "a", "d", "B")
STORIES += [
 ("an addition that met its count, then taken back by its asker", [G, B, back("B")], (), "ab"),
 ("the same, the withdrawal has seen the next change", [G, B, C3, back("B", "C")], (), "abc"),
 ("three phones, an addition two had approved, taken back", [G, B, C3, back("C")], (), "abc"),
 ("an open addition taken back, then the other phone approves and names that", [G, B, AD, back("D"), R("Y", "yes", "b", on="D", refs=frozenset({"W"}))], (), "ab"),
 ("an open addition, approved and taken back beside each other", [G, B, AD, back("D"), R("Y", "yes", "b", on="D")], (), "abd"),
 ("a day's addition, taken back beside its landing", [G, B, AD] + one_day("D", "a") + [back("D")], (), "ab"),
 ("the same, the withdrawal names the landing", [G, B, AD] + one_day("D", "a") + [back("D", "lD")], (), "abd"),
 ("the same, the landing has the withdrawal in its past", [G, B, AD, back("D"), R("hD", "held", "a", on="D"), R("lD", "land", "a", on="D", held="hD", refs=frozenset({"W"}))], (), "ab"),
 ("a day's addition that the other phone takes back", [G, B, AD] + one_day("D", "a") + [back("D", by="b")], (), "abd"),
]
# 3. One list for each person, handed whole to whoever needs it. A reader that holds part of it waits for the rest.
T3 = add("T", "a", "t", "C"); EA = evict("E", "b", "a", "C", "c")
PV = act("V1", "b", t=3); PX = act("X", "b", refs=["V1"], t=4)
XB = act("XB", "b", t=1); FF = R("F", "evict", "b", key="a", head="B", t=2)
UNDONE = [G, B, act("XA", "a", t=1), XB, FF, R("hF", "held", "b", on="F", cite="XA", t=3), R("lF", "land", "b", on="F", held="hF", t=4)]
NO = R("N", "no", "a", on="F", t=5); EE = R("E", "evict", "a", key="b", head="B", t=6)
def then(*refs): return [EE, R("hE", "held", "a", on="E", cite="lF", refs=frozenset(refs), t=7), R("lE", "land", "a", on="E", held="hE", t=8)]
def add(i, by, key, head, *co, refs=(), fh=()): return R(i, "bind", by, key=key, head=head, co=frozenset(co) | {key}, refs=frozenset(refs), fh=frozenset(fh))
THREE = [G, add("B", "a", "b", "G"), add("C", "a", "c", "B", "b")]; DD = add("D", "a", "d", "C", "b"); FD = add("F", "a", "f", "C", "c")
BACK = [G, B, XB, act("XA", "a", t=1), R("F", "evict", "a", key="b", head="B", t=2), R("hF", "held", "a", on="F", cite="XB", t=3), R("lF", "land", "a", on="F", held="hF", t=4),
        add("B2", "a", "b", "lF"), R("E", "evict", "b", key="a", head="B2", t=6), R("hE", "held", "b", on="E", cite="XA", refs=frozenset({"lF"}), t=7), R("lE", "land", "b", on="E", held="hE", t=8)]
SWAP = THREE + [DD, R("E", "evict", "b", key="a", head="C", co=frozenset("a"))]
LATE = THREE + [DD, FD, add("H", "a", "h", "D", "b", "c"), add("M", "a", "m", "H", "b", "c", "d", fh=("F",))]
ONE = [R("D", "bind", "a", key="d", head="B", co=frozenset("d"), refs=frozenset(), t=6), R("hD", "held", "a", on="D", t=7), R("lD", "land", "a", on="D", held="hD", t=8)]
def off(i, by, key, head, *co): return R(i, "evict", by, key=key, head=head, co=frozenset(co))
DAYT = [add("T", "a", "t", "C"), R("hT", "held", "a", on="T", t=3), R("lT", "land", "a", on="T", held="hT", t=4)]
def offa(*fh): return R("E", "evict", "b", key="a", head="C", co=frozenset("c"), fh=frozenset(fh), t=9)
BOTH = THREE + [add("D4", "a", "d", "C", "b"), off("E4", "c", "a", "D4", "b", "d"), off("F4", "c", "b", "E4", "d")]
DAYA = [act("xb", "b", t=1), R("K", "evict", "a", key="b", head="B", t=2), R("hK", "held", "a", on="K", cite="xb", t=3), R("lK", "land", "a", on="K", held="hK", t=4)]
DAYB = [act("xb", "b", t=1), R("K", "evict", "a", key="b", head="C", t=2), R("hK", "held", "a", on="K", cite="xb", t=3), R("lK", "land", "a", on="K", held="hK", t=4)]
DAYH = [add("D", "b", "d", "C"), R("hD", "held", "b", on="D", t=3), R("lD", "land", "b", on="D", held="hD", t=4)]
PLACED = [
 ("three voices over further heads that a count landed: three of six", THREE + [DD, FD, add("W", "b", "w", "C", "c"), add("M", "a", "m", "D", "b", "c", fh=("F", "W"))], "", (), "abcdfw"),
 ("two remove the thief and name no device it added alone", THREE + DAYT + [offa()], "", (), "bc"),
 ("the same, that device acknowledged", THREE + DAYT + [offa()], "", ("T",), "bc"),
 ("the same, a further device the two added on top", THREE + DAYT + [R("U", "bind", "a", key="u", head="lT", co=frozenset("tu")), R("hU", "held", "a", on="U", t=5), R("lU", "land", "a", on="U", held="hU", t=6), offa()], "", ("T", "U"), "bc"),
 ("they name it as a further head, against the rule: it takes nothing from the count and stays", THREE + DAYT + [offa("lT")], "", (), "bct"),
 ("the thief took b off by the day, the two name that landing", THREE + DAYB + [offa("lK")], "", (), "c"),
 ("the same, b objects to its removal", THREE + DAYB + [offa("lK"), R("NK", "no", "b", on="K", t=5)], "", (), "bc"),
 ("the thief took b off and adds a device on top with one voice of two", THREE + DAYB + [add("T", "a", "t", "lK")], "", (), "ac"),
 ("a thief alone on the list adds a device on top", [G, B] + DAYA + [add("T", "a", "t", "lK")], "", (), "at"),
 ("the same, b objects: the list is read now, not in that row's past", [G, B] + DAYA + [add("T", "a", "t", "lK"), R("NK", "no", "b", on="K", t=5)], "", (), "ab"),
 ("a removal names a device an honest key added alone, three of four", THREE + DAYH + [R("E", "evict", "b", key="a", head="C", co=frozenset("cd"), fh=frozenset({"lD"}), t=9)], "", (), "bcd"),
 ("a lone first phone at the first head that names the second device", [G, B, add("T", "a", "t", "G", refs=("B",))], "", (), "ab"),
 ("a removed first phone at the first head that names its own removal", THREE + [off("E", "b", "a", "C", "c"), add("T", "a", "t", "G", refs=("E",))], "", (), "bc"),
 ("two removed phones at an older head that name their removals", BOTH + [add("T", "a", "t", "B", "b", refs=("F4",))], "", (), "cd"),
 ("a phone swap, then a device added on the addition, naming the removal", SWAP + [add("X", "b", "e", "D", "c", "d", fh=("E",))], "", (), "bcde"),
 ("a phone is swapped, the removal acknowledged first", SWAP, "", ("E",), "bcd"),
 ("a phone is swapped, the addition acknowledged first", SWAP, "", ("D",), "bcd"),
 ("a late change at an older head, settled by one that names both", LATE, "", ("D", "H", "M"), "abcdfhm"),
 ("the same before that change", LATE[:-1], "", ("D", "H"), "abcdh"),
 ("an acknowledged removal that was undone puts no later change behind it", UNDONE + [NO] + ONE, "", ("F",), "abd"),
 ("two changes this reader acknowledged, one key each", [G, B, add("X", "a", "x", "G")], "", ("B", "X"), "abx"),
 ("two additions at one head, the first acknowledged", THREE + [DD, FD], "", ("D",), "abcdf"),
 ("two additions at one head, the second acknowledged", THREE + [DD, FD], "", ("F",), "abcdf"),
 ("two stolen phones at an older head", THREE + [DD, add("F", "a", "f", "D", "b", "c"), add("X", "a", "x", "C", "b")], "", ("D", "F"), "abcdf"),
 ("the lone first phone beside an acknowledged device", THREE + [add("X", "a", "x", "G")], "", ("B", "C"), "abc"),
 ("an acknowledged change names both", THREE + [DD, FD, add("H", "a", "h", "D", "b", "c", "d", fh=("F",))], "", ("D", "H"), "abcdfh"),
 ("removed, added back with its key, then removes the other", BACK, "", (), "b"),
 ("a removal undone by its target's objection, who then removes the other", UNDONE + [NO] + then("lF", "N"), "", (), "a"),
 ("the same, the objection not named", UNDONE + [NO] + then("lF"), "", (), "ab"),
 ("the same, it never objected but asked for a removal itself, a sign of life", UNDONE + then("lF"), "", (), "ab"),
 ("the target agreed to its removal by count, then lands one of its own", [G, B, XB, FF, R("Y", "yes", "a", on="F", t=3), R("hF", "held", "b", on="F", t=4), R("lF", "land", "b", on="F", held="hF", t=5)] + then("lF"), "", (), "b"),
 ("the removal trusts a private row a contact does not hold", [G, B, PV, evict(co="b", tt=["V1"])], "G B E", (), "a"),
 ("a one-day removal cites a private post a contact does not hold", [G, B, PV, evict()] + one_day("E", "a", cite="V1"), "G B E hE lE", (), "a"),
 ("the same, and the target objects", [G, B, PV, evict(), R("N", "no", "b", on="E")] + one_day("E", "a", cite="V1"), "G B E hE lE N", (), "ab"),
 ("the only device removes itself", [G, evict(by="a", key="a", head="G")], "", (), "a"),
 ("both removed at one head, each by both", [G, B, evict("E", "a", "a", "B", "b"), evict("F", "a", "b", "B", "b")], "", (), "ab"),
 ("two of three removed at one head", [G, B, C3, evict("E", "a", "b", "C", "c"), evict("F", "b", "a", "C", "c")], "", (), "c"),
 ("a thief lands its own device in a day, beside its counted removal", [G, B, C3, T3, EA] + one_day("T", "a"), "", (), "bc"),
 ("the same, the removal has the landing in its past", [G, B, C3, T3] + one_day("T", "a") + [evict("E", "b", "a", "C", "c", refs=["lT"])], "", (), "bct"),
 ("the same, the removal names the landing", [G, B, C3, T3] + one_day("T", "a") + [evict("E", "b", "a", "C", "c", tt=["lT"])], "", (), "bct"),
 ("an addition two approved, beside the removal of one of them", [G, B, C3, add("D", "a", "d", "C", "b"), EA], "", (), "bcd"),
 ("C says yes, the majority is met, C takes it back", [G, B, C3, evict(head="C"), R("Yc", "yes", "c", on="E"), R("W", "wd", "c", on="Yc")], "", (), "ac"),
 ("C says yes, then no, naming its yes", [G, B, C3, evict(head="C"), R("Yc", "yes", "c", on="E"), R("N", "no", "c", on="E", refs=frozenset({"Yc"}))], "", (), "ac"),
 ("the same, the landing only cited", [G, B, R("E", "evict", "a", key="b", head="B", t=2), act("p", "a", t=3), R("F", "evict", "b", key="a", head="B", t=4),
   R("hF", "held", "b", on="F", cite="p", t=5), R("lF", "land", "b", on="F", held="hF", t=6), R("hE", "held", "a", on="E", cite="lF", t=7), R("lE", "land", "a", on="E", held="hE", t=8)], "", (), "ab"),
 ("a lost phone that once objected to something else, not named", [G, B, add("D", "a", "d", "B"), R("nD", "no", "b", on="D", t=1), act("X", "b", t=5), evict(), R("hE", "held", "a", on="E", cite="X", t=7), R("lE", "land", "a", on="E", held="hE", t=8)], "", (), "a"),
 ("each removes the other in a day, the second after its own removal", [G, B, R("E", "evict", "a", key="b", head="B", t=2), act("p", "a", t=3), R("F", "evict", "b", key="a", head="B", t=4),
   R("hF", "held", "b", on="F", cite="p", t=5), R("lF", "land", "b", on="F", held="hF", t=6), R("hE", "held", "a", on="E", cite="lF", refs=frozenset({"lF"}), t=7), R("lE", "land", "a", on="E", held="hE", t=8)], "", (), "b"),
 ("the first device gone, a new contact is handed the list", [G, B, evict(by="b", key="a", co="a"), add("D", "b", "d", "E")], "", (), "bd"),
 ("and one who is handed the last row alone", [G, B, evict(by="b", key="a", co="a"), add("D", "b", "d", "E")], "D", (), ""),
 ("a contact with the list before the removal reached it", [G, B, evict(co="b")], "G B", (), "ab"),
 ("two changes at one head, both acknowledged", [G, B, C3, add("D", "a", "d", "C", "b"), add("F", "b", "f", "C", "c")], "", ("D", "F"), "abcdf"),
 ("one device says yes and no", [G, B, evict(), R("Yb", "yes", "b", on="E"), R("N", "no", "b", on="E")], "", (), "ab"),
 ("a thief withdraws the owner's objection", [G, B, evict(), R("N", "no", "b", on="E"), R("W", "wd", "a", on="N")] + one_day("E", "a"), "", (), "ab"),
 ("a thief withdraws an objection to its own device", [G, B, add("T", "a", "t", "B"), R("N", "no", "b", on="T"), R("W", "wd", "a", on="N")] + one_day("T", "a"), "", (), "ab"),
 ("a device added twice, then removed by a row that saw the second adding", [G, B, C3, add("B2", "a", "b", "C", "b", "c"), R("Y", "evict", "a", key="b", head="C", co=frozenset("c"), refs=frozenset({"B2"}))], "", (), "ac"),
 ("a request that never met its count is in the removal's past", [G, B, C3, add("T", "b", "t", "C"), R("X", "act", "b", refs=frozenset({"T"}), t=5), R("Y", "evict", "a", key="b", head="C", co=frozenset("c"), refs=frozenset({"X"}))], "", (), "ac"),
 ("a second adding at the first head, seen by the removal and not named as a head", [G, B, C3, add("B2", "a", "b", "G"), R("Y", "evict", "a", key="b", head="C", co=frozenset("c"), refs=frozenset({"B2"}))], "", (), "ac"),
 ("a removal by the day signed again on its own landing, then its target objects to the first", [G, B, R("E1", "evict", "b", key="a", head="B", t=2), R("hE1", "held", "b", on="E1", t=3), R("lE1", "land", "b", on="E1", held="hE1", t=6),
   R("E2", "evict", "b", key="a", head="lE1", t=8), R("N", "no", "a", on="E1", t=20)], "", (), "ab"),
 ("two requests to remove each other, both still used", [G, B, evict(), evict("F", "b", "a")] + one_day("E", "a") + one_day("F", "b") + [act("X", "a", t=6), act("Y", "b", t=6)], "", (), "ab"),
]
PLACED += [
 ("the stolen first phone adds one at the first head; the two left take both off and leave that row unnamed", [G, B, C3, add("T", "a", "t", "G"), off("E", "b", "a", "C", "c"), off("F", "b", "t", "E", "c")], "", (), "bc"),
 ("a removal signed again on the first one, and a phone added on that", [G, B, C3, off("E", "b", "a", "C", "c"), off("F", "b", "a", "E", "c"), add("D", "b", "d", "F", "c")], "", (), "bcd"),
]
# 4. A room's seats: (name, rows, the seat read, the counted row's past, whose it is, the keys that speak for it, the room's members there)
def seat(i, key, *refs): return R(i, "seat", "z", key=key, refs=frozenset(refs))
OFF = evict(co="b"); OFA = evict("EA", by="b", key="a", co="a"); SB = seat("S", "b", "B"); SA = seat("SA", "a", "G")
def own(*refs, what="landed"): return R("GB", "gen", "b", "b", "b", refs=frozenset(refs), what=what)      # a first record the phone signs as itself
M = R("M", "gen", "m", "m", "m", what="agent"); LM = add("LM", "a", "m", "G", ()); LMW = R("LM", "bind", "a", key="m", head="G", co=frozenset("m"), refs=frozenset({"M"}))
BESIDE = [G, R("C", "bind", "a", key="c", head="G", co=frozenset("c")), R("B", "bind", "a", key="b", head="C", co=frozenset("bc")), R("E", "evict", "a", key="b", head="C", co=frozenset("c")), seat("S", "b")]
SEATS = [
 ("a seat that names a further phone", [G, B, SB], "S", "S", "P", "ab", "P"),
 ("with the person's own seat: one member", [G, B, SA, SB], "S", "SA S", "P", "ab", "P"),
 ("no row of that past links the two: both count", [G, B, SA, seat("S", "b")], "S", "SA S", "b", "b", "Pb"),
 ("the phone is taken off the list", [G, B, SA, SB, OFF], "S", "SA S E", "P", "a", "P"),
 ("the same, and it is the room's only seat", [G, B, SB, OFF], "S", "S E", "P", "a", "P"),
 ("the phone then signs a first record of its own", [G, B, SB, OFF, own("E")], "S", "S E GB", "P", "a", "P"),
 ("the room seats it after the removal, and it has such a record", [G, B, OFF, own("E"), seat("S", "b", "GB")], "S", "S", "b", "b", "b"),
 ("the same, the record held and not named", [G, B, OFF, own("E"), seat("S", "b", "E")], "S", "S GB", "b", "b", "b"),
 ("the same, and it has no record of its own", [G, B, OFF, seat("S", "b", "E")], "S", "S", "", "", ""),
 ("seated beside the removal", [G, B, OFF, SB], "S", "S E", "P", "a", "P"),
 ("taken off, added back, then seated", [G, B, OFF, BB, seat("S", "b", "B2")], "S", "S", "P", "ab", "P"),
 ("the same, and taken off again", [G, B, OFF, BB, seat("S", "b", "B2"), evict("E2", head="B2", co="b")], "S", "S E2", "P", "a", "P"),
 ("the first phone is taken off: the person's own seat", [G, B, SA, OFA], "SA", "SA EA", "P", "b", "P"),
 ("the first phone is taken off, then the room seats the person by name", [G, B, OFA, seat("SA", "a", "EA")], "SA", "SA", "P", "b", "P"),
 ("the same, the row names no record", [G, B, OFA, seat("SA", "a")], "SA", "SA EA", "P", "b", "P"),
 ("a phone with a name of its own, seated by it, then added to the list", [G, B, own(), seat("S", "b", "GB")], "S", "S B", "b", "", "b"),
 ("the same, and taken off the list", [G, B, own(), seat("S", "b", "GB"), OFF], "S", "S E", "b", "b", "b"),
 ("a phone taken off signs a record that calls it an agent's", [G, B, SB, OFF, own("E", what="agent")], "S", "S E GB", "P", "a", "P"),
 ("the same, and the seat's row does not have the list: nothing tells it from an agent's", [G, B, seat("S", "b"), OFF, own("E", what="agent")], "S", "S E GB", "b*", "", ""),
 ("the same, and the record calls it a person's", [G, B, seat("S", "b"), OFF, own("E")], "S", "S E GB", "P", "a", "P"),
 ("a phone still on the list signs a record that calls it an agent's", [G, B, SB, own(what="agent")], "S", "S GB", "P", "a", "P"),
 ("a phone on the list signs a record of its own, and the room seats it by a row that names that record", [G, B, own("B"), seat("S", "b", "GB")], "S", "S", "P", "ab", "P"),
 ("a phone on the list signs that it is an agent's, and the room seats it by a row that names that", [G, B, own("B", what="agent"), seat("S", "b", "GB")], "S", "S", "b*", "", ""),
 ("an agent's key its owner listed by a row that names its record, seated by a row that names nothing", [G, M, LMW, seat("S", "m")], "S", "S LM", "m*", "", ""),
 ("the same, seated by a row that names its record", [G, M, LMW, seat("S", "m", "M")], "S", "S LM", "m*", "", ""),
 ("the same, listed by a row that names no record, beside the seat or after it: no add takes an agent's seat", [G, M, LM, seat("S", "m")], "S", "S LM", "m*", "", ""),
 ("the same, listed so before the room seats it: a person's phone to every reader", [G, M, LM, seat("S", "m", "LM")], "S", "S", "P", "am", "P"),
 ("listed with its record, seated by a row that names nothing, it then calls itself a person's: its own seat, never its owner's", [G, M, LMW, seat("S", "m"), R("GM", "gen", "m", "m", "m")], "S", "S LM GM", "m", "", "m"),
 ("a phone added and taken off beside that, seated by a row that names neither; a leaving with the removal and not the adding: the phone's own seat", BESIDE, "S", "S E", "b", "b", "b"),
 ("the same, and the leaving has the adding too: the person's seat, and the phone gives no voice for it", BESIDE, "S", "S B E", "P", "ac", "P"),
]
ACKED = [("8a the act beside the removal, acknowledged by this reader", [G, B, act(), evict(co="b")], ("X",), "person"),
         ("8b' the same, not acknowledged", [G, B, act(), evict(co="b")], (), "author")]
DEV = {"p1": "P", "p2": "P", "q1": "Q"}; who = lambda k: DEV.get(k, k)
FOUND = [("all sign", "PQ", ["p1", "q1"], [], "PQ"), ("one has not signed", "PQ", ["p1"], [], "P"), ("the second device signs", "PQ", ["p2", "q1"], [], "PQ"),
 ("one leaves", "PQ", ["p1", "q1"], ["q1"], "P"), ("one leaves by another device", "PQ", ["p1", "q1"], ["p2"], "Q"),
 ("a stranger signed", "PQ", ["p1", "q1", "z"], [], "PQ"), ("a stranger who signed withdraws", "PQ", ["p1", "q1", "z"], ["z"], "PQ")]
def run_table():
    bad = []
    for n, l, sg, wd, want in FOUND:
        g = "".join(sorted(seated(l, sg, wd, who)))
        if g != want: bad.append(f"founding {n}: {g}, expected {want}")
    for n, rs, held, A, want in PLACED:
        W = rowset(*rs); H = held.split() if held else list(W); v = V(W, [i for i in H if i in W], A); g = "".join(sorted(v.roster("P")))
        if g != want: bad.append(f"placed {n}: {g}, expected {want}")
    for n, rs, g, top, want, keys, all_ in SEATS:
        W = rowset(*rs); v = V(W, W); seen = set(top.split()) | {i for t in top.split() for i in v.past(t)}
        r = (v.whose(g, seen) or "", "".join(k for k in "abcdm" if v.voice(g, k, seen)), "".join(sorted(v.members(seen))))
        if r != (want, keys, "".join(sorted(all_))): bad.append(f"seat {n}: {r}, expected {(want, keys, all_)}")
    for n, rs, A, want in ACKED:
        W = rowset(*rs); g = V(W, W, A).act("X")
        if g != want: bad.append(f"table {n}: {g}, expected {want}")
    for n, rs, want in TABLE:
        W = rowset(*rs); g = V(W, W).act("X")
        if g != want: bad.append(f"table {n}: {g}, expected {want}")
    for n, rs, A, want in STORIES:
        W = rowset(*rs); g = "".join(sorted(V(W, W, A).roster("P")))
        if g != want: bad.append(f"story {n}: {g}, expected {want}")
    return bad

def run_orders():
    """Over every set a reader can hold, one row added at a time: no voice never becomes a voice by a row the act does not name."""
    bad, n = [], 0
    for name, rs, _ in TABLE:
        W = rowset(*rs)
        for H in closed(W):
            if "X" not in H: continue
            v = V(W, H).act("X")
            for r in W.values():
                H2 = frozenset(V(W, H | {r.id}).H)
                if r.id in H2 and H2 != H:
                    n += 1; w = V(W, H2).act("X")
                    if v in ("author", "none") and w == "person" and r.kind not in ("no",): bad.append(f"orders {name}: {v} -> {w} on {r.id}")
    return bad, n

def pasts(W, v):
    """Every set of rows of W that is closed under what its rows name."""
    seen = {frozenset()}; todo = [frozenset()]
    while todo:
        T = todo.pop()
        for i in W:
            if i not in T and v.past(i) <= T and T | {i} not in seen: seen.add(T | {i}); todo.append(T | {i})
    return seen

# 5. A room one person founded, and the counts they met alone: (name, rows, acknowledgements, the members). Written before the run.
FO = R("FO", "found", "a"); W1 = R("W1", "adm", "a", key="q", head="FO"); W2 = R("W2", "adm", "a", key="r", head="W1", co=frozenset("q"))
def gone(*tt, refs=()): return R("E", "evict", "b", key="a", head="C", co=frozenset("c"), tt=frozenset(tt), refs=frozenset(refs))
L3 = [G, B, C3]; SAY = R("SY", "say", "b", on="W1")
ROOMS = [
 ("nobody is removed", L3 + [FO, W1, W2], (), "Pqr"),
 ("the founder's phone is taken off, and the removal names nothing", L3 + [FO, W1, W2, gone()], (), "P"),
 ("the founding record alone", L3 + [FO, gone()], (), "P"),
 ("the removal names the admission", L3 + [FO, W1, W2, gone("W1")], (), "Pqr"),
 ("the removal names the room's newest row", L3 + [FO, W1, W2, gone("W2")], (), "Pqr"),
 ("the removal has the admission in its past", L3 + [FO, W1, W2, gone(refs=["W1"])], (), "Pqr"),
 ("the removal names nothing, and another phone of theirs signs the same row", L3 + [FO, W1, W2, gone(), SAY], (), "Pqr"),
 ("two of their phones had signed it from the start", L3 + [FO, R("W1", "adm", "a", key="q", head="FO", co=frozenset("b")), W2, gone()], (), "Pqr"),
 ("a reader who had acknowledged the admission", L3 + [FO, W1, W2, gone()], ("W1",), "Pqr"),
 ("a reader who had acknowledged a later row", L3 + [FO, W1, W2, gone()], ("W2",), "Pqr"),
 ("an admission signed after the removal", L3 + [FO, gone(), R("W1", "adm", "a", key="q", head="FO", refs=frozenset({"E"}))], (), "P"),
 ("a thief with that phone lets somebody in beside it, the removal names the honest row", L3 + [FO, W1, W2, R("T1", "adm", "a", key="t", head="FO"), gone("W1")], (), "Pqr"),
 ("the same, and nobody else was in", L3 + [FO, R("T1", "adm", "a", key="t", head="FO"), gone()], (), "P"),
 ("two founders: every later count has the other's voice", L3 + [R("FO", "found", "a", co=frozenset("q")), R("W1", "adm", "a", key="r", head="FO", co=frozenset("q")), gone()], (), "Pqr"),
 ("two founders, and somebody let in after the day with no other yes", L3 + [R("FO", "found", "a", co=frozenset("q")), R("W1", "adm", "a", key="r", head="FO", what="day"), gone()], (), "Pq"),
 ("the same, the removal names it", L3 + [R("FO", "found", "a", co=frozenset("q")), R("W1", "adm", "a", key="r", head="FO", what="day"), gone("W1")], (), "Pqr"),
]
def run_rooms():
    """The cases above; then every set of rows a reader can hold of the lone founder's room, with a thief's admission beside: the founder is a member,
    the thief lets nobody in, a live phone's signature brings back all that was built on the row, and a reader who had acknowledged it loses nothing."""
    bad = []
    for n, rs, A, want in ROOMS:
        W = rowset(*rs); g = "".join(sorted(V(W, W, A).roomies()))
        if g != want: bad.append(f"room {n}: {g}, expected {want}")
    n = 0; W = rowset(*L3, FO, W1, W2, R("T1", "adm", "a", key="t", head="FO"), gone("W1"), SAY); X = dict(W); X["E"] = gone()
    for w, named in ((W, True), (X, False)):
        for H in closed(w):
            n += 1; v = V(w, H); got = v.roomies(); off = "E" in v.H and v.inforce("E"); me = v.of("a")      # the founder, by the first phone's name where the list is not held
            if "FO" in H and me not in got: bad.append(f"{sorted(H)}: the founder is out")
            if off and v.room("T1") is not None: bad.append(f"{sorted(H)}: the thief let somebody in")
            if off and "W2" in H and ("SY" in H or named) and got != {me, "q", "r"}: bad.append(f"{sorted(H)}: {sorted(got)}, signed or named")
            if "W2" in H and V(w, H, ("W2",)).roomies() != {me, "q", "r"}: bad.append(f"{sorted(H)}: an acknowledged room changed")
    return bad or ([] if n else ["no step was run"]), n

def run_seats():
    """A removal from a person's list, added to every past of a counted row: it adds no member to a room and takes none, it gives no key a voice
    and it takes the voice of no key but the one it removes. Three phones: the second is removed, added back and removed again, the first is
    removed, and a fourth is removed before it is added. Each seat's row stands at every place. Then a first record the removed phone signs, of
    either kind, is held beside each of them: a seat given while the phone was on the list stays whose it was, and the record takes no voice but
    the phone's own (added back after it, the phone is on two lists and speaks for neither). One case is a stated cost and must show itself: the
    seat's row has neither the list nor a record of the key behind it, and the record calls the key an agent's."""
    bad, n, cost = [], 0, 0
    lists = [G, B, C3, off("E", "a", "b", "C", "c"), add("B2", "a", "b", "E", "c"), off("E2", "a", "b", "B2", "c"), off("EA", "b", "a", "C", "c"), off("E3", "a", "d", "C", "c"), add("D", "a", "d", "E3", "c")]
    for ra, rb, rd in itertools.product(("G", "EA"), ("", "B", "E", "B2", "E2"), ("D", "E3")):
        W = rowset(*lists, seat("SA", "a", ra), seat("S", "b", *([rb] if rb else [])), seat("SD", "d", rd)); v = V(W, W)
        if rb not in ("E", "E2"):
            for what in ("landed", "agent"):
                X = dict(W); X["GB"] = own("E", what=what); u = V(X, X)
                for T in pasts(W, v):
                    for U in (T, T | {"GB"}) if "E" in T else (T,):
                        n += 1; was, now = ((y.whose("S", Y), {k for k in "abcd" if y.voice("S", k, Y)}, y.members(Y)) for y, Y in ((v, T), (u, U))) if "S" in T else (0, 0)
                        if was == now or was[0] == now[0] and was[2] == now[2] and was[1] - {"b"} <= now[1] <= was[1]: continue
                        if not rb and what == "agent" and now[0] == "b*": cost += 1; continue
                        bad.append(f"{ra} {rb} {rd} {sorted(U)}, a record ({what}) the removed phone signed: {was} -> {now}")
        offs = [e.id for e in v.rows("evict") if v.inforce(e.id)]
        if len(offs) != 4: bad.append(f"{ra} {rb} {rd}: removals in force {offs}")
        for T in pasts(W, v):
            for e in offs:
                if e in T or not v.past(e) <= T: continue
                n += 1; U = T | {e}
                if len(v.members(U)) != len(v.members(T)): bad.append(f"{ra} {rb} {rd} {sorted(T)} + {e}: members {sorted(v.members(T))} -> {sorted(v.members(U))}")
                for g in ("SA", "S", "SD"):
                    if g not in T: continue
                    was, now = ({k for k in "abcd" if v.voice(g, k, X)} for X in (T, U))
                    if not now <= was or not was - now <= {W[e].key}: bad.append(f"{ra} {rb} {rd} {sorted(T)} + {e}: seat {g} {sorted(was)} -> {sorted(now)}")
    return bad or ([] if n and cost else ["no step was run, or the stated cost did not show"]), n

def run_thief(devices, stolen, depth, acked):
    """The thief holds one key, adds its own, and signs up to `depth` changes at any head, by count or alone.
    The owner's devices then each object to everything they are asked about or that adds a key. Wanted: no honest device off, the thief no majority."""
    base = [G, B] + ([C3] if devices == 3 else []); own = set("abc"[:devices]) - {stolen}
    last = base[-1].id; A = tuple(r.id for r in base[1:]) if acked else ()
    bad, n = [], 0
    def objections(W):
        out = []
        for c in [r for r in W.values() if r.kind in ("bind", "evict") and r.id[0] == "T"]:
            for k in own: out.append(R(f"N{k}{c.id}", "no", k, on=c.id))
        return out
    def rec(W, d, keys):
        nonlocal n
        n += 1
        F = dict(W); F.update(rowset(*objections(W))); r = V(F, F, A).roster("P")
        if not own <= r: bad.append((sorted(W), "honest device off", "".join(sorted(r))))
        elif 2 * len(r - own) > len(r): bad.append((sorted(W), "thief majority", "".join(sorted(r))))
        if d == 0 or len(bad) > 3: return
        heads = [r.id for r in W.values() if r.kind in ("gen", "bind", "evict", "land")]
        fresh = "tuvw"[len(keys) - 1] if len(keys) < 4 else None
        if "TV" not in W:
            for cite in (frozenset(),):
                X = dict(W); X.update(rowset(R("TV", "rev", keys[0], key=keys[0], refs=cite))); rec(X, d - 1, keys)
        for h in heads:
            for kind, key in ([("bind", fresh)] if fresh else []) + [("evict", k) for k in sorted(own)]:
                for alone in (False, True):
                    i = f"T{depth - d}"; co = set(keys) | ({key} if kind == "bind" else set())
                    rs = [R(i, kind, keys[-1] if "TV" in W else keys[0], key=key, head=h, co=frozenset(co), refs=frozenset({"TV"} & set(W)))] + (one_day(i, keys[-1] if "TV" in W else keys[0]) if alone else [])
                    X = dict(W); X.update(rowset(*rs)); rec(X, d - 1, keys + ([key] if kind == "bind" else []))
    rec(rowset(*base), depth, [stolen]); return bad, n

if __name__ == "__main__":
    fail = 0
    def say(name, bad, want_ok=True):
        global fail
        ok = not bad; print(("ok  " if ok == want_ok else "FAIL"), name, "" if ok else f"({len(bad)}) e.g. {bad[0]}"); fail |= ok != want_ok
    say("the table and the stories", run_table())
    o, n = run_orders(); say(f"no voice never becomes a voice ({n} steps)", o)
    q, n = run_rooms(); say(f"a room its founder let people into alone, and the founder's phone taken off ({n} sets of rows)", q)
    q, n = run_seats(); say(f"a removal from a list moves no member of a room and gives no key a voice, nor does a record the removed phone signs ({n} steps)", q)
    for dv, st, dp in [(2, "a", 3), (2, "b", 3), (3, "a", 2), (3, "b", 2), (3, "c", 2)] + ([(3, "a", 3), (3, "b", 3), (3, "c", 3)] if "--deep" in sys.argv else []):
        b, n = run_thief(dv, st, dp, True); say(f"thief with {st} of {dv} devices, {dp} changes, a reader that acknowledged the list ({n} worlds)", b)
    b, n = run_thief(2, "a", 2, False); say(f"the residual: the first device stolen of two, a reader that acknowledged nothing ({n} worlds)", b, False)
    for dv, st in [(2, "b"), (3, "a"), (3, "b"), (3, "c")]:
        b, n = run_thief(dv, st, 2, False); print("note", f"{st} stolen of {dv}, a reader that acknowledged nothing ({n} worlds):", "holds" if not b else f"fails, e.g. {b[0]}")
    for k, v in [("seating", "past"), ("end", "ignore"), ("end", "drop"), ("line", "siblings"), ("line", "none"), ("inforce", False), ("adds", "neither"), ("adds", "both"),
                 ("life", "any"), ("life", "never"), ("fall", True), ("target_no", True), ("iss", True), ("revoke", "voids"), ("base", "held"), ("base", "all"), ("founding", "all"), ("founding", "none"), ("again", True), ("twice", False), ("each", False), ("both", False), ("kept", False), ("gone", False), ("undone", True), ("beside", "none"), ("beside", "any"), ("taken", "all"), ("merge", False), ("outrun", False), ("further", False), ("further", "all"), ("alone", False), ("empty", False), ("unheld", False), ("citelist", False), ("own", False), ("acks", False), ("signer", False), ("ack", False),
                 ("had", "past"), ("had", "all"), ("unplaced", False), ("seat", "now"), ("seat", "never"), ("seat", "records"), ("name", False), ("word", False), ("silent", "held"), ("met", False), ("asker", False), ("selfname", "held"), ("selfname", "past"), ("early", False), ("alone1", "key"), ("alone1", "never"), ("alone1", "founding")]:
        keep = RULE[k]; RULE[k] = v; bad = run_table() + run_rooms()[0] + run_orders()[0] + (run_thief(2, "a", 2, True)[0] if not run_table() else [])
        RULE[k] = keep; print(("caught " if bad else "IDLE   ") + f"{k}={v}", "" if not bad else str(bad[0])[:150]); fail |= not bad
    sys.exit(fail)
