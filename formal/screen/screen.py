"""
screen.py: A SCREEN IS A FUNCTION OF THE ROWS A NODE HOLDS, THE VIEWER'S KEY AND NOW.

    screen(offered, viewer, now, slots=(), flights=(), inputs=None) -> a frozen, comparable value

The node holds an unsorted set of rows. The kernel keeps what it can (causal_kernel.kept: a row whose named rows
are not all held waits), concludes every kept row against its own past (seat.py for seats, the door below for an
act on an object), and derives the live seats. For one viewer the screen then draws:

  objects   every object row in the viewer's audience (route.audience, the closed rule of CC 5.2), with its state
            and its facts. The state folds the concluded acts on the object (CC 3.5.1: recants outranks withdraws
            outranks supersedes), so it is the same in every arrival order.
  items     on each object, and on each slot the viewer opened (a view of a family with no row yet, state none),
            exactly the transitions `may` admits: those of manifests/transitions.json whose `from` is the state and
            whose roles meet the viewer's standing over the object (CC 4.5.13: the queue is the door run forwards).
            An item carries a ConfirmSheet exactly when the transition's confirm cell holds for the row as it
            would be signed: `when: if_widens` asks whether the row widens, read from where it is entered (CC
            4.5.13): a row placed at `self` or at its `entered_at`, the scope of the surface it is entered on, does
            not widen, a row placed at any other scope does, and a row with no `entered_at` is read by the cell's
            boolean, which never under-states. A cell with `stages` answers a view that knows its stage from it.
  facts     each with the provenance of manifests/choice_item.cddl: `wire` and `by_rule` draw the value, and
            `not_sent` draws that the node did not send it, never a value.
  waiting   every held row the viewer may see that is not kept, drawn as waiting with the rows it waits on (the
            `missing` answer, route.needs), never as refused and never as done (KERNEL.md section 3).
  inert     every kept object or act that concludes nothing, drawn as counting for nothing, never as refused.
  flights   every start of a write in flight the viewer made (manifests/ui_primitives.json `write_outcomes`, laws
            L3, L6, L12 and L13), each in its own one outcome: `pending` with its progress only as the node answered
            it or as this device's count of what it sent, drawn as sent, and its Stop, one step, naming what it leaves; `failed` as no answer, never as a refusal; `done` with the node's answer,
            a refusal drawn as one. How it started (a ConfirmSheet or one step) and what it sends were fixed at the
            press, and nothing the person changes after it moves them.

Standing over an object is read from the rows (seat.py and the row itself, formal/causal_kernel/role_shapes.tsv):
`author` and `subject` off the row, `member` and the four duty scopes from the live seats over the object's room,
`self` over the viewer's own slots, `registered` for every key. Nothing is read from arrival order or an instant;
`now` is read only against a row's own stated end (`valid_until`), which draws the object as lapsed.

  rowless   a write that signs no row (`rowless`), and a stop (`stop`, `signed_stop`): a ConfirmSheet as CC 4.5.13 places it.

  entries   where a write is entered (`surface_of`, `chosen`, `entered`, `entry_item`; CSD/5 L6). A scope is one of
            the seven values of `cohort_scope` (CC 2.1), and its group where the scope has more than one, so a row
            placed in another room widens. The three scopes of the Commons have one audience (CC 5.2) and are three
            scopes, so a row placed at `species` from a surface at `federation` widens. A row addressed to one
            recipient is placed at the signer's `self` and at that recipient (CC 2.1): it widens unless it is entered
            on a surface of that recipient alone. A write whose
            act is drawn on an ItemRow is entered at the scope of that row's item where a ScopePill on the row draws
            that scope, the write sends nothing chosen or entered off the row and no DestinationPicker places it. A
            share or a forward sends a thing chosen before its destination and is entered where that thing was
            chosen: at the scope of an ItemRow whose pill draws it, and otherwise at the surface of the card it was
            chosen on. A destination picked or opened afterwards does not move it. Any other write is entered at the
            surface of its card: the scope the card is opened in, and `self` for a surface opened in no one circle,
            as a list of items of several circles is. A DestinationPicker chooses where a row is placed. Its entry is
            no ItemRow, and a pick never decides where a write is entered.

  pills     what a ScopePill draws (`pill`): the scope the row is placed at, by its own name, and its group.

  reads     a read the screen asks again (`read`, `read_step`, `draw_read`; CSD/5 L3 and L11). `ask` drops what the
            read holds, and `reask` keeps it until a new answer lands: a held answer in its own state, and a failure
            as `error`. A re-read that fails leaves a held answer drawn with `freshness`, which says when that answer
            was read and that the last read failed. `freshness` is drawn exactly from a failed re-read until a re-read
            is answered or the answer is let go.

  refusals  the entry of `on_refused` a refusal takes (`refusal_branch`; CSD/5 L3): the entry of the reason id the
            node sent where the write lists it, and `other` for every other refusal.

MUT names deliberate breaks; formal/screen/check_screen.py switches each on and must see it caught.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "formal", "causal_kernel"))
sys.dont_write_bytecode = True
import causal_kernel as CK  # noqa: E402
import kernel_path  # noqa: E402,F401   the kernel's models, in place (formal/vendor/kernel)
import route as RT          # noqa: E402
import seat as ST           # noqa: E402

K, R = CK.K, CK.row
load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
TR = load("manifests", "transitions.json")
UI = load("manifests", "ui_primitives.json")
GP = load("manifests", "governance_policy.json")
FAM = {r["family"]: r for r in TR["rows"]}
WINDOW = {f["family"]: f.get("window_secs") for f in GP["families"]}       # a Ceremony's numbers come from this table
SCOPES = ("self", "family", "community", "affiliations", "species", "biosphere", "federation")   # CC 2.1: `cohort_scope`
COMMONS = ("species", "biosphere", "federation")                            # CC 5.2: one audience, every node
# CC 4.4.3.12, the order of widening as the text lists it: `self`, `family`, then `community` and `affiliations` side
# by side, then `species`, `biosphere` and `federation`.
WIDTH = {"self": 0, "family": 1, "community": 2, "affiliations": 2, "species": 3, "biosphere": 4, "federation": 5}
EXITS = ("withdraw", "recant")                                              # CC 4.5.13: one step each
DUTY_TOKENS = {d: d for d in ST.DUTIES}                                     # a duty scope is the role token of its name
MUT = set()

# what the screen draws a state as, from the manifest's closed list (ui_primitives.json `states`)
DRAWN = {"admitted": "populated", "withdrawn": "gone", "recanted": "gone", "superseded": "gone",
         "waiting": "waiting", "lapsed": "lapsed", "inert": None}
NOT_SURFACED = UI.get("not_surfaced", {})                                   # (family verb) -> reason; the manifest has none


# ---- the door ------------------------------------------------------------------------------------------
def stage_of(cell, atoms):
    return (cell.get("stages") or {}).get((atoms or {}).get("stage"), cell["value"])


def _lock_table():
    out = {}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "derivation", "lock_reach.tsv")
    for line in open(path).read().split("\n"):
        if line and not line.startswith("#") and not line.startswith("family\t"):
            c = line.split("\t"); out[c[0]] = (c[1], c[2])
    return out


LOCK = _lock_table()


def lock_stops(family, verb, standing, atoms):
    """Whether a community with no duty holder stops this act (CC 4.5.13, formal/derivation/lock_reach.tsv).
    A person's withdrawal of their own row is never stopped."""
    if verb in ("withdraw", "recant") and "author" in standing: return False
    answer, basis = LOCK[family]
    if answer == "by_act":
        acts = dict(part.split("=", 1) for part in basis.split("; "))
        act = (atoms or {}).get("act") or (atoms or {}).get("stage")
        act = {"acceptance": "acceptance of an admission"}.get(act, act)
        answer = acts.get(act, acts.get("any other label"))
    return answer in ("door", "stopped")


def may(family, state, standing, atoms=None):
    """The transitions the door admits for this standing in this state (CC 4.5.13, formal/event_lifecycle).
    A view whose atoms say the room is locked is offered nothing the lock stops."""
    out = []
    for t in FAM.get(family, {}).get("transitions", ()):
        if t["from"] != state: continue
        if (atoms or {}).get("locked") and "ignore_lock" not in MUT and lock_stops(family, t["verb"], standing, atoms): continue
        need = stage_of(t["roles"], atoms)
        if not need: continue
        if "not_subject" in t["roles"].get("conditions", []) and "subject" in standing: continue
        if any(r in need for r in standing) or ("registered" in need and standing): out.append(t)
    return out


def circle_of(scope):
    """A scope is one of the seven values of `cohort_scope`, and its group where the scope has more than one, written
    `(scope, group)`. `self` and the scopes of the Commons are written by their name alone. The story, the grid and the
    generated worlds write every scope by its name alone; the entry worlds write a room and a household with its group.
    The two forms are never compared with each other. A row addressed to one recipient is written `("addressed",
    recipient)`: it states `self`, it is placed at the signer's `self` and at that recipient (CC 2.1), and for widening
    it is read at the recipient."""
    return scope[0] if isinstance(scope, tuple) else scope


def one_commons(scope):
    """The break `commons_one_scope`: the three scopes of the Commons read as one."""
    return "federation" if scope is not None and circle_of(scope) in COMMONS else scope


def widens_at(t, scope, prior=None, entered_at=None, atoms=None):
    """Does the row this transition signs widen, placed at `scope` from a surface at `entered_at` and replacing a row
    at `prior`? CC 4.5.13: widening is read from where a row is entered; with no `entered_at` the boolean is read. Two
    scopes are the same when their circle and their group are, so a row placed in another room of one circle widens.
    `by_scope_change` compares the scopes' names alone, as the manifest's `_meta.widens_when` reads it: wider than the
    row it replaces, in the order of widening (`WIDTH`)."""
    w = t["widens"]
    if not stage_of(w, atoms): return False
    if w.get("when") == "by_scope": return entered_at is None or not (circle_of(scope) == "self" or scope == entered_at)
    if w.get("when") == "by_scope_change": return prior is not None and WIDTH[circle_of(scope)] > WIDTH[circle_of(prior)]
    return True


def confirm_cell(t, scope, prior=None, entered_at=None, atoms=None):
    """The lookup: the confirm cell at the view's stage, narrowed by its `when` for the row as signed (L6)."""
    c = t["confirm"]
    if not (c["value"] if "confirm_ignores_stage" in MUT else stage_of(c, atoms)): return False
    if "widens_from_self" in MUT: entered_at = "self"
    if "undeclared_as_own" in MUT and entered_at is None: entered_at = scope
    if "group_ignored" in MUT: scope, entered_at = circle_of(scope), (None if entered_at is None else circle_of(entered_at))
    if "commons_one_scope" in MUT: scope, entered_at = one_commons(scope), one_commons(entered_at)
    if "addressed_as_self" in MUT and circle_of(scope) == "addressed": scope = "self"
    if c.get("when") == "if_widens" and "confirm_ignores_when" not in MUT: return widens_at(t, scope, prior, entered_at, atoms)
    return True


# ---- the kernel's rule for objects and acts --------------------------------------------------------------
def obj(id, signer, family, room, scope="community", names=(), subjects=(), facts=(), valid_until=None, atoms=None):
    """A row of `family`; `facts` is a tuple of (name, value, provenance)."""
    return R(id, "obj", signer, tuple(names), family=family, room=room, scope=scope, subjects=tuple(subjects),
             facts=tuple(facts), valid_until=valid_until, atoms=dict(atoms or {}))


def act(id, signer, target, verb, family, room, names=(), scope=None):
    return R(id, "act", signer, (target,) + tuple(n for n in names if n != target), family=family, room=room,
             target=target, verb=verb, scope=scope)


def room_of(o):
    return o["room"] if o["scope"] != "self" else ("self", o["signer"])


def standing(viewer, o, Q):
    """The role tokens the held rows give `viewer` over object row `o` (Q: the live seats)."""
    toks = {"registered"}
    if viewer == o["signer"]: toks.add("author")
    if viewer in o["subjects"]: toks.add("subject")
    if o["scope"] != "self":
        if Q.stands(viewer, "member", o["room"]): toks.add("member")
        for d, tok in DUTY_TOKENS.items():
            if Q.stands(viewer, d, o["room"]): toks.add(tok)
    return frozenset(toks)


def state_of(o, acts):
    """CC 3.5.1: recants outranks withdraws outranks supersedes; one named party's withdrawal is enough (CC 2.4.1.1)."""
    if "first_held" in MUT and acts:
        return {"recant": "recanted", "withdraw": "withdrawn", "supersede": "superseded"}[acts[0]["verb"]]
    verbs = {a["verb"] for a in acts}
    for v, s in (("recant", "recanted"), ("withdraw", "withdrawn"), ("supersede", "superseded")):
        if v in verbs: return s
    return "admitted"


def rule(r, P, past):
    k = r["kind"]
    if k == "obj":
        if r["scope"] == "self": return True
        return r["signer"] in ST.members_at(P, past, r["room"], r["names"][:1] or (r["id"],)) if r["names"] else False
    if k == "act":
        o = next((q for q in P if q["id"] == r["target"]), None)
        if o is None or o["kind"] != "obj": return False
        Q = ST.Seats(CK.State(P, {q["id"]: True for q in P}))
        st = state_of(o, [a for a in P if a["kind"] == "act" and a["target"] == o["id"]])
        return any(t["verb"] == r["verb"] for t in may(o["family"], st, standing(r["signer"], o, Q), o["atoms"]))
    return ST.seat_rule(r, P, past)


def concluded(offered):
    return CK.concluded(CK.kept(offered), rule)


# ---- the screen ----------------------------------------------------------------------------------------
def item(t, scope, atoms=None, prior=None, entered_at=None):
    """One item: the verb, the state it reaches, a ConfirmSheet or one step, and the Ceremony it runs under (the
    policy row of the transition, or of its stage, with that row's window from the governance policy table)."""
    exit_ = t["verb"] in EXITS
    sheet = confirm_cell(t, scope, prior, entered_at, atoms)
    if "confirm_exit" in MUT and exit_: sheet = True
    if "confirm_none" in MUT: sheet = False
    pol = stage_of(t["policy"], atoms)
    return (t["verb"], t["to"], "sheet" if sheet else "one_step", pol["policy"], tuple((r, WINDOW.get(r)) for r in pol["rows"]))


def draw_items(family, state, toks, atoms, scope, prior=None, entered_at=None):
    if "draw_all" in MUT:
        ts = [t for t in FAM.get(family, {}).get("transitions", ()) if t["from"] == state]
    else:
        ts = may(family, state, toks, atoms)
    if "drop_exits" in MUT: ts = [t for t in ts if t["verb"] not in EXITS]
    return tuple(sorted(item(t, scope, atoms, prior, entered_at) for t in ts))


def draw_fact(name, value, prov):
    if prov == "not_sent" and "not_sent_as_value" not in MUT: return (name, "not_sent")
    return (name, "sent", value)


def screen(offered, viewer, now, slots=(), flights=(), inputs=None):
    S = concluded(offered)
    Q = ST.Seats(S)
    aud = RT.audience(S, "closed")
    sees = lambda i: viewer in aud[i] or "ignore_audience" in MUT
    kept = set(S.by)
    objects, inert = [], []
    for o in S.rows:
        if o["kind"] != "obj" or not sees(o["id"]):
            continue
        if not S.C.get(o["id"]):
            inert.append((o["id"], "counts for nothing")); continue
        acts = [a for a in S.Cs if a["kind"] == "act" and a["target"] == o["id"]]
        st = state_of(o, acts)
        toks = standing(viewer, o, Q)
        lapsed = o["valid_until"] is not None and now >= o["valid_until"]
        objects.append((o["id"], o["family"], st, DRAWN["lapsed" if lapsed and st == "admitted" else st],
                        draw_items(o["family"], st, toks, o["atoms"], o["scope"]),
                        tuple(sorted(draw_fact(*f) for f in o["facts"]))))
    for a in S.rows:
        if a["kind"] == "act" and not S.C.get(a["id"]) and sees(a["id"]):
            inert.append((a["id"], "counts for nothing"))
    waiting = []
    for r in offered:
        if r["id"] in kept or r["kind"] not in ("obj", "act"): continue
        if not may_see_waiting(r, viewer, Q): continue
        missing = waits_on(r, offered, kept)
        if "waiting_as_refused" in MUT: waiting.append((r["id"], "refused", ())); continue
        if "waiting_as_done" in MUT: waiting.append((r["id"], "populated", ())); continue
        if "waiting_unnamed" in MUT: missing = ()
        waiting.append((r["id"], "waiting", missing))
    drawn_slots = []
    for family, entered_at, scope in slots:     # a slot is opened on a surface, and its row is placed at `scope`
        toks = frozenset({"self", "registered"}) | (standing(viewer, {"signer": None, "subjects": (), "scope": scope,
                                                                      "room": RT.ROOM}, Q) if scope != "self" else frozenset())
        drawn_slots.append((family, entered_at, scope, draw_items(family, "none", toks, {}, scope, entered_at=entered_at)))
    drawn_flights = tuple(sorted(draw_flight(f, inputs or {}) for f in flights))
    return (tuple(sorted(objects)), tuple(sorted(waiting)), tuple(sorted(inert)), tuple(sorted(drawn_slots)), drawn_flights)


# ---- writes in flight (CSD/5 draft 4) ---------------------------------------------------------------------
WRITE_OUTCOMES = tuple(UI["write_outcomes"])                                # pending, failed, done


def press(id, family, verb, scope, entered_at, sends, atoms=None):
    """The press that starts a write in flight: L6 and L12 are decided here and never again. It fixes whether the write
    starts from a ConfirmSheet (the confirm cell for the row as it is placed, from the surface it is entered on) and
    every value it will send. Each start is its own press with its own outcome, `pending` until the node answers or
    nothing does; `progress` is the node's answer and `sent` this device's own count of what it sent."""
    t = next(x for x in FAM[family]["transitions"] if x["verb"] == verb)
    return {"id": id, "family": family, "verb": verb, "scope": scope, "entered_at": entered_at, "atoms": dict(atoms or {}),
            "started": "sheet" if confirm_cell(t, scope, None, entered_at, atoms) else "one_step",
            "sends": tuple(sorted(sends.items())), "outcome": "pending", "progress": None, "sent": None, "admitted": (),
            "on_stop": "withdraw", "refusal": None}


def draw_flight(f, inputs):
    """One start of a write in flight as drawn: (id, outcome, how it started, what it sends, progress, Stop, result).
    Progress is (the node's number, this device's count drawn as sent)."""
    sends = tuple(sorted(inputs.items())) if "resend_at_answer" in MUT else f["sends"]
    o, prog, stop, result = f["outcome"], None, None, None
    if o == "pending":
        node = f["progress"]                                                 # None: the node has not said; drawn as a dash
        if node is None and "progress_unanswered" in MUT: node = 0
        sent = None if f["sent"] is None else ("sent", f["sent"])
        if sent and node is None and "sent_as_received" in MUT: node, sent = f["sent"], None
        prog = (node, sent)
        held = f["admitted"]
        leaves = (f["on_stop"], held) if held and "stop_unnamed" not in MUT else ("nothing",)
        stop = ("stop", "sheet" if "stop_confirmed" in MUT else "one_step", leaves)
    else:
        if "stop_after_end" in MUT: stop = ("stop", "one_step", ("nothing",))
        if "progress_after_end" in MUT: prog = (f["progress"], None)
        if o == "failed":
            result = ("refused", None) if "failed_as_refused" in MUT else ("no_answer",)
        else:
            result = ("refused", f["refusal"]) if f["refusal"] else ("admitted", f["admitted"])
    return (f["id"], o, f["started"], sends, prog, stop, result)


# ---- a write that signs no row, and a stop (CSD/5 L6, CC 4.5.13) -----------------------------------------
def rowless(card, write, cannot_be_undone=False):
    """A write that signs no row, and is not a stop, has no family and so no cell of manifests/transitions.json. It is
    confirmed when it cannot be undone (`way_back: none` on the card), as an erasure of the person's own data cannot,
    and takes one step otherwise. Drawn as (card, write, a ConfirmSheet or one step, what the confirmation asks)."""
    sheet = cannot_be_undone
    if "rowless_undoable_confirmed" in MUT and not cannot_be_undone: sheet = True
    if "rowless_irreversible_unconfirmed" in MUT and cannot_be_undone: sheet = False
    return (card, write, "sheet" if sheet else "one_step", ())


def stop(card, write, can_be_undone, reach, delay_harms=False):
    """A stop, signed or not (CC 4.5.13, "One step, or a confirmation"). The cell does not change: the draw reads the cell
    (`can_be_undone`) and where the control is drawn (`reach`: `landing` is a surface the person reaches without choosing
    to go to it, `navigated` is not). A stop that can be undone is confirmed on a landing surface and is one step when
    navigated to; a stop whose delay can harm a person is one step wherever it is drawn; a stop that cannot be undone and
    does not declare that is confirmed. The confirmation is one more step and asks for nothing else."""
    sheet = (not can_be_undone) or reach == "landing"
    if delay_harms: sheet = False
    if "landing_stop_unconfirmed" in MUT and can_be_undone and reach == "landing" and not delay_harms: sheet = False
    if "navigated_stop_confirmed" in MUT and can_be_undone and reach == "navigated": sheet = True
    if "harmful_delay_stop_confirmed" in MUT and delay_harms: sheet = True
    asks = ("a reason",) if sheet and "stop_confirm_asks_more" in MUT else ()
    return (card, write, "sheet" if sheet else "one_step", asks)


def signed_stop(family, verb, reach, delay_harms=False, scope="self", entered_at="self"):
    """A stop that signs a row: the cell says whether the row alone is confirmed, and `stop` adds the placement."""
    t = next(x for x in FAM[family]["transitions"] if x["verb"] == verb)
    return stop(family, verb, not confirm_cell(t, scope, None, entered_at), reach, delay_harms)


# ---- where a write is entered (CC 4.5.13, CSD/5 L6) -------------------------------------------------------
def surface_of(opened_in=None):
    """The scope a write is entered at on a card's surface. A card opened in one scope (a room, a household, the
    person's own circle) is a surface at that scope. A surface opened in no one circle, as a list of items of several
    circles is, has none of its own, and a write entered on it says `entered_at: self`: a row placed from it widens
    unless it is placed at `self` (CC 4.5.13: "A row placed at any other scope but `self` widens")."""
    if opened_in is not None: return opened_in
    return None if "list_as_undeclared" in MUT else "self"


def chosen(surface, on_row=None):
    """The scope a thing is chosen at, for a share or a forward. `surface` is the scope of the surface of the card it
    is chosen on, and `on_row` the ItemRow it is chosen on, as (the scope of that row's item, whether a ScopePill on
    the row draws that scope), or None for a thing chosen off every row. A thing chosen on a row whose pill draws its
    scope is chosen at that scope, and any other thing at the surface of its card."""
    if on_row is not None:
        scope, drawn = on_row
        if drawn or "row_entry_undrawn" in MUT: return scope
    return surface


def entered(surface, on_row=None, carried=False, picked=None, thing=None):
    """The scope a write is entered at. `surface` is the scope of the surface of the card the write is drawn on.
    `on_row` is the ItemRow its act is drawn on, as (the scope of that row's item, whether a ScopePill on the row
    draws that scope), or None for an act off every row. `carried` says that the write sends something chosen or
    entered off that row. `picked` is the scope a DestinationPicker chose: it is where the row is placed, it never
    decides where the write is entered, and a write that a picker places is not entered on a row. `thing` is None
    when the write is no share and no forward; else it is where the thing it sends was chosen before its destination
    was picked or opened, as the two arguments of `chosen`."""
    if picked is not None and "pick_as_entry" in MUT: return picked
    if thing is not None and "opened_as_entry" not in MUT: return chosen(*thing)
    if on_row is not None:
        scope, drawn = on_row
        off_row = carried or picked is not None
        if (drawn or "row_entry_undrawn" in MUT) and (not off_row or "carried_as_row_entry" in MUT): return scope
    return surface


def entry_item(family, verb, placed, surface, on_row=None, carried=False, picked=None, thing=None, atoms=None):
    """One write as drawn, a ConfirmSheet or one step: its row is placed at `placed` (the scope a picker chose, where
    one did) and entered where `entered` reads."""
    t = next(x for x in FAM[family]["transitions"] if x["verb"] == verb)
    return item(t, placed, atoms, None, entered(surface, on_row, carried, picked, thing))[2]


# ---- what a ScopePill draws (CSD/5 draft 8, L6) -----------------------------------------------------------
def pill(scope):
    """What a ScopePill draws for a row placed at `scope`: (the scope's name, its group or None). The name is the
    row's own `cohort_scope`, one of the seven of CC 2.1. The three scopes of the Commons have one audience (CC 5.2)
    and are three scopes still, so each is drawn by its own name and never as a grouping."""
    name, group = scope if isinstance(scope, tuple) else (scope, None)
    if "pill_folds_commons" in MUT and name in COMMONS: name = "federation"
    return (name, group)


# ---- a read the screen asks again (CSD/5 draft 8, L3 and L11) ---------------------------------------------
READ_EVENTS = ("ask", "reask", "answer", "fail", "change", "drop")


def read():
    """A read nobody has asked: no answer held, nothing pending. `held` is (the kind of the answer, the instant it was
    read). `failed` says that an ask with no answer held got none. `stale` says that the last re-read of the held
    answer got none."""
    return {"held": None, "pending": False, "failed": False, "stale": False}


def read_step(r, event, kind=None, now=None):
    """One event on a read. `ask` drops what the read holds first. `reask` asks again over the same inputs and keeps
    what the read holds, an answer or a failure, until a new answer lands; with neither held it is `ask`. `answer`
    and `fail` end a pending ask and are nothing otherwise. `change` is an input the answer was taken over getting
    another value (L11), and `drop` lets go of the read: either leaves nothing held and nothing pending, so an answer
    for the older question is never drawn."""
    r = dict(r)
    if event == "ask" or (event == "reask" and r["held"] is None and not r["failed"]):
        r.update(held=None, pending=True, failed=False, stale=False)
    elif event == "reask":
        r["pending"] = True
    elif event == "answer" and r["pending"]:
        r.update(held=(kind, now), pending=False, failed=False)
        if "freshness_kept" not in MUT: r["stale"] = False
    elif event == "fail" and r["pending"]:
        r["pending"] = False
        if r["held"] is None: r["failed"] = True
        else: r["stale"] = True
    elif event in ("change", "drop"):
        r.update(held=None, pending=False, failed=False, stale=False)
    return r


def draw_read(r):
    """A read as its StateBlock draws it: (the state, the instant the answer drawn was read, `freshness`). A held
    answer is drawn in its own state, whether or not a re-read is pending, and `loading` and `error` are drawn only
    with no answer held (L3). A failure stays drawn as `error` while the read is asked again, and `loading` is drawn
    only for an ask that holds nothing. `freshness` is drawn exactly while the held answer is stale: it says when that
    answer was read and that the last read failed."""
    if r["pending"] and "reread_as_loading" in MUT: return ("loading", None, None)
    if r["held"] is not None:
        kind, at = r["held"]
        fresh = (at, "the last read failed") if r["stale"] and "stale_unmarked" not in MUT else None
        return (kind, at, fresh)
    return ("error" if r["failed"] else "loading" if r["pending"] else "idle", None, None)


# ---- a write whose refusals a card draws apart (CSD/5 draft 8, L3) ----------------------------------------
def refusal_branch(listed, reason):
    """The entry of `on_refused` that a refusal takes. A write MAY list the reason ids it draws apart (`refusals:`),
    and its `on_refused` then has one entry for each listed id and one `other`. A refusal that carries a listed id
    takes that id's entry. Every other refusal takes `other`, one that carries no id included. A write that lists
    none has the one entry `refused`."""
    if not listed: return "refused"
    if "refusal_remedy_crossed" in MUT: return listed[0]
    return reason if reason in listed else "other"


def waits_on(r, offered, kept):
    """The rows r names that are not held, through every held row it names that waits in turn (route.needs)."""
    by = {q["id"]: q for q in offered}
    out, todo, seen = set(), list(r["names"]), set()
    while todo:
        n = todo.pop()
        if n in seen: continue
        seen.add(n)
        if n not in by: out.add(n)
        elif n not in kept: todo.extend(by[n]["names"])
    return tuple(sorted(RT.needs(out, kept)))


def may_see_waiting(r, viewer, Q):
    """A row that waits is not concluded, so its audience is its own: its signer, the keys it names as subjects, and
    the members of its room under the seats held now."""
    if viewer == r["signer"] or viewer in r.get("subjects", ()): return True
    return r.get("room") is not None and Q.stands(viewer, "member", r["room"])
