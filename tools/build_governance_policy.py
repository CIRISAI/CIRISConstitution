#!/usr/bin/env python3
"""
CC — the governance policy table as data: the decisions the models take, published so an implementation
replays them.

One row per door in constitution/governance_policy.tsv: five numbers (enact, cancel, floor, window,
irreversible) over a named standing set and base. This tool

  * checks every two-path row against the corridor (a Python port of formal/two_path/PolicyCorridor.lean,
    self-tested against that file's own examples) and refuses to build a row outside it;
  * writes manifests/governance_policy.json — the rows, the base law, the decider as prose, a pin;
  * writes manifests/governance_policy_vectors.json — (policy, base, approvals, objections, elapsed) → verdict,
    so an implementation replays the decision function rather than re-reading the text;
  * writes formal/two_path/generated/<family>.cfg — every two-path row is a TLC instance of TwoPath.tla
    (CI runs them), so a row that breaks the machine's invariants fails the build, not a card.

The one decision function, which every consumer implements and replays against the vectors:

    enact_votes  = base   where the fraction is the whole base      (every voice of it, never more than there are)
    enact_votes  = enact_num  * base // enact_den + 1   otherwise   (strictly more than the fraction)
    cancel_votes = max(min_count, ceil(cancel_num * base / cancel_den))   (at least the fraction, never one voice)
    floor_votes  = max(min_count, ceil(floor_num  * base / floor_den))    (min_count = 2 for a community, 1 for a self)
    voices       = approvals + (1 if target_voice else 0)      (target_voice: the target's own yes is held, and the
                                                                row's target_voice cell is yes; it is never a member)
    enacted      = approvals >= enact_votes and voices >= min_count   (one voice never decides who is in a room)
    if enacted and not irreversible:                   lands  (forward, now)
    if elapsed < window:                               pending
    if objections >= cancel_votes:                     cancelled (cancel reached)
    if enacted:                                        lands  (forward; it waited its window)
    if reverse_path and voices >= floor_votes:         lands  (reverse: floored, unopposed, window closed)
    else:                                              cancelled (below the floor, or no reverse path)

The floor is a reverse-path predicate only: it never lands anything before the window closes (the
machine's Prop_FloorNeverLandsEarly). Two per-row fields answer the implementer's questions: `cancel_over`
is the denominator of the cancel fraction — `base` for a community (the proposer counted), `others` for a
self roster (every key is one person's, so the proposer is not asked to object to itself); `at_window` is
what happens to a proposal that has not landed when the window closes — `cancelled` for a community
row unless the row states another value, `dropped` for a counted row under the hold (CC 3.3.4), `refused` for the self roster
(the target of an eviction signed inside the window, or a strict majority of the others objected), `lapsed` for the halt, `tallied` for moderation. Nine explicit columns
(concluder, opener, opener_says, outcome_words, stated_census, answer_words, default_at_close, landed_means,
refused_means) state what a door would otherwise derive; at_window
and cancel_over are the one authoritative column each for the outcome at the close and the cancel base. The base is the standing roster at or below k members and the
expected-active count above it, never below `min` (the law's constants are provisional until the
participation law is measured).

Run: python3 tools/build_governance_policy.py            # build
     python3 tools/build_governance_policy.py --self-test  # replay the vectors + the Lean examples
     python3 tools/build_governance_policy.py decide <family> --base N --approvals A --objections O --elapsed S
"""
import csv, re, hashlib, json, os, sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "constitution", "governance_policy.tsv")
OUT = os.path.join(ROOT, "manifests", "governance_policy.json")
VEC = os.path.join(ROOT, "manifests", "governance_policy_vectors.json")
GEN = os.path.join(ROOT, "formal", "two_path", "generated")
TEXT = os.path.join(ROOT, "formal", "derivation", "policy_text.tsv")
PROTO = os.path.join(ROOT, "constitution", "consensus_protocols.tsv")
ADMIT = os.path.join(ROOT, "constitution", "protocol_admissibility.tsv")
ROLES = json.load(open(os.path.join(ROOT, "manifests", "transitions.json")))["_meta"]["role_tokens"]
# Who a door counts, typed. `deciding` and `outside` are the two seats of CC 4.4.3.12, which no role token names.
COUNTED = OrderedDict([("count_set", None), ("voice", ("person", "key")), ("counted_at", ("signed", "named", "act", "founding")),
                       ("voices", ("scrubs", "objection", "ballot")), ("target_silent", ("yes", "no")), ("changes_set", ("adds", "removes", "no")),
                       ("target_voice", ("yes", "assent", "no"))])
COUNTED_DEFAULT = {"target_silent": "no", "changes_set": "no", "target_voice": "no"}
SET_ROLES = set(ROLES) | {"deciding", "outside", "key"}   # `key`: a seat of a room voice's key roster (CC 3.1.3.2)
SET_EXCL = ("target", "proposer", "node")
UNSTATED_MAX = 5   # cells the text leaves unstated; the number only falls
EXPLICIT_UNSTATED_MAX = 6   # explicit cells the text leaves unstated; the number only falls

BASE_LAW = OrderedDict([("kind", "standing_then_census"), ("k", 12), ("tail", 30), ("min", 3),
                        ("status", "provisional: k and the tail are a stand-in for the measured participation law"),
                        ("rule", "base(N) = N if N <= k, else the census:expected_active count of the community (CC 4.5.13, CC 6.1.9), "
                                 "falling at most a tenth per period and never below min; rows with base=standing use N"),
                        ("stand_in", "max(min, k + (N - k) // tail): the vectors' value for the census count above k, "
                                     "a test stand-in and not the law")])
WINDOW_CLASSES = OrderedDict([("content_24h", 86400), ("standing_72h", 259200), ("irreversible_7d", 604800),
                              ("ruled_24h", 86400), ("ruled_48h", 172800), ("fuse_24h", 86400), ("none", 0)])


# The explicit columns: every value an implementer would otherwise derive, stated per row (CC 4.5.13, the policy as
# data). `unstated` marks a cell the text does not determine; the build counts those cells.
SCOPE_WORD = lambda v: bool(re.fullmatch(r"[a-z_:]+(?:\+[a-z_:]+)*(?:-(?:target|proposer|node))?", v)) and all(
    x in SET_ROLES | {"protocol"} for x in v.split("-")[0].split("+"))
OUTCOME_WORDS = ("held", "landed", "refused")            # the window:{state} leaves, and no third state (CC 3.1.3)
MEANS = lambda v: v in ("—", "unstated") or bool(re.fullmatch(r"[a-z_]+", v))
ANSWER_WORDS = ("assent", "raised", "for", "against", "confirmed", "ballot", "cosign")
EXPLICIT = OrderedDict([
    ("cancel_over", lambda v: v in ("base", "others", "—")),
    ("at_window", lambda v: v in ("cancelled", "refused", "lapsed", "tallied", "stay_open", "dropped", "—")),
    ("concluder", lambda v: v in ("none", "local", "unstated") or SCOPE_WORD(v)),
    ("opener", lambda v: v in ("none", "unstated") or SCOPE_WORD(v)),
    ("opener_says", lambda v: v in ("approve", "nothing", "fires", "unstated")),
    ("outcome_words", lambda v: v in ("—", "unstated") or all(w in OUTCOME_WORDS for w in v.split("|"))),
    ("answer_words", lambda v: v in ("—", "unstated") or all(w in ANSWER_WORDS for w in v.split("|"))),
    ("stated_census", lambda v: v == "" or v.isdigit()),
    ("default_at_close", lambda v: v in ("—", "unstated") or v in OUTCOME_WORDS),
    ("landed_means", MEANS),
    ("refused_means", MEANS),
])
EXPLICIT_MEANING = OrderedDict([
    ("cancel_over", "the base the cancel fraction is taken over: base (every member, the proposer counted), others (the set less the proposer), — (the row has no cancel)"),
    ("at_window", "the text's description of the outcome when the window closes with no count met (default_at_close is the leaf): cancelled, refused, lapsed, tallied, stay_open, "
                  "dropped (a node drops the held voices of a counted row, which is no verdict, CC 3.3.4), — (no window)"),
    ("concluder", "who signs the landing: a scope word (one voice of that set; -proposer: any but the opening act's author), "
                  "local (each node reads its own close and signs nothing), none (the row lands when its count is met)"),
    ("opener", "the scope word whose act opens the window; none: nothing signed opens it"),
    ("opener_says", "what the opening act counts as: approve (the opener's own yes), nothing (no voice), fires (the act is in force and is no voice of the count)"),
    ("outcome_words", "the leaves a landing of the row's window may state: held, landed, refused (window:{state}, CC 3.1.3); — where the row has no window rows"),
    ("default_at_close", "the authoritative outcome when the window closes with no count met, as a window leaf; at_window keeps the text's description of it"),
    ("landed_means", "what a `landed` landing means for this row, in the text's words; never a third state"),
    ("refused_means", "what a `refused` landing means for this row, in the text's words; never a third state"),
    ("answer_words", "what an answer counted by the row says: assent and raised (objection:{state}, CC 3.1.9.2), for and against (a ballot), "
                     "confirmed (accord:lifecycle:confirmed), ballot (a ranked ballot), cosign (a cosignature over the one row, CC 2.6.1.9)"),
    ("stated_census", "the base where the text states it as a number; empty where the base is a roster"),
])


def frac(s):
    """'2/3' -> (2,3); '1/N' -> ('N',); '—' -> None; anything with letters -> the string (an instance's own rule)."""
    s = s.strip()
    if s in ("—", "-", ""):
        return None
    if s == "1/N":
        return ("one_voter",)
    if "/" in s and all(p.strip().isdigit() for p in s.split("/")):
        a, b = s.split("/"); return (int(a), int(b))
    return s


def rule_of(s):
    """Every cell as a typed rule, so no implementer parses prose (CEWP#16, 2026-11-08). One of:
    fraction{num,den}; one_of_n (any one member of the standing set); strict_majority (more than half of the
    standing set); strict_majority_of_others (more than half of the set less the actor); role_at{roles,count}
    (a named role, count holders); voices{count}; voices_or_roster{count} (count voices, or the whole standing set if it is smaller); voted_majority{count} (more than half of the members who voted,
    never fewer than count voices: its base is the number who voted, not the roster); ranked_irv{choices};
    none (this path does not exist)."""
    s = s.strip()
    if s in ("—", "-", ""):
        return OrderedDict([("kind", "none")])
    if s == "protocol":   # the rule comes from the group's declared kind, in the protocol sheet
        return OrderedDict([("kind", "protocol")])
    if s in ("1/N", "1/N fires"):
        return OrderedDict([("kind", "one_of_n")])
    if "/" in s and all(p.strip().isdigit() for p in s.split("/")):
        a, b = s.split("/"); return OrderedDict([("kind", "fraction"), ("num", int(a)), ("den", int(b))])
    m = re.match(r"^more than 1/2 of those who voted, at least (\d+) voices$", s)
    if m:   # CC 4.5.13: "the vote carries by a strict majority of those who voted, and the floor is two voices"
        return OrderedDict([("kind", "voted_majority"), ("count", int(m.group(1)))])
    if s.startswith("more than 1/2 of the others"):
        return OrderedDict([("kind", "strict_majority_of_others")])
    if s in ("more than 1/2 confirms", "more than 1/2"):
        return OrderedDict([("kind", "strict_majority")])
    m = re.match(r"^role:([a-z_|]+) at (\d+)$", s)
    if m:
        return OrderedDict([("kind", "role_at"), ("roles", m.group(1).split("|")), ("count", int(m.group(2)))])
    m = re.match(r"^(\d+) voices?$", s)
    if m:
        return OrderedDict([("kind", "voices"), ("count", int(m.group(1)))])
    m = re.match(r"^(\d+) voices?, or the roster's size if smaller$", s)
    if m:   # CC 4.5.4: the floor in a small room is the smaller of two voices and the roster's size
        return OrderedDict([("kind", "voices_or_roster"), ("count", int(m.group(1)))])
    if s == "instant runoff over ranked choice of three":
        return OrderedDict([("kind", "ranked_irv"), ("choices", 3)])
    sys.exit(f"governance_policy: cell {s!r} is prose with no typed rule; add one to rule_of")


def rule_votes(rule, base, strict):
    """The count a typed rule needs at a given base; None where the rule is not a count (ranked_irv, none).
    For voted_majority the base is the number of members who voted, never the roster."""
    k = rule["kind"]
    if k == "fraction":
        return votes((rule["num"], rule["den"]), base, strict)
    if k == "one_of_n":
        return 1
    if k == "strict_majority":
        return base // 2 + 1
    if k == "strict_majority_of_others":
        return (base - 1) // 2 + 1
    if k in ("role_at", "voices"):
        return rule["count"]
    if k == "voices_or_roster":
        return min(rule["count"], base)
    if k == "voted_majority":
        return max(rule["count"], base // 2 + 1)
    return None


def ceil_div(a, b):
    return (a + b - 1) // b


def votes(fr, base, strict):
    n, d = fr
    if n >= d:                                # the whole set: every member, never more than there are
        return base
    return n * base // d + 1 if strict else ceil_div(n * base, d)


def expected_active(N, k=BASE_LAW["k"], tail=BASE_LAW["tail"], mn=BASE_LAW["min"]):
    return N if N <= k else max(mn, k + (N - k) // tail)


# ---- the corridor (port of PolicyCorridor.lean; checked against its examples in --self-test) ----
def rigidity(e, c, base):
    return votes(c, base, False) <= 1 or votes(e, base, True) >= base

def chaos(e, c, f, base):
    return votes(e, base, True) <= 1 or votes(c, base, False) >= base or votes(f, base, False) <= 1

def in_corridor(e, c, f, window, base, window_floor, with_floor=True):
    ok = not rigidity(e, c, base)
    ok = ok and not (votes(e, base, True) <= 1 or votes(c, base, False) >= base)
    if with_floor:
        ok = ok and not votes(f, base, False) <= 1 and f[0] * e[1] <= e[0] * f[1]
    ok = ok and c[0] * e[1] <= e[0] * c[1] and 2 * e[0] >= e[1] and window_floor <= window
    return ok


def lean_examples_agree():
    ruled = ((2, 3), (1, 3), (1, 3), 259200)
    assert in_corridor(*ruled, 6, 86400) and in_corridor(*ruled, 7, 86400)
    assert not in_corridor((2, 3), (1, 6), (1, 3), 259200, 6, 86400)        # libertumVeto
    assert not in_corridor((1, 7), (1, 3), (1, 7), 259200, 6, 86400)        # oneEnacts
    assert rigidity((1, 1), (1, 3), 6)                                       # unanimity
    assert not in_corridor((2, 3), (1, 3), (1, 3), 60, 6, 86400)            # tooFast
    assert chaos((2, 3), (1, 3), (0, 1), 6) and chaos((2, 3), (1, 3), (0, 1), 10000)   # noFloor
    assert in_corridor((2, 3), (1, 3), (2, 3), 259200, 344, 86400)          # strict
    assert not in_corridor((2, 3), (1, 3), (1, 344), 259200, 344, 86400)    # lax
    assert votes((1, 3), expected_active(10000), False) == 115 and votes((1, 3), 10000, False) == 3334
    assert votes((1, 3), 10, False) == 4 and votes((2, 3), 10, True) == 7
    assert in_corridor((1, 2), (1, 2), (1, 3), 86400, 3, 86400, with_floor=False)      # self roster, own corridor
    assert not in_corridor((1, 2), (1, 2), (1, 3), 86400, 3, 86400)                     # and outside the community one


# ---- the decision function ----
MIN_COUNT = {"community": 2, "self": 1}


def target_voice_cell(row):
    """The row's target_voice cell (formal/derivation/policy_text.tsv): whether the target's own yes is a voice."""
    if "_target_voice" in row: return row["_target_voice"]
    return row.get("counted", row.get("_counted", {})).get("target_voice", {}).get("value") == "yes"


PLANT = set()   # --self-test switches a misreading on to show the vectors catch it


def decide(row, base, approvals, objections, elapsed, target_voice=False):
    """target_voice: the target's own yes is held. It is a voice only where the row's target_voice cell says so."""
    e, c, f = row["_enact"], row["_cancel"], row["_floor"]
    mc = MIN_COUNT.get(row["corridor"], 2)
    ev = votes(e, base, True)
    voices = approvals + (1 if target_voice and target_voice_cell(row) else 0)
    enacted = approvals >= ev and (voices >= mc or "lone_enact" in PLANT)     # CC 4.5.13: the floor of two voices
    if enacted and not row["irreversible"]:
        return "lands", "forward", "enact reached"
    if elapsed < row["window_secs"]:
        return "pending", "none", "window open"
    if c and objections >= max(mc, votes(c, base, False)):
        return "cancelled", "none", "cancel reached at the window"
    if enacted:
        return "lands", "forward", "enact reached; the irreversible waited its window"
    if row["reverse_path"] and f and voices >= max(mc, votes(f, base, False)):
        return "lands", "reverse", "floored and unopposed when the window closed"
    if not row["reverse_path"]:
        return "cancelled", "none", "window closed below enact; this door has no reverse path"
    return "cancelled", "none", "window closed below the floor: silence alone never admits"


def load():
    rows = list(csv.DictReader(open(TSV, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    tv = {t["row"] for t in csv.DictReader((l for l in open(TEXT, encoding="utf-8") if not l.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE)
          if t["column"] == "target_voice" and t["value"] == "yes"}
    for r in rows:
        r["_target_voice"] = r["family"] in tv
        r["window_secs"] = int(r["window_secs"])
        r["irreversible"] = r["irreversible"] == "yes"
        r["reverse_path"] = r["reverse_path"] == "yes"
        r["_enact"], r["_cancel"], r["_floor"] = frac(r["enact"]), frac(r["cancel"]), frac(r["floor"])
        r["_rules"] = OrderedDict((k, rule_of(r[k])) for k in ("enact", "cancel", "floor"))
        if r["window_class"] not in WINDOW_CLASSES or WINDOW_CLASSES[r["window_class"]] != r["window_secs"]:
            sys.exit(f"governance_policy: {r['family']} window {r['window_secs']} does not match class {r['window_class']}")
        for col, ok in EXPLICIT.items():
            if col not in r or r[col] is None or not ok(r[col]):
                sys.exit(f"governance_policy: {r['family']} {col} {r.get(col)!r} is not a value of the column")
    ex = [f"{r['family']}.{c}" for r in rows for c in EXPLICIT if r[c] == "unstated"]
    if len(ex) > EXPLICIT_UNSTATED_MAX:
        sys.exit(f"governance_policy: {len(ex)} explicit cells are unstated, more than {EXPLICIT_UNSTATED_MAX}: " + ", ".join(ex))
    return rows


def counted_ok(col, v):
    if col == "count_set" and v == "protocol":   # the set the group's declared kind names
        return True
    if col == "count_set":
        m = re.fullmatch(r"([a-z_:]+(?:\+[a-z_:]+)*)(?:-([a-z]+))?", v)
        return bool(m) and all(x in SET_ROLES for x in m.group(1).split("+")) and (m.group(2) is None or m.group(2) in SET_EXCL)
    if col == "voices":
        return all(x in COUNTED[col] for x in v.split("|"))
    return v in COUNTED[col]


def load_counted(rows):
    """Give each row its `counted` cells from formal/derivation/policy_text.tsv, each value typed and its quote verbatim
    in the cited section. A cell with no row is `unstated` (or its stated default) and is counted."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from build_family_model import section_span
    by = {r["family"]: r for r in rows}
    for r in rows:
        r["_counted"] = OrderedDict((c, OrderedDict([("value", COUNTED_DEFAULT.get(c, "unstated"))])) for c in COUNTED)
    seen = set()
    for t in csv.DictReader((l for l in open(TEXT, encoding="utf-8") if not l.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE):
        key = (t["row"], t["column"])
        where = f"policy_text.tsv: {t['row']} {t['column']}"
        if t["row"] not in by or t["column"] not in COUNTED:
            sys.exit(f"{where}: no such row or column")
        if key in seen:
            sys.exit(f"{where}: stated twice")
        seen.add(key)
        if not counted_ok(t["column"], t["value"]):
            sys.exit(f"{where}: {t['value']!r} is not a value of the column")
        span = section_span(t["cc_ref"])
        if span is None or t["quote"] not in span:
            sys.exit(f"{where}: the quoted words do not stand in {t['cc_ref']}")
        by[t["row"]]["_counted"][t["column"]] = OrderedDict([("value", t["value"]), ("cc_ref", t["cc_ref"])])
    unstated = [f"{r['family']}.{c}" for r in rows for c, v in r["_counted"].items() if v["value"] == "unstated"]
    if len(unstated) > UNSTATED_MAX:
        sys.exit(f"governance_policy: {len(unstated)} counted cells are unstated, more than {UNSTATED_MAX}: " + ", ".join(unstated))
    # The set that is counted cannot be chosen by the counted: a door that removes from its own count set counts
    # the set as signed or as at the act, or leaves the target out, or lands only on the target's silence.
    for r in rows:
        c = {k: v["value"] for k, v in r["_counted"].items()}
        if c["changes_set"] == "removes" and not (c["counted_at"] in ("signed", "act", "named") or c["count_set"].endswith("-target") or c["target_silent"] == "yes"):
            sys.exit(f"governance_policy: {r['family']} removes from the set it counts and nothing fixes that set before the act")
        if c["voice"] == "key" and r["corridor"] != "self":
            sys.exit(f"governance_policy: {r['family']} counts keys and is not a self roster (CC 4.5.13, one vote per person)")
    return unstated


def proto_votes(rule, size, m=2):
    """The voices a protocol's rule needs over a set of `size`; None where the table alone cannot evaluate it."""
    if rule.startswith("role_at:"):
        return int(rule.split(":")[2])
    if rule == "all":
        return size
    if rule == "all_and_majority":            # every member but the target, and that number a strict majority of the roster
        return size - 1 if 2 * (size - 1) > size else None
    if rule == "strict_majority":
        return size // 2 + 1
    if rule.startswith("voices:"):
        return m
    return None


def load_protocols():
    """The protocol kinds as typed rows, each quote verbatim in its section, with the count each needs by roster size
    and the sizes at which one voice alone meets it (the exceptions to the floor of two voices, named as data)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from build_family_model import section_span
    rule_re = re.compile(r"role_at:[a-z]+:\d+|all|all_and_majority|strict_majority|voices:\{m\}|weight:\{rubric\}|predicate:\{[a-z_]+\}")
    out = []
    for t in csv.DictReader((l for l in open(PROTO, encoding="utf-8") if not l.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE):
        where = f"consensus_protocols.tsv: {t['kind']}"
        for c in ("count_set", "removal_set"):
            if not counted_ok("count_set", t[c]):
                sys.exit(f"{where}: {c} {t[c]!r} is not a count set")
        for c in ("rule", "removal_rule"):
            if not rule_re.fullmatch(t[c]):
                sys.exit(f"{where}: {c} {t[c]!r} is not a typed rule")
        span = section_span(t["cc_ref"])
        if span is None or t["quote"] not in span:
            sys.exit(f"{where}: the quoted words do not stand in {t['cc_ref']}")
        d = OrderedDict((k, t[k]) for k in ("kind", "count_set", "rule", "removal_set", "removal_rule", "cc_ref"))
        d["votes"] = OrderedDict((str(n), proto_votes(t["rule"], n)) for n in (1, 2, 3, 5, 9))
        d["removal_votes"] = OrderedDict((str(n), proto_votes(t["removal_rule"], n)) for n in (2, 3, 5, 9))
        d["evaluable"] = proto_votes(t["rule"], 3) is not None
        d["one_voice_admits"] = any(proto_votes(t["rule"], n) == 1 for n in (2, 3, 5, 9))
        out.append(d)
    return out


def load_admissibility(protocols):
    """Which group kind may declare which protocol kind. Checked: every kind is a row of the protocol sheet, no pair is
    both allowed and refused, a condition hangs on a pair that is allowed or required, and a kind under which one
    voice admits is allowed only where a row says so (those rows are listed as `one_voice_doors`)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from build_family_model import section_span
    kinds = {p["kind"]: p for p in protocols}
    cond_re = re.compile(r"entrenched=true|count_set=[a-z]+|m_min=\d+|founding_margin=\d+")
    out, verdict = [], {}
    for t in csv.DictReader((l for l in open(ADMIT, encoding="utf-8") if not l.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE):
        where = f"protocol_admissibility.tsv: {t['group']} {t['kind']}"
        if t["kind"] not in kinds or not re.fullmatch(r"family|publication|accord|community(/[a-z_]+)?", t["group"]):
            sys.exit(f"{where}: no such kind or group")
        if t["verdict"] not in ("allowed", "required", "refused", "condition"):
            sys.exit(f"{where}: verdict {t['verdict']!r}")
        if (t["verdict"] == "condition") != bool(cond_re.fullmatch(t["condition"])) or (t["verdict"] == "refused") != (t["refusal"] != "—"):
            sys.exit(f"{where}: a condition row carries a typed condition and only a refused row carries a refusal token")
        span = section_span(t["cc_ref"])
        if span is None or t["quote"] not in span:
            sys.exit(f"{where}: the quoted words do not stand in {t['cc_ref']}")
        pair = (t["group"], t["kind"])
        if t["verdict"] != "condition":
            if pair in verdict:
                sys.exit(f"{where}: two verdicts")
            verdict[pair] = t["verdict"]
        out.append(OrderedDict((k, t[k]) for k in ("group", "kind", "verdict", "condition", "refusal", "cc_ref")))
    for r in out:
        if r["verdict"] == "condition" and verdict.get((r["group"], r["kind"])) not in ("allowed", "required"):
            sys.exit(f"protocol_admissibility.tsv: {r['group']} {r['kind']}: a condition on a pair that is not allowed")
    # a general refusal for `community` is not overridden silently by a subkind
    for (g, k), v in verdict.items():
        if "/" in g and v in ("allowed", "required") and verdict.get((g.split("/")[0], k)) == "refused":
            sys.exit(f"protocol_admissibility.tsv: {g} allows {k}, which {g.split('/')[0]} refuses")
    doors = [f"{g} {k}" for (g, k), v in sorted(verdict.items()) if v in ("allowed", "required") and kinds[k]["one_voice_admits"]]
    return out, doors


def machine_rows(rows):
    """rows the generic machine decides: numeric fractions, community corridor"""
    return [r for r in rows if r["kind"] == "two_path" and r["corridor"] == "community"]


def check_corridor(rows):
    bad = []
    for r in machine_rows(rows):
        e, c, f = r["_enact"], r["_cancel"] or r["_enact"], r["_floor"] or r["_enact"]
        wf = WINDOW_CLASSES["content_24h"] if r["window_class"] == "content_24h" else WINDOW_CLASSES["standing_72h"]
        if r["irreversible"]:
            wf = WINDOW_CLASSES["irreversible_7d"]
        for base in (3, 6, 7, 10, expected_active(10000)):
            # the count minimum lifts a tiny community's floor and cancel to two voices; the corridor is
            # checked on the fraction alone from base 6 up and on the lifted counts at 3
            if r["reverse_path"] and base >= 6 and not in_corridor(e, c, f, r["window_secs"], base, wf):
                bad.append(f"{r['family']} outside the corridor at base {base}")
            if not r["reverse_path"] and (votes(e, base, True) <= 1 or 2 * e[0] < e[1] or r["window_secs"] < wf):
                bad.append(f"{r['family']} forward-only row below the enact floor or window floor at base {base}")
    for r in rows:
        if r["corridor"] == "self":
            if not in_corridor((1, 2), (1, 2), (1, 3), r["window_secs"], 3, 86400, with_floor=False):
                bad.append(f"{r['family']} outside the self corridor")
    if bad:
        sys.exit("governance_policy: " + "; ".join(bad))


def vectors(rows):
    out = []
    for r in machine_rows(rows):
        e, c, f = r["_enact"], r["_cancel"], r["_floor"]
        for N in (3, 6, 10, 10000):
            base = N if r["base"] == "standing" else expected_active(N)
            ev = votes(e, base, True)
            cv = max(2, votes(c, base, False)) if c else None
            fv = max(2, votes(f, base, False)) if f else None
            A = sorted({0, 1, max(fv - 1, 0) if fv else 0, fv or 0, ev - 1, ev})
            O = sorted({0, max((cv or 1) - 1, 0), cv or 0})
            T = sorted({0, r["window_secs"] - 1, r["window_secs"]})
            for a in A:
                for o in O:
                    if a + o > base:
                        continue
                    for t in T:
                        v, path, why = decide(r, base, a, o, t)
                        out.append(OrderedDict([("family", r["family"]), ("roster", N), ("base", base),
                                                ("thresholds", {"enact": ev, "cancel": cv, "floor": fv}),
                                                ("approvals", a), ("objections", o), ("elapsed_secs", t),
                                                ("verdict", v), ("path", path), ("why", why)]))
    # the small rooms, appended so every earlier vector keeps its place: rosters of one and two, every count, and on a
    # row whose target_voice cell is yes, with and without the target's own yes (CC 4.5.13, the floor of two voices)
    for r in machine_rows(rows):
        e, c, f = r["_enact"], r["_cancel"], r["_floor"]
        for N in (1, 2):
            base = N if r["base"] == "standing" else expected_active(N)
            ev = votes(e, base, True)
            cv = max(2, votes(c, base, False)) if c else None
            fv = max(2, votes(f, base, False)) if f else None
            for tv in ((False, True) if target_voice_cell(r) else (False,)):
                for a in range(base + 1):
                    for o in range(base - a + 1):
                        for t in sorted({0, r["window_secs"] - 1, r["window_secs"]}):
                            v, path, why = decide(r, base, a, o, t, tv)
                            out.append(OrderedDict([("family", r["family"]), ("roster", N), ("base", base),
                                                    ("thresholds", {"enact": ev, "cancel": cv, "floor": fv}),
                                                    ("approvals", a), ("objections", o), ("elapsed_secs", t)]
                                                   + ([("target_voice", tv)] if target_voice_cell(r) else [])
                                                   + [("verdict", v), ("path", path), ("why", why)]))
    return out


def rule_vectors(rows):
    """One vector per family, cell and base: the count the typed rule needs, so every row of the table has a
    machine-checked reading, not only the two-path community rows (CEWP#16)."""
    out = []
    for r in rows:
        for cell in ("enact", "cancel", "floor"):
            rule = r["_rules"][cell]
            for base in (2, 3, 5, 9, 100):
                out.append(OrderedDict([("family", r["family"]), ("cell", cell), ("rule", rule), ("base", base),
                                        ("votes", rule_votes(rule, base, cell == "enact"))]))
    return out


def gen_cfgs(rows):
    os.makedirs(GEN, exist_ok=True)
    names = []
    for r in machine_rows(rows):
        e, c, f = r["_enact"], r["_cancel"] or r["_enact"], r["_floor"] or r["_enact"]
        for N, coerced in ((6, "{v6}"), (7, "{v6, v7}")):
            vs = ", ".join(f"v{i}" for i in range(1, N + 1))
            consts = " ".join(f"v{i} = v{i}" for i in range(1, N + 1))
            name = f"{r['family']}_{N}"
            inv = "Inv_OneVoiceNeverAdmits Inv_BelowFloorNothingLands Inv_AdversaryBelowCancelCannotBlock Inv_HonestAtCancelStopsAdversary"
            cfg = f"""\\* generated by tools/build_governance_policy.py from constitution/governance_policy.tsv — do not edit
SPECIFICATION Spec
CONSTANTS {consts}
  Voters = {{{vs}}}
  Silent = {{}}
  Coerced = {coerced}
  EnactNum = {e[0]}  EnactDen = {e[1]}
  CancelNum = {c[0]}  CancelDen = {c[1]}
  FloorNum = {f[0]}  FloorDen = {f[1]}
  Window = 2
  MaxChanges = 2
  Irreversible = {"TRUE" if r["irreversible"] else "FALSE"}
  ReversePath = {"TRUE" if r["reverse_path"] else "FALSE"}
  MinCount = 2
INVARIANTS {inv}
PROPERTIES Prop_IrreversibleWaits Prop_HonestChangeResolves Prop_FloorNeverLandsEarly
"""
            open(os.path.join(GEN, name + ".cfg"), "w").write(cfg)
            names.append(name)
    open(os.path.join(GEN, "INSTANCES.txt"), "w").write("\n".join(names) + "\n")
    return names


PART4 = os.path.join(ROOT, "constitution", "part_4_composition_governance.md")
PART_LEAD = "The rows are these, generated into this section from the table:"


def part_table(rows):
    """The rows as the table CC 4.5.13 prints: the Part's own statement of each row, written from the data."""
    voice = {"person": "one voice a person", "key": "one voice a key", "unstated": "voice not stated"}
    at = {"signed": "the set as signed", "named": "the set at the head its row names", "act": "the set at the act",
          "founding": "the set the record lists", "unstated": "instant not stated"}
    esc = lambda x: x.replace("|", "\\|")
    out = ["| Row | Who is counted | Enact | Cancel | Floor | Window | At the window | Opened by | Landed by |", "|---|---|---|---|---|---|---|---|---|"]
    who_word = lambda v: {"none": "—", "local": "each node, unsigned", "unstated": "not stated"}.get(v, f"`{esc(v)}`")
    for r in rows:
        c = {k: v["value"] for k, v in r["_counted"].items()}
        who = f"`{esc(c['count_set'])}`, {voice[c['voice']]}, {at[c['counted_at']]}"
        if c["target_silent"] == "yes": who += ", the target silent"
        win = "none" if not r["window_secs"] else f"{r['window_secs']:,}".replace(",", " ") + " s"
        if r["window_class"] == "fuse_24h":      # the charter's fuse; the number is its value where the charter states none (CC 4.2.1.1)
            win = f"the charter's `halt_fuse_secs`, {win} where it states none"
        out.append(f"| `{r['family']}` | {who} | {esc(r['enact'])} | {esc(r['cancel'])} | {esc(r['floor'])} | {win} | {r['at_window']} | {who_word(r['opener'])} | {who_word(r['concluder'])} |")
    return out


def write_part_table(rows, check=False):
    lines = open(PART4, encoding="utf-8").read().split("\n")
    lead = [i for i, l in enumerate(lines) if PART_LEAD in l]
    if len(lead) != 1 or lines[lead[0] + 1] != "" or not lines[lead[0] + 2].startswith("| Row |"):
        sys.exit("governance_policy: CC 4.5.13 has no table after its lead sentence")
    a = lead[0] + 2
    b = a
    while b < len(lines) and lines[b].startswith("|"): b += 1
    new = lines[:a] + part_table(rows) + lines[b:]
    if new != lines:
        if check: sys.exit("governance_policy: the table in CC 4.5.13 is stale (run tools/build_governance_policy.py)")
        open(PART4, "w", encoding="utf-8").write("\n".join(new))


def build():
    lean_examples_agree()
    rows = load()
    check_corridor(rows)
    unstated = load_counted(rows)
    protocols = load_protocols()
    admit, one_voice_doors = load_admissibility(protocols)
    fams = []
    for r in rows:
        d = OrderedDict()
        for k in ("family", "cc_ref", "kind", "standing_set", "base"):
            d[k] = r[k]
        for k in ("enact", "cancel", "floor"):
            v = r["_" + k]
            d[k] = {"num": v[0], "den": v[1]} if isinstance(v, tuple) and len(v) == 2 else (None if v is None else (v[0] if isinstance(v, tuple) else v))
        for k in ("enact", "cancel", "floor"):
            d[k + "_rule"] = r["_rules"][k]   # the typed form of the cell beside its prose (additive; CEWP#16)
        d["counted"] = r["_counted"]   # who the door counts, typed, each with the section that states it
        d["cancel_over"] = r["cancel_over"]; d["at_window"] = r["at_window"]   # persist v59 questions (b) and (c)
        for k in ("concluder", "opener", "opener_says"):
            d[k] = r[k]
        for k in ("outcome_words", "answer_words"):
            d[k] = r[k].split("|") if r[k] not in ("—", "unstated") else r[k]
        for k in ("default_at_close", "landed_means", "refused_means"):
            d[k] = r[k]
        # how each count compares: enact is met by strictly more than its fraction, cancel and floor by at least theirs
        d["comparison"] = OrderedDict([("enact", "more_than"), ("cancel", "at_least"), ("floor", "at_least")])
        d["stated_census"] = int(r["stated_census"]) if r["stated_census"] else None
        d["window_secs"] = r["window_secs"]; d["window_class"] = r["window_class"]
        d["irreversible"] = r["irreversible"]; d["reverse_path"] = r["reverse_path"]
        d["corridor"] = r["corridor"]; d["model"] = r["model"].split(); d["status"] = r["status"]; d["note"] = r["note"]
        fams.append(d)
    body = OrderedDict([("families", fams), ("base_law", BASE_LAW), ("min_count", MIN_COUNT), ("window_classes", WINDOW_CLASSES),
                        ("counted_columns", OrderedDict([
                            ("count_set", "the role tokens whose keys the fold seats, joined by + (one voice each), less -target, -proposer or -node"),
                            ("voice", "person: signatures fold to one voice per fedID; key: each key is a voice (a self roster only)"),
                            ("counted_at", "signed: the set at the row's signed instant; named: the set at the roster head the counted row names (CC 2.7.4); act: the set at the first-held instant of the act the count answers; founding: the set the record lists"),
                            ("voices", "where the voices are found: scrubs (cosignatures of the one row), objection (objection:{state} rows), ballot (ballot rows)"),
                            ("target_silent", "yes: the reverse path lands only if no row signed by the target was first held inside the window"),
                            ("changes_set", "whether the act adds to or removes from the set it counts"),
                            ("target_voice", "yes: the target's own row naming the act is one of the voices counted, though the target is not in the count set; "
                                             "assent: the target is in the count set, its assent counts and its objection does not"),
                            ("unstated", "the text does not state the cell"), ("unstated_cells", unstated)])),
                        ("explicit_columns", OrderedDict(list(EXPLICIT_MEANING.items()) + [
                            ("unstated_cells", [f"{r['family']}.{c}" for r in rows for c in EXPLICIT if r[c] == "unstated"])])),
                        ("protocols", OrderedDict([
                            ("source", "constitution/consensus_protocols.tsv"),
                            ("reading", "a kind is a count set and a typed rule; votes gives the voices the rule needs by set size, at m = 2 for a quorum kind, null where the table alone cannot evaluate it"),
                            ("kinds", protocols),
                            ("one_voice_admits", [p["kind"] for p in protocols if p["one_voice_admits"]]),
                            ("not_evaluable", [p["kind"] for p in protocols if not p["evaluable"]]),
                            ("admissibility_source", "constitution/protocol_admissibility.tsv"),
                            ("admissibility", admit),
                            ("one_voice_doors", one_voice_doors)])),
                        ("decider", [l.strip() for l in __doc__.split("The one decision function")[1].split("The floor is")[0].strip().splitlines() if l.strip()][1:]),
                        ("verdicts", ["lands", "pending", "cancelled"]), ("paths", ["forward", "reverse", "none"]),
                        ("floor_is_reverse_only", "the floor is consulted only when the window has closed; before that only enact lands (Prop_FloorNeverLandsEarly)"), ("votes_family", "objection:{state} — proposal (counts as the proposer's approval), assent (+1), raised (−1); CC 3.1.9.2")])
    pin = hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    doc = OrderedDict([("_meta", OrderedDict([("source", "constitution/governance_policy.tsv"), ("cc_section", "4.5.13"),
                                               ("policy_sha256", pin), ("corridor", "formal/two_path/PolicyCorridor.lean"),
                                               ("machine", "formal/two_path/TwoPath.tla; one generated instance per two-path row in formal/two_path/generated/")]))])
    doc.update(body)
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False); open(OUT, "a").write("\n")
    vec = vectors(rows)
    rv = rule_vectors(rows)
    json.dump(OrderedDict([("_meta", {"policy_sha256": pin, "count": len(vec), "rule_vector_count": len(rv),
                                       "target_voice": "on a row whose target_voice cell is yes, a vector's target_voice says whether the target's own yes is held: "
                                                       "one voice toward the floor of two and toward the floor count, never a member and never part of the enact fraction; "
                                                       "a vector without the field reads false",
                                       "rule_kinds": ["fraction", "one_of_n", "strict_majority", "strict_majority_of_others", "role_at", "voices", "voted_majority", "ranked_irv", "protocol", "none"]}),
                           ("vectors", vec), ("rule_vectors", rv)]),
              open(VEC, "w", encoding="utf-8"), indent=1, ensure_ascii=False); open(VEC, "a").write("\n")
    names = gen_cfgs(rows)
    write_part_table(rows)
    print(f"governance_policy: {len(rows)} rows ({len(machine_rows(rows))} machine rows), pin {pin[:8]}, {len(vec)} vectors, {len(names)} TLC instances; counted cells unstated {len(unstated)}; {len(protocols)} protocol kinds, one voice admits under {sum(p['one_voice_admits'] for p in protocols)}")


def self_test():
    lean_examples_agree()
    rows = {r["family"]: r for r in load()}
    vec = json.load(open(VEC))["vectors"]
    bad = 0
    replay = lambda: sum(1 for v in vec if decide(rows[v["family"]], v["base"], v["approvals"], v["objections"], v["elapsed_secs"],
                                                  v.get("target_voice", False))[:2] != (v["verdict"], v["path"]))
    bad = replay()
    # a room of one (CC 4.5.13): the founder alone never admits; the founder and the invitee's yes do
    ci = rows["community_invite"]
    room = {(tv, t): decide(ci, 1, 1, 0, t, tv)[0] for tv in (False, True) for t in (0, ci["window_secs"])}
    room_ok = room == {(False, 0): "pending", (False, ci["window_secs"]): "cancelled", (True, 0): "lands", (True, ci["window_secs"]): "lands"}
    small = sum(1 for v in vec if v["base"] < 3)
    PLANT.add("lone_enact"); planted = replay(); PLANT.clear()        # the misreading: the enact met on one of one
    # the floor never lands before the window, in every vector
    early = [v for v in vec if v["verdict"] == "lands" and v["path"] == "reverse" and v["elapsed_secs"] < rows[v["family"]]["window_secs"]]
    lone = [v for v in vec if v["verdict"] == "lands" and v["approvals"] + (1 if v.get("target_voice") else 0) <= 1]
    # voted_majority counts over those who voted: two of three voters carry, two of four do not, one voice never does
    vm = rule_of("more than 1/2 of those who voted, at least 2 voices")
    vm_ok = [rule_votes(vm, n, False) for n in (1, 2, 3, 4, 5, 9)] == [2, 2, 2, 3, 3, 5]
    rv = json.load(open(VEC))["rule_vectors"]
    rv_bad = sum(1 for v in rv if rule_votes(v["rule"], v["base"], v["cell"] == "enact") != v["votes"])
    print(f"self-test: {len(vec)} vectors replayed, {bad} mismatches; reverse landings before the window: {len(early)}; landings on one voice: {len(lone)}; "
          f"{len(rv)} rule vectors replayed, {rv_bad} mismatches; voted_majority counts {'as stated' if vm_ok else 'WRONG'}; "
          f"{small} vectors below a base of 3; a room of one {'as stated' if room_ok else 'WRONG'}; "
          f"plant (the enact met on one of one): {planted} vectors disagree, {'caught' if planted else 'NOT CAUGHT'}")
    sys.exit(1 if bad or early or lone or rv_bad or not vm_ok or not room_ok or not planted else 0)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    elif len(sys.argv) > 1 and sys.argv[1] == "decide":
        import argparse
        ap = argparse.ArgumentParser(); ap.add_argument("family"); ap.add_argument("--base", type=int, required=True)
        ap.add_argument("--approvals", type=int, default=0); ap.add_argument("--objections", type=int, default=0); ap.add_argument("--elapsed", type=int, default=0)
        ap.add_argument("--target-voice", action="store_true")
        a = ap.parse_args(sys.argv[2:]); r = {x["family"]: x for x in load()}[a.family]
        print(*decide(r, a.base, a.approvals, a.objections, a.elapsed, a.target_voice))
    else:
        build()
