# CSD-095 — Changes to your devices (the self-key roster's held changes)

**CSD**: CSD-095 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: CIRISServer#794 (CC 3.3.6.3), in CIRISServer#802 (`feat/multi-device-csd4`). The rule, the rows and the executor are persist's (`self_roster`, CIRISPersist v59.0.0)
**Pairs with**: CSD-094 (Approve a new device: on a 0.5.x node, from two devices its approval IS an add proposal; on 0.6 it is not, §3.1) · CSD-037 (My keys: the revoke on the roster IS an evict proposal) · CSD-093 (the new device, which waits while the add is held)
**Flow**: unwritten. The quorum path (three keys) can be driven; the lone path cannot until persist's `W_self` seam ships (CIRISPersist#1111, §5). The server QA runs it on T10, three tests (§5)
**Card**: `ui/screens/SelfRosterCard.kt` (`SelfRosterCard`, `RosterTags`), placed on `ui/screens/IdentityManagementScreen.kt` directly below the Approve card; `viewmodels/SelfRosterViewModel.kt`; wire `api/SelfRosterApi.kt` + `CIRISApiClient.{getRosterProposals,answerRosterProposal}`; shapes `models/federation/SelfRoster.kt`; tests `SelfRosterViewModelTest` (commonTest), `SelfRosterWireTest`, `RosterHeldWireTest.aHeldApprovalAnswers202AndIsHeldNotApproved` (desktopTest)

```yaml csd:stage
stage: sketched
day_one: true
owner: CIRISClient
```

`sketched`, not `building`: every §3 row is wired and wire-tested against an
in-test node shaped from the handlers, but no run has driven it against a real
node yet. **On a 0.6 node (edition 2) the three roster routes are mounted but not
built: 0.6: pending (CIRISServer / CIRISPersist)** (§3.1, read from source, not
observed). On edition 2 the card calls nothing, polls nothing and draws one
not-yet line. Where the screen differs from this card, `csd:code_gaps` says so.

## 1. Mission (why)

**When a person has two or more devices, adding a device or removing one is a
change their other devices answer. On any device that did not propose the
change, the person sees what is proposed, who proposed it, how many signatures
it has of how many, how it can still take effect, who objected, and can agree
or object. Each answer is this device's own signed row.**

Serves **Integrity** through CC 3.3.6.3: from a roster of two or more keys, a
change to the self's own keys is a PROPOSAL (persist holds it in
`federation_self_roster_not_landed`) decided by the shared two-path function.
A strict majority of the live roster lands it at once; otherwise it lands by
itself after the node's window (`w_self_secs`, `W_self`) unless the other keys object
(CIRISServer#802, `src/self_devices.rs:1405-1414` there). A stolen device alone cannot add a key to
the person or remove their other devices quietly. The person's other devices
see it here and can stop it.

The answer is signed on the node by this device's pen. A joined device's
roster key (`<fedID>-<fp>`) signs as the fedID (CIRISServer#793,
CIRISServer#802 `src/self_devices.rs:1469-1477`), as a `scores` row to the fedID at
`federation` scope, ±1 (`:1514-1521`). It is federation-scoped because every
node holding the self decides landing from the answers it holds. If the
answer stayed on the person's own devices, the canonical node could land by
the lone path a change the devices had refused (`:1471-1476`).

**#793 in this client.** Nothing in the client treats only the first device as
the owner: `IdentityManagementViewModel.load`
takes the identity from `owned-nodes.owner` (the fedID, the same on every
device), and no action is gated on the node key equalling the owner. A joined
device gets this card and its answers like any other.

## 2. Surface (what)

```yaml csd:surface
surface: identity-management
screen: IdentityManagement
```

**Where it lives, decided by routes.** No other card calls `/v1/self/roster/*`,
so it is not a duplicate. Its proposals are made by two
existing controls, and it sits beside them on My keys
(`btn_my_things -> nav_instrument_devices_keys -> nav_epistemic_identity_management`):
CSD-094's Approve, and CSD-037's revoke on the roster. Neither control gets a
new route. When the roster holds the change, the approval or the revoke IS the
proposal (`:1413-1414`).

**The list.** One row per change the node holds open (`self_roster_row_<id>`):

* What changes: "Add Tablet" / "Add a new device" / "Remove Old laptop". A
  device is named by its roster label, then by the name this device gave it
  when approving, then by the short key.
* "Proposed by …", named the same way.
* "Signatures: N of M". N is the proposer plus the live approvers. M is N plus
  `needs` while pending, otherwise a strict majority of the roster.
* How it can still take effect. Pending: "Needs n more agreement from your
  other devices." plus either "If none of your devices objects, it takes effect
  by itself at <local time>" (`earliest_lone_at`) or "It can no longer take
  effect by itself…" (`earliest_lone_at: null`). Landing: by quorum, or by the
  lone path. Refused or cancelled: the reason in plain words (§2 fields).
* "Objected: …" when any key objected.
* **Agree** / **Object**, each behind a ConfirmSheet whose three facts are
  Change, Proposed by and What your answer does. On a change THIS device
  proposed, there are no buttons. The row says "This device proposed this
  change, so another of your devices answers it." (`text_self_roster_own_<id>`).

**Which changes are this device's.** The node knows: it compares the answering
pen to the proposer (`:1506-1513`). The client learns it three ways: a held
approval names its `proposal_id` (202, 0.5.x only); a held revoke names its
target, which makes the one pending evict of that target this device's; and a 409
`self.roster_own_proposal` that the node sent back. The node still refuses
anything the client missed, and the refusal renders by id. Each device answers a change once. After this device answers, Agree and Object
are off for that change, with the reason "This device has answered this change."
(`mobile.roster_already_answered`), drawn only then. **Open (CIRISConstitution):**
whether an answer can be changed (the table has `withdraw` and `supersede` on this
family, and neither the node nor this card offers them). **Open (coordinator):**
`answered` is this session's memory; whether the client can tell from `approvers`
and `objectors` that its own roster key already answered, after a restart, needs
the client to know its own roster key id.

**History.** A change that leaves the open set while the card watches is kept
under "No longer waiting", with how it ended. The roster that follows decides
this: an added key on it, or an evicted key off it, is "done". Otherwise the
change's last decision gives the cancel or refusal reason. With no such
decision it reads "no longer waiting, and your devices do not show it, so it
was cancelled or withdrawn". A CLOSED entry is looked at again on every read and becomes "done" once the roster shows it: the roster can lag the open set by a moment (T10 on #802). The node's settle row is not on this route, so the
client never claims more than this.

**Polling.** The card reads every 5 s while a change is pending and every 30 s
otherwise. It stops for good on a too-old node. It never reads while an answer
is in flight: `refresh()` stands down, a read already out is joined rather
than raced, and a read that started before an answer is discarded rather than
painted over it (the epoch). The answer re-reads once, after itself.

**The badge.** Devices & keys (the My things row, the rail row) and the My
Identity row under it carry a count of the pending changes this device can
still answer: not proposed here, not answered here (`badge_nav_instrument_devices_keys`,
`badge_nav_epistemic_identity_management`). It is as fresh as the last read,
and opening My things reads again.

**A held release (CSD-037, CSD-133).** Releasing a device, or evicting it, with two or
more roster keys is an evict proposal like any other. The row reads "Remove
{device}" with the same Agree / Object. While it is held, the device is still
yours. When the change lands, the answer and the proposals read carry
`released_nodes` (in the handler's answer on the 0.6 tree, `src/self_devices.rs:1427-1436`
and `:1529-1537`, never reached while 0.6 answers 503 (§3.1); the unreleased
`feat/release-by-roster-quorum` on 0.5): the nodes whose
owner-binding your devices withdrew. The history entry for such a change then
says so: "{device} will erase itself and return as a new node" (what a released
node does, `src/device_release.rs`). **The code does not read `released_nodes`
yet** (`csd:code_gaps`, `released-nodes-unread`). **Open (CIRISServer):** whether a
row of the proposals list says that its target is one of the person's nodes, so
a confirm could say "erases itself" before the change lands. Nothing in
`standing_view` says it today.

**The held approval (CSD-094), 0.5.x only.** A 202 `{held: true}` answers "Held: adding
Tablet is a proposal your other devices must agree to…", then "Held: another of your
devices must agree, or it takes effect after 24 hours unless one of them
objects." (`text_approve_device_held_window`). A "See changes to your devices"
button (`btn_approve_device_held_roster`) scrolls to this card. The new
device's waiting screen (CSD-093) says that a held addition can take up to a
day, that the new device stops asking after 15 minutes, and that if it is
added later the person sends a new request from there (`text_add_device_held_note`).
**On a 0.6 node the add-device approval is a different route that this
card does not read** (CSD-094 §3): nothing there names a roster proposal, and no 0.6
route is known to propose an add (§3.1).

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:roster_change_kind
    use: display-only
    type: "enum[add,evict]"
    example: add
    renders: "'Add Tablet' / 'Add a new device' / 'Remove Old laptop' — the kind and the target, the target by roster label, else the name this device approved it under, else the short key"
    tag: "text_self_roster_kind_*"
  - ceg: x_private:roster_change_signatures
    use: display-only
    type: string
    example: "1/2"
    renders: "'Signatures: 1 of 2' — the proposer plus live approvers, of that plus `needs` (pending) or a strict majority of the roster"
    tag: "text_self_roster_signatures_*"
  - ceg: x_private:roster_change_path
    use: display-only
    type: "enum[pending:lone_open,pending:lone_closed,lands:quorum,lands:lone,refused:*,cancelled:*]"
    example: "pending:lone_open"
    renders: "'Needs 1 more agreement from your other devices. If none of your devices objects, it takes effect by itself at 2026-10-21 10:00.' / '…It can no longer take effect by itself…' / 'Your devices agreed. It takes effect now.' / 'None of your devices objected in time…' / 'Refused: <reason>' / 'Cancelled: <reason>'"
    tag: "text_self_roster_path_*"
  - ceg: x_private:roster_refusal_reason
    use: display-only
    type: "enum[proposer_not_on_roster,target_already_on_roster,target_not_on_roster,proposer_is_target,proposer_has_open_proposal,target_has_open_proposal]"
    example: target_has_open_proposal
    renders: "each in plain words (mobile.roster_refused_<token>): no longer one of your devices / already one of yours / no longer one of yours / cannot propose removing itself / an earlier change from it is decided first / an earlier change for the same device is waiting"
    tag: "text_self_roster_path_*"
  - ceg: x_private:roster_cancel_reason
    use: display-only
    type: "enum[cancel_reached,below_floor,no_reverse_path,target_spoke]"
    example: cancel_reached
    renders: "each in plain words (mobile.roster_cancelled_<token>): enough devices objected / too few devices remained / time ran out without enough agreement / the device it would remove was still in use"
    tag: "text_self_roster_path_*"
  - ceg: x_private:roster_change_objectors
    use: display-only
    type: int
    example: 1
    renders: "'Objected: Old laptop' — the objecting keys, named as above"
    tag: "text_self_roster_objectors_*"
  - ceg: x_private:roster_answer_assent
    use: emit
    type: bool
    example: true
    renders: "'Agree' (`btn_self_roster_assent_<id>`) → ConfirmSheet (`confirm_roster_answer`) → `POST …/{id}/assent`. 'Your agreement is signed.' plus 'Signed answer: <attestation id>' — the receipt of the `scores` row the node wrote (`text_self_roster_receipt`)"
    tag: text_self_roster_answer_outcome
    assert:
      one_of: {text_self_roster_answer_outcome: ["assent", "assent:settled", "object", "object:settled"]}
  - ceg: x_private:roster_answer_object
    use: emit
    type: bool
    example: true
    renders: "'Object' (`btn_self_roster_object_<id>`), destructive, → the same sheet → `POST …/{id}/object`. 'Your objection is signed.'"
    tag: "btn_self_roster_object_*"
  - ceg: x_private:refusal_reason_id
    use: display-only
    type: "enum[self.roster_proposal_unknown,self.roster_own_proposal,self.owner_session_required,self.delegate_may_not_author,self.author_signer_unavailable,self.store_unavailable]"
    example: "self.roster_own_proposal"
    renders: "the refusal by id, inline on the card (`self_roster_answer_refusal`); an own-proposal refusal also removes the row's buttons. `self.store_unavailable` on an answer is drawn as the unknown line below, not as a refusal: what the node says there does not tell whether the answer was signed"
    tag: self_roster_answer_refusal
  - ceg: x_private:roster_answer_unknown
    use: display-only
    type: bool
    example: true
    renders: "'We could not tell whether your answer was signed. The list below shows where the change stands.' (`mobile.roster_answer_unknown`), drawn when no answer arrived (a timeout, a 5xx with no body, a dropped connection) and for `self.store_unavailable` on an answer. A write whose reply is missing may have happened. The card reads the list again at once"
    tag: txt_identity_management_answer_unknown
```

```yaml csd:states
populated: {tag: card_self_roster, renders: "one row per open change with kind, proposer, signatures, path, objectors, and Agree/Object or the own-proposal line"}
empty:     {tag: self_roster_empty, renders: "'No change to your devices is waiting.'"}
loading:   {tag: card_self_roster, renders: "the card's title and description before the first read; no rows and no empty line until the node has said"}
error:     {tag: self_roster_refusal, renders: "the list's refusal by id (e.g. self.owner_session_required), inline"}
```

A node without CIRISServer#794 answers the list with a bare 404: the card says
"This node is too old to hold changes to your devices…"
(`self_roster_too_old`), offers nothing, and stops polling. That is the model's
`not_on_this_node`. A 0.6 node serves the route (§3.1), so a bare 404 there would be
unexpected, and the sentence would be wrong for it (no update exists to take);
**open (CIRISServer):** whether a 0.6 build can answer the list with a bare 404.

### 2.1 The screen as a function of its inputs (CSD/5)

The three blocks below are the card of changes as a function of one read, the
person's answers and one confirm. `packaging/check_csd5.py` walks every state they
allow and checks the thirteen laws in each (`FSD/CSD5.md`). The Kotlin it
describes is `SelfRosterCard.kt` with its `RosterTags`; the card is placed on the
My keys screen (`IdentityManagementScreen.kt`), which another card draws, and the
badge on Devices & keys is drawn by the My things rows (CSD-037, CSD-133), so neither
is modelled here.

**One model, both editions.** The list and the two answers are the same routes
with the same members on 0.5.x (with #794) and on 0.6 (§3.1), so no part of the
drawing of a list depends on `edition`. What differs is what can be in the list: on 0.5.x an
add and an evict. **On edition 2 it differs:** the routes answer 503 today (§3.1),
so the card makes no call, polls nothing and draws one line, "Changes to your
devices are not available on this node yet." (`mobile.roster_not_on_v62`, tag
`txt_identity_management_roster_unavailable`). The model carries that as a `kind`
of the read, `unavailable`, which the client decides itself from `edition` and
answers without asking the node. The rest is one row for both.

**What a row carries.** The read's answer carries, for the one change the gate
follows (`per: change`): whether any change is listed (`any`); whether it is still
open (`pending`, the decision's outcome); whether this device proposed it (`mine`,
the client's best knowledge, §2); whether any key objected (`objected`); and
whether the card holds a change that left the open set (`history`). Which of
`lands`, `refused`, `cancelled` or `pending` a closed-but-listed row is in changes
only the words of the path line, not which controls are drawn, so the model does
not split them.

**What the model says the code does not do.** It says a failed read is its own
state, `error`; the code draws it as the refusal block
(`failure-drawn-as-refusal`). Under a refusal or a failed read no change and no
history are drawn; the card keeps its history for the next good read. The model
also blanks the rows while a re-read is out (§5, what the model leaves out).

```yaml csd:inputs
terminal: "proposals = ok and proposals.kind in [not_mounted, unavailable]"
terminal_why: "section 3.1: the three roster routes are mounted but not built on 0.6 (0.6: pending), so this card draws only the pending note and has nothing to press; the person is on My keys, whose own acts are CSD-037's"
local:
  # What the last answer of this device did. Opening a sheet clears it (askAssent / askObject).
  result:   {type: enum, values: [none, assent, object, refused, unknown]}
  # This device answered this change in this session (`answered`, SelfRosterUiState).
  answered: {type: bool}
reads:
  proposals:
    via: {verb: GET, path: /v1/self/roster/proposals}
    of: []
    carries:
      # listed: 200 with `proposals` (roster_proposals, src/self_devices.rs:1428-1451). refused: a non-2xx
      # with a reason id (the owner gate, store_unavailable). not_mounted: an id-less 404 (SelfRosterViewModel.read).
      # unavailable: edition 2; the client asks nothing and says so (§3.1).
      kind:     {type: enum, values: [listed, refused, not_mounted, unavailable]}
      # at least one change is listed
      any:      {type: bool}
      # the change's decision is `pending` (TwoPathDecision, two_path.rs:645-674)
      pending:  {type: bool}
      # the client's best knowledge that this device proposed it (ownProposals)
      mine:     {type: bool}
      # the change's `objectors` is not empty
      objected: {type: bool}
      # the card holds a change that left the open set while it watched (history)
      history:  {type: bool}
    where:
      # Only a list names changes or keeps a history; a refusal or a bare 404 draws neither in this model.
      - "proposals.kind = listed or not (proposals.any or proposals.history)"
      # A change's own facts are a change's.
      - "proposals.any or not (proposals.pending or proposals.mine or proposals.objected)"
      # The own-proposal line and the answer buttons are drawn only on a pending change; the client's
      # `mine` set is not looked at for any other.
      - "proposals.pending or not proposals.mine"
writes:
  # Each is one `scores` row to the fedID at `federation` scope, signed by this device's pen
  # (src/self_devices.rs:1514-1521). The assent is persist's DIMENSION_ASSENT, the objection
  # `objection:raised:v1` (src/gone/retired.rs:281-298); both are in the family `objection:{state}`.
  # The row widens (federation, entered on the person's own screen), so it is confirmed. Provisional:
  # the cell's role for this family is `registered`, which no roster key is (open question for CIRISConstitution).
  assent:
    via: {verb: POST, path: "/v1/self/roster/proposals/{proposal_id}/assent"}
    sends: []
    row: {family: "objection:{state}", verb: attest, scope: federation}
    entered_at: self
    confirm: true
    in_flight: true
  object:
    via: {verb: POST, path: "/v1/self/roster/proposals/{proposal_id}/object"}
    sends: []
    row: {family: "objection:{state}", verb: attest, scope: federation}
    entered_at: self
    confirm: true
    in_flight: true
defs:
  listed: "proposals = ok and proposals.kind = listed and proposals.any"
  open_change: "listed and proposals.pending"
  answerable: "open_change and not proposals.mine"
  signing: "assent = pending or object = pending"
  stopped: "proposals = ok and proposals.kind in [not_mounted, unavailable]"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SelfRosterCard.kt
instances:
  - {id: roster, primitive: CardShell, was: card_self_roster}
  - id: roster_list
    primitive: StateBlock
    of: proposals
    states:
      idle:             "proposals = idle"
      loading:          "proposals = pending"
      error:            "proposals = failed"
      refused:          "proposals = ok and proposals.kind = refused"
      not_on_this_node: "proposals = ok and proposals.kind in [not_mounted, unavailable]"
      empty:            "proposals = ok and proposals.kind = listed and not proposals.any"
      populated:        listed
    was: {refused: self_roster_refusal, empty: self_roster_empty, not_on_this_node: self_roster_too_old}
  - {id: roster_unavailable, primitive: FieldRow, of: proposals, present: "proposals = ok and proposals.kind = unavailable"}
  - {id: roster_change, primitive: ItemRow, of: proposals, per: change, present: listed, was: "self_roster_row_$id"}
  - {id: roster_kind, primitive: FieldRow, of: proposals, per: change, present: listed, was: "text_self_roster_kind_$id"}
  - {id: roster_signatures, primitive: FieldRow, of: proposals, per: change, present: listed, was: "text_self_roster_signatures_$id"}
  - {id: roster_path, primitive: FieldRow, of: proposals, per: change, present: listed, was: "text_self_roster_path_$id"}
  - {id: roster_objectors, primitive: FieldRow, of: proposals, per: change, present: "listed and proposals.objected", was: "text_self_roster_objectors_$id"}
  - {id: roster_own, primitive: FieldRow, of: proposals, per: change, present: "open_change and proposals.mine", was: "text_self_roster_own_$id"}
  - {id: roster_answered, primitive: FieldRow, per: change, present: "answerable and answered", was: "text_self_roster_answered_$id"}
  # The line under the buttons once this device has answered: the reason the two acts below are off. Drawn only then.
  - {id: roster_already_answered, primitive: FieldRow, per: change, present: "answerable and answered", was: "txt_self_roster_already_answered_$id"}
  - {id: roster_history, primitive: FieldRow, of: proposals, present: "proposals = ok and proposals.history", was: self_roster_history}
  - {id: roster_settled, primitive: FieldRow, of: proposals, per: change, present: "proposals = ok and proposals.history", was: "text_self_roster_settled_$id"}
  - {id: answer_outcome, primitive: FieldRow, present: "result in [assent, object]", was: text_self_roster_answer_outcome}
  - {id: answer_receipt, primitive: FieldRow, present: "result in [assent, object]", was: text_self_roster_receipt}
  - {id: answer_refusal, primitive: FieldRow, present: "result = refused", was: self_roster_answer_refusal}
  - {id: answer_unknown, primitive: FieldRow, present: "result = unknown"}
  - id: assent_sheet
    primitive: ConfirmSheet
    while: answerable
    shows: []
    confirm:
      - set: {result: none}
      - issue: assent
        on_ok:      [{set: {result: assent, answered: true}}, {ask: proposals}]
        on_refused: [{set: {result: refused}}, {ask: proposals}]
        on_fail:    [{set: {result: unknown}}, {ask: proposals}]
    # One sheet in the Kotlin, drawn for either answer with the prefix `confirm_roster_answer`; the model has one per answer
    # because its confirm issues one write. The Kotlin's tags are claimed on the first; the second has none until the rename.
    was: {fact_1: confirm_roster_answer_fact_1, fact_2: confirm_roster_answer_fact_2, fact_3: confirm_roster_answer_fact_3, note: confirm_roster_answer_note, confirm: btn_confirm_roster_answer_confirm, cancel: btn_confirm_roster_answer_cancel, root: sheet_confirm_roster_answer}
  - id: object_sheet
    primitive: ConfirmSheet
    while: answerable
    shows: []
    confirm:
      - set: {result: none}
      - issue: object
        on_ok:      [{set: {result: object, answered: true}}, {ask: proposals}]
        on_refused: [{set: {result: refused}}, {ask: proposals}]
        on_fail:    [{set: {result: unknown}}, {ask: proposals}]
```

```yaml csd:acts
acts:
  # The card asks when it is composed and then on a timer, every 5 s while a change is open and every
  # 30 s otherwise; the view model stands down while an answer is in flight and stops for good on a bare 404.
  # On edition 2 it never starts. Not a press: it draws no control.
  - {id: poll, present: "not signing and not stopped", effect: [{ask: proposals}]}
  - id: roster_assent
    per: change
    present: answerable
    enabled: "not signing and not answered"
    reason: mobile.roster_already_answered
    effect: [{set: {result: none}}, {open: assent_sheet}]
    was: "btn_self_roster_assent_$id"
  - id: roster_object
    per: change
    present: answerable
    enabled: "not signing and not answered"
    reason: mobile.roster_already_answered
    effect: [{set: {result: none}}, {open: object_sheet}]
    was: "btn_self_roster_object_$id"
```

```yaml csd:code_gaps
- id: failure-drawn-as-refusal
  card: 'a read that got no readable answer is the error state; a refusal (the node answered no) is refused (CSD/5 L3)'
  code: 'read() folds an exception into RosterRefusal(null, message, 0), so both draw self_roster_refusal and the exception text is the title'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SelfRosterViewModel.kt
  open_while: 'loading = false, refusal = RosterRefusal\(null, e\.message, 0\)'
- id: buttons-disabled-without-reason
  card: 'Agree and Object are off while an answer is being signed, and say why (mobile.roster_signing; CSD/5 L5)'
  code: 'both buttons are CirisButton / CirisTextButton with enabled = state.canAnswer(s), which is false while working is set, and draw no reason'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SelfRosterCard.kt
  open_until: 'mobile\.roster_signing'
- id: released-nodes-unread
  card: 'when a change lands, the answer and the proposals read carry released_nodes and the history says those devices will erase themselves'
  code: 'RosterProposalsResponse and RosterAnswerResponse have no released_nodes member and the history has no such line'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SelfRosterCard.kt
  open_until: 'mobile\.roster_settled_released'
- id: answer-routes-invisible-to-route-map
  card: 'both answer routes are this card''s and the route map lists them as called (CSD/5 via)'
  code: 'answerRosterProposal picks the path with val path = if (assent) ... else ..., which packaging/check_csd_routes.py cannot read, so neither POST route is in the map and the card cannot say via'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/api/CIRISApiClient.kt
  open_while: 'val path = if \(assent\) "/v1/self/roster/proposals/\$id/assent"'
- id: sheet-one-tag-set
  card: 'the confirm sheet has one tag set per answer, sheet_identity_management_assent_sheet and _object_sheet, because its confirm issues one write'
  code: 'one ConfirmSheet is drawn for either answer with the one prefix confirm_roster_answer'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SelfRosterCard.kt
  open_while: 'tagPrefix = RosterTags\.CONFIRM_PREFIX'
- id: state-root-undrawn
  card: 'one root tag whose value is the state (idle, loading, error, refused, not_on_this_node, empty, populated)'
  code: 'refused, empty and too-old are three separate tags, idle and loading draw nothing, and error is the refused block (failure-drawn-as-refusal)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SelfRosterCard.kt
  open_until: 'ListState\.Loading'
```

## 3. Contracts (who)

Verified against CIRISServer#802 (`src/self_devices.rs`,
`src/add_device.rs`) and CIRISPersist
v59.0.0 (`src/federation/self_roster.rs`, `src/federation/two_path.rs`). Every
route is owner-session gated (`owner_caller`, `false` = no delegate), with the
bearer, on the ACTIVE node read at call time (`ClientSelfRoster`, as
`ClientDeviceRequests`).

| value | endpoint | owner | state |
|---|---|---|---|
| the held changes | `GET /v1/self/roster/proposals` → `{identity_key_id, roster: [key_id], w_self_secs, proposals: [{proposal: {id, kind, proposer, target, asserted_at, received_at}, decision, decided_at, approvers, objectors, outcome, lands}]}` | CIRISServer `roster_proposals`, `src/self_devices.rs:1428-1451`; `standing_view` `:1417-1424`; route `:1572-1575`. persist `Standing` `self_roster.rs:880-892`; `TwoPathDecision` (`#[serde(tag = "outcome")]`: `lands{path}` / `pending{earliest_lone_at, needs}` / `refused{reason}` / `cancelled{reason}`) `two_path.rs:645-674`; tokens `:470-500`, `:600-643` | **unreleased (#802)**, wired; polled by the card. Bare 404 on an older node → too old |
| agree | `POST /v1/self/roster/proposals/{proposal_id}/assent` body `{}` → `{proposal_id, answer: "assent", answer_attestation_id, settled, proposal}` | CIRISServer `assent_proposal` `:1453-1459` → `answer_proposal` `:1478-1541`; route `:1576-1579` | **unreleased (#802)**, wired behind the ConfirmSheet. 404 `self.roster_proposal_unknown` ("There is no open change to your devices with that id.", `:1494-1501`); 409 `self.roster_own_proposal` ("This device proposed that change; another of your devices answers it.", `:1506-1513`) |
| a release that landed | `released_nodes: [node_key_id]` on `GET /v1/self/roster/proposals` and on the assent/object answers | CIRISServer (`feat/release-by-roster-quorum`) | **unreleased.** Names the nodes whose owner-binding your devices withdrew when an evict of them landed; drawn in the history as released |
| object | `POST /v1/self/roster/proposals/{proposal_id}/object` body `{}` → the same, `answer: "object"` | CIRISServer `object_proposal` `:1461-1467`; route `:1580-1583` | **unreleased (#802)**, wired; the same two refusals |
| propose an add (0.5.x) | `POST /v1/self/device-requests/{id}/approve` → **202** `{approved: false, held: true, match_code, node_key_id, occurrence_key_id, proposal_id, detail}` | CIRISServer `approve`, `src/add_device.rs:1331-1408` (held arm `:1354-1400`); resumes the approval when the roster lands the key, `resume_when_landed` `:1460-1494` | **unreleased (#802)**; CSD-094's card. The 409 `add_device.roster_change_held` of 0.5.232 without #794 is still read as held, with no proposal id |
| propose an evict | `POST /v1/self/occurrence/revoke` → `{revoked: false, held: true, occurrences_held: [{occurrence_key_id, door}]}` | CIRISServer `revoke_occurrence` (route `:1564-1567`) | live since 0.5.232 (CSD-037, `RevokeState.Held`); its target marks the evict proposal this device's |

No route applies the window: the node's executor lands or cancels on a 30 s
tick. No route reads settled changes: the history is the card's own, kept
while it watched (§2).

The table above is the 0.5.x node, with #794. §3.1 is 0.6.

### 3.1 On a 0.6 node (edition 2)

A 0.6 node says `"edition": 2` on `GET /v1/federation/conformance`; a 0.5.x node
has no `edition` member. **This card gates on it, and on it alone:** on edition 2
the three routes below are not called (§2.1). Read from the 0.6 candidate's
source tree at `/home/emoore/CIRISServer-06-6203` and the persist it builds
against (v62.0.4, patched to a local 62.0.5); **not observed on a running node**.
Line numbers are that tree's. Every refusal is `{error, reason_id, detail}`; the
client keys on `reason_id`.

**The routes are mounted and answer 503.** `src/self_devices.rs:1563-1574`
registers them (merged at `src/compose.rs:1416`). Each handler's first call is
persist's `self_roster::standing`, which in v62.0.4 is
`Unsupported { method: "standing" }` (`src/federation/self_roster.rs:647-653`),
and the handler maps that to 503 `self.store_unavailable` (`:1420-1422` for the
list, `:1477-1479` for an answer, before anything is signed). So on the
candidate as pinned every call answers 503 and no answer is written. **0.6:
pending (CIRISServer / CIRISPersist):** when `standing` is re-sourced on
`ask::*`, and with which shape. The shape below is what the handler would send.

| value | 0.6 | notes |
|---|---|---|
| the held changes | `GET /v1/self/roster/proposals` | **0.6: pending (CIRISServer / CIRISPersist).** Mounted, 503 `self.store_unavailable` today. Handler's shape (`:1408-1438`): 200 `{identity_key_id, released_nodes: [node_key_id], roster: [key_id], w_self_secs, proposals: [{proposal: {id, kind, proposer, target, asserted_at, received_at}, decision, decided_at, approvers, objectors, outcome, lands}]}`, the 0.5.x shape plus `released_nodes`. Refusals: 401 `self.owner_session_required` (no bearer or an unknown one); 403 `self.owner_session_required` (not the owner's session, or a node nobody owns); 403 `self.delegate_may_not_author`; 503 `self.store_unavailable` (`:97-166`) |
| agree | `POST /v1/self/roster/proposals/{proposal_id}/assent`, body `{}` | **0.6: pending (CIRISServer / CIRISPersist).** Mounted, 503 before anything is signed. Handler's shape (`:1440-1540`): 200 `{proposal_id, answer: "assent", answer_attestation_id, settled, proposal, released_nodes}`. Refusals: the owner gate's three; 404 `self.roster_proposal_unknown`; 409 `self.roster_own_proposal`; 403 `self.author_signer_unavailable`; 503 `self.store_unavailable` |
| object | `POST /v1/self/roster/proposals/{proposal_id}/object`, body `{}` | **0.6: pending**, the same (`:1448`) |
| propose an add | none | **0.6: pending (CIRISServer).** `POST /v1/self/device-requests/{id}/approve` is gone, replaced by `/v1/self/add-device` (CSD-094 §3.1), which never touches the roster (`src/add_device.rs`). `/v1/self/occurrence/portable` and `/v1/self/associate` would answer 202 `{held, proposal_id}`, but their roster-row producer refuses `portable_occurrence.awaits_persist` (`src/auth/portable_occurrence.rs:1206-1212`) |
| propose an evict | `POST /v1/self/occurrence/revoke` `{identity_key_id, occurrence_key_id, reason?, force_self?}` | **served; never held on 0.6.** The held arm fires only when the write fails with `federation_self_roster_not_landed` (`:322-325`), and persist 62.0.4 and 62.0.5 construct no such error, so a revoke lands or fails. Answer (`:857-1000`): 200 `{identity_key_id, occurrence_key_id, revoked, held, revoked_by, released_self, nodes, withdrawn, occurrences_revoked, occurrences_already_revoked, occurrences_held, bindings_pending_quorum, failed, replication_kicked, nodes_owned_by, history}`. Refusals: 404 `self.not_your_device`; 409 `self.release_self_requires_force`; 500 `self.evict_incomplete`; 400 `self.bad_request`; the owner gate's three; 403 `self.author_signer_unavailable`; 503 `self.store_unavailable`. Called by CSD-037 and CSD-133, not by this card |

**Reason ids and their English.** Every id above has English in the bundle
(`self.*`, `en.json`): `self.owner_session_required`, `self.delegate_may_not_author`,
`self.store_unavailable`, `self.author_signer_unavailable`, `self.roster_proposal_unknown`,
`self.roster_own_proposal`, `self.not_your_device`, `self.release_self_requires_force`,
`self.evict_incomplete`, `self.bad_request`. `self.release_incomplete` belongs to the
release route, not these. `mobile.roster_not_on_v62` and `mobile.roster_already_answered` are new
(not reason ids).

**What each write puts on the node** (the triple, for CIRISConstitution):

| route | CC cell | what the source says it writes |
|---|---|---|
| `POST …/assent` | `objection:{state}` attest: roles `registered`, policy `selfAct`, widens by scope, confirm if it widens (true at federation, entered on the person's own screen) | one `scores` row, score +1, `cohort_scope: federation`, about the fedID, `objects_to_attestation_id` the proposal id, signed by this device's pen as the fedID (`:1498-1507`, `src/gone/retired.rs:281-298`). Dimension `objection:assent:v1` (persist v62.0.4 `self_roster.rs:205`) |
| `POST …/object` | the same cell | the same row, score -1, dimension `objection:raised:v1` |
| `POST /v1/self/occurrence/revoke` (CSD-037) | `identity:occurrence` withdraw: roles author or subject, policy `selfAct`, confirm false; and `identity:occurrence_revocation` attest at stage `user_self`: policy `two_path self_roster_evict`, confirm true | a signed `withdraws` of the device's `identity:occurrence` row, which the roster's door holds for the two-path decision (`withdraw_occurrence`, `:289-330`) |

The family is `objection:{state}`: `STATE_TABLE.tsv:160-162` is the roster vote itself
(`assent`, a +1 on an open proposal; `raised`, a -1; voter "any voter of the standing
set"; CC 3.1.9.2, 3.3.6.4; this card says CC 3.3.6.3 as the server does). The cell's
role is `registered`, which a roster key is not, so `confirm: true` is read from it and
marked provisional for that role only. **Open (CIRISConstitution):** the cell offers
`withdraw` and `supersede` of an answer, the node writes a fresh `attest` each time,
and persist (0.5.x) counts both rows of a device that answered twice; and
`GET /v1/self/roster/proposals` also runs `finish_landed_releases`, which withdraws
owner-bindings, so a read writes (no cell).

## 4. Flow (how)

Three devices of one person (the quorum path): A, B, C, with A and B on the
roster. **This is the 0.5.x flow** and is not driven on 0.6 (§3.1). On A, approve C
(CSD-094); A's card shows the held line. On B, open My
things › Devices & keys (the badge reads 1) › My keys:

```yaml
expect:
  visible: [card_self_roster]
```

B's card lists A's add with its signatures (`1/2`), and Agree. Agree through
the confirm:

```yaml
expect:
  visible: [text_self_roster_answer_outcome]
  one_of: {text_self_roster_answer_outcome: ["assent:settled", "assent"]}
```

The change lands at once (2 of 2), the next read files it under "No longer
waiting" as done, and C's approval is delivered by `resume_when_landed`.

## 5. QA plan

**What was observed on a node, and what was read.** The 0.5.x rows of §3 and the T10 run
below were observed on the earlier mesh (CIRISServer 0.5.233), which does not count as
evidence for v62 (AGENTS.md). Everything this card says of a 0.6 node (§3.1) was read from
the candidate's source at `eb88049b` and **not observed**: no flow has driven the list or an
answer on a 0.6 node, so the card is not `testable` on 0.6. The `where:` clauses of §2.1
are the card's reading of `src/self_devices.rs` and the view model.

**The CSD/5 model (§2.1).** `check_csd5.py` reaches 959 states and finds no law broken;
TLC on `formal/csd5/CSD095.tla` is the coordinator's to generate and run. Not
modelled, and so not tested by it: a re-read in flight keeps the rows on screen
(the model blanks them; the standard's limit, no fix would remove it); the receipt
line is drawn only when the answer carries an attestation id (the model draws it on
every answer); that the view model keeps the history through a refusal; the `settled` flag of an answer (which changes the words of the
outcome line, not which line is drawn); a bare 404 on an answer, which the view
model turns into the too-old state; which of `lands`, `refused` or `cancelled` a
listed-but-decided row is in (it changes the path line's words only); the lines
that carry no tag today ("Proposed by", the window sentence); and the order of the
5 s and 30 s polls against an answer, which `SelfRosterViewModelTest` holds.

**Unit and wire (green on this branch).** `SelfRosterViewModelTest`
(commonTest, 10 cases):
* polling stands down while an answer is in flight, and the answer re-reads
  once, after itself. Red on a planted "no stand-down": `[list, assent:p1, list, list]`;
* a second tap signs once;
* a change this device proposed (by a 202 proposal id, or by a held revoke's
  target) offers no answer and is not counted on the badge;
* a 409 own-proposal is learned;
* settled history: LANDED by the roster or by a landing decision, CLOSED (upgraded to LANDED when a lagging roster catches up), or REFUSED with its reason,
  never repeated;
* a bare 404 is the version fact;
* the signature arithmetic.

`SelfRosterWireTest` (desktopTest, 5 cases) runs an in-test node with the
handlers' shapes:
* the list with every decision shape and the bearer;
* assent and object with `{}` bodies on their own routes;
* both refusals, in the server's English;
* a bare 404.

`RosterHeldWireTest.aHeldApprovalAnswers202AndIsHeldNotApproved`: a 202 held
approval is held, never Approved.

**A real run (T10, the server session's harness).** Three nodes, the quorum
path. The drive tags, in order, are:
1. `btn_my_things` → `nav_instrument_devices_keys` → `nav_epistemic_identity_management`;
2. `card_self_roster`;
3. `self_roster_row_<id>`;
4. `btn_self_roster_assent_<id>` → `btn_confirm_roster_answer_confirm`, read `text_self_roster_answer_outcome`;
5. `btn_self_roster_object_<id>` → `btn_confirm_roster_answer_confirm`;
6. on the approving device, `btn_approve_device_<id>` → `btn_confirm_device_request_confirm`, read `text_approve_device_outcome = held` and `text_approve_device_held_window`.

**The server's QA runs this card on topology T10** (CIRISServer `v0.5.233`,
whose release asset is the catalogue, version 3,
`harness/native/topologies/catalog/requirements.yaml:48-74`, through
`harness.native run --csd CSD-095`). Catalogue v3 carries the atom
`key.membership.proposed_add` (CC rc9). It has three tests:

```yaml csd:tests
CSD-095:
  catalogue_version: 3
  topology: T10
  tests:
    add_held:
      at: [key.membership.proposed_add, device.join_requested]
      probe: {node: A2, path: /v1/self/roster/proposals, status: 200,
              expect: {proposals.0.proposal.kind: add, proposals.0.decision.outcome: pending}}
    evict_held:
      at: [key.membership.proposed_evict, key.holder.thief, self.roster_size.three_more]
      probe: {node: A2, path: /v1/self/roster/proposals, status: 200,
              expect: {proposals.0.proposal.kind: evict, proposals.0.decision.outcome: pending}}
    evicted_by_quorum:
      at: [key.membership.evicted, key.holder.thief]
      probe: {node: A2, path: /v1/self/roster/proposals, status: 200, expect: {proposals.0: null}}
```

This is the server's entry, typed (`csd:tests`, CSD4.md §1). `check_csd_v3.py`
binds it through `packaging/check_csd4.py`. Each atom is checked against
the pinned catalogue's version-3 vocabulary, every test must be reachable at one
instant in the server model's trace, and the block must match `requirements.yaml`'s
CSD-095 entry exactly (`packaging/csd4/`, pinned per PIN.md).

The same T10 mesh has passed this client's code live:
* a held evict;
* a held ADD, which is what `add_held` asks: a proposal pending on A2; after
  A2 assented, the third device went from `requested` to `approved` in about
  6 s, and the history read LANDED on both devices.

**Not in T10.** The lone path is T11 (two devices lost; the person
recovers alone after `W_self`). One card names one topology (CSD/4 §1), and
T10 does not reach it. It also waits on persist's test-anchor `W_self` seam
(CIRISPersist#1111).

**The lone path is not drivable in CI.** No released persist has a `W_self`
test override (`CIRIS_TEST_W_SELF_SECS`, CIRISPersist#1111), so a one-day
window cannot be run.

## 6. Delta — card vs API vs CC

* **Stated limits.**
  * The list carries open changes only. A change that settled while no card
    was watching appears nowhere here; the roster (CSD-037) shows the result.
  * The new device's poll stops at 15 minutes (REQUEST_TTL). An add that
    lands later by the lone path needs the new device to send a new request,
    and its waiting screen says so.
  * "Proposed here" is the client's best knowledge (§2). The node is the
    authority.
* **Strings still to write** (the code work list names each): `mobile.roster_signing` ("Signing your
  answer…"), `mobile.roster_answer_unknown` (§2, the unknown line) and
  `mobile.roster_settled_released` ("{change}: done. {device} will erase itself and return as a new node.").
* **Strings.** Every refusal and cancel token has a bundle string. The two
  server ids carry the server's English exactly. All other locales are
  machine-translated and MQM-reviewed by a judge of a different model family
  (`draft` / `machine_reviewed`). There is no native review, no check of
  dialect, and no cultural adaptation.
* **CC.** CC 3.3.6.3 holds as §1 says. The card adds no path around the
  proposal: it only answers.
