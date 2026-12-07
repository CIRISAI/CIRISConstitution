# CSD-103 — Communities and affiliations: who is in it (People) and the rooms (Chats)

**CSD**: CSD-103 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: the Locked Spec, B6 Local community / B7 Communities and affiliations
**Companion**: CSD-102 (the community itself, on the circle's Rules hub) — the same `CommunitiesViewModel` per tier.
**Reads with**: CSD-106 (the invitations drawn under each room's members), CSD-110 (the rooms you talk in, the Chats list this card used to describe), CSD-091 (the chat a pair room opens), CSD-005 (the contacts that name members)
**Flow**: `testing/flows/drafts/csd-103-community-roster.yaml` (floor `unreleased`)

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**In Communities and affiliations, a person can see who is in
each group they belong to — by the node's fold, as it is now — add a contact to
one, remove someone, and see which members joined late and cannot read yet.**
Serves **Contextual Integrity**:
CC 4.4.3.2.4 resolves a community's CURRENT member set, and CC 2.1 says a roster
is "producer- + self-queryable, NEVER globally enumerable" — so this card
shows only rooms the caller is active in, which is all `GET /v1/communities`
serves.

This is the card CSD-043 §1 says the Locked Spec placed in Communities ›
People — *"the people in the affiliations I belong to"* — and says Users is not.
It is not a second Contacts either: a contact is a person you consented to
exchange rows with (CSD-005); a roster is who is in a group, and most of a
group's members need not be your contacts.

**What it is not: the group book.** Who admitted each member, since when, what
changed and what is pending is CIRISServer#650; the node serves the current
roster `{key_id, role, joined_at}` and two plane counts. The card says so
(`txt_community_group_book_unavailable`) rather than dressing a roster as a
history.

**The Chats list moved to CSD-110.** This card's first edition also described
`community-chats` and `affiliations-chats`. Those are `CommunityChatsScreen`,
a different screen with its own surface, and CSD-110 holds them (states, the
pair-room tap, the room opened by its id). What this card keeps of them is one
rule, below.

## 2. Surface (what)

```yaml csd:surface
surface: community-roster
screen: CommunityRoster
scopes: [community-roster, affiliations-roster]
```

`nav_map` derives `circle_global_communities -> tab_people ->
nav_epistemic_community_roster` and `circle_global_communities -> tab_people ->
nav_epistemic_affiliations_roster`: People holds Contacts first in the circle,
so the chain ends on the row. Both render `CommunityRosterScreen`
(`ui/screens/CommunitiesScreens.kt`) over that tier's view model. **Local
community has no roster of its own:** it is not available yet (CSD-102 §1), and
who is in a room is read under Communities.

### 2.0 Pair rooms and the roster

**A roster is a governed room's.** A pair room's roster IS its identity
(`community.pair_room_fixed`, `kind_of` :202, :291, 0.5.x), so `roomsFor(…,
includePairs = false)` leaves a `kind: pair` row off this screen; the Chats list
carries it (CSD-110, tapping it opens the chat CSD-091 draws). That is a
client filter on the row's `kind`, and it holds only where the node sends the
kind.

**A 0.6 node sends it another way.** Every row of `GET /v1/communities` on
0.6 says `kind: "room"`, a two-person chat included, and carries `is_pair_room`
(true for the chat between two people) and `chat_with` (the contact it is with,
or null) (`room_json`, `communities.rs`, §3.2 A1). The client treats a row as a
pair's when `is_pair_room` is true or `kind` is `pair`, so `roomsFor(…,
includePairs = false)` leaves it off this roster on both editions and a pair
room offers no Add or Invite. The node refuses a widening or an invitation on
it, 409 `community.pair_room_fixed` (English exists). `POST /v1/chat` founds
the room, and the node settles a both-open race by keeping the lower room id
and hiding the other (`settle_pair_races`). The source states the refusal only
for the invitation; whether a removal on a pair room is refused is not stated
(open question 1).

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:community_member_key_id
    use: display-only
    type: string
    example: "wa-ann-7c31…"
    renders: "one row per member of each room, titled by the contact's alias when this node has one and the short key otherwise, the key under it. On a 0.6 private room the key is the person's ROOM key, which no contact holds, so every row is titled by its short key (§2.2)"
    tag: "row_community_member_*"
  - ceg: x_private:community_member_role
    use: display-only
    type: string
    example: "founder"
    renders: "a chip with the role word; founder in the brand tone"
    tag: "row_community_member_*"
  - ceg: x_private:community_member_joined_at
    use: display-only
    type: timestamp
    example: "2026-09-02T00:00:00Z"
    renders: "not printed. Read against the room's founded_at: a member who joined after founding carries 'Added after founding: cannot read yet' (CIRISPersist#907). An instant that does not parse is not 'late'. A 0.6 node sends `joined_at: null` on every member, so no 0.6 row is flagged"
    tag: "txt_community_roster_member_late.*"
  - ceg: x_private:community_widened_member_reads
    use: display-only
    type: unconfirmed
    blocked_by: CIRISPersist#907
    example: false
    renders: "'Someone added after a room was founded is listed and sealed to, and cannot read its messages yet (CIRISPersist#907).' — always on the card, because the node lists and seals to a widened member that persist's read gate still refuses. #907 is fixed in persist v49; the server markers (the ignored `a_widened_member_reads_the_rooms_messages_cirispersist_907`, the module doc 'What a widened member cannot do yet') are still on `integ/0.5.218` and clear with CIRISServer#700, and this sentence goes when a release carries that"
    tag: txt_community_limit_widened_reads
  - ceg: x_private:community_group_book
    use: display-only
    type: unconfirmed
    blocked_by: CIRISServer#650
    example: "admitted by wa-me on 2026-09-02"
    renders: "'Who admitted each member, and what changed when, is not served yet (CIRISServer#650). This is who is in it now.'"
    tag: txt_community_group_book_unavailable
  - ceg: x_private:community_add_member
    use: emit
    type: string
    example: "wa-cy-11d0…"
    renders: "'Add someone' opens a key field and a chip per contact not already in the room; 'They must already be a contact. Under the room's rule this may need more signatures before it takes effect.' Only on a node that has no invitations route (0.5.216 and 0.5.217); every other node draws the invitation below. Pressing Add opens the three-fact confirm a widening needs (gap `direct-add-unconfirmed`)"
    tag: input_community_add_member
  - ceg: x_private:community_remove_member
    use: emit
    type: string
    example: "wa-bo-e2a4…"
    renders: "'Remove' on each row but the viewer's own, behind a ConfirmSheet: which room · what changes (removed, key rotated, nothing new reaches them, what they had stays) · who signs (you, under the room's rule). The viewer's own row carries none: leaving is the person's own act and never waits on the rule, and CSD-102's Leave does it"
    tag: "btn_community_member_remove_*"
  - ceg: x_private:membership_invitation
    use: emit
    type: string
    example: "wa-cy-19c2"
    renders: "on a node that carries invitations (≥ 0.5.218, detected by GET /v1/communities/{id}/invites answering, as 0.6 does) each room's 'Add someone' is 'Invite someone': a key or a contact chip, then the three-fact confirm (which room · they join only if they accept · you, under the room's rule) and POST /v1/communities/{id}/invites. The room's section then shows them under its members as 'Invited: waiting for them to accept · expires {date}' until they accept or decline (CSD-106, which draws those rows; a 0.6 node keeps no list, so none appears). On an older node (a bare 404 on that route) the direct add stands"
    tag: "btn_community_add_member_open_*"
  - ceg: x_private:community_write_not_known
    use: display-only
    type: string
    example: "The node did not answer"
    renders: "after a change this screen sent and the node did not answer (a timeout, a 5xx, an unreadable reply): 'The node did not answer, so it is not known whether that change was made. Read the room again before you try it twice.' It is never the refusal line, which says the node answered no"
    tag: txt_community_roster_write_unknown
```

```yaml csd:states
populated: {tag: community_roster_list, renders: "the column of per-room sections (`community_roster_section_*`, one card per room at this tier), each with its members as rows and 'Add someone'"}
empty:     {tag: community_roster_empty, renders: "You are not in any room at this tier yet. Found one from this circle's Rules."}
loading:   {tag: community_roster_loading, renders: "the loading block, never the empty sentence"}
error:     {tag: community_roster_error, renders: "Could not read your communities. … This is not a report that you have none. — the node's reason id, localized"}
```

`community_roster_not_on_this_node` is the fifth: an id-less 404, "This node
doesn't serve communities yet". A 404 that carries a reason id is a refusal, not
an unmounted route.

**A change the rule holds.** On 0.5, an add or a remove that one signature
does not meet comes back `community.quorum_pending` with a change envelope;
the view model holds it and the roster says "A roster change is waiting for
signatures. Finish it from this circle's Rules." — where CSD-102's pending card
collects and assembles it. One view model per tier, app-scoped, is what lets a
change started here be finished there. **On 0.6 there is nothing to collect:**
the node answers the same 409 `community.quorum_pending` with its sentence and
no envelope, because the row it signed and sent to the other members is all
there is (`rooms.rs` `remove`), and `…/changes/*` is not served. The change
is held without an envelope: the member stays listed, nothing here is a
failure, and the pending card on the Rules hub (CSD-102) says the removal is
held (`community_removal_held`, no share, sign or assemble). The roster draws
no line of its own for it, so that line is CSD-102's to claim, not this card's. In a room too small to meet the
community floor it says so every time: a removal there needs voices the room
does not have, so the exit is leaving. Each 0.6 room row carries `removal:
{voices_needed: n or null, floor, counted_over}`, the kernel's own count, asked
of the node and never computed here. The Rules hub's detail card (CSD-102,
`txt_community_removal_voices`) draws it; null means a removal cannot be decided in
this room, and a row without it keeps the words-only line. This roster draws no
number.

### 2.1 The screen as a function of its inputs (CSD/5)

The three blocks below are the roster as the code draws it on a node of either
edition. `packaging/check_csd5.py` walks every state they allow and checks the
thirteen laws in each; the same model is `formal/csd5/CSD103.tla`. Where the
code does not meet a law, the blocks draw what the card says is right and the
difference is a `csd:code_gaps` entry below.

* **No edition input.** The screen reads no edition. What differs on 0.6 is what
  the node answers, and the carries cover both: a 0.6 list row has no
  `kind: pair` (it sends `is_pair_room`, which the pair filter reads), no `joined_at`, one rule (`majority`) and, in a private room,
  room keys for people; its invitations list is always empty; its seat queue is
  a bare 404 (§2.2). The edition is a context for the code that is not in this
  file (§3.2 says where the client picks by `edition`).
* **One room, one member, one contact.** `per:` instances are checked for one
  element, so each of `rooms.late`, `rooms.full`, `rooms.own` and
  `contacts.other` stands for "this element has it".
* **The circle is not a context here.** The Neighbours, Affiliations and Local
  rosters are one screen over three view models and draw the same states; a
  context of five circles would multiply the model by five and add no state.
  The writes are placed at `community` and entered there. The confirm cell of
  `membership:{stage}` is `always` at the stages these writes use, so the scope
  decides no confirm here (the count at `affiliations` is the node's); the Affiliations roster's rows land at `affiliations`.
* **What `rooms.full` folds.** The code draws "A room holds two people for now"
  from the room's own `max_people`, or the limit this node's refusal taught it
  (`community.two_people_only`), plus the room's open invitations
  (`roomIsFull`). The carry is the result; the three inputs are not separate.
  A 0.6 row has `max_people: null` and the node has no such refusal, so on 0.6
  the line never appears.
* **The door.** `legacy` is the node's answer to the invitations route (a bare
  404 is an older node). The view model remembers it across rooms and re-reads
  (`inviteSupport`, sticky), so one failed re-read keeps the last door; the
  model drops it with the answer.
* **Sheets hold their own copy.** The code closes the add control at the
  press and the sheet keeps a copy of the key (`inviting = room to addKey`).
  The model keeps the control open while the sheet is up, lists the key and
  the pick under `shows:`, and closes it when the write is answered. Cancel on
  the sheet also leaves the control closed in the code; the model returns to
  it open. The same screen's Withdraw and Approve are CSD-106's
  (rows, sheets and writes), drawn by `InvitesScreens.kt`; this file draws
  their sheets (`community_invite_withdraw`, and `SeatApproveConfirm`), which
  CSD-106 holds: Withdraw is one step (CC cell `withdraw`, confirm false) and
  its sheet is the gap `withdraw-confirmed` there.
* **Not modelled.** `busy` (Add, Invite and Reload are disabled while a change is
  in flight, and draw no reason), the held change and its note on 0.5
  (`community_roster_pending_note` has no tag), the member count line, a title
  per section, the names (a contact's alias or the short key), the invitation
  rows, the owner key read for Withdraw (`GET /v1/setup/owned-nodes`, CSD-106),
  `GET /v1/communities/{id}` (the re-read after an applied change when the room
  is the one selected on Rules, CSD-102), and the notice `invitation_notice` the
  roster draws with a `_roster` suffix, which the scan cannot read. A confirmed
  invitation that meets a bare 404 sets the door to the direct add and re-reads
  nothing; the model reaches the same state by asking `invites` again. The
  contacts read keeps its last list on a failed re-read in the code; the model
  drops it with the answer (§2.1 gap `roster-reread-keeps-rooms` covers the
  rooms; the contacts and invitations reads keep rows the same way, CSD-106's
  `reread-keeps-rows`).

**The tie to the Kotlin.** `CommunitiesScreens.kt` builds the roster's tags from
`CommunityTags`. The gate reads the constants and the one-parameter builders
(`community_roster_section_$id`, `btn_community_add_member_open_$id`,
`btn_invitation_seat_reload_$communityId`) and the three two-parameter builders of the members (`row_community_member_${id}_$key`, `txt_community_roster_member_late.${id}_$key`, which is already the derived name, `btn_community_member_remove_${id}_$key`), and claims them with `was:`.
The one tag it cannot read is the roster's notice:

| derived (this model) | the Kotlin today |
|---|---|
| `txt_community_roster_invited` | `invitation_notice_roster` (`InviteTags.INBOX_NOTICE + "_roster"`, a `+` the scan cannot read) |

The sheets of the room's other writes are drawn here and are not claimed here:
`community_invite_withdraw` (`sheet_`, `_fact_1..3`, `_note`, `btn_…_confirm`,
`btn_…_cancel`) is the as-built Withdraw confirm, CSD-106's gap
`withdraw-confirmed`; it leaves the tree when that gap closes.


```yaml csd:inputs
local:
  # The add control of the room's section is open.
  adding:   {type: bool}
  add_key:  {type: text, lives_while: adding}
  # A contact chip pressed: the code writes that contact's key into the same field (`addKey = c.keyId`).
  picked:   {type: enum, values: [none, contact], lives_while: adding}
  # CommunitiesViewModel.refusal: the node's refusal of the last act (a reason id), or no answer at all.
  refusal:  {type: enum, values: [none, refused, failed]}
  # CommunitiesViewModel.applied ("Done: {op}.") and inviteNotice ("Invitation sent."), each said once and cleared when Add is opened again.
  done:     {type: enum, values: [none, applied, invited]}
reads:
  # GET /v1/communities at the node URL (`listCommunities`), then the tier filter and the pair filter of
  # `roomsFor`: only this circle's rooms, a pair's row (`kind: pair` or `is_pair_room`) left out.
  rooms:
    via: {verb: GET, path: /v1/communities}
    of: []
    carries:
      kind: {type: enum, values: [listed, refused, not_mounted]}
      any:  {type: bool}
      late: {type: bool}
      full: {type: bool}
      # A member row is the viewer's own. 0.6 sends `my_key_id` on the room, so the row can be told; 0.5 sends no key of one's own on a
      # list row (the owner key comes from GET /v1/setup/owned-nodes, which the list's reader reads for Withdraw only).
      own:  {type: bool}
    where:
      - "rooms.kind = listed or (not rooms.any and not rooms.late and not rooms.full and not rooms.own)"
      - "rooms.any or (not rooms.late and not rooms.full and not rooms.own)"
  contacts:
    via: {verb: GET, path: /v1/contacts}
    of: []
    carries:
      other: {type: bool}
  invites:
    via: {verb: GET, path: "/v1/communities/{community_id}/invites"}
    of: []
    carries:
      # A bare 404 (no reason id): a node older than 0.5.218 (`isInviteRouteMissing`). Any other answer is a node that carries invitations.
      not_mounted: {type: bool}
  seats:
    via: {verb: GET, path: /v1/self/decisions}
    of: []
    carries:
      # A refusal that is not a bare 404 (a bare 404 is `NotOnThisNode`, which draws nothing new).
      refused: {type: bool}
writes:
  remove: {via: {verb: DELETE, path: "/v1/communities/{community_id}/members/{key_id}"}, sends: [], row: {family: "membership:{stage}", verb: attest, scope: community}, entered_at: community, stage: removal, confirm: true, observed_by: rooms.any}
  invite: {via: {verb: POST, path: "/v1/communities/{community_id}/invites"}, sends: [add_key, picked], row: {family: "membership:{stage}", verb: attest, scope: community}, entered_at: community, stage: proposal, confirm: true, observed_by: invites.not_mounted}
  add:    {via: {verb: POST, path: "/v1/communities/{community_id}/members"}, sends: [add_key, picked], row: {family: "membership:{stage}", verb: attest, scope: community}, entered_at: community, stage: widening, confirm: true, observed_by: rooms.any}
defs:
  listed:  "rooms = ok and rooms.kind = listed and rooms.any"
  legacy:  "invites = ok and invites.not_mounted"
  open_ok: "listed and not rooms.full"
  seat_unread: "listed and (seats = failed or (seats = ok and seats.refused))"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
instances:
  - id: rooms
    primitive: StateBlock
    of: rooms
    states:
      idle:             "rooms = idle"
      loading:          "rooms = pending"
      error:            "rooms = failed"
      refused:          "rooms = ok and rooms.kind = refused"
      not_on_this_node: "rooms = ok and rooms.kind = not_mounted"
      empty:            "rooms = ok and rooms.kind = listed and not rooms.any"
      populated:        listed
    was: {loading: community_roster_loading, error: community_roster_error, refused: community_roster_error, not_on_this_node: community_roster_not_on_this_node, empty: community_roster_empty, populated: community_roster_list}
  - {id: screen, primitive: CardShell, was: screen_community_roster}
  - {id: limit_widened, primitive: FieldRow, was: txt_community_limit_widened_reads}
  - {id: group_book, primitive: FieldRow, was: txt_community_group_book_unavailable}
  - {id: refusal, primitive: FieldRow, present: "refusal = refused", was: txt_community_refusal}
  - {id: write_unknown, primitive: FieldRow, present: "refusal = failed"}
  - {id: applied, primitive: FieldRow, present: "done = applied", was: txt_community_applied}
  - {id: invited, primitive: FieldRow, present: "done = invited"}
  - {id: section, primitive: CardShell, of: rooms, per: room, present: listed, was: "community_roster_section_$id"}
  - {id: member, primitive: ItemRow, of: rooms, per: member, present: listed, was: "row_community_member_${id}_$key"}
  - {id: member_late, primitive: FieldRow, of: rooms, per: member, present: "listed and rooms.late", was: "txt_community_roster_member_late.${id}_$key"}
  - {id: room_full, primitive: FieldRow, of: rooms, per: room, present: "listed and rooms.full", was: txt_community_room_full_}
  # The picker is the first thing drawn (contacts by name with the short key under it), the typed key a fallback beneath it.
  # A contacts read that is idle or in flight says so; one that failed says so and offers Try again; one that answered with nobody to offer says that.
  - {id: add_contacts_loading, primitive: FieldRow, present: "open_ok and adding and (contacts = idle or contacts = pending)", was: txt_community_add_contacts_loading}
  - {id: add_contacts_failed, primitive: FieldRow, present: "open_ok and adding and contacts = failed", was: txt_community_add_contacts_failed}
  - {id: add_contact, primitive: Choice, var: picked, present: "open_ok and adding and contacts = ok and contacts.other", was: "row_community_add_contact_$key"}
  - {id: add_no_candidates, primitive: FieldRow, present: "open_ok and adding and contacts = ok and not contacts.other", was: txt_community_add_no_candidates}
  - {id: add_key, primitive: Field, var: add_key, present: "open_ok and adding", was: input_community_add_member}
  - {id: seat_read_failed, primitive: FieldRow, per: room, present: seat_unread, was: txt_invitation_seat_read_failed}
  - id: remove
    primitive: ConfirmSheet
    while: "listed or not listed"
    shows: []
    confirm:
      - issue: remove
        on_ok:      [{set: {done: applied, adding: false}}, {ask: rooms}]
        on_refused: [{set: {refusal: refused}}]
        on_fail:    [{set: {refusal: failed}}, {ask: rooms}]
    was: {root: sheet_community_remove, fact_1: community_remove_fact_1, fact_2: community_remove_fact_2, fact_3: community_remove_fact_3, note: community_remove_note, confirm: btn_community_remove_confirm, cancel: btn_community_remove_cancel}
  - id: invite
    primitive: ConfirmSheet
    while: adding
    shows: [add_key, picked]
    confirm:
      - issue: invite
        on_ok:      [{set: {done: invited, adding: false}}, {ask: invites}]
        on_refused: [{set: {refusal: refused, adding: false}}]
        on_fail:    [{set: {refusal: failed, adding: false}}, {ask: rooms}, {ask: invites}]
    was: {root: sheet_community_invite, fact_1: community_invite_fact_1, fact_2: community_invite_fact_2, fact_3: community_invite_fact_3, note: community_invite_note, confirm: btn_community_invite_confirm, cancel: btn_community_invite_cancel}
  - id: add
    primitive: ConfirmSheet
    while: adding
    shows: [add_key, picked]
    confirm:
      - issue: add
        on_ok:      [{set: {done: applied, adding: false}}, {ask: rooms}]
        on_refused: [{set: {refusal: refused, adding: false}}]
        on_fail:    [{set: {refusal: failed, adding: false}}, {ask: rooms}]
```

```yaml csd:acts
acts:
  # The screen asks on its own when composed (`LaunchedEffect`), and each room's section asks for its invitations and its seat queue
  # when it is composed; the model writes each as a press.
  - {id: load_rooms, effect: [{ask: rooms}, {ask: contacts}]}
  - {id: load_room, per: room, present: listed, effect: [{ask: invites}, {ask: seats}]}
  - {id: refresh, effect: [{ask: rooms}, {ask: contacts}], was: btn_community_roster_refresh}
  - {id: remove_open, per: member, present: "listed and not rooms.own", effect: [{open: remove}], was: "btn_community_member_remove_${id}_$key"}
  - {id: add_open, per: room, present: "open_ok and not adding", effect: [{set: {adding: true, refusal: none, done: none}}], was: "btn_community_add_member_open_$id"}
  - {id: add_cancel, present: "open_ok and adding", effect: [{set: {adding: false}}], was: btn_community_add_member_cancel}
  - {id: add_contacts_retry, present: "open_ok and adding and contacts = failed", effect: [{ask: contacts}], was: btn_community_add_contacts_retry}
  - {id: add_submit_invite, present: "open_ok and adding and not legacy", enabled: "add_key != blank or picked = contact", reason: mobile.community_add_key_needed, effect: [{open: invite}], was: btn_community_add_member_submit}
  - {id: add_submit_add, present: "open_ok and adding and legacy", enabled: "add_key != blank or picked = contact", reason: mobile.community_add_key_needed, effect: [{open: add}]}
  - {id: seat_reload, per: room, present: seat_unread, effect: [{ask: seats}], was: "btn_invitation_seat_reload_$communityId"}
```

The checked blocks are as large as the screen's independent reads make them
(33,529 states, `formal/csd5/CSD103.tla` must reach the same count). Five reads
and four locals multiply; none can be merged without saying two different
things were one.

### 2.2 On a 0.6 node (edition 2)

A 0.6 node says `"edition": 2` on `GET /v1/federation/conformance`; the client
reads it in `NodeEdition` and gates v62 paths on it, never on a version string.
Everything below was **read from the 0.6 source** (CIRISServer `eb88049b`,
`src/communities.rs`, `src/rooms.rs`, `src/contacts_chat.rs`, and its
`FSD/SERVER_0_6_REV6_ROOMS_CHAT.md`, `REV10_PRIVATE_ROOMS.md`). **None of it was
observed on a running node.** The exact shapes are §3.2.

* **The roster is a different kind of list.** A room is private unless it was
  founded public (`private` defaults true), and in a private room every
  `members[].key_id`, and the row's own `my_key_id`, is a ROOM key (a voice
  the person holds in that room), not the person's key. So (a) no contact holds
  it, and every row is titled by its short key, the viewer's own included; (b) a
  contact who IS in the room is still offered as someone to invite, because the
  client compares the contact's person key with the room's keys (gap
  `candidates-by-room-key-0-6`); (c) the viewer's own row can be told by
  `my_key_id`. **Open (CIRISServer):** a person key (or a "this is you") on each
  member (open question 2).
* **No late flag, no cap, no rule to choose.** `joined_at` is `null` on every
  member, so `addedAfterFounding` is unknown for every row and nothing is
  flagged; `max_people` is `null` and no `community.two_people_only` or
  `community.room_full` exists, so a room is never "full"; every room is
  `consensus_protocol: "majority"`.
* **Roles are two words.** `founder` and `member`; the role chip says so.
  `roles` and `duty_holders` are sent beside it (the client reads `roles`).
* **Affiliations is empty.** Every row says `tier: community`, and `POST
  /v1/communities` with another tier is refused 400 `community.tier_unknown`, so
  the Affiliations roster draws its empty state on 0.6. Nothing is marked local:
  every room, whoever founded it, is under Communities (CSD-102 §1;
  `cohort_subkind` is never sent, **0.6: pending (CIRISServer#852)**).
* **Invite is the same route and a different answer.** `POST
  /v1/communities/{id}/invites` (and `…/members`, the 0.6 alias) is CSD-106's R3.
  It seals the invitation to each of the invitee's devices that the node holds a
  binding key for, and refuses 409 `membership.invitee_has_no_binding_key`
  ("That person has no device that can receive an invitation yet.") when it
  holds none. The request may carry the invitee's `introduction` rows (their
  `GET /v1/self/device-rows`); this roster sends none and there is no screen
  that gets them (CSD-106 open question 4). Until one exists, inviting a person
  this node has not met stops here.
* **A room keeps no list of invitations.** `GET …/invites` answers `invites: []`
  always (R4), the door is "Invite someone" (the route answered), the notice
  after sending is the only trace, and a room's pending seats are not rows of
  this list (CSD-106 §3.2 R7).
* **Remove is a counted removal, and it waits.** §3.2 R3: 200 when the removal
  concluded, 409 `community.quorum_pending` when the rule has not met it (the
  row is signed and sent, the member stays on the roster, nothing to collect).
  Naming your own room key leaves the room (`remove_member`, the same code
  path as `…/leave`).
* **The seat queue is a bare 404.** `GET /v1/self/decisions` is not in 0.6.0 (the next wheel answers 501 `self.decisions_not_in_0_6`), so
  the room's seat read answers `NotOnThisNode` and draws nothing; the queue is
  `GET /v1/chat/{id}/pending` (CSD-106 R7).
* **Contacts have no alias.** `GET /v1/contacts` on 0.6 sends `{key_id, node,
  identity, kind, dial_hints, recorded_at, contact}`: no `alias_override`, no
  `chat_community_id` (so a pair room's contact is not found, CSD-110 §2.2).


```yaml csd:model
# `membership:{stage}` is the row family of an invitation (stage proposal), a direct add (widening) and a counted
# removal (removal). The cell's roles, policy and confirm are the model's; the card's writes name their stage and the
# gate holds each `confirm:` to the cell at that stage.
- act: 'membership:{stage} attest'
  roles: 'founder member self'
  policy: 'cosigned'
  confirm: 'true'
```

```yaml csd:code_gaps
- id: roster-not-asked-drawn-as-loading
  card: 'before the rooms are asked for, the roster is in its own idle state; loading is only while a read is in flight (CSD/5 L3)'
  code: 'roomsOrState draws community_roster_loading for CommunityListRead.NotAsked as well as for Loading'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'CommunityListRead\.NotAsked, CommunityListRead\.Loading ->'
- id: roster-failure-drawn-as-refusal
  card: 'a refusal (the node answered no, with a reason id) and a failure (nothing readable arrived) are two states, refused and error'
  code: 'classify folds a transport failure into CommunityReadFailure.Refused(null, message), so both draw community_roster_error'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/CommunitiesViewModel.kt
  open_while: 'else -> CommunityReadFailure\.Refused\(null'
- id: roster-reread-keeps-rooms
  card: 'asking again drops the last answer first (CSD5.md section 6): Refresh draws the loading state until the node answers'
  code: 'refresh keeps the rooms already read and draws loading only when none are held, so the old sections stay on screen under a re-read'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/CommunitiesViewModel.kt
  open_while: 'if \(_rooms\.value !is CommunityListRead\.Loaded\) _rooms\.value = CommunityListRead\.Loading'
- id: direct-add-unconfirmed
  card: 'a direct add (a node with no invitations route, 0.5.216 and 0.5.217) widens the room, so it is sent only from a ConfirmSheet with the room, what changes and who signs (membership:{stage} attest at stage widening, confirm true)'
  code: 'the Add button calls CommunitiesViewModel.addMember at the press; only the invitation door has a sheet'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'if \(legacy\) viewModel\.addMember\(room\.communityId, addKey\) else inviting'
- id: invite-no-answer-reads-rooms-only
  card: 'an invitation that got no answer re-reads the room''s invitations (the read that shows what it wrote), as well as the rooms'
  code: 'a write that got no answer, or a 5xx, re-reads the rooms and contacts (refresh) and not the room''s invitations, so a sent invitation does not appear until the row is next composed'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/CommunitiesViewModel.kt
  open_until: 'answered = false\)[^}]*loadInvites'
- id: member-names-by-room-key-0-6
  card: 'a member is titled by the contact''s alias when this node has one'
  code: 'names compare the contact''s key with the member row''s key, which on a 0.6 private room is a room key, and a 0.6 contact has no alias; this closes only when the node sends a person key and an alias'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'contacts\.firstOrNull \{ it\.keyId == key \}\?\.aliasOverride'
  blocked_on: '0.6: next wheel (CIRISServer): names come from the member entry''s `person`; a 0.6 contact stores no alias and will not in 0.6.0 unless Eric asks, so any alias is a client-local label keyed by key_id'
  decides: 'CIRISServer'
  asked: 2026-12-05
```

## 3. Contracts (who)

Node URL only (CSD-102 §3 has the full table of the community routes and the
refusal shape). The 0.5 column is CIRISServer 0.5.217 to 0.5.246,
`src/communities.rs`. **The client picks the shape by `edition` on
`GET /v1/federation/conformance`** (`2` is 0.6, no member is 0.5.x), never by a
version string; where the shapes differ, §3.2 gives the 0.6 one (this screen needs no branch: every 0.6 difference it reads is a tolerant decode). Where a 0.6
route has none, the cell says `0.6: pending (CIRISServer)` and the screen
draws what §2.2 says.

| value | route | 0.5 | 0.6 (edition 2) |
|---|---|---|---|
| rosters | `GET /v1/communities` | `list_communities` :1418. Every room's `members` is the fold (record ∪ widenings − revocations): "the roster is the FOLD", module doc; a removed member is already gone. Pair rows are `kind: pair` | **different shape**, §3.2 A1: `kind` is always `room`, `joined_at` and `max_people` are `null`, `my_key_id`, `is_pair_room`, `chat_with` and `removal` are new, members are room keys in a private room |
| one room, re-read after a change | `GET /v1/communities/{id}` | `read_community` :1497. The shared view model re-reads the selected room after an add or remove applies (`loadDetail`); `community.not_found` for a room you are no longer in | **same room shape as A1**, §3.2 A2 |
| names, and who can be added | `GET /v1/contacts` | `list_contacts`, `src/contacts_chat.rs` (CSD-005). The add control offers a chip per contact not already in the room, and each member row is titled by the contact's alias when this node has one. A member need not be a contact; the roster is the node's, the names are a courtesy | **different shape**, §3.2 A4: no alias, no `chat_community_id` |
| add | `POST /v1/communities/{id}/members` `{key_id, role?}` | `add_member` :1524 → `direct_change` :1133. Target must be a contact (`community.not_a_contact`), not already in (`.already_member`); `founder_only` admits a founder OR an appointed `moderate` holder for a plain member (`tally` :752). **At 0.5.218 an alias for the invitation** (202 `{state: "invited"}`, `communities.rs::add_member` :1695), read as `CommunityChangeOutcome.Invited`, never an applied add. Called only on a node without the invites route (§3.1) | **the invitation's alias**: CSD-106 §3.2 R3 (the same request and answer). No direct add exists on 0.6 |
| invite | `POST /v1/communities/{community_id}/invites` `{key_id, role?}` → 202 `{state: "invited", proposal_id, …, expires_at}` | `communities.rs::invite` :1725 (0.5.218). One inviter: a founder under `founder_only`, any member otherwise; a contact grant is NOT required. Sent by `CommunitiesViewModel.invite` behind the `community_invite` confirm (CSD-106) | **served**, CSD-106 §3.2 R3: `{key_id, role?, introduction?: [hex]}`; this roster sends no `introduction`. `membership.invitee_has_no_binding_key` until the node holds a binding key for the invitee |
| the invitations | `GET /v1/communities/{community_id}/invites` → `{community_id, invites: [{proposal_id, invitee_key_id, role, proposer_key_id, proposed_at, expires_at, state, reply_id}], seated_now}` | `list_invites` :1808 (0.5.218). Read per room section (`loadInvites`). A bare 404 is an older node: the room keeps the direct add. A founder's read seats an accepted invitee of a `founder_only` room | **served, always empty**, CSD-106 §3.2 R4: `{community_id, invites: []}`; no `viewer_key_id`, no `seated_now` |
| withdraw | `DELETE /v1/communities/{community_id}/invites/{proposal_id}` | `withdraw_invite` :1888 (0.5.218). The proposer only (`membership.not_the_proposer`). Offered only where the row's `proposer_key_id` is the viewer's own key; with no key readable, on every pending row, and the node answers by id. One step (CSD-106) | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05), with no withdraw verb: a sent invitation lapses (the 2-hour envelope, the 7-day proposal) or is declined. The next wheel answers 501 `community.invite_withdraw_not_in_0_6`, and the client hides the Withdraw door (CSD-106 gap `withdraw-0-6`) |
| who may seat an accepted invitee, and how many have signed | `GET /v1/self/decisions?circle={community_id}` → `kind: quorum_cosign` items with `required`, `eligible`, `my_answer`, `signed` | `list_decisions` / `seat_decisions` (0.5.246; `signed` 0.5.247). The node's queue, read per room beside its invitations. The row matches an invitation by `decision_id` (`quorum_cosign:{proposal_id}`); the client computes no part of the rule. A failed read draws a line and Reload (`txt_invitation_seat_read_failed`, `btn_invitation_seat_reload_{room}`). Full contract in CSD-106 §3 | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05): a bare 404 today, 501 `self.decisions_not_in_0_6` on the next wheel, so nothing is drawn. The 0.6 queue is `GET /v1/chat/{id}/pending` (CSD-106 R7) |
| approve a seat | `POST /v1/self/decisions/{decision_id}/answer {answer: "approve"}` → 200 `applied` / 202 `decisions.awaiting_members` | `answer_decision` (0.5.247). Behind a confirm (seating widens the room); a 202 is a recorded answer, not a seat. Full contract in CSD-106 §3 | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05): 501 `self.decisions_not_in_0_6` on the next wheel. A room's approval is `POST /v1/chat/{id}/pending/{attestation_id}/voice` (CSD-106 R8) |
| who "you" are, for Withdraw | `viewer_key_id` beside `invites` (**0.5.219 addition**), else `GET /v1/setup/owned-nodes` → `owner` | the list's own `viewer_key_id` is preferred; on 0.5.218, which does not send it, the view model reads `owned-nodes` once (`CommunitiesViewModel.myKeyId`), the same source the household roster uses (CSD-101) | served `{owner, nodes}` (`auth/bootstrap.rs`); nothing to withdraw on 0.6. A room row's own `my_key_id` names the viewer's ROOM key, which is what tells the viewer's own row |
| remove | `DELETE /v1/communities/{id}/members/{key_id}` | `remove_member` :1556. Naming yourself is leaving (:1569); `community.last_founder` guards an orphaned room | **different shape**, §3.2 A3: 200 `{community_id, op, key_id, attestation_id}`; 409 `community.quorum_pending` with no envelope |
| a pair room | `kind: pair` on a list row | `kind_of` :202; `community.pair_room_fixed` (409) for any roster change on it, :291 | served: `kind` is always `room`; `is_pair_room` and `chat_with` mark it; 409 `community.pair_room_fixed` on an invitation (§2.0); a removal on it is not stated (open question 1) |
| widened reads | — | module doc, "What a widened member cannot do yet": listed, shown and sealed to; refused by the message read gate (`chat.not_a_member`) until CIRISPersist#907. #907 is **fixed in persist v49**; the server markers (the module doc and the ignored `…_cirispersist_907` test, both still on `integ/0.5.218`) clear with CIRISServer#700 | no widened plane in the list: a member is seated or not. The sentence stays until a release carries #700 |
| the room's rule at creation | `POST /v1/communities` `consensus_protocol` | **at the persist 61.0.2 pin (0.5.245), not built yet**: persist refuses `founder_only` for a room (`founder_only_above_family`), so the node defaults to `majority` and the client drops the "The founder" chip. `quorum:` is refused at create, so the "A set number" chip and its M field go too. They come back when persist v62 lets a quorum room grow (CIRISPersist#1173). "Everyone" (`unanimous`) stays: from persist 61.0.2 (#1192) a removal needs every other member, and those voices must be a strict majority of the roster, so at two members nobody can be removed and leaving is the exit. The removed member's own signature never counts. Admissions still need every member. A stored `founder_only` room is frozen until its founder's node moves it to `majority` (no route; a per-founder loop), and reads as frozen: only leaving works. A household keeps `founder_only` | the request has no rule member; every 0.6 room is `majority` (`CONSENSUS`, `rooms.rs`). CSD-102's |
| who moderates a `majority` room | the duty reads (`is_named_moderator`, `moderators_of`) | CIRISPersist 61.0.2 (#1195): active founders and the people they delegate to, in every room. Being a member grants nothing. From 61.0.3 a moderator alone cannot remove a member in any protocol (`RosterAuthorityUnauthorized`, #1200): removal takes the room's protocol signatures, and a founder or delegate may take down chat content (#1199). Until the pin no client may badge a non-founder as a moderator | `duty_holders` is sent (`{duty: [key_id]}`); not read by this screen |
| the invite window and the approval floor | none | **not built** (CIRISServer#796) | same |
| a moderator's lapse, and merit | none | **not built** (CIRISServer#795) | same |
| the moderator chain, and a founder's appointment | none | **not built** (CIRISServer#688): today "no moderator appointed" and "the chain could not be read" are the same empty list (CSD-102 §2) | `0.6: pending (CIRISServer)` |

### 3.1 Nobody joins without their own consent

**Adding someone to a family or a community requires their consent**,
founding members included (CIRISConstitution#133; persist enforces it in
CIRISPersist#955, v52: one inviter proposes, the invitee accepts or declines,
the quorum stays on the admitting record). **CIRISServer 0.5.218** carries it,
and 0.6 does (a founding that names anyone but the founder is 409
`membership.founding_member_unsigned`). On this card (CSD-106):

* **each room's add is "Invite someone"** on a node that answers
  `GET /v1/communities/{id}/invites`: the key field and contact chips
  (anyone already invited and unanswered is left out), then a
  three-fact confirm, then `POST …/invites`. The notice says "Invitation sent.
  They join only if they accept.", never "Done: add".
* **pending rows** under the room's members (CSD-106), never counted as members:
  pending (with "expires {date}", and Withdraw on your own), accepted,
  declined, expired. A 0.6 room has none.
* **an accepted invitee of a quorum room** is seated by the members through
  `…/changes/envelope {op: add}` → cosign → assemble on 0.5 (a co-signed
  widening, refused `membership.awaiting_acceptance` without the acceptance),
  which this client does not call: the row says "this app can't start that yet".
  On 0.6 it is a pending widening a member voices (CSD-106 R7, R8).
* **an older node** (a bare 404 on the invites route) keeps "Add someone" and
  the direct add. A confirmed invitation that meets a bare 404 sends nothing
  in its place; a direct add answered 409 `membership.consent_required` (an
  unreleased node build, CIRISServer#700) re-reads the invites route and offers
  Invite if served.
* **no self-join on 1.0** (owner's ruling): a public room's "Join" is asking a
  member to vouch; `POST /v1/communities/{id}/join` answers 403
  `community.private_room` for a private room and 409
  `membership.join_by_vouch_only` and no screen calls it (CSD-106, CSD-102).

Unaffected: remove, role changes, re-adding someone already active (still
`community.already_member`), and pair rooms, whose invitation is the chat's
own (`POST /v1/chat`, CSD-091).

### 3.2 The 0.6 contracts (edition 2)

Read from CIRISServer `eb88049b`; none observed on a node. `reason_id`s are the
node's; the sentence is in `error` or `detail`. The **owner gate** (every route
below) answers 401 `auth.owner_gate.missing_bearer`, 401
`auth.owner_gate.invalid_session`, 403 `auth.owner_gate.not_owner`, 403
`auth.owner_gate.node_unowned`, 503 `auth.owner_gate.store_unavailable`, 503
`auth.owner_gate.no_self_identity`. The reads of `communities.rs` also refuse a
delegate without the chat-read verb 403 `community.delegation_denied`; its
writes refuse a delegate 403 `community.delegate_may_not_author` and a node that
cannot sign for the owner 403 `community.author_signer_unavailable`. An unserved
0.6 route answers a bare empty 404; a 404 with a body is a refusal.

* **A1 `GET /v1/communities`.** No request (the `after` the client may send is
  ignored). The handler first reads the node's mailbox. 200 `{communities:
  [room…], total, resume: null}`. `room` = `{community_id, name, kind: "room",
  tier: "community", cohort_scope: "community", private, consensus_protocol:
  "majority", founded_at (RFC 3339), member_count, max_people: null,
  is_pair_room (bool), chat_with (string or null), removal: {voices_needed:
  n or null, floor, counted_over}, my_key_id (string or null), my_role: "founder"|"member"|null, members: [{key_id, role:
  "founder"|"member", joined_at: null}], roles: {role: [key_id]},
  duty_holders: {duty: [key_id]}, call}`. In a private room (the default)
  `members[].key_id` and `my_key_id` are room keys, in a public one the
  person's. Both `my_key_id` and `my_role` are null when this node holds no
  voice of the person's in that room; then no row is known to be the viewer's own. A pair room that lost a both-open race is left out. Refusals: the
  owner gate, `community.delegation_denied`, 503 `community.undecided`, 503
  `chat.store_unavailable`.
* **A2 `GET /v1/communities/{id}`.** The same `room`. 404
  `community.not_found` for a room that is not there and for one the caller is
  not in, alike. Refusals as A1.
* **A3 `DELETE /v1/communities/{community_id}/members/{key_id}`.** No body;
  `key_id` is a key on the roster. 200 `{community_id, op: "remove", key_id,
  attestation_id}`; when `key_id` is the caller's own room key it is a
  resignation: 200 `{community_id, op: "leave", attestation_id}`. The removal is
  counted over the other members and needs the community floor of voices
  (`removal_floor_met`): short of it the node has signed the caller's voice,
  sent it to the others, and answers 409 `community.quorum_pending` ("The room's
  rule needs more signatures before this change takes effect.") with **no
  `change_envelope`**, no signatures to collect and no `…/changes/*` route; the
  key stays on the roster. In a room too small to meet the community floor (`removal_floor_met`) it can
  never conclude, so the exit is leaving. Refusals: the
  owner gate, `community.delegate_may_not_author`,
  `community.author_signer_unavailable`, 404 `community.not_found`, 404
  `community.not_a_member` (the key is not on the roster), 409
  `community.quorum_pending`, 409 `chat.epoch_closed`, 409
  `write_author_has_no_wrap_target`, 503 `chat.room_keys_unavailable`, 503
  `community.undecided`, 502 `chat.write_failed`, 503 `chat.store_unavailable`.
  A 5xx, or no answer, to this write is drawn as not known
  (`txt_community_roster_write_unknown`), never as the node's no: the row may
  have been put. The same holds for the invitation write (CSD-106 R3).
* **A4 `GET /v1/contacts`.** No request. 200 `{contacts: [{key_id, node,
  identity, kind, dial_hints, recorded_at, contact: true}], total}`. No
  `alias_override`, no `chat_community_id`, no `chat_started`. Refusals: the
  owner gate, 403 `contacts.delegation_denied`, 503 `contacts.store_unavailable`.
* The invitation (`POST …/invites`, `…/members`), its list (`GET …/invites`),
  the room's pending list and voice are **CSD-106 §3.2 R3, R4, R7, R8**; the chat
  that founds a pair room is **R9** and CSD-091's. They are cited, not repeated.

**Refusal ids with no English in `en.json`** among the ones above:
`chat.epoch_closed` and `write_author_has_no_wrap_target` (A3). R3's four
(`membership.binding_key_malformed`, `mailbox.envelope_invalid`,
`membership.mailbox_unavailable`, `rooms.person_record_not_held`) are CSD-106's
list. The sentence a node sends for `chat.write_failed` ("The message couldn't
be saved.") and `chat.store_unavailable` is a chat's, not a roster change's.

### 3.3 What each write puts

| write | route | CC cell (`packaging/model/`) | what the server source says it puts |
|---|---|---|---|
| Remove | `DELETE …/members/{key_id}` | `membership:{stage}` attest, stage `removal`, confirm true, roles member, policy cosigned | 0.6: persist's `counted_removal` row signed by the person's room voice (`rooms.rs` `remove`); the family string is not stated in this source. Naming your own key: a `resign` row, stage `resignation`, confirm false |
| Invite | `POST …/invites` | `membership:{stage}` attest, stage `proposal`, confirm true | `membership:proposal:v1` row (7 days) plus a sealed envelope that holds 2 hours (CSD-106) |
| Add (0.5.216–217) | `POST …/members` | `membership:{stage}` attest, stage `widening`, confirm true | 0.5: a counted widening (`direct_change`); not stated in the 0.6 source (the route is the invitation's alias) |
| Withdraw, Approve | CSD-106 | CSD-106 | CSD-106 |
| every read | `GET …` | no write cell | reads of persist's seat lane and the node's voice table; no row family stated |

## 4. Flow (how)

The draft is `testing/flows/drafts/csd-103-community-roster.yaml`. Land on
`CommunityRoster`.

```yaml
expect:
  visible: [screen_community_roster, txt_community_limit_widened_reads, txt_community_group_book_unavailable]
```

With a room founded (CSD-102's flow founds one), its section shows its one
member and the add control:

```yaml
expect:
  state: populated
  count: {of: "row_community_member_*", min: 1}
```

*Cannot assert on one node:* an add or an invitation (the target must be a
person this node has met), a remove, a late member's flag, or a pair room.
On a 0.6 node the one member is the viewer's own, titled by a short room key,
with no Remove.

## 5. QA plan

**Platforms.** All five.

**Acceptance — functional**
1. The roster is the node's fold; nothing is inferred from Contacts except a
   display name.
2. A late member is flagged from `joined_at` > `founded_at`, and an unparseable
   or absent instant is not flagged (`CommunitiesLogicTest.aMemberAddedAfterFoundingIsLate_andUnknownIsNotLate`).
3. A pair room is left off this list and listed in Chats (CSD-110) under
   Communities and never under Affiliations
   (`CommunitiesLogicTest.chatsShowPairRoomsAtTheCommunityTierOnly`). On 0.6
   there is no `kind: pair`; nothing here is asserted about it.
4. Each tier is placed only in its own circle, and no placement is agent-only
   (`CommunitiesLogicTest.eachTierLivesInItsOwnCircle`).
5. A change the node did not answer is never drawn as a refusal, and a removal
   the node held for signatures is never drawn as a failure (unit tests in `commonTest`, named when they land).

**The CSD/5 model (§2.1).** `check_csd5.py` reaches **33,529 states** and finds
no law broken (the two L5 debts are the Add button's, §2.1). TLC on
`formal/csd5/CSD103.tla` must reach the same count and no violated invariant
(CI runs it). The model has no write in flight, so no Stop. **Read from source,
not observed on a node:** every `where:` clause, every 0.6 shape in §3.2 and
every claim of §2.2. **Observed:** nothing on this card.

**Not tested here.**
* Whether a removed member's future reads fail — the DEK rotation is the
  node's (CC 4.4.3.2.2), and a client fixture cannot observe it.
* Peer-authored roster rows: persist before v49 admits them on signature alone
  (CIRISPersist#908), so a row another node wrote can appear here without the
  room's rule having been checked by this node. Not visible on the card.
* The transcript of a room of more than two, and the Chats list — CSD-091's and
  CSD-110's.

**Open questions**
1. Does the node refuse a removal on a pair's room, as it does an invitation
   (`community.pair_room_fixed`)? Decides: CIRISServer. The marker itself
   (`is_pair_room`, `chat_with`) is served.
2. Does a 0.6 member row carry the person (a person key, or "this is you")
   beside the room key, so names, "already in the room" and the viewer's own row
   can be told? Decides: CIRISServer.
3. Which row family does a counted removal put, and is a removal naming
   oneself a `membership` `resignation` stage? Decides: CIRISConstitution (the
   cell says `removal` and `resignation`; the source does not name the family).
4. Do `/v1/self/decisions`, the invite DELETE and `…/changes/*` return for
   0.6.0? **Answered** (CIRISServer, 2026-12-05): no, none is in 0.6.0 (CSD-106
   open question 3). Whether any comes into 0.6.0 is Eric's scope call.
5. Does Refresh drop the rooms until the node answers (CSD5.md §6), or keep
   them? Decides: Eric. If keep, gap `roster-reread-keeps-rooms` becomes a model
   change, not code. The refresh is shared with CSD-110 and CSD-102.
