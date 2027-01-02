#!/usr/bin/env python3
"""The band a person is read at, and who their guardians are, as a function of the rows held (CC 3.4.11, CC 3.4.13, CC 3.2).

The expected answers were written first (BANDS, GUARDIANS). The rules are then run against them and against every small set of
entries, and each switch in RULE is a wrong reading that must fail a case.
  python3 -I age_band.py            every check

An entry is one signer's word about one person: the person's own declaration (level 0), or a witness's attestation at the
provider rung (1) or the government rung (2). No node's clock is read, and no entry ends by a date it states.

A third source (section 4, ATTESTED): what a third party's age service answered, recorded by a node of the person's own. The
list the root's holders publish says which service and which of its methods count, and at which rung. A record the list names
is read as that service's entry at the list's rung; any other record concludes nothing.
"""
import itertools, sys
from dataclasses import dataclass

RULE = dict(
    newest="date",        # date | first | lowest_band   of one signer's entries the one that stands: the newest | the oldest | the youngest ever said
    tie="younger",        # younger | older              two entries at one instant: the younger band stands
    top="level_date",     # level_date | protective | date   among witnesses: the highest level, then the later date | the youngest whatever the date | the later date whatever the level
    self_lowers=True,     # the person's own younger band lowers a witness's reading
    self_adult="alone",   # alone | never | always       own `adult`: read as adult at the self level where no witness entry stands | never | also over a witness
    ward=True,            # while a guardian's binding stands, the person's own `adult` raises nothing
    subject_wd="never_raises",   # never_raises | restores   the subject's withdrawal of a witness's minor entry: it still lowers | it is gone
    author_wd=True,       # an entry its author took back no longer stands
    coarse="under_13",    # under_13 | 16_17             how the coarse token `minor` ranks
    expiry=False,         # an entry ends at the date it states
    bar_kept=True,        # the bar on a duty seat reads every minor entry held, also one taken back or replaced
    bar_live_adult=True,  # only an assured adult entry that stands lifts the bar
    bar_now=True,         # a person whose band reads minor is barred, whatever else is held
    guard_end="assured",  # assured | never     a guardianship stops counting where the band reads adult at an assured level | never
    ward_signs=True,      # a first guardian's binding counts only with the ward's own statement
    add_needs="all",      # all | one | none            a further guardian's binding needs the statements of: every standing guardian | one | nobody
    replace="stepdown",   # stepdown | alone            a binding that replaces a guardian's needs that guardian's step-down or an admitted order | nothing
    cosign="one",         # one | all                   an ordinary act of a child under 16 takes the statement of: one standing guardian | all
    widen="all",          # all | one                   an act that widens takes: every standing guardian | one
    public_seat="band",   # band | any_adult            a public room's seat is open where: the band reads adult | any `adult` entry is held
    att_signer="own_node",   # own_node | any_node | subject_too   a record counts where its signer is: a node the person owns | any node | also the person's own key
    att_unlisted="nothing",  # nothing | own | provider | minor_stays   a record the list does not name: concludes nothing | is the person's own word | reads at the provider rung | its minor band still lowers
    att_level="list",        # list | stated               the rung is the list's | the one the record states
    att_key="service",       # service | node              of a service's records the newest stands, whichever node signed | each node's newest
    att_wd="minor_stays",    # minor_stays | gone          a record taken back, by its node or by the person: an adult one goes and a minor one still lowers | it is gone
    reject="blocks",         # blocks | ignored            a standing guardian's rejection of the request: the act is not placed | an approval beside it is enough
    answer_binds="act",      # act | any                   an answer counts for the act it names | for any act of the ward
    ward_seat="guardians",   # guardians | any_seat        a ward's request is answered by: a standing guardian | also a person one guardian seated over it
    cosign_as="answer",      # answer | statement          a guardian's word on an act: an answer to the ward's request, kept among them | a statement on the act, which names the binding
    bind_placed="among",     # among | room                a guardianship's rows are placed: among the ward and the guardians | also where the ward acts
)

RANK = {"under_13": 0, "13_15": 1, "16_17": 2, "adult": 3}
def rank(b): return RANK[RULE["coarse"]] if b == "minor" else RANK[b]
def fine(b): return RULE["coarse"] if b == "minor" else b

@dataclass(frozen=True)
class E:                     # an age entry
    id: str; signer: str; level: int; band: str; at: int
    wd: str = ""             # taken back by: "" | "author" | "subject"
    ends: int = 0            # a date it states as its end (never read)
    svc: str = ""            # a record of a third party's answer: the service, and `signer` is the node that signed it
    method: str = ""         #   how the service says it knows (checked, declared, a government's credential)
    owner: str = ""          #   whose node the signer is
    says: int = 0            #   a rung the record itself states (never read)

LIST = {("plat", "checked"): 1, ("wallet", "gov"): 2}     # the root's list: (service, method) -> the rung it reads at

def seen(entries):
    """The entries as the fold reads them: a record of a third party's answer becomes that service's entry, or nothing."""
    out = []
    for e in entries:
        if not e.svc: out.append(e); continue
        own_node = e.owner == "me" and e.signer != "me"
        if not (own_node or RULE["att_signer"] == "any_node" or (RULE["att_signer"] == "subject_too" and e.signer == "me")): continue
        lv = LIST.get((e.svc, e.method))
        if lv is not None and RULE["att_level"] == "stated" and e.says: lv = e.says
        if lv is None:
            u = RULE["att_unlisted"]
            if u == "nothing": continue
            if u == "own": out.append(E(e.id, "me", 0, e.band, e.at, wd=("author" if e.wd else ""))); continue
            if u == "minor_stays" and e.band == "adult": continue
            lv = 1
        wd = "" if not e.wd else ("subject" if RULE["att_wd"] == "minor_stays" else "author")     # an adult one goes, a minor one stays
        out.append(E(e.id, "svc:" + (e.svc if RULE["att_key"] == "service" else e.signer), lv, e.band, e.at, wd=wd))
    return out

NOW = 100                    # for the planted reading of `ends` only

def stands(e):               # for the band: an entry counts unless its author took it back
    if RULE["expiry"] and e.ends and e.ends <= NOW: return False
    if e.wd == "author" and RULE["author_wd"]: return False
    if e.wd == "subject":    # the subject's withdrawal of a witness's entry never raises: an adult entry goes, a minor one stays
        return e.level > 0 and e.band != "adult" and RULE["subject_wd"] == "never_raises"
    return True

def better(a, b):            # a stands over b among one signer's entries, or among the witnesses of one level
    if a.at != b.at: return a.at > b.at
    return rank(a.band) <= rank(b.band) if RULE["tie"] == "younger" else rank(a.band) >= rank(b.band)

def current(entries):        # each signer's one entry that stands
    out = {}
    for e in entries:
        if not stands(e): continue
        o = out.get(e.signer)
        if o is None: out[e.signer] = e; continue
        if RULE["newest"] == "date": keep = e if better(e, o) else o
        elif RULE["newest"] == "first": keep = e if (e.at, e.id) < (o.at, o.id) else o
        else: keep = e if rank(e.band) < rank(o.band) else o
        out[e.signer] = keep
    return list(out.values())

def band(entries, ward=False):
    """(band or None, level). None is read as under 13 by every rule that reads a band (`reading`)."""
    cur = current(seen(entries))
    own = next((e for e in cur if e.level == 0), None)
    wit = [e for e in cur if e.level > 0]
    w = None
    if wit:
        if RULE["top"] == "protective": w = min(wit, key=lambda e: rank(e.band))
        else:
            pool = wit if RULE["top"] == "date" else [e for e in wit if e.level == max(x.level for x in wit)]
            w = pool[0]
            for e in pool[1:]:
                if better(e, w): w = e
    if own and own.band != "adult" and RULE["self_lowers"] and (w is None or rank(own.band) < rank(w.band)):
        return fine(own.band), 0
    if own and own.band == "adult" and RULE["self_adult"] == "always" and not (ward and RULE["ward"]): return "adult", 0
    if w: return fine(w.band), w.level
    if own and own.band == "adult" and RULE["self_adult"] == "alone" and not (ward and RULE["ward"]): return "adult", 0
    return None, 0

def reading(entries, ward=False): return band(entries, ward)[0] or "under_13"
def placed_minor(entries, ward=False): return band(entries, ward)[0] in ("under_13", "13_15", "16_17")
def acts_alone(entries, ward=False): return reading(entries, ward) in ("16_17", "adult")      # at community scope, with no guardian's statement
def gate_open(entries, ward=False):                                                          # a gate that asks a verified level (adult content)
    b, lv = band(entries, ward); return b == "adult" and lv >= 1
def public_seat(entries, ward=False):   # the person's own node signs an acceptance of a public room's seat (CC 3.4.13)
    if RULE["public_seat"] == "any_adult": return any(e.band == "adult" for e in seen(entries))
    return reading(entries, ward) == "adult"
def barred(entries):         # the person's own node signs no acceptance of a duty seat
    entries = seen(entries)
    if RULE["bar_now"] and placed_minor(entries): return True
    minor_ever = any(e.band != "adult" and (RULE["bar_kept"] or stands(e) and e in current(entries)) for e in entries)
    lifts = [e for e in entries if e.level > 0 and e.band == "adult" and (not RULE["bar_live_adult"] or e in current(entries))]
    return minor_ever and not lifts
def guardianship_counts(entries):   # a guardian's binding over the person counts
    b, lv = band(entries, True)
    if RULE["guard_end"] == "never": return True
    return not (b == "adult" and lv >= 1)

# ---------------------------------------------------------------------------------------------------------------------
# 1. The band: (name, entries, is a ward, expected band, level). Written before any run.
P = lambda i, band, at, **k: E(i, "me", 0, band, at, **k)                 # the person's own declaration, from any device of theirs
W = lambda i, who, lv, band, at, **k: E(i, who, lv, band, at, **k)        # a witness's
BANDS = [
 ("nothing on record", [], False, None, 0),
 ("own adult, nothing else (ruling of 2026-12-11)", [P("a", "adult", 1)], False, "adult", 0),
 ("own 16_17, nothing else", [P("a", "16_17", 1)], False, "16_17", 0),
 ("own under_13", [P("a", "under_13", 1)], False, "under_13", 0),
 ("own coarse minor: read as the youngest", [P("a", "minor", 1)], False, "under_13", 0),
 ("own minor, then own adult: the newest stands (a mis-click, a birthday)", [P("a", "16_17", 1), P("b", "adult", 2)], False, "adult", 0),
 ("own adult, then own minor", [P("a", "adult", 1), P("b", "13_15", 2)], False, "13_15", 0),
 ("two devices at one instant, adult and 13_15: the younger", [P("a", "adult", 2), P("b", "13_15", 2)], False, "13_15", 0),
 ("own minor taken back by its author", [P("a", "13_15", 1, wd="author")], False, None, 0),
 ("own minor taken back, own adult beside", [P("a", "13_15", 1, wd="author"), P("b", "adult", 1)], False, "adult", 0),
 ("a ward's own adult raises nothing", [P("a", "under_13", 1), P("b", "adult", 2)], True, None, 0),
 ("a ward whose own minor stands", [P("a", "13_15", 1)], True, "13_15", 0),
 ("a provider says adult", [W("p", "w1", 1, "adult", 5)], False, "adult", 1),
 ("a provider says adult, own adult too", [W("p", "w1", 1, "adult", 5), P("a", "adult", 1)], False, "adult", 1),
 ("a provider says adult, the person says 13_15: it lowers", [W("p", "w1", 1, "adult", 5), P("a", "13_15", 9)], False, "13_15", 0),
 ("a provider says 13_15, the person says adult: nothing raised", [W("p", "w1", 1, "13_15", 5), P("a", "adult", 9)], False, "13_15", 1),
 ("a provider says 13_15, the person says 16_17: nothing raised", [W("p", "w1", 1, "13_15", 5), P("a", "16_17", 9)], False, "13_15", 1),
 ("the government outranks a provider, whatever the dates", [W("p", "w1", 1, "adult", 9), W("g", "w3", 2, "16_17", 2)], False, "16_17", 2),
 ("two providers: 13_15 at 15, then adult at 19: the later", [W("p", "w1", 1, "13_15", 15), W("q", "w2", 1, "adult", 19)], False, "adult", 1),
 ("two providers: adult, then 13_15 later: the later", [W("p", "w1", 1, "adult", 15), W("q", "w2", 1, "13_15", 19)], False, "13_15", 1),
 ("two providers at one instant: the younger", [W("p", "w1", 1, "adult", 15), W("q", "w2", 1, "16_17", 15)], False, "16_17", 1),
 ("one provider, two entries: its newest", [W("p", "w1", 1, "13_15", 15), W("q", "w1", 1, "adult", 19)], False, "adult", 1),
 ("one provider, two entries at one instant: the younger", [W("p", "w1", 1, "adult", 4), W("q", "w1", 1, "16_17", 4)], False, "16_17", 1),
 ("a provider's minor entry its author took back", [W("p", "w1", 1, "13_15", 15, wd="author"), P("a", "adult", 1)], False, "adult", 0),
 ("a provider's minor entry the SUBJECT took back: it still lowers", [W("p", "w1", 1, "13_15", 15, wd="subject"), P("a", "adult", 1)], False, "13_15", 1),
 ("a provider's adult entry the subject took back: gone", [W("p", "w1", 1, "adult", 15, wd="subject")], False, None, 0),
 ("an entry that states an end in the past still stands", [W("p", "w1", 1, "adult", 15, ends=50)], False, "adult", 1),
 ("a provider's coarse minor beside another's 16_17 at one instant", [W("p", "w1", 1, "minor", 15), W("q", "w2", 1, "16_17", 15)], False, "under_13", 1),
]
# 2. What reads the band: (name, entries, ward, acts alone at community scope, a verified gate opens, barred from a duty seat, a guardianship counts)
T, F = True, False
READS = [
 ("nothing on record", [], F, F, F, F, T),
 ("own adult", [P("a", "adult", 1)], F, T, F, F, T),
 ("own 16_17", [P("a", "16_17", 1)], F, T, F, T, T),
 ("own 13_15", [P("a", "13_15", 1)], F, F, F, T, T),
 ("own minor, then own adult: acts alone, and stays barred", [P("a", "16_17", 1), P("b", "adult", 2)], F, T, F, T, T),
 ("own minor taken back, own adult: the same", [P("a", "16_17", 1, wd="author"), P("b", "adult", 2)], F, T, F, T, T),
 ("own minor stands beside a provider's later adult: their own word still lowers, and bars", [P("a", "16_17", 1), W("p", "w1", 1, "adult", 5)], F, T, F, T, T),
 ("own 13_15 stands beside a provider's adult", [P("a", "13_15", 1), W("p", "w1", 1, "adult", 5)], F, F, F, T, T),
 ("own minor taken back, a provider's adult: the bar lifts, the gate opens, the guardianship ends", [P("a", "16_17", 1, wd="author"), W("p", "w1", 1, "adult", 5)], F, T, T, F, F),
 ("a provider's adult alone", [W("p", "w1", 1, "adult", 5)], F, T, T, F, F),
 ("own minor replaced by own adult, a provider's adult", [P("a", "16_17", 1), P("b", "adult", 2), W("p", "w1", 1, "adult", 5)], F, T, T, F, F),
 ("own minor, a provider's adult its author took back: barred again", [P("a", "16_17", 1, wd="author"), W("p", "w1", 1, "adult", 5, wd="author")], F, F, F, T, T),
 ("a ward's own adult ends no guardianship", [P("a", "under_13", 1), P("b", "adult", 2)], T, F, F, T, T),
]
# 2a. A public room's seat: (name, entries, ward, the person's own node signs an acceptance). Written before any run.
SEATS = [
 ("nothing on record: no seat", [], F, F),
 ("own adult: their own declaration is enough", [P("a", "adult", 1)], F, T),
 ("own minor, then own adult: the newest stands", [P("a", "16_17", 1), P("b", "adult", 2)], F, T),
 ("own adult, then own minor: an adult entry is held, and the band reads minor", [P("a", "adult", 1), P("b", "13_15", 2)], F, F),
 ("own 16_17: a teen who acts alone elsewhere takes no seat here", [P("a", "16_17", 1)], F, F),
 ("a provider says 13_15, the person says adult: nothing raised", [W("p", "w1", 1, "13_15", 5), P("a", "adult", 9)], F, F),
 ("a provider says adult, the person says 13_15: it lowers", [W("p", "w1", 1, "adult", 5), P("a", "13_15", 9)], F, F),
 ("a provider says adult", [W("p", "w1", 1, "adult", 5)], F, T),
 ("a provider's minor entry the subject took back, own adult: it still lowers", [W("p", "w1", 1, "13_15", 15, wd="subject"), P("a", "adult", 1)], F, F),
 ("a ward's own adult opens no seat", [P("a", "under_13", 1), P("b", "adult", 2)], T, F),
 ("a ward with an adult entry alone", [P("a", "adult", 1)], T, F),
]

# ---------------------------------------------------------------------------------------------------------------------
# 3. Guardians. A binding is the guardian's row over the ward. `ward`: the ward's own statement on it. `yes`: the standing guardians
#    who signed it too. `repl`: the guardian whose binding it replaces. `past`: the rows it has in its past.
@dataclass(frozen=True)
class G:
    id: str; kind: str; by: str = ""          # bind | down (a step-down) | order (an admitted order naming `by`, displacing `repl`)
    ward: bool = False; yes: frozenset = frozenset(); repl: str = ""; past: frozenset = frozenset()

def guardians(rows):
    """Who the ward's guardians are over the rows held. Order of arrival is not read."""
    ids = {r.id: r for r in rows}
    down = {r.by for r in rows if r.kind == "down"}
    ordered = {(r.by, r.repl) for r in rows if r.kind == "order"}
    seated = set(); changed = True
    while changed:                                   # a least fixed point: a binding that needs a guardian's word waits for that guardian to be seated
        changed = False
        for r in sorted(rows, key=lambda r: r.id):
            if r.kind != "bind" or r.by in seated: continue
            gone = {ids[p].by for p in r.past if p in ids and ids[p].kind == "down"}
            knew = {ids[p].by for p in r.past if p in ids and ids[p].kind == "bind"} - gone - {r.by}     # the guardians standing in its own past
            if r.repl:
                ok = RULE["replace"] == "alone" or r.repl in down or (r.by, r.repl) in ordered
            elif not knew:                           # a first guardian, as its own past has it
                ok = r.ward or not RULE["ward_signs"]
            elif RULE["add_needs"] == "none": ok = True
            elif RULE["add_needs"] == "one": ok = bool(knew & seated & r.yes)
            else: ok = knew <= seated and knew <= r.yes
            if ok: seated.add(r.by); changed = True
    return seated - down - {x for g, x in ordered if g in seated}

def cosigned(rows, signed_by, widens=False, gs=None):
    gs = guardians(rows) if gs is None else gs
    if not gs: return False
    need = RULE["widen"] if widens else RULE["cosign"]
    return gs <= signed_by if need == "all" else bool(gs & signed_by)

B = lambda i, by, **k: G(i, "bind", by, **{a: (frozenset(v) if a in ("yes", "past") else v) for a, v in k.items()})
GUARDIANS = [
 ("a stranger's binding with no word of the ward", [B("1", "x")], ""),
 ("the first guardian, with the ward's statement", [B("1", "a", ward=True)], "a"),
 ("two first bindings that do not know of each other, each with the ward's statement", [B("1", "a", ward=True), B("2", "b", ward=True)], "ab"),
 ("a second guardian that knows of the first, with its statement", [B("1", "a", ward=True), B("2", "b", yes="a", past="1")], "ab"),
 ("a second that knows of the first, without it", [B("1", "a", ward=True), B("2", "b", ward=True, past="1")], "a"),
 ("a third needs both", [B("1", "a", ward=True), B("2", "b", yes="a", past="1"), B("3", "c", yes="a", past="12")], "ab"),
 ("a third with both", [B("1", "a", ward=True), B("2", "b", yes="a", past="1"), B("3", "c", yes="ab", past="12")], "abc"),
 ("a replacement by its own signature", [B("1", "a", ward=True), B("2", "b", repl="a", past="1")], "a"),
 ("a replacement, the old guardian's step-down held, not in its past", [B("1", "a", ward=True), B("2", "b", repl="a", past="1"), G("3", "down", "a")], "b"),
 ("a step-down and no successor: no guardian", [B("1", "a", ward=True), G("3", "down", "a")], ""),
 ("an admitted order names b over a", [B("1", "a", ward=True), B("2", "b", repl="a", past="1"), G("3", "order", "b", repl="a")], "b"),
 ("an admitted order moves nothing until the named guardian's binding is held", [B("1", "a", ward=True), G("3", "order", "b", repl="a")], "a"),
 ("two guardians, an order displaces one for the other: the other stays", [B("1", "a", ward=True), B("2", "b", yes="a", past="1"), G("3", "order", "b", repl="a")], "b"),
 ("two guardians, one steps down: the other stays", [B("1", "a", ward=True), B("2", "b", yes="a", past="1"), G("3", "down", "a")], "b"),
]
ACTS = [   # (name, rows, who signed the child's act, it widens, counts)
 ("no guardian", [], "a", F, F),
 ("one of two guardians signs an ordinary act", [B("1", "a", ward=True), B("2", "b", yes="a", past="1")], "a", F, T),
 ("one of two signs an act that widens", [B("1", "a", ward=True), B("2", "b", yes="a", past="1")], "a", T, F),
 ("both sign an act that widens", [B("1", "a", ward=True), B("2", "b", yes="a", past="1")], "ab", T, T),
 ("a stranger signs", [B("1", "a", ward=True)], "x", F, F),
 ("a guardian who stepped down signs", [B("1", "a", ward=True), B("2", "b", yes="a", past="1"), G("3", "down", "a")], "a", F, F),
]

# ---------------------------------------------------------------------------------------------------------------------
# 4. A third party's answer, recorded by a node of the person's own. Written before any run.
#    (name, entries, ward, the list, expected band, level)
A = lambda i, node, svc, method, band, at, owner="me", **k: E(i, node, -1, band, at, svc=svc, method=method, owner=owner, **k)
FULL = {("plat", "checked"): 1, ("wallet", "gov"): 2}
NO_PLAT = {("wallet", "gov"): 2}
ATTESTED = [
 ("a listed service's check says adult", [A("a", "n1", "plat", "checked", "adult", 5)], False, FULL, "adult", 1),
 ("the same, and own adult", [A("a", "n1", "plat", "checked", "adult", 5), P("o", "adult", 1)], False, FULL, "adult", 1),
 ("a government's credential from a wallet", [A("a", "n1", "wallet", "gov", "adult", 5)], False, FULL, "adult", 2),
 ("what the person only told the platform (a method the list does not name)", [A("a", "n1", "plat", "declared", "adult", 5)], False, FULL, None, 0),
 ("the same, and own adult: their own word stands as before", [A("a", "n1", "plat", "declared", "adult", 5), P("o", "adult", 1)], False, FULL, "adult", 0),
 ("a service the list does not name", [A("a", "n1", "other", "checked", "adult", 5)], False, FULL, None, 0),
 ("a service the list does not name says 13_15, own adult: it concludes nothing", [A("a", "n1", "other", "checked", "13_15", 5), P("o", "adult", 1)], False, FULL, "adult", 0),
 ("another person's node records a listed adult about this person", [A("a", "x1", "plat", "checked", "adult", 5, owner="other")], False, FULL, None, 0),
 ("another person's node records a listed 13_15, own adult: a stranger lowers nobody", [A("a", "x1", "plat", "checked", "13_15", 5, owner="other"), P("o", "adult", 1)], False, FULL, "adult", 0),
 ("the person's own key signs such a record", [A("a", "me", "plat", "checked", "adult", 5)], False, FULL, None, 0),
 ("a record that states the government rung for a platform's check: the list's rung is read", [A("a", "n1", "plat", "checked", "adult", 5, says=2)], False, FULL, "adult", 1),
 ("a platform's adult at 9, a government's 16_17 at 2, one node: the government outranks", [A("a", "n1", "plat", "checked", "adult", 9), A("b", "n1", "wallet", "gov", "16_17", 2)], False, FULL, "16_17", 2),
 ("the same on two nodes", [A("a", "n1", "plat", "checked", "adult", 9), A("b", "n2", "wallet", "gov", "16_17", 2)], False, FULL, "16_17", 2),
 ("one service, 13_15 on one node, then adult on another: its newest", [A("a", "n1", "plat", "checked", "13_15", 5), A("b", "n2", "plat", "checked", "adult", 9)], False, FULL, "adult", 1),
 ("one service, adult, then 13_15 later", [A("a", "n1", "plat", "checked", "adult", 5), A("b", "n2", "plat", "checked", "13_15", 9)], False, FULL, "13_15", 1),
 ("one service, two answers at one instant: the younger", [A("a", "n1", "plat", "checked", "adult", 5), A("b", "n2", "plat", "checked", "16_17", 5)], False, FULL, "16_17", 1),
 ("a listed 16_17, then own adult: nothing raised", [A("a", "n1", "plat", "checked", "16_17", 5), P("o", "adult", 9)], False, FULL, "16_17", 1),
 ("a listed adult, own 13_15: their own word lowers", [A("a", "n1", "plat", "checked", "adult", 5), P("o", "13_15", 9)], False, FULL, "13_15", 0),
 ("a listed 16_17 its node took back, own adult: it still lowers", [A("a", "n1", "plat", "checked", "16_17", 5, wd="author"), P("o", "adult", 9)], False, FULL, "16_17", 1),
 ("a listed 16_17 the person took back, own adult: it still lowers", [A("a", "n1", "plat", "checked", "16_17", 5, wd="subject"), P("o", "adult", 9)], False, FULL, "16_17", 1),
 ("a listed 16_17 taken back, the service's later adult: the newer answer stands", [A("a", "n1", "plat", "checked", "16_17", 5, wd="author"), A("b", "n1", "plat", "checked", "adult", 9)], False, FULL, "adult", 1),
 ("a listed adult its node took back: gone", [A("a", "n1", "plat", "checked", "adult", 5, wd="author")], False, FULL, None, 0),
 ("a listed adult taken back, own adult", [A("a", "n1", "plat", "checked", "adult", 5, wd="author"), P("o", "adult", 1)], False, FULL, "adult", 0),
 ("the service has left the list: its 16_17 concludes nothing, own adult stands", [A("a", "n1", "plat", "checked", "16_17", 5), P("o", "adult", 9)], False, NO_PLAT, "adult", 0),
 ("the service has left the list: its adult concludes nothing", [A("a", "n1", "plat", "checked", "adult", 5)], False, NO_PLAT, None, 0),
 ("an assessor's 13_15 at 5, a listed service's adult at 9: one rung, the later", [W("p", "w1", 1, "13_15", 5), A("a", "n1", "plat", "checked", "adult", 9)], False, FULL, "adult", 1),
 ("an assessor's government 16_17 at 2, a listed platform's adult at 9", [W("g", "w3", 2, "16_17", 2), A("a", "n1", "plat", "checked", "adult", 9)], False, FULL, "16_17", 2),
 ("a ward whose own under_13 stands, a listed adult: their own word still lowers", [P("o", "under_13", 1), A("a", "n1", "plat", "checked", "adult", 9)], True, FULL, "under_13", 0),
 ("a ward with a listed adult and no own minor entry: adult at a verified rung, and the guardianship ends", [A("a", "n1", "plat", "checked", "adult", 9)], True, FULL, "adult", 1),
 ("a ward, what they only told the platform: nothing raised", [A("a", "n1", "plat", "declared", "adult", 9), P("o", "adult", 1)], True, FULL, None, 0),
]
# 4a. What reads it: (name, entries, the list, a verified gate opens, barred from a duty seat, a guardianship counts, a public room's seat)
ATT_READS = [
 ("a listed adult", [A("a", "n1", "plat", "checked", "adult", 5)], FULL, T, F, F, T),
 ("what the person only told the platform, own adult: community scope and no gate", [A("a", "n1", "plat", "declared", "adult", 5), P("o", "adult", 1)], FULL, F, F, T, T),
 ("another's node, a listed adult: nothing", [A("a", "x1", "plat", "checked", "adult", 5, owner="other")], FULL, F, F, T, F),
 ("own 16_17 taken back, a listed adult: the bar lifts, the gate opens, the guardianship ends", [P("o", "16_17", 1, wd="author"), A("a", "n1", "plat", "checked", "adult", 5)], FULL, T, F, F, T),
 ("the same after the service has left the list: barred again, no gate", [P("o", "16_17", 1, wd="author"), A("a", "n1", "plat", "checked", "adult", 5)], NO_PLAT, F, T, T, F),
 ("a listed adult taken back: no gate", [A("a", "n1", "plat", "checked", "adult", 5, wd="subject")], FULL, F, F, T, F),
 ("a listed 16_17: no gate, barred, no public seat", [A("a", "n1", "plat", "checked", "16_17", 5)], FULL, F, T, T, F),
]

# ---------------------------------------------------------------------------------------------------------------------
# 5. A child's act, asked of the guardians and answered (CC 3.4.13 Q7, CC 4.3). Written before any run.
#    The ward's own node asks: a request that carries the act. A guardian answers: approved or rejected, for that act.
#    The act, once placed, names neither the request nor a binding.
@dataclass(frozen=True)
class Ans:
    by: str; ok: bool = True; act: str = "x"

def placed(rows, answers, act="x", widens=False, seats="", gs=None):
    """Whether the ward's own node places the act: the approvals asked are held, and no standing guardian's rejection is."""
    gs = guardians(rows) if gs is None else gs
    if not gs: return False
    voices = gs | (set(seats) if RULE["ward_seat"] == "any_seat" else set())
    mine = [a for a in answers if a.act == act or RULE["answer_binds"] == "any"]
    yes = {a.by for a in mine if a.ok} & voices
    no = {a.by for a in mine if not a.ok} & gs
    if no and RULE["reject"] == "blocks": return False           # the most restrictive answer wins (Q7 rule 6)
    need = RULE["widen"] if widens else RULE["cosign"]
    return gs <= yes if need == "all" else bool(yes)

def held_by(rows, rid, gs=None):
    """Whose nodes hold a row of a guardianship: the ward's, each standing guardian's, and its own signer's."""
    r = next(x for x in rows if x.id == rid)
    return frozenset({"w", r.by} | (guardians(rows) if gs is None else gs))

def room_reads(rows, answers, widens=False, gs=None):
    """What a member of the room the ward acts in can read about the ward beyond the act itself."""
    gs = guardians(rows) if gs is None else gs
    out = set()
    if RULE["bind_placed"] == "room" and gs: out.add("a guardian's binding")
    if RULE["cosign_as"] == "statement" and placed(rows, answers, widens=widens, gs=gs): out.add("a guardian's statement on the act")
    return out

TWO = [B("1", "a", ward=True), B("2", "b", yes="a", past="1")]
PLACED = [   # (name, bindings, answers, it widens, a person one guardian seated, the act is placed)
 ("no guardian, and somebody approves", [], [Ans("a")], F, "", F),
 ("one of two guardians approves an ordinary act", TWO, [Ans("a")], F, "", T),
 ("one of two approves an act that widens", TWO, [Ans("a")], T, "", F),
 ("both approve an act that widens", TWO, [Ans("a"), Ans("b")], T, "", T),
 ("nobody has answered", TWO, [], F, "", F),
 ("a stranger approves", [B("1", "a", ward=True)], [Ans("x")], F, "", F),
 ("a guardian who stepped down approves", TWO + [G("3", "down", "a")], [Ans("a")], F, "", F),
 ("one approves and the other rejects: the most restrictive answer wins", TWO, [Ans("a"), Ans("b", ok=False)], F, "", F),
 ("a rejection alone", TWO, [Ans("b", ok=False)], F, "", F),
 ("one approves, a stranger rejects: a stranger's answer is nothing", TWO, [Ans("a"), Ans("x", ok=False)], F, "", T),
 ("one approves, a guardian who stepped down rejects", TWO + [G("3", "down", "b")], [Ans("a"), Ans("b", ok=False)], F, "", T),
 ("an approval of another act", TWO, [Ans("a", act="y")], F, "", F),
 ("a rejection of another act beside an approval of this one", TWO, [Ans("a"), Ans("b", ok=False, act="y")], F, "", T),
 ("a person one guardian seated over the ward's requests approves: only a guardian answers", TWO, [Ans("s")], F, "s", F),
 ("both approve a widening, and a seated person rejects", TWO, [Ans("a"), Ans("b"), Ans("s", ok=False)], T, "s", T),
]
HELD = [     # (name, rows, the row, whose nodes hold it)
 ("a first guardian's binding", [B("1", "a", ward=True)], "1", "aw"),
 ("a second guardian's binding, once it counts", TWO, "2", "abw"),
 ("the first guardian's binding, once a second stands", TWO, "1", "abw"),
 ("a binding that does not count yet: its signer, the ward and the standing guardian", [B("1", "a", ward=True), B("2", "b", ward=True, past="1")], "2", "abw"),
 ("a step-down: the ward, who still stands, and its signer", TWO + [G("3", "down", "a")], "3", "abw"),
 ("a stranger's binding with no word of the ward", [B("1", "x")], "1", "wx"),
]

def run_written():
    bad = []
    for n, es, ward, want, lv in BANDS:
        g = band(es, ward)
        if g != (want, lv): bad.append(f"band {n}: {g}, expected {(want, lv)}")
    for n, es, ward, alone, gate, bar, guard in READS:
        g = (acts_alone(es, ward), gate_open(es, ward), barred(es), guardianship_counts(es))
        if g != (alone, gate, bar, guard): bad.append(f"reads {n}: {g}, expected {(alone, gate, bar, guard)}")
    for n, es, ward, want in SEATS:
        if public_seat(es, ward) != want: bad.append(f"seat {n}: {not want}, expected {want}")
    for n, rs, want in GUARDIANS:
        g = "".join(sorted(guardians(rs)))
        if g != want: bad.append(f"guardians {n}: {g or '-'}, expected {want or '-'}")
    for n, rs, by, widens, want in ACTS:
        if cosigned(rs, set(by), widens) != want: bad.append(f"act {n}: {not want}, expected {want}")
    for n, rs, by, widens, want in ACTS:          # the same acts, as answers to the ward's request
        if placed(rs, [Ans(g) for g in by], widens=widens) != want: bad.append(f"act as answers {n}: {not want}, expected {want}")
    for n, rs, ans, widens, seats, want in PLACED:
        if placed(rs, ans, widens=widens, seats=seats) != want: bad.append(f"placed {n}: {not want}, expected {want}")
        if room_reads(rs, ans, widens): bad.append(f"placed {n}: the room reads {sorted(room_reads(rs, ans, widens))}")
    for n, rs, rid, want in HELD:
        g = "".join(sorted(held_by(rs, rid)))
        if g != want: bad.append(f"held {n}: {g}, expected {want}")
    global LIST
    keep = LIST
    for n, es, ward, lst, want, lv in ATTESTED:
        LIST = lst; g = band(es, ward)
        if g != (want, lv): bad.append(f"attested {n}: {g}, expected {(want, lv)}")
    for n, es, lst, gate, bar, guard, seat in ATT_READS:
        LIST = lst; g = (gate_open(es), barred(es), guardianship_counts(es), public_seat(es))
        if g != (gate, bar, guard, seat): bad.append(f"attested reads {n}: {g}, expected {(gate, bar, guard, seat)}")
    LIST = keep
    return bad

def run_attested():
    """Every set of up to four entries from a universe that holds records of a third party's answers, under four lists, with every
    way of taking them back. What must always hold:
    1 with nothing on the list, the records change nothing;
    2 a record by a node that is not the person's own, or by the person's own key, changes nothing;
    3 a verified gate opens, and a guardianship ends, only where an adult entry stands that an assessor signed or that a node
      of the person's own recorded from a service and a method the list names;
    4 taking a record back, by its node or by the person, never raises the band and never opens a gate;
    5 a younger own declaration, added last, never leaves the person less protected;
    6 a ward never reads as adult by their own word or by a record the list does not name;
    7 the answer is the same in every order of the entries."""
    global LIST
    uni = [P("o0", "adult", 1), P("o1", "13_15", 3), W("w0", "w1", 1, "16_17", 2), W("w1", "w3", 2, "adult", 1),
           A("a0", "n1", "plat", "checked", "adult", 4), A("a1", "n2", "plat", "checked", "16_17", 2), A("a2", "n1", "wallet", "gov", "adult", 3),
           A("a3", "n1", "plat", "declared", "adult", 5), A("a4", "x1", "plat", "checked", "adult", 6, owner="other"), A("a5", "me", "plat", "checked", "adult", 6)]
    lists = [FULL, NO_PLAT, {("plat", "checked"): 1}, {}]
    def mine(e): return bool(e.svc) and e.owner == "me" and e.signer != "me"
    bad, n, keep = [], 0, LIST
    for lst in lists:
        LIST = lst
        for k in range(5):
            for pick in itertools.combinations(uni, k):
                for wds in itertools.product(("", "author", "subject"), repeat=k):
                    es = [E(e.id, e.signer, e.level, e.band, e.at, wd=("author" if e.level == 0 and w else w), svc=e.svc, method=e.method, owner=e.owner) for e, w in zip(pick, wds)]
                    n += 1
                    b, lv = band(es)
                    plain = [e for e in es if not e.svc]
                    if not lst and (band(plain), gate_open(plain), barred(plain), guardianship_counts(plain)) != ((b, lv), gate_open(es), barred(es), guardianship_counts(es)):
                        bad.append(f"1 {es}: a record counted with nothing on the list")
                    if band([e for e in es if not e.svc or mine(e)]) != (b, lv): bad.append(f"2 {es}: a stranger's record or the person's own counted")
                    ok = any(not e.wd and e.band == "adult" and ((not e.svc and e.level > 0) or (mine(e) and (e.svc, e.method) in lst)) for e in es)
                    if gate_open(es) and not ok: bad.append(f"3 {es} under {lst}: a gate opened on no verified adult entry")
                    if not guardianship_counts(es) and not ok: bad.append(f"3 {es} under {lst}: a guardianship ended on no verified adult entry")
                    for i, e in enumerate(es):
                        if not e.svc or e.wd: continue
                        for w in ("author", "subject"):
                            back = es[:i] + [E(e.id, e.signer, e.level, e.band, e.at, wd=w, svc=e.svc, method=e.method, owner=e.owner)] + es[i + 1:]
                            if rank(reading(back)) > rank(reading(es)) or (gate_open(back) and not gate_open(es)): bad.append(f"4 {es}: taking {e.id} back raised the reading")
                    late = es + [P("late", "13_15", 99)]
                    if rank(reading(late)) > rank("13_15") or (b is not None and rank(reading(late)) > rank(b)): bad.append(f"5 {es}: a younger declaration raised the band")
                    wb, wl = band(es, True)
                    if wb == "adult" and wl == 0: bad.append(f"6 {es}: a ward reads adult by their own word")
                    if k <= 3 and any(band(list(p)) != (b, lv) for p in itertools.permutations(es)): bad.append(f"7 {es}: the order matters")
    LIST = keep
    return bad, n

def run_all():
    """Every set of up to four entries from a small universe, with every way of taking them back. What must always hold:
    1 nothing the person signs or takes back raises the band over what the witnesses say, or opens a verified gate;
    2 a ward's own word never reads as adult, and never ends the guardianship;
    3 a younger own declaration, added last, never leaves the person less protected;
    4 the bar on a duty seat is never lifted by the person's own word where no witness's adult entry stands;
    5 the answer is the same in every order of the entries;
    6 a public room's seat is open only where the band reads adult, and a younger own declaration, added last, closes it."""
    own = [("adult", 1), ("16_17", 2), ("13_15", 3), ("adult", 4)]
    wit = [("w1", 1, "adult", 2), ("w1", 1, "13_15", 4), ("w2", 1, "adult", 4), ("w2", 1, "16_17", 2), ("w3", 2, "adult", 1), ("w3", 2, "16_17", 3)]
    uni = [P(f"o{i}", b, t) for i, (b, t) in enumerate(own)] + [W(f"w{i}", s, lv, b, t) for i, (s, lv, b, t) in enumerate(wit)]
    bad, n = [], 0
    for k in range(5):
        for pick in itertools.combinations(uni, k):
            for wds in itertools.product(("", "author", "subject"), repeat=k):
                es = [E(e.id, e.signer, e.level, e.band, e.at, wd=("author" if e.level == 0 and w else w)) for e, w in zip(pick, wds)]
                n += 1
                wb = band([e for e in es if e.level > 0])[0]
                b, lv = band(es)
                if wb is not None and (b is None or rank(b) > rank(wb)): bad.append(f"1 {es}: {b} over the witnesses' {wb}")
                if gate_open(es) and not any(e.level > 0 and e.band == "adult" and not e.wd for e in es): bad.append(f"1 {es}: a gate opened with no witness")
                if band(es, True)[0] == "adult" and band(es, True)[1] == 0: bad.append(f"2 {es}: a ward reads adult by their own word")
                if not guardianship_counts(es) and not any(e.level > 0 and e.band == "adult" and not e.wd for e in es): bad.append(f"2 {es}: a guardianship ended with no witness")
                late = es + [P("late", "13_15", 99)]
                if rank(reading(late)) > rank("13_15") or (b is not None and rank(reading(late)) > rank(b)): bad.append(f"3 {es}: a younger declaration raised the band")
                if barred(es) and not any(e.level > 0 and e.band == "adult" and e in current(es) for e in es):
                    more = es + [P("more", "adult", 98)]
                    if not barred(more): bad.append(f"4 {es}: the person's own word lifted the bar")
                if k <= 3 and any(band(list(p)) != (b, lv) for p in itertools.permutations(es)): bad.append(f"5 {es}: the order matters")
                if public_seat(es) != (b == "adult"): bad.append(f"6 {es}: a seat where the band reads {b}")
                if public_seat(late): bad.append(f"6 {es}: a seat after a younger declaration")
                if public_seat(es, True) and band(es, True)[1] == 0: bad.append(f"6 {es}: a ward's seat by their own word")
    return bad, n

ANSWERS = [[Ans(w, ok) for w, ok in zip(who, oks) if ok is not None] for who in ("abcs",) for oks in itertools.product((None, True, False), repeat=4)]

def run_guardians():
    """Every set of up to three bindings among three adults, with and without the ward's statement and the others' statements, and any
    step-downs: nobody is a guardian by their own signature alone; a standing guardian is displaced only by its own step-down or an
    order; and whoever is added beside a guardian it knew of has that guardian's statement."""
    bad, n = [], 0
    who = "abc"
    opts = []
    for g in who:
        for ward in (F, T):
            for yes in ("", "a", "b", "ab"):
                for past in ("", "1", "12"):
                    if g in yes: continue
                    opts.append((g, ward, yes, past))
    for k in (1, 2, 3):
        for pick in itertools.product(opts, repeat=k):
            if len({p[0] for p in pick}) < k or [p[0] for p in pick] != sorted(p[0] for p in pick): continue
            rows = [B(str(i + 1), g, ward=w, yes=y, past="".join(c for c in past if int(c) <= i)) for i, (g, w, y, past) in enumerate(pick)]
            for downs in itertools.product((F, T), repeat=k):
                rs = rows + [G(f"d{i}", "down", rows[i].by) for i in range(k) if downs[i]]
                n += 1; gs = guardians(rs)
                for r in rows:
                    if r.by in gs and not r.ward and not r.yes: bad.append(f"{rs}: {r.by} by their own signature alone")
                    if r.by in gs and any(x.kind == "down" and x.by == r.by for x in rs): bad.append(f"{rs}: {r.by} stepped down and still stands")
                for r in rows:
                    known = {rows[int(p) - 1].by for p in r.past}
                    if r.by in gs and known - r.yes: bad.append(f"{rs}: {r.by} added beside {known} without their word")
                # a child's act: every way the three adults and a seated person answer it
                for ans in ANSWERS:
                    yes = {a.by for a in ans if a.ok}; no = {a.by for a in ans if not a.ok}
                    for widens in (F, T):
                        got = placed(rs, ans, widens=widens, seats="s", gs=gs)
                        if got and not (yes & gs): bad.append(f"{rs} {ans}: placed with no standing guardian's approval")
                        if got and (no & gs): bad.append(f"{rs} {ans}: placed over a standing guardian's rejection")
                        if got and widens and not gs <= yes: bad.append(f"{rs} {ans}: a widening without every standing guardian")
                        if got != cosigned(rs, yes & gs, widens, gs=gs) and not (no & gs): bad.append(f"{rs} {ans}: differs from the statements' rule")
                        if room_reads(rs, ans, widens, gs=gs): bad.append(f"{rs} {ans}: the room reads {sorted(room_reads(rs, ans, widens, gs=gs))}")
                for r in rs:
                    if held_by(rs, r.id, gs=gs) - {"w", r.by} - gs: bad.append(f"{rs}: {r.id} is held outside the ward, the guardians and its signer")
    return bad, n

if __name__ == "__main__":
    fail = 0
    def say(name, bad, want_ok=True):
        global fail
        ok = not bad; print(("ok  " if ok == want_ok else "FAIL"), name, "" if ok else f"({len(bad)}) e.g. {str(bad[0])[:260]}"); fail |= ok != want_ok
    say("the written answers", run_written())
    b, n = run_all(); say(f"the band over every small set of entries ({n} sets)", b)
    b, n = run_guardians(); say(f"the guardians over every small set of bindings ({n} sets)", b)
    b, n = run_attested(); say(f"a third party's answers over every small set of entries, under four lists ({n} sets)", b)
    plants = [("newest", "first"), ("newest", "lowest_band"), ("tie", "older"), ("top", "protective"), ("top", "date"), ("self_lowers", False), ("self_adult", "never"),
              ("self_adult", "always"), ("ward", False), ("subject_wd", "restores"), ("author_wd", False), ("coarse", "16_17"), ("expiry", True), ("bar_kept", False),
              ("bar_live_adult", False), ("bar_now", False), ("guard_end", "never"), ("ward_signs", False), ("add_needs", "one"), ("add_needs", "none"),
              ("replace", "alone"), ("cosign", "all"), ("widen", "one"), ("public_seat", "any_adult"),
              ("att_signer", "any_node"), ("att_signer", "subject_too"), ("att_unlisted", "own"), ("att_unlisted", "provider"), ("att_unlisted", "minor_stays"),
              ("att_level", "stated"), ("att_key", "node"), ("att_wd", "gone"),
              ("reject", "ignored"), ("answer_binds", "any"), ("ward_seat", "any_seat"), ("cosign_as", "statement"), ("bind_placed", "room")]
    for k, v in plants:
        keep = RULE[k]; RULE[k] = v
        bad = run_written() or run_all()[0] or run_guardians()[0] or run_attested()[0]
        RULE[k] = keep; print(("caught " if bad else "IDLE   ") + f"{k}={v}", "" if not bad else str(bad[0])[:170]); fail |= not bad
    sys.exit(fail)
