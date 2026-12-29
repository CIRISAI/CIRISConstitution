#!/usr/bin/env python3
"""check_screen.py: the twelve properties of formal/screen/screen.py over nine sets of worlds, each with its breaks.

  story   the 98 (view, standing) pairs of manifests/mesh_story_trace.json: the items drawn are the queue the story
          served, and properties 1 to 3 hold at every step.
  grid    every family x lifecycle state x standing (no role, each role token alone, every token) x the stage
          its cells answer (none, and each stage a roles, widens or confirm cell names) x where the row is placed
          and its `entered_at` (self on self, community on community, community on self, community with none):
          properties 1 to 3, and `may` equals the door as tools/mesh_story.py runs it.
  worlds  generated rows over the kernel at a small bound: a room founded by two duty holders, a third key
          admitted or not and removed or not, one object of one of six families signed by a holder or by the
          third key at self or community scope, a subset of acts on it, a row that waits or not. Four viewers
          (the two holders, the third key, a stranger). Properties 1 to 6.
  flights every write in flight at a small bound (three places, each outcome, the node's progress answer or none,
          this device's count of what it sent or none, rows already admitted or none, what a Stop leaves, a refusal
          or none, the input since the press), and two starts of one write: property 7.
  rowless every write that signs no row, undoable or not, and every stop: undoable or not, drawn where the person
          lands or reached by navigating, with a delay that harms or not, signing a row or none: property 8.
  entries every write at a small bound by where it is entered: a card opened in one scope (the person's own, one of
          two rooms of a circle, a household) or a surface opened in no one circle; the act off every row, or on a row
          of each scope whose pill draws its scope or does not; sending something chosen or entered off the row or
          not; a share or a forward of a thing chosen on a card at each scope or on a surface opened in no one
          circle, off every row or on a row of each scope that draws its scope or does not; a picker that chose each
          scope, or none; the row placed where the picker chose, else at each scope: property 9. Two of the five
          writes are read by where they are entered. The other three are controls: one is always confirmed and two
          are always one step. A second, smaller set has the scopes the first leaves out: the three scopes of the
          Commons and a row addressed to one recipient, on a card opened in the person's own space, in the federation
          circle, on a surface of one recipient alone or in no one circle.
  pills   a row placed at each of the seven scopes, with a group or none: property 10.
  reads   every sequence of up to six events on one read (ask, ask again, an answer of one of two kinds, no answer, a
          changed input, a let-go): property 11.
  refusals a write that lists no reason id, one or two, refused with each listed id, with an id it does not list and
          with no id: property 12.

The properties:
  1 nothing drawn that the door refuses       every item drawn is a transition the viewer's standing admits
  2 nothing admitted undrawn                  every transition admitted is drawn, or the manifest lists it as not
                                              surfaced with its reason
  3 a confirm sheet iff confirm               an item shows a sheet exactly when its rows widen, read from the
                                              surface they are entered on (by the boolean where none is
                                              declared), or have no way back (CC 4.5.13,
                                              computed from widens and undo at the view's stage, not from the
                                              confirm cell), and an exit is always one step
  4 the view is the rows                      every arrival order draws the same screen, and a row outside the
                                              viewer's audience changes nothing drawn
  5 a fact not sent is never drawn as sent
  6 waiting is shown as waiting               a held row that waits on a missing row is drawn as waiting, with the
                                              rows it waits on, never as refused and never as done
  7 a write in flight                         each start drawn in its own one outcome of `write_outcomes`; how it
                                              started and what it sends are those of the press; progress only while
                                              pending, a number only as the node answered or as this device's count
                                              drawn as sent; a Stop only while pending, one step, naming the
                                              withdraw that follows or that the rows remain; failed is no answer and
                                              never a refusal; a refusal ends in done and is drawn
  8 a write that signs no row, and a stop     a write that signs no row is confirmed when it cannot be undone; a stop, signed or
                                              not, is confirmed or one step as CC 4.5.13 places it, and its
                                              confirmation asks for nothing else
  9 where a write is entered                  a write on an ItemRow whose pill draws its scope, sending nothing
                                              chosen or entered off the row and placed by no picker, is entered at
                                              that row's scope; a share or a forward is entered where the thing it
                                              sends was chosen (at such a row's scope, else at the surface of the
                                              card it was chosen on), whatever was picked or opened afterwards; any
                                              other write is entered at the surface of its card, which is `self` for
                                              a surface opened in no one circle; a pick never decides where a write
                                              is entered; two scopes are the same only when their name and group
                                              are, so the three scopes of the Commons are three; a row addressed to
                                              one recipient is placed at that recipient, and widens unless it is
                                              entered on a surface of that recipient alone (CC 4.5.13, CC 2.1, L6)
 10 a pill names the row's scope              a ScopePill draws the scope the row is placed at by its own name, one
                                              of the seven of CC 2.1, and its group, never a grouping (L6)
 11 a read asked again                        an ask drops what the read holds and an ask again keeps it; a held
                                              answer is drawn in its own state while a re-read is pending, and a
                                              failure as `error`; `loading` and `error` are drawn only with no
                                              answer held, and `loading` only for an ask that holds nothing;
                                              `freshness` is drawn exactly from a failed re-read until a re-read is
                                              answered or the answer is let go, and says when the answer was read;
                                              a changed input leaves nothing drawn (L3, L11)
 12 a refusal takes its own entry             a refusal that carries a reason id the write lists takes that id's
                                              entry of `on_refused`, and every other refusal takes `other` (L3)

Every break of screen.MUT is run against the set its property reads and must be caught. A break of property 9 is
caught only by a write drawn wrong, a ConfirmSheet for one step or one step for a ConfirmSheet; a scope read wrong
that draws nothing wrong is counted apart. Writes or checks
formal/screen/screen_expected.tsv. No output line carries the word the gate reads as failure.

  python3 formal/screen/check_screen.py            # exit 1 on a breach, a break not caught or a changed verdict
  python3 formal/screen/check_screen.py --write    # rewrite screen_expected.tsv
"""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import screen as SC  # noqa: E402

ST, RT, CK, R = SC.ST, SC.RT, SC.CK, SC.R
sys.path.insert(0, os.path.join(SC.ROOT, "tools"))
import mesh_story as STORY  # noqa: E402   the door as the story runs it

EXPECTED = os.path.join(HERE, "screen_expected.tsv")
TOKENS = SC.TR["_meta"]["role_tokens"]
STATES = SC.TR["_meta"]["states"]
VIEWERS = ("A", "B", "C", "X")
FAMILIES = ("chat:*", "capacity:relay_delivery", "ballot:moderator", "age_self_declared:band:{band}:{version}",
            "accord:invoke:drill:{drill_id}", "census:member:share")
SLOTS = (("chat:*", "self", "self"), ("chat:*", "community", "community"), ("chat:*", "self", "community"),
         ("moderation:{allegation_type}", "community", "community"), ("takedown_notice:{basis}", "community", "community"),
         ("ballot:moderator", "community", "community"))       # (family, the surface it is opened on, the scope placed at)
PLACES = (("self", "self"), ("community", "community"), ("self", "community"), (None, "community"))   # (entered_at, scope); None: undeclared
BREAKS = {  # break -> the property that must catch it
    "draw_all": 1, "drop_exits": 2, "ignore_lock": 2, "confirm_exit": 3, "confirm_ignores_when": 3, "confirm_none": 3,
    "widens_from_self": 3, "confirm_ignores_stage": 3, "undeclared_as_own": 3,
    "first_held": 4, "ignore_audience": 4, "not_sent_as_value": 5,
    "waiting_as_refused": 6, "waiting_as_done": 6, "waiting_unnamed": 6,
    "progress_unanswered": 7, "progress_after_end": 7, "failed_as_refused": 7, "stop_after_end": 7,
    "stop_unnamed": 7, "stop_confirmed": 7, "resend_at_answer": 7, "sent_as_received": 7,
    "rowless_irreversible_unconfirmed": 8, "rowless_undoable_confirmed": 8, "landing_stop_unconfirmed": 8,
    "navigated_stop_confirmed": 8, "harmful_delay_stop_confirmed": 8, "stop_confirm_asks_more": 8,
    "row_entry_undrawn": 9, "carried_as_row_entry": 9, "pick_as_entry": 9, "opened_as_entry": 9, "list_as_undeclared": 9,
    "group_ignored": 9, "commons_one_scope": 9, "addressed_as_self": 9,
    "pill_folds_commons": 10,
    "reread_as_loading": 11, "stale_unmarked": 11, "freshness_kept": 11,
    "refusal_remedy_crossed": 12,
}
PROPERTIES = range(1, 13)


# ---- the truth each property is held to -----------------------------------------------------------------
def test_4513(t, scope, prior=None, entered_at=None, atoms=None):
    """CC 4.5.13, from the cells it names: confirmed when the rows widen, read from the surface they are entered on,
    or have no way back."""
    return SC.widens_at(t, scope, prior, entered_at, atoms) or not t["undo"]["value"]


def check_items(drawn, family, state, toks, atoms, scope, where, errs, entered_at=None):
    """Properties 1 to 3 for the items drawn on one view."""
    admitted = {t["verb"]: t for t in SC.may(family, state, toks, atoms)}
    got = {v: (to, how) for v, to, how, *_ in drawn}
    for v in got:
        if v not in admitted: errs[1].append(f"{where}: {v} drawn and the door refuses it")
    for v in admitted:
        if v not in got and f"{family} {v}" not in SC.NOT_SURFACED:
            errs[2].append(f"{where}: {v} admitted and not drawn")
    for v, (to, how) in got.items():
        t = admitted.get(v)
        if t is None: continue
        want = "sheet" if test_4513(t, scope, None, entered_at, atoms) else "one_step"
        if v in SC.EXITS and how != "one_step": errs[3].append(f"{where}: the exit {v} is not one step")
        elif how != want: errs[3].append(f"{where}: {v} drawn {how}, CC 4.5.13 gives {want}")


# ---- the story ------------------------------------------------------------------------------------------
def run_story(errs):
    steps = SC.load("manifests", "mesh_story_trace.json")["steps"]
    for s in steps:
        v, fam = s["view"], s["view"]["family"]
        if s["refused"]: state = v["state_after"]
        else: state = next(t["from"] for t in SC.FAM[fam]["transitions"] if t["verb"] == s["chosen"])
        state = state or "none"
        toks = frozenset(s["standing"])
        drawn = SC.draw_items(fam, state, toks, v["atoms"], "community")
        where = f"story step {s['n']}"
        if sorted(d[0] for d in drawn) != sorted(s["queue"]) and "drop_exits" not in SC.MUT and "draw_all" not in SC.MUT:
            errs[2].append(f"{where}: drawn {sorted(d[0] for d in drawn)}, the story served {sorted(s['queue'])}")
        check_items(drawn, fam, state, toks, v["atoms"], "community", where, errs)
    return len(steps)


# ---- the grid -------------------------------------------------------------------------------------------
def stages_of(fam):
    """The stages a family's cells answer: none, and each stage a roles, widens or confirm cell names."""
    out = set()
    for t in SC.FAM[fam]["transitions"]:
        for c in ("roles", "widens", "confirm"):
            out.update((t[c].get("stages") or {}).keys())
    return [{}] + [{"stage": x} for x in sorted(out)]


def run_grid(errs, families=None):
    standings = [frozenset()] + [frozenset([t]) for t in TOKENS] + [frozenset(TOKENS)]
    n = 0
    for fam in families or sorted(SC.FAM):
        for state in STATES:
            for toks in standings:
                if not SC.MUT:
                    door = sorted(t["verb"] for t in STORY.enabled(fam, state, list(toks)))
                    if door != sorted(t["verb"] for t in SC.may(fam, state, toks)):
                        errs[1].append(f"{fam} {state} {sorted(toks)}: may and the story's door differ")
                for atoms in stages_of(fam):
                    for entered_at, scope in PLACES:
                        n += 1
                        check_items(SC.draw_items(fam, state, toks, atoms, scope, entered_at=entered_at), fam, state, toks, atoms,
                                    scope, f"{fam} {state} {sorted(toks)} {atoms} {scope} on {entered_at}", errs, entered_at)
    return n


# ---- generated worlds -----------------------------------------------------------------------------------
def room(admit, remove):
    g = ST.offer("g", "A", ("A", "B"), "duty", "@", "self", cosigners=("B",), room="g")
    rows = [g, R("md", "record", "A", ("g",), room="g", duties=("moderate",))]
    if admit:
        rows += [dict(ST.accept("ac", "C", None, ("g",), scope="member", obj="g"), room="g"),
                 dict(ST.cosign("cb", "B", "w", ("g",)), room="g"),
                 ST.offer("w", "A", "C", "member", "g", "group", ("g", "ac", "cb"), head=("g",), policy="community_invite",
                          content="w", room="g")]
    if admit and remove:
        rows += [dict(ST.cosign("xc", "B", "x", ("w",)), room="g"),
                 ST.unseat("x", "A", "C", "member", "g", "group", ("w", "xc"), head=("w",), policy="community_remove",
                           content="x", room="g")]
    return rows


FACTS = (("count", 3, "wire"), ("holders", 0, "not_sent"), ("window", 86400, "by_rule"))
ACTS = ((), ("withdraw",), ("supersede",), ("recant",), ("withdraw", "supersede"), ("withdraw_subject",))


def worlds():
    for admit, remove in ((False, False), (True, False), (True, True)):
        for fam in FAMILIES:
            for signer in ("A", "C"):
                if signer == "C" and not admit: continue
                for scope in ("community", "self"):
                    for acts in ACTS:
                        for wait in (False, True):
                            rows = room(admit, remove)
                            head = "w" if signer == "C" else "g"
                            rows.append(SC.obj("o", signer, fam, "g", scope, names=(head,), subjects=("C",) if signer == "A" else ("B",),
                                               facts=FACTS, valid_until=100))
                            for i, a in enumerate(acts):
                                by = ("C" if signer == "A" else "B") if a == "withdraw_subject" else signer
                                rows.append(SC.act(f"a{i}", by, "o", a.split("_")[0], fam, "g", scope=scope))
                            if wait:
                                rows.append(SC.obj("p", "B", fam, "g", "community", names=("g", "zz")))
                                rows.append(SC.act("q", signer, "o", "withdraw", fam, "g", names=("p",)))
                            yield (admit, remove, fam, signer, scope, acts, wait), rows


def foreign(rows):
    """Rows the generator adds to test that a row outside a viewer's audience changes nothing drawn."""
    return [SC.obj("f1", "Y", "chat:*", "h", "community", names=("hh",)),          # another room, never founded: waits
            SC.obj("f2", "B", "chat:*", "g", "self"),                              # B's own row at self scope
            dict(ST.offer("h", "Y", ("Y",), "duty", "@", "self", room="h")),       # another room, founded
            SC.obj("f3", "Y", "chat:*", "h", "community", names=("h",))]           # a row in it


def views(rows, viewer, now):
    return SC.screen(rows, viewer, now, SLOTS)


def run_worlds(errs, limit=None, only=None):
    n = 0
    for key, rows in itertools.islice(worlds(), limit):
        n += 1
        S = SC.concluded(rows)
        Q = ST.Seats(S)
        for viewer in VIEWERS:
            if only and viewer not in only: continue
            scr = views(rows, viewer, 0)
            objects, waiting, inert, slots, _ = scr
            where = f"world {key} viewer {viewer}"
            for oid, fam, state, drawn_state, items, facts in objects:
                o = S.by[oid]
                check_items(items, fam, state, SC.standing(viewer, o, Q), o["atoms"], o["scope"], where, errs)
                for f, (name, value, prov) in zip(facts, sorted(o["facts"])):
                    if prov == "not_sent" and f != (name, "not_sent"): errs[5].append(f"{where}: {name} not sent and drawn {f}")
                    if prov != "not_sent" and f != (name, "sent", value): errs[5].append(f"{where}: {name} drawn {f}")
            for fam, entered_at, scope, items in slots:
                toks = frozenset({"self", "registered"}) | (SC.standing(viewer, {"signer": None, "subjects": (), "scope": scope,
                                                                                 "room": RT.ROOM}, Q) if scope != "self" else frozenset())
                check_items(items, fam, "none", toks, {}, scope, where + f" slot {fam} on {entered_at}", errs, entered_at)
            # 6: what waits
            kept = set(S.by)
            for r in rows:
                if r["kind"] in ("obj", "act") and r["id"] not in kept and SC.may_see_waiting(r, viewer, Q):
                    w = [x for x in waiting if x[0] == r["id"]]
                    if len(w) != 1 or w[0][1] != "waiting" or not w[0][2]:
                        errs[6].append(f"{where}: {r['id']} waits and is drawn {w}")
                    if any(x[0] == r["id"] for x in objects): errs[6].append(f"{where}: {r['id']} waits and is drawn as done")
            for wid, st, missing in waiting:
                if wid in kept or st != "waiting": errs[6].append(f"{where}: {wid} drawn {st} as waiting")
            # 4: now is read only against a row's own stated end: past it an admitted object is drawn lapsed, and
            # nothing else on the screen moves
            late = views(rows, viewer, 100)
            lapse = lambda objs: tuple((i, f, s, "lapsed" if s == "admitted" else d, it, fa) for i, f, s, d, it, fa in objs)
            if late != (lapse(objects),) + scr[1:]: errs[4].append(f"{where}: now moved more than a lapsed state")
            # 4: arrival order, and rows outside the audience
            for order in (list(reversed(rows)), rows[1:] + rows[:1]):
                if views(order, viewer, 0) != scr: errs[4].append(f"{where}: another arrival order draws another screen"); break
            for extra in foreign(rows):
                more = rows + [extra]
                T = SC.concluded(more)
                aud = RT.audience(T, "closed")
                if extra["id"] in aud and viewer in aud[extra["id"]]: continue          # inside: it may change the screen
                if extra["id"] not in T.by and SC.may_see_waiting(extra, viewer, ST.Seats(T)): continue
                if views(more, viewer, 0) != scr: errs[4].append(f"{where}: {extra['id']}, outside the audience, changed the screen")
    return n


# ---- writes in flight ------------------------------------------------------------------------------------
FLIGHT_PLACES = (("chat:*", "community", "community"), ("chat:*", "self", "community"), ("chat:*", None, "community"))   # (family, entered_at, scope)


def flights():
    """Every write in flight at a small bound: a place, an outcome, the node's progress answer or none, rows the node
    already admitted or none, what a Stop leaves, a refusal or none (on done), and the person's input since the press."""
    sends = {"body": "filled", "file": "filled"}
    for fam, entered_at, scope in FLIGHT_PLACES:
        for outcome in SC.WRITE_OUTCOMES:
            for progress, sent in itertools.product((None, 40), (None, 30)):
                for admitted in ((), ("r1",)):
                    for on_stop in ("withdraw", "remain"):
                        for refusal in (None, "envelope_too_large"):
                            if refusal and outcome != "done": continue
                            for now in (sends, {"body": "blank", "file": "filled"}):
                                f = SC.press("w1", fam, "attest", scope, entered_at, sends)
                                f.update(outcome=outcome, progress=progress, sent=sent, admitted=admitted, on_stop=on_stop, refusal=refusal)
                                yield f, sends, now


def run_flights(errs):
    n = 0
    for f, sends, now in flights():
        n += 1
        t = next(x for x in SC.FAM[f["family"]]["transitions"] if x["verb"] == f["verb"])
        drawn = SC.screen([], "A", 0, flights=(f,), inputs=now)[4]
        where = f"flight {f['family']} {f['scope']} on {f['entered_at']} {f['outcome']} progress={f['progress']} admitted={f['admitted']} {f['on_stop']} {f['refusal']}"
        if len(drawn) != 1: errs[7].append(f"{where}: drawn {len(drawn)} times"); continue
        _, o, started, sent, prog, stop, result = drawn[0]
        if o != f["outcome"] or o not in SC.WRITE_OUTCOMES: errs[7].append(f"{where}: drawn {o}")
        if started != ("sheet" if test_4513(t, f["scope"], None, f["entered_at"]) else "one_step"):
            errs[7].append(f"{where}: started {started}, CC 4.5.13 at the press gives otherwise")
        if sent != tuple(sorted(sends.items())): errs[7].append(f"{where}: sends {sent}, not what the press drew")
        if o == "pending":
            want = (f["progress"], None if f["sent"] is None else ("sent", f["sent"]))
            if prog != want: errs[7].append(f"{where}: progress {prog}, the node answered {f['progress']} and this device sent {f['sent']}")
            want = (f["on_stop"], f["admitted"]) if f["admitted"] else ("nothing",)
            if stop != ("stop", "one_step", want): errs[7].append(f"{where}: Stop drawn {stop}")
            if result is not None: errs[7].append(f"{where}: a result while pending")
        else:
            if stop is not None: errs[7].append(f"{where}: a Stop after the write ended")
            if prog is not None: errs[7].append(f"{where}: progress after the write ended")
            want = ("no_answer",) if o == "failed" else (("refused", f["refusal"]) if f["refusal"] else ("admitted", f["admitted"]))
            if result != want: errs[7].append(f"{where}: result {result}, the outcome gives {want}")
    # the same write started again while an earlier start is pending: each start is drawn in its own outcome (L6)
    sends = {"body": "filled", "file": "filled"}
    a, b = SC.press("w1", "chat:*", "attest", "community", "community", sends), SC.press("w2", "chat:*", "attest", "community", "community", sends)
    b.update(outcome="done")
    if sorted((d[0], d[1]) for d in SC.screen([], "A", 0, flights=(a, b), inputs=sends)[4]) != [("w1", "pending"), ("w2", "done")]:
        errs[7].append("two starts of one write are not each drawn in their own outcome")
    return n


# ---- writes that sign no row, and stops ------------------------------------------------------------------
ROWLESS = (("CSD-000", "act", False), ("CSD-999", "erase", True))      # (card, write, cannot be undone); not stops


def run_rowless(errs):
    """A write that signs no row and is not a stop is confirmed exactly when it cannot be undone. A stop, signed or not,
    is confirmed as CC 4.5.13 places it: when it can be undone and its control is drawn where the person lands, and
    when it cannot be undone; one step when it can be undone and is reached by navigating, and one step wherever it is
    drawn when its delay can harm a person. A confirmation asks for nothing else."""
    n = 0
    for card, write, irreversible in ROWLESS:
        n += 1
        want = "sheet" if irreversible else "one_step"
        if SC.rowless(card, write, irreversible) != (card, write, want, ()):
            errs[8].append(f"{card} {write}, which signs no row and {'cannot' if irreversible else 'can'} be undone, is not {want}")
    signed = [(f, v) for f, v in (("chat:*", "withdraw"), ("chat:*", "recant"))]
    for reach in ("landing", "navigated"):
        for harms in (False, True):
            for undoable in (True, False):
                n += 1
                got = SC.stop("CSD-000", "stop", undoable, reach, harms)
                want = "one_step" if harms else ("sheet" if (not undoable or reach == "landing") else "one_step")
                if got != ("CSD-000", "stop", want, ()):
                    errs[8].append(f"a stop that {'can' if undoable else 'cannot'} be undone, {reach}, delay_harms={harms}: drawn {got[2]} asking {got[3]}, CC 4.5.13 gives {want} asking nothing")
    for fam, verb in signed:
        t = next(x for x in SC.FAM[fam]["transitions"] if x["verb"] == verb)
        assert not SC.confirm_cell(t, "self", None, "self"), (fam, verb)       # the cell says one step: the stop can be undone
        for reach in ("landing", "navigated"):
            n += 1
            want = "sheet" if reach == "landing" else "one_step"
            if SC.signed_stop(fam, verb, reach) != (fam, verb, want, ()):
                errs[8].append(f"the stop {fam} {verb}, {reach}: drawn {SC.signed_stop(fam, verb, reach)[2]}, CC 4.5.13 places {want}")
    return n


# ---- where a write is entered ---------------------------------------------------------------------------
ROOM_A, ROOM_B, HOUSE = ("community", "a"), ("community", "b"), ("family", "h")
ENTRY_SCOPES = ("self", ROOM_A, ROOM_B, HOUSE)
ENTRY_WRITES = (("chat:*", "attest", {}), ("consent:{kind}", "attest", {}), ("membership:{stage}", "attest", {}),
                ("membership:{stage}", "attest", {"stage": "decline"}), ("chat:*", "withdraw", {}))


def chosen_truth(thing):
    """The reading, written apart from the model: where the thing a share or a forward sends was chosen. `thing` is
    (the scope the card it is chosen on is opened in, or None for a surface opened in no one circle; the row it is
    chosen on, or None). A thing chosen on a row whose pill draws its scope is chosen at that scope. Any other thing is
    chosen at the surface of its card, which is `self` for a surface opened in no one circle."""
    opened_in, row = thing
    if row is not None and row[1]: return row[0]
    return "self" if opened_in is None else opened_in


def entered_truth(surface, on_row, carried, thing, picked):
    """The reading, written apart from the model. A share or a forward is entered where the thing it sends was chosen,
    whatever surface was opened afterwards. A write on a row that draws its scope, sending nothing chosen or entered
    off the row and placed by no picker, is entered at the row's scope. Any other write is entered at the surface of
    its card. A pick never decides it."""
    if thing is not None: return chosen_truth(thing)
    row_entry = on_row is not None and on_row[1] and not carried and picked is None
    return on_row[0] if row_entry else surface


def widens_truth(placed, entered_at):
    """CC 4.5.13: a row placed at `self`, or at the scope of the surface it is entered on, does not widen, and a row
    placed at any other scope does. A scope is the circle and its group."""
    return not (placed == "self" or placed == entered_at)


def entries():
    """Every write at a small bound, by where it is entered (see the module's head). `thing` is None for a write that
    is no share and no forward; else it is where the thing it sends was chosen, before the destination: (the scope the
    card it is chosen on is opened in, or None for a surface opened in no one circle; the row it is chosen on, or
    None)."""
    rows = (None,) + tuple((s, drawn) for s in ENTRY_SCOPES for drawn in (True, False))
    things = (None,) + tuple((o, r) for o in (None,) + ENTRY_SCOPES for r in rows)
    for opened_in in (None,) + ENTRY_SCOPES:                  # None: a surface opened in no one circle
        for on_row in rows:
            for thing in things:
                for carried in ((True,) if thing and on_row else (False, True) if on_row else (False,)):
                    for picked in (None,) + ENTRY_SCOPES:
                        for placed in ((picked,) if picked else ENTRY_SCOPES):
                            yield opened_in, on_row, carried, picked, thing, placed


TO_X, TO_Y = ("addressed", "x"), ("addressed", "y")
COMMONS_SCOPES = ("self", "federation", "species", "biosphere")
PLACED_SCOPES = COMMONS_SCOPES + (TO_X, TO_Y)


def entries_wide():
    """The scopes the first set leaves out, at a small bound: the three scopes of the Commons, and a row addressed to
    one recipient. A card is opened in the person's own space, in the federation circle, on a surface of one recipient
    alone, or in no one circle. The act is off every row, or on a row of each scope a pill can draw whose pill draws it
    or does not. A picker chose each scope, or none. No write here is a share or a forward."""
    rows = (None,) + tuple((s, drawn) for s in COMMONS_SCOPES for drawn in (True, False))
    for opened_in in (None, "self", "federation", TO_X):
        for on_row in rows:
            for carried in ((False, True) if on_row else (False,)):
                for picked in (None,) + PLACED_SCOPES:
                    for placed in ((picked,) if picked else PLACED_SCOPES):
                        yield opened_in, on_row, carried, picked, None, placed


def run_entries(errs):
    """Returns (the writes visited, those of them read by where they are entered). A write drawn wrong goes to
    property 9. A scope read wrong goes to `entered`, apart, so that a break counts as caught only at the draw."""
    n = by_entry = 0
    for opened_in, on_row, carried, picked, thing, placed in itertools.chain(entries(), entries_wide()):
        surface = "self" if opened_in is None else opened_in
        at = entered_truth(surface, on_row, carried, thing, picked)
        where = (f"a write on {'a surface opened in no one circle' if opened_in is None else opened_in}, row {on_row}, "
                 f"carried={carried}, thing chosen on {thing}, picked={picked}, placed at {placed}")
        seen = None if thing is None else (SC.surface_of(thing[0]), thing[1])       # the thing, as the model is given it
        got_at = SC.entered(SC.surface_of(opened_in), on_row, carried, picked, seen)
        if got_at != at: errs["entered"].append(f"{where}: entered at {got_at}, the reading gives {at}")
        for fam, verb, atoms in ENTRY_WRITES:
            n += 1
            t = next(x for x in SC.FAM[fam]["transitions"] if x["verb"] == verb)
            w = t["widens"]
            by_entry += bool(SC.stage_of(w, atoms)) and w.get("when") == "by_scope"
            widens = bool(SC.stage_of(w, atoms)) and (w.get("when") != "by_scope" or widens_truth(placed, at))
            want = "sheet" if widens or not t["undo"]["value"] else "one_step"
            got = SC.entry_item(fam, verb, placed, SC.surface_of(opened_in), on_row, carried, picked, seen, atoms)
            if verb in SC.EXITS and got != "one_step": errs[9].append(f"{where}: the exit {fam} {verb} is not one step")
            elif got != want: errs[9].append(f"{where}: {fam} {verb} {atoms} drawn {got}, CC 4.5.13 gives {want}")
    return n, by_entry


# ---- what a ScopePill draws -----------------------------------------------------------------------------
def run_pills(errs):
    """A pill draws the scope its row is placed at by its own name, and its group. The reading is the row's own
    member: `cohort_scope` is one of seven (CC 2.1), and nothing gives a screen leave to draw one as another."""
    n = 0
    for name in SC.SCOPES:
        for group in (None, "a"):
            n += 1
            got = SC.pill((name, group) if group else name)
            if got != (name, group): errs[10].append(f"a row placed at {name}, group {group}: the pill draws {got}")
    return n


# ---- a read the screen asks again -----------------------------------------------------------------------
READ_ALPHABET = (("ask", None), ("reask", None), ("answer", "populated"), ("answer", "empty"), ("fail", None), ("change", None), ("drop", None))
READ_DEPTH = 6


def read_truth(events):
    """The reading, written apart from the model: what a StateBlock draws after these events, as (the state, the
    instant the answer drawn was read, `freshness`). An ask drops what the read holds, and an ask again keeps it: an
    answer, or a failure, which stays drawn as `error`. With neither held an ask again is an ask. An answer or no
    answer ends a pending ask and is nothing otherwise. A re-read with no answer leaves the held answer stale until a
    re-read is answered. A changed input and a let-go leave nothing held and nothing pending."""
    kind = at = None
    pending = failed = stale = False
    for i, (e, k) in enumerate(events):
        if e == "ask" or (e == "reask" and kind is None and not failed): kind, at, pending, failed, stale = None, None, True, False, False
        elif e == "reask": pending = True
        elif e == "answer" and pending: kind, at, pending, failed, stale = k, i, False, False, False
        elif e == "fail" and pending:
            pending = False
            if kind is None: failed = True
            else: stale = True
        elif e in ("change", "drop"): kind, at, pending, failed, stale = None, None, False, False, False
    if kind is not None: return (kind, at, (at, "the last read failed") if stale else None)
    return ("error" if failed else "loading" if pending else "idle", None, None)


def run_reads(errs):
    """Every sequence of up to READ_DEPTH events on one read, walked depth first so that each prefix is drawn once."""
    n = 0
    stack = [((), SC.read())]
    while stack:
        events, r = stack.pop()
        if events:
            n += 1
            got, want = SC.draw_read(r), read_truth(events)
            if got != want:
                errs[11].append(f"after {' '.join(e if k is None else e + ':' + k for e, k in events)}: drawn {got}, the reading gives {want}")
        if len(events) < READ_DEPTH:
            for e, k in READ_ALPHABET:
                stack.append((events + ((e, k),), SC.read_step(r, e, k, now=len(events))))
    return n


# ---- a write whose refusals a card draws apart -------------------------------------------------------------
REASONS = ("auth.no_local_identity", "auth.token_invalid", "auth.malformed_body")


def run_refusals(errs):
    """A refusal takes the entry of its own reason id where the write lists it, and `other` otherwise. A write that
    lists none has one entry for every refusal."""
    n = 0
    for listed in ((), REASONS[:1], REASONS[:2], (REASONS[1], REASONS[0])):
        for reason in REASONS + (None,):
            n += 1
            want = "refused" if not listed else (reason if reason in listed else "other")
            got = SC.refusal_branch(listed, reason)
            if got != want: errs[12].append(f"a write that lists {listed}, refused with {reason}: takes {got}, the reading gives {want}")
    return n


READ_BREAKS = {b for b, p in BREAKS.items() if p == 11}


def run(breaks=None, limit=None):
    """The property suites with the breaks in `breaks` switched on; returns (counts, errs). The reads are walked with
    no break and with a break of their own property: no other break is read by them."""
    SC.MUT.clear(); SC.MUT.update(breaks or ())
    errs = {**{p: [] for p in PROPERTIES}, "entered": []}
    entries_n, by_entry = run_entries(errs)
    counts = {"rowless": run_rowless(errs), "flights": run_flights(errs), "entries": entries_n, "by_entry": by_entry, "story": run_story(errs),
              "pills": run_pills(errs), "refusals": run_refusals(errs),
              "reads": run_reads(errs) if not breaks or set(breaks) & READ_BREAKS else 0,
              "grid": run_grid(errs, families=list(SC.FAMILIES_FOR_BREAKS) if breaks else None),
              "worlds": run_worlds(errs, limit=limit)}
    SC.MUT.clear()
    return counts, errs


def main():
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    counts, errs = run()
    rows = []
    breach = sum(len(v) for v in errs.values())
    for p in PROPERTIES:
        for e in errs[p][:5]: print(f"  property {p} breached: {e}")
    for e in errs["entered"][:5]: print(f"  property 9 breached, a scope read wrong: {e}")
    for b, p in sorted(BREAKS.items()):
        _, e = run({b}, limit=BREAK_WORLDS)
        caught = len(e[p])
        rows.append((p, b, "caught" if caught else "missed", caught))
    out = ["property\tbreak\tverdict"] + [f"{p}\t{b}\t{v}" for p, b, v, _ in sorted(rows)]
    stated = sorted(f"{r['family']} {t['verb']}" for r in SC.TR["rows"] for t in r["transitions"]
                    if t["undo"].get("stated") and t["undo"]["via"] not in {u["verb"] for u in r["transitions"]})
    out += [f"#\tstory steps\t{counts['story']}", f"#\tgrid views\t{counts['grid']}", f"#\tgenerated worlds\t{counts['worlds']}", f"#\twrites in flight\t{counts['flights']}", f"#\twrites that sign no row\t{counts['rowless']}",
            f"#\twrites by where they are entered\t{counts['entries']}",
            f"#\tof them, writes read by where they are entered (the others are controls)\t{counts['by_entry']}",
            f"#\tpills\t{counts['pills']}", f"#\tsequences of events on a read\t{counts['reads']}", f"#\trefusals\t{counts['refusals']}",
            f"#\tbreaches\t{breach}",
            f"#\tways back the text states that no transition of the table offers (not drawable)\t{len(stated)}"]
    text = "\n".join(out) + "\n"
    print(f"screen: {counts['story']} story steps, {counts['grid']} grid views, {counts['worlds']} generated worlds x "
          f"{len(VIEWERS)} viewers, {counts['flights']} writes in flight, {counts['entries']} writes by where they are entered, "
          f"{counts['pills']} pills, {counts['reads']} sequences of events on a read, {counts['refusals']} refusals; breaches {breach}")
    for p, b, v, n in sorted(rows):
        print(f"  property {p}: break {b:22s} {v} ({n} views)")
    print(f"  measured: {len(stated)} transitions have a way back the text states (CC 2.4.1.1) and no transition of the "
          f"table offers it, so no screen built from the table draws it")
    if "--write" in sys.argv:
        open(EXPECTED, "w").write(text); print("screen: wrote screen_expected.tsv"); return 0
    same = os.path.exists(EXPECTED) and open(EXPECTED).read() == text
    missed = [b for p, b, v, _ in rows if v != "caught"]
    if breach or missed or not same:
        print("screen: BREACH" + (" (a break was not caught: %s)" % missed if missed else "") +
              ("" if same else " (verdicts differ from screen_expected.tsv)"))
        return 1
    print("screen: every property holds, and every break is caught")
    return 0


BREAK_WORLDS = 120
SC.FAMILIES_FOR_BREAKS = FAMILIES + tuple(dict.fromkeys(f for f, *_ in SLOTS)) + ("membership:{stage}",)

if __name__ == "__main__":
    sys.exit(main())
