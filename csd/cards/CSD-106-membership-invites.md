# CSD-106 — Invitations to a household or a community (nobody joins without saying yes)

**CSD**: CSD-106 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: CIRISConstitution#133 (the normative text); CIRISPersist#955; CIRISServer#700
**Extends**: CSD-100 (the household hub) · CSD-101 (the household roster) · CSD-102 (the community hub) · CSD-103 (the community roster). **No new card** (§2).
**Reads with**: CSD-005 (People: a pair room's invitation is answered there) · CSD-091 (the chat a pair room opens) · CSD-110 (the rooms list, where the inbox is drawn)
**Flow**: `testing/flows/drafts/csd-106-membership-invites.yaml` (a draft flow; floor `unreleased`)

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**A person is added to a household or a community only by accepting an
invitation themselves. The person invited sees every invitation addressed to
them, with who sent it, to which group, in which role and until when, and
accepts or declines it. The person who invited sees it waiting until it is
answered or expires.**

Adding someone to a family or a community requires their consent, **founding
members named when the group is formed included** (CIRISConstitution#133):
a member is admitted only by their own signed acceptance (CC 4.4.3.2.3). Nodes
older than CIRISServer 0.5.218 do not enforce this: they admit a new member on
the existing members' signatures alone, so a founder can enrol any key they can
name and that person's node starts receiving the group's rows and key wraps.
Serves **Contextual
Integrity** and **Integrity**: joining a `cohort_scope: family` or `community`
roster changes who can read what, in both directions (CC 4.4.3.4.1 wraps every
extant family DEK to a new member), so it must be the joiner's own signed act.

**Reverse quorum is not a membership rule.** It stays CSD-070's commons
objection brake and is not offered here.

**On a 0.6 node the same promise holds with other machinery** (§2.2, §3.2). An
invitation is a sealed envelope to the invitee's devices plus the inviter's
signed `membership:proposal:v1`; the invitee's node keeps it until they answer;
nobody is seated without their own acceptance. A public room is not joined by
asking at its door: `POST /v1/communities/{id}/join` on a public room always
answers 409 `membership.join_by_vouch_only` (a private room 403
`community.private_room`), and "Join" means asking a member to invite you (the owner's
ruling: no self-join of a public room on 1.0; CIRISServer e06b8e71 has no
request route, so a member invites and the person accepts). This card has no
screen for that ask; CSD-102 carries the affordance, and it needs no new route.

## 2. Surface (what)

```yaml csd:surface
surface: layer-family
screen: LayerFamily
scopes: [layer-family, layer-local-community, layer-global-communities]
```

**No new card: this extends four that exist, found by the routes they call**
(`packaging/check_csd_routes.py`). The cards that called the roster-growing
routes are the places the invitation replaces them:

| role | where it is | the card it extends | what it replaces |
|---|---|---|---|
| **the inviter's Invite and pending rows** — "Invited: waiting for them to accept · expires {date}" under the members, Withdraw on your own, and "Propose adding" on an accepted row of a quorum household | Family › People › Household; Local community / Communities and affiliations › People | CSD-101 (`HouseholdMembers`), CSD-103 (`CommunityRoster`) | `POST /v1/families/{id}/members`, `POST /v1/communities/{id}/members` |
| **founding alone** — on a node that carries invitations the founding cards drop their member chips and say "you form it on your own, then invite" | Family › Rules; the two community Rules hubs | CSD-100 (`LayerFamily`), CSD-102 (`LayerLocalCommunity` / `LayerGlobalCommunities`) | `members` on `POST /v1/families` and `POST /v1/communities` |
| **the invitee's inbox** — accept or decline | the same hubs, above the household or community list | CSD-100, CSD-102 | none; it is new |

The inbox sits on the hub because the person invited is by definition not in
the group yet: its roster screen has nothing to show them, while the hub is
where "You're not in a household yet" and "You are not in any community yet"
already stand. One app-scoped view model (`InvitationsViewModel`) reads
`GET /v1/self/invites` once for all three hubs; the household hub draws the
`family` rows and each community hub the `community` rows
(`inboxFor`, `ui/screens/InvitesSupport.kt`). A pair room's invitation is left
out: a two-person chat is answered by opening it (CSD-091, `POST /v1/chat`).
**A row's `tier` places it on its own list and hub** (`community` →
Communities, `affiliations` → Affiliations, both in Communities and
affiliations › Chats and Rules). A row without `tier` (no server sends it yet)
is drawn on **both** rather than hidden from either (§6).

**The invite sheet says what the new member can read.** Before an invitation is sent
(CSD-103's invite sheet; its three facts are *who*, *what changes* and *who signs*), the
*what changes* fact says that the new member will be able to read the messages already
in the room: "They will be able to read the messages already in this room." Read
access is decided by the roster (CC 5.2), so a person seated later gets earlier rows
(CIRISServer measured it live on ebed33ab, 2026-12-05). It is one sentence in the same
fact because a ConfirmSheet has three fact slots, and it is said for every room, pair
rooms excepted (a pair has no invite).

**Accept is behind a ConfirmSheet with three facts; Decline takes one step.**
The sheet names *who invites you* (the inviter, by your contact's name for them
when you have one), *into what* ("The Okafors (household), as Member"), and
*what accepting means*. Accepting a household: "You say yes with your own key.
You're in the household once it seats you; then you can read what it already
shares, and its members see what you share with it." Accepting a community adds
that under a rule needing more signatures the members still have to sign.
Accepting widens who can read what, so the pinned table confirms it
(`membership:{stage}` attest at stage `acceptance`: `confirm` true). Declining
is a way out: the same row family at stage `decline` has `confirm` false (CC
4.5.13, `packaging/model/`; settled for every invitation, 2026-12-02), so
Decline sends at the press and no sheet stands in front of it. The code still
asks a three-fact confirm for Decline (§2.1, gap `decline-confirmed`). A
declined invitation is final for that invitation; inviting again is a new one.
Withdrawing an invitation you sent is also a way out and also one step
(`membership:{stage}` withdraw: `confirm` false); the code asks a confirm there
too (gap `withdraw-confirmed`).

**Old nodes keep the direct add, detected by the route.** A bare 404 (no
`reason_id`) on `GET …/{id}/invites` or `GET /v1/self/invites` is a node older
than 0.5.218: the roster keeps "Add someone" and its confirm, the hub says
"This node can't carry invitations yet", never "you have none". A refusal
*with* an id (`family.not_found`, `membership.owner_session_required`) is a
node that has the route and said no, and decides nothing about support. Two
act-time answers are taken at their word: a confirmed invitation that meets a
bare 404 sends **nothing** in its place (a direct add is a different act) and
the roster switches to Add, saying why (`mobile.invites_node_adds_directly`);
a direct add answered 409 `membership.consent_required` (an unreleased node build)
re-reads the invites route and offers Invite if it is served. A direct add
answered 202 `{state: "invited"}` (0.5.218's alias) is reported as an
invitation, never as "Added".

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:membership_invitation
    use: display-only
    type: string
    example: "Ada invited you as Member · Until 15 Oct 2026"
    renders: "the invitee's inbox row: the group's name (or a short id when this node does not hold its record), 'Ada invited you as Member', and 'Until {date}'. The group, the inviter, the role and the expiry come from the proposal row as GET /v1/self/invites sends it; nothing is inferred from a roster the invitee cannot read"
    tag: "invitation_row_*"
  - ceg: x_private:membership_acceptance
    use: emit
    type: string
    example: "att-9"
    renders: "Accept, behind the three-fact confirm, signed with the invitee's own key. The notice is 'Accepted. You're not in it until the group seats you.', never 'Joined'"
    tag: "btn_invitation_accept_*"
  - ceg: x_private:membership_decline
    use: emit
    type: string
    example: "att-9"
    renders: "Decline, one step, signed with the invitee's own key. The notice is 'Declined.'; the row goes on the re-read. The invitation is final: joining later takes a new one"
    tag: "btn_invitation_decline_*"
  - ceg: x_private:membership_invitation_pending
    use: display-only
    type: "enum[pending,accepted,declined,expired]"
    example: "pending"
    renders: "on the inviter's roster (CSD-101 / CSD-103), one row per invitation under the members: 'Invited: waiting for them to accept', 'Accepted: waiting to be seated' (founder_only) or 'Accepted: waiting for the members to sign' (a quorum, and every room at persist v61, where `majority` is the default: the acceptance is the second voice only in a room of one), 'Declined', 'Expired'. `joined` is already a member row and `withdrawn` is gone, so neither is drawn; none is counted as a member"
    tag: "row_layer_family_pending.*"
  - ceg: x_private:membership_invitation_expires_at
    use: display-only
    type: timestamp
    example: "2026-10-15T00:00:00+00:00"
    renders: "'Until {date}' in the inbox and 'expires {date}' on a pending roster row, from the proposal's signed expires_at (14 days by default, at most 30; on 0.6 the inbox row's date is the node's display default, arrival plus 14 days, not the signed proposal's, §2.2). The client never judges expiry on its own clock: the node's `state` says expired"
    tag: "invitation_expires_*"
  - ceg: x_private:membership_invite_withdraw
    use: emit
    type: string
    example: "att-1"
    renders: "Withdraw, one step, on a pending row whose `proposer_key_id` is the viewer's own key: the list's `viewer_key_id` (0.5.219+) when sent, else the owner from GET /v1/setup/owned-nodes (`withdrawShown`, `viewerOf`). Someone else's invitation shows none. Only when no key is readable is it offered on every pending row, and the node refuses anyone but the proposer by id (`membership.not_the_proposer`)"
    tag: "btn_invitation_withdraw_*"
```

```yaml csd:states
populated: {tag: invitations_list, renders: "the 'Invitations' heading and one row per open invitation of this hub's kind, newest first"}
empty:     {tag: invitations_empty, renders: "nothing visible: no invitations is the normal case, and the hub's own empty state speaks. A zero-height marker carries the tag"}
loading:   {tag: invitations_loading, renders: "a progress affordance and no sentence"}
error:     {tag: invitations_error, renders: "'Couldn't read your invitations.' with the node's refusal by id. A node without the route is its own block, invitations_not_on_this_node: 'This node can't carry invitations yet. It needs ciris-server 0.5.218 or newer.', never 'you have none'"}
```


### 2.1 The screen as a function of its inputs (CSD/5)

This section models `ui/screens/InvitesScreens.kt`, the one file that draws an
invitation: the invitee's inbox on a hub (`InvitationsInbox`), the inviter's
pending rows on a roster (`PendingInvites`), and the seat confirm
(`SeatApproveConfirm`). `packaging/check_csd5.py` walks every state the blocks
allow and checks the thirteen laws in each (`FSD/CSD5.md`); the same model is
`formal/csd5/CSD106.tla`. The blocks draw the screen as the code builds it
today, on a 0.5 node and on a 0.6 node, in every place the gate can hold it.
In four places the code as built breaks a law, and the gate refuses it: a
confirm sheet in front of Decline and in front of Withdraw (L6, the pinned cells
are one step), an inbox drawn as loading before it is asked (L3), and a roster
that draws nothing for four of its states (L2). The checked blocks draw the
right behaviour there and each difference is a `csd:code_gaps` entry (below).
The code as built is in the `csd5-draft` fence after the acts: the gate does
not check it (`CSD5_GUIDE.md`, the draft fence), and it is what a reader
should believe of today's build until the gaps close.

* **One context key, `circle`.** The inbox is drawn on three hubs (Family › Rules,
  and the two community Rules hubs, as `family`, `community`, `affiliations`) and
  the pending rows on the matching rosters. They are different screens of one
  composable file; the model holds them in one state so the rows and the hub
  share the reads they really share. A row is drawn on a hub by the rule in
  `inboxFor`: a household row on the household hub, a community row on its tier's
  hub, a community row with no `tier` on both community hubs.
* **Three reads, no edition read.** Nothing in this file branches on the node's
  edition. What differs on 0.6 is what the node answers, and the carries cover
  both: a 0.6 inbox row is always `place: both` (it sends `group_kind: community`
  and no `tier`), a 0.6 room's invitation list is always empty (`roster.state:
  none`), and a 0.6 node serves no `/v1/self/decisions` (`seats.kind:
  not_mounted`). The edition is a context for the code that is not in this file
  (§3.2).
* **`roster.state` and the seat reads are derived** from the node's rows by
  `rosterInvites`, `withdrawShown` and `seatStatus`; they are the first row the
  screen draws, not the payload. The household's rule (`accepted_quorum`) is read
  with the household or the room, not with the invitation list.
* **Not in the model, and why.**
  *The send door.* "Invite someone", the contact picker, the direct-add door of a
  node without the invites route, and the invite and withdraw sheets are drawn by
  `HouseholdsScreen.kt` and `CommunitiesScreens.kt` (CSD-101, CSD-103); the sheet
  `seat_propose` is listed here only because the "Propose adding" press opens it.
  *What a roster does not draw.* `PendingInvites` draws nothing for a roster
  that is not asked, is loading, is not on this node, or is empty; the checked
  `roster` block draws a state for each (gap `roster-draws-nothing`), the draft
  fence says what the code draws.
  *The hub of the notice.* The notice "You accepted" or "You declined" is drawn
  only on the hub the answered row belonged to; the model carries no hub for it
  and draws it on every hub (it over-draws, never under-draws).
  *A re-read in flight.* The inbox and the invitation lists keep their last rows
  on screen while a re-read is out (gap `reread-keeps-rows`); `ask` drops the
  answer first (`CSD5.md` §6), so the model draws loading in that window.
  *An answer in flight.* Accept, Decline and Withdraw are disabled while an
  answer is being sent and draw no reason; the model sends instantly (`CSD5.md` §6
  item 1).
  *More than one invitation.* A `per:` instance is checked for one row; two rows
  do not interfere because the proposal id is in each tag.
  *Which household or room a roster belongs to.* Each has its own list; the model
  follows one.
  *Pair rooms.* `inboxFor` leaves them out; CSD-005 and CSD-091 answer them.
  *Words.* The group's name or short id, the inviter's name, the role word and the
  date are text, not state.

**The tie to the Kotlin.** `InviteTags` builds every tag from constants and
one-line builders, which the scan reads (`FSD/CSD5.md` §3). Each old tag is under
`was:`. Two are not: `AnswerConfirm` passes `tagPrefix` as an `if`, which the scan
reads as the bare constants `invitation_answer_accept` and
`invitation_answer_decline`, not as the sheet's seven tags, so the accept
sheet's `was:` names the bare constant, and the decline sheet is in the draft
fence only.

| the Kotlin today | derived (this model) |
|---|---|
| `invitation_answer_accept` (the prefix of the accept sheet) | `sheet_layer_family_answer_accept` and its slots |
| `invitation_answer_decline` (the prefix of the decline sheet) | none in the checked model: Decline is one step; the draft fence has the sheet the code opens (gap `decline-confirmed`) |
| `invitations_error` | `state_layer_family_inbox__error` (no answer) and `__refused` (the node refused); one tag draws both |
| `invitations_roster_error` | `state_layer_family_roster__error` and `__refused`, likewise |
| `invitation_expires_<id>` | `txt_layer_family_invite_until.<id>` in the inbox and `txt_layer_family_pending_until.<id>` on a roster row: the builder is shared |
| `btn_invitation_accept_<id>` | `btn_layer_family_accept.<id>`; and `btn_layer_family_accept_affiliation.<id>` for a row of group kind `affiliations`, whose press opens no sheet |
| `COMMUNITY_CONFIRM_INVITE`, `COMMUNITY_CONFIRM_WITHDRAW`, `FOUND_ALONE_*` | not in this file: CSD-103 and CSD-102 |

```yaml csd:inputs
context: [circle]
# A circle with no invitation surface (Just me and the federation draw no inbox and no roster): the card has nothing to show
# there, on purpose, so it ends the card (CSD/5 L14).
terminal: "circle in [self, federation]"
terminal_why: "CSD-106 section 1: the inbox and roster are drawn in Family, Communities and Affiliations; Just me and the federation draw neither, so the card has nothing to press there"
local:
  # InvitationsViewModel.refusal: the node's refusal of the last answer (refused), or an answer that
  # never came (failed): the two are different outcomes and the inbox is read again after either.
  refusal: {type: enum, values: [none, refused, failed]}
  # InvitationsViewModel.answered: what was just answered, said once.
  notice:  {type: enum, values: [none, accepted, declined]}
reads:
  # GET /v1/self/invites at the node URL, read once for the three hubs (`InvitationsViewModel`).
  # 0.5.218: src/membership_invites.rs::inbox. 0.6: the same route (src/membership_invites.rs).
  inbox:
    via: {verb: GET, path: /v1/self/invites}
    of: []
    carries:
      # listed: the node answered 2xx. refused: a non-2xx that is not a bare 404 (a reason id,
      # or another status). not_mounted: a bare 404, a node older than 0.5.218.
      kind:    {type: enum, values: [listed, refused, not_mounted]}
      # Which hub the first invitation belongs on, by `inboxFor`: a pair room's row is left out;
      # `family` -> household; `community` with a `tier` -> that tier's hub; `community` with no
      # `tier` -> both community hubs; `affiliations` (0.5.222+) -> the affiliations hub.
      # 0.6 sends `group_kind: community` and no `tier` on every row, so only none and both.
      place:   {type: enum, values: [none, household, community, affiliations, both]}
      # The row's `group_kind` is the literal `affiliations` (0.5.222+). Never on 0.6.
      affil:   {type: bool}
      # The row carries an `expires_at` the client can read as a date.
      expires: {type: bool}
    where:
      - "inbox.kind = listed or (inbox.place = none and not inbox.affil and not inbox.expires)"
      - "inbox.place != none or (not inbox.affil and not inbox.expires)"
      - "not inbox.affil or inbox.place = affiliations"
  # GET {families,communities}/{id}/invites, as a roster reads it (GroupInvitesRead). 0.5.218: the
  # family and community `list_invites`. 0.6: a household's list is `{family_id, invites: [{proposal_id,
  # voices}], total}` and a room's is always `invites: []` (src/family_api.rs :1000, src/communities.rs :378).
  roster:
    via: {verb: GET, path: "/v1/communities/{community_id}/invites"}
    of: []
    carries:
      kind:     {type: enum, values: [listed, refused, not_mounted]}
      # The first row the roster draws (`rosterInvites` leaves out joined and withdrawn). accepted_quorum
      # is an accepted row in a group whose rule is not founder_only, read with the group, not with this list.
      state:    {type: enum, values: [none, pending, accepted, accepted_quorum, declined, expired]}
      # Withdraw is offered: the row is pending and (the viewer's key is unreadable, or it is the
      # proposer's) (`withdrawShown`).
      withdraw: {type: bool}
      # A pending row carries a date to show as "expires {date}".
      until:    {type: bool}
    where:
      - "roster.kind = listed or roster.state = none"
      - "roster.state = pending or (not roster.withdraw and not roster.until)"
  # The room's seat queue, for an accepted row (`seatStatus`). 0.5.246+: GET /v1/self/decisions?circle={id}.
  # 0.6: not in 0.6.0 (501 self.decisions_not_in_0_6 next wheel); the queue is GET /v1/chat/{id}/pending, read on edition 2 (`listRoomPending`). Asked only on a
  # community hub; a household has no queue (`seatStatusOf` is null there).
  seats:
    via: {verb: GET, path: /v1/self/decisions}
    of: []
    carries:
      kind:  {type: enum, values: [listed, refused, not_mounted]}
      # This person's entry on the accepted row's seat: none (no decision held for them: waiting),
      # can_approve (not yet answered), can_approve_counted (the node counts voices and the rule needs more
      # than one), approved, declined.
      entry: {type: enum, values: [none, can_approve, can_approve_counted, approved, declined]}
    where:
      - "seats.kind = listed or seats.entry = none"
writes:
  # POST /v1/self/invites/{proposal_id}/accept, signed by the invitee. membership:{stage} attest at stage
  # acceptance (CC 3.1.3.2; confirm true at every stage but decline and resignation). Behind the
  # three-fact sheet. Shows afterwards as the row gone from the inbox the press reads again.
  accept:       {via: {verb: POST, path: "/v1/self/invites/{proposal_id}/accept"}, sends: [], row: {family: "membership:{stage}", verb: attest, scope: circle}, entered_at: circle, stage: acceptance, confirm: true, observed_by: inbox.place}
  # POST /v1/self/invites/{proposal_id}/decline: attest at stage decline, refs.answers the proposal. The cell's
  # stages.decline is false (CC 4.5.13: a way out, one step); the code asks a confirm first (gap `decline-confirmed`, draft fence).
  decline:      {via: {verb: POST, path: "/v1/self/invites/{proposal_id}/decline"}, sends: [], row: {family: "membership:{stage}", verb: attest, scope: circle}, entered_at: circle, stage: decline, confirm: false, observed_by: inbox.place}
  # DELETE {families,communities}/{id}/invites/{proposal_id}: the proposer withdraws the proposal. The cell is
  # confirm false; the code asks a confirm first (gap `withdraw-confirmed`). 0.6: not in 0.6.0, no withdraw verb; `withdrawShown` is false off edition 1 and once the node answered the id.
  withdraw:     {via: {verb: DELETE, path: "/v1/communities/{community_id}/invites/{proposal_id}"}, sends: [], row: {family: "membership:{stage}", verb: withdraw, scope: circle}, entered_at: circle, confirm: false, observed_by: roster.state}
  # POST /v1/families/{id}/changes/envelope {action: add}, then cosign and assemble: a quorum household seats
  # someone who accepted. Provisional: the row is the co-signed widening, put at assemble. 0.6: pending (CIRISServer).
  seat_propose: {via: {verb: POST, path: "/v1/families/{family_id}/changes/envelope"}, sends: [], row: {family: "membership:{stage}", verb: attest, scope: family}, entered_at: family, stage: widening, confirm: true, observed_by: roster.state}
  # POST /v1/self/decisions/{id}/answer {answer: approve} (0.5.246+); 0.6: POST /v1/chat/{id}/pending/{row}/voice,
  # a further voice on the held widening. Seating widens, so it is confirmed.
  approve_seat: {via: {verb: POST, path: "/v1/chat/{community_id}/pending/{attestation_id}/voice"}, sends: [], row: {family: "membership:{stage}", verb: attest, scope: circle}, entered_at: circle, stage: widening, confirm: true, observed_by: seats.entry}
defs:
  hub:           "circle in [family, community, affiliations]"
  community_hub: "circle in [community, affiliations]"
  here:          "inbox = ok and inbox.kind = listed and ((circle = family and inbox.place = household) or (circle = community and inbox.place in [community, both]) or (circle = affiliations and inbox.place in [affiliations, both]))"
  rows:          "hub and roster = ok and roster.kind = listed and roster.state != none"
  accepted_row:  "rows and roster.state in [accepted, accepted_quorum]"
  seat_known:    "community_hub and accepted_row and seats = ok and seats.kind = listed"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InvitesScreens.kt
instances:
  # ── the invitee's inbox, on a hub ──
  - id: inbox
    primitive: StateBlock
    of: inbox
    present: hub
    states:
      idle:             "inbox = idle"
      loading:          "inbox = pending"
      error:            "inbox = failed"
      refused:          "inbox = ok and inbox.kind = refused"
      not_on_this_node: "inbox = ok and inbox.kind = not_mounted"
      empty:            "inbox = ok and inbox.kind = listed and not here"
      populated:        here
    was: {loading: invitations_loading, error: invitations_error, refused: invitations_error, not_on_this_node: invitations_not_on_this_node, empty: invitations_empty, populated: invitations_list}
  - {id: invite, primitive: ItemRow, of: inbox, per: invite, present: here, was: "invitation_row_$proposalId"}
  - {id: invite_until, primitive: FieldRow, of: inbox, per: invite, present: "here and inbox.expires", was: "invitation_expires_$proposalId"}
  - {id: answer_refusal, primitive: FieldRow, present: "hub and refusal != none", was: invitation_refusal}
  - {id: answered, primitive: FieldRow, present: "hub and notice != none", was: invitation_notice}
  - id: answer_accept
    primitive: ConfirmSheet
    while: hub
    shows: []
    confirm:
      - issue: accept
        on_ok:      [{set: {notice: accepted}}, {ask: inbox}]
        on_refused: [{set: {refusal: refused}}, {ask: inbox}]
        on_fail:    [{set: {refusal: failed}}, {ask: inbox}]
    was: {root: sheet_invitation_answer_accept, fact_1: invitation_answer_accept_fact_1, fact_2: invitation_answer_accept_fact_2, fact_3: invitation_answer_accept_fact_3, note: invitation_answer_accept_note, confirm: btn_invitation_answer_accept_confirm, cancel: btn_invitation_answer_accept_cancel}
  # ── the inviter's side, on a roster ──
  - id: roster
    primitive: StateBlock
    of: roster
    present: hub
    states:
      idle:             "roster = idle"
      loading:          "roster = pending"
      error:            "roster = failed"
      refused:          "roster = ok and roster.kind = refused"
      not_on_this_node: "roster = ok and roster.kind = not_mounted"
      empty:            "roster = ok and roster.kind = listed and roster.state = none"
      populated:        rows
    was: {error: invitations_roster_error, refused: invitations_roster_error}
  - {id: pending, primitive: ItemRow, of: roster, per: invite, present: rows, was: "row_layer_family_pending.$proposalId"}
  - {id: pending_until, primitive: FieldRow, of: roster, per: invite, present: "rows and roster.state = pending and roster.until", was: "invitation_expires_$proposalId"}
  - {id: seat_line, primitive: FieldRow, of: seats, per: invite, present: "seat_known and seats.entry in [can_approve_counted, approved, declined]", was: "txt_invitation_seat_approved_$proposalId"}
  - {id: seat_waiting, primitive: FieldRow, of: seats, per: invite, present: "seat_known and seats.entry = none", was: "txt_invitation_seat_waiting_$proposalId"}
  # A failed read of the room's queue says so, with Reload (drawn by CommunitiesScreens.kt, CSD-103).
  - {id: seat_read_failed, primitive: FieldRow, present: "community_hub and rows and seats = failed"}
  - id: seat_approve
    primitive: ConfirmSheet
    while: hub
    shows: []
    confirm:
      - issue: approve_seat
        on_ok:      [{ask: roster}, {ask: seats}]
        on_refused: [{ask: roster}, {ask: seats}]
        on_fail:    [{ask: roster}, {ask: seats}]
    was: {root: sheet_invitation_seat_approve, fact_1: invitation_seat_approve_fact_1, fact_2: invitation_seat_approve_fact_2, fact_3: invitation_seat_approve_fact_3, note: invitation_seat_approve_note, confirm: btn_invitation_seat_approve_confirm, cancel: btn_invitation_seat_approve_cancel}
  # Drawn by HouseholdsScreen.kt (CSD-101), not by this file: the sheet a quorum household's "Propose adding" opens.
  - id: seat_propose
    primitive: ConfirmSheet
    while: hub
    shows: []
    confirm:
      - issue: seat_propose
        on_ok:      [{ask: roster}]
        on_refused: []
        on_fail:    [{ask: roster}]
```

```yaml csd:acts
acts:
  # The screens ask on their own when composed (`LaunchedEffect`); the model writes each as a press.
  - {id: load_inbox, present: hub, effect: [{ask: inbox}]}
  - {id: load_roster, present: hub, effect: [{ask: roster}]}
  - {id: load_seats, present: community_hub, effect: [{ask: seats}]}
  - id: accept
    per: invite
    present: "here and not inbox.affil"
    effect: [{set: {refusal: none, notice: none}}, {open: answer_accept}]
    was: "btn_invitation_accept_$proposalId"
  # A row filed under `affiliations`: the press asks, and the sheet never draws (code gap `affiliation-confirm-never-opens`).
  - id: accept_affiliation
    per: invite
    present: "here and inbox.affil"
    effect: [{set: {refusal: none, notice: none}}]
    was: "btn_invitation_accept_$proposalId"
  - id: decline
    per: invite
    present: here
    effect:
      - set: {refusal: none, notice: none}
      - issue: decline
        on_ok:      [{set: {notice: declined}}, {ask: inbox}]
        on_refused: [{set: {refusal: refused}}, {ask: inbox}]
        on_fail:    [{set: {refusal: failed}}, {ask: inbox}]
    was: "btn_invitation_decline_$proposalId"
  - id: withdraw
    per: invite
    present: "rows and roster.state = pending and roster.withdraw"
    effect:
      - issue: withdraw
        on_ok:      [{ask: roster}]
        on_refused: []
        on_fail:    [{ask: roster}]
    was: "btn_invitation_withdraw_$proposalId"
  - {id: seat, per: invite, present: "rows and circle = family and roster.state = accepted_quorum", effect: [{open: seat_propose}], was: "btn_invitation_seat_$proposalId"}
  - {id: seat_reload, present: "community_hub and rows and seats = failed", effect: [{ask: seats}]}
  - {id: approve, per: invite, present: "seat_known and seats.entry in [can_approve, can_approve_counted]", effect: [{open: seat_approve}], was: "btn_invitation_seat_approve_$proposalId"}
```

**The code as built, four places the gate refuses (a draft).** The fence below is
what `InvitesScreens.kt`, `HouseholdsScreen.kt` and `CommunitiesScreens.kt` do
today. The gate does not read it: Decline and Withdraw each put a confirm in
front of a write whose pinned cell is one step (L6); the inbox draws loading for
a read nobody has asked (L3); the roster draws nothing for four states (L2).
Each is a gap below; when it closes, the block it names is deleted from this
fence in the same commit and the checked block already says it.

```yaml csd5-draft
# Decline: AnswerConfirm opens for Decline as it does for Accept (gap decline-confirmed).
acts:
  - id: decline
    per: invite
    present: here
    effect: [{set: {refusal: none, notice: none}}, {open: answer_decline}]
    was: "btn_invitation_decline_$proposalId"
  # Withdraw: a three-fact sheet in HouseholdsScreen.kt and CommunitiesScreens.kt (gap withdraw-confirmed).
  - id: withdraw
    per: invite
    present: "rows and roster.state = pending and roster.withdraw"
    effect: [{open: withdraw_confirm}]
    was: "btn_invitation_withdraw_$proposalId"
view:
  - id: answer_decline
    primitive: ConfirmSheet
    while: hub
    shows: []
    confirm:
      - issue: decline
        on_ok:      [{set: {notice: declined}}, {ask: inbox}]
        on_refused: [{set: {refusal: refused}}, {ask: inbox}]
        on_fail:    [{set: {refusal: failed}}]
    was: {root: sheet_invitation_answer_decline, fact_1: invitation_answer_decline_fact_1, fact_2: invitation_answer_decline_fact_2, fact_3: invitation_answer_decline_fact_3, note: invitation_answer_decline_note, confirm: btn_invitation_answer_decline_confirm, cancel: btn_invitation_answer_decline_cancel}
  - id: withdraw_confirm
    primitive: ConfirmSheet
    while: hub
    shows: []
    confirm:
      - issue: withdraw
        on_ok:      [{ask: roster}]
        on_refused: []
        on_fail:    []
  # The inbox has no idle: InboxRead.NotAsked is drawn as loading (gap not-asked-drawn-as-loading).
  - {id: inbox, states: {loading: "inbox = pending or inbox = idle"}}
  # The roster draws only these; idle, loading, not_on_this_node and empty draw nothing (gap roster-draws-nothing).
  - {id: roster, states: {error: "roster = failed", refused: "roster = ok and roster.kind = refused", populated: rows}}
```

The card cites the model; it does not restate it.
`packaging/check_csd_model.py` holds these lines to the pinned
`transitions.json` and `STATE_TABLE.tsv`. The pinned `member.stage` lists
`removed` and `resigned`; an invitation does not (CC 3.1.3.2, `membership`, the
`membership:{stage}` row: `{stage}` is one of `proposal`, `acceptance`,
`decline`, `widening`, `removal`, `resignation`, `keeps`, closed; the first
three are single-signer, and widening, removal and resignation are cosigned
roster events). The invitation states map to rows so: `pending` is the proposal
held, `accepted` the acceptance held, `declined` the decline held, `joined` the
widening landed (the invitation ends there: an acceptance is spent by the
widening that seats it), `withdrawn` a withdraw on the proposal row, and
`expired` the proposal's `expires_at` window closed, with no row marking it
(the node reports `expired` and `withdrawn` as `InviteState`). `removed` (a
cosigned `removal`) and `resigned` (the member's `resignation`) act on the seat
after `joined`; they are drawn on the roster, not as invitation states, and
coming back needs a new proposal; the roster covers them in the next
`group:roster` version (CC 3.2 T6). CIRISConstitution answered this 2026-12-05.

```yaml csd:model
- var: member.stage
  states: 'proposed accepted_awaiting_group declined member removed resigned'
  code: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/models/federation/MembershipInvite.kt
  code.proposed: 'const val PENDING = "pending"'
  code.accepted_awaiting_group: 'const val ACCEPTED = "accepted"'
  code.declined: 'const val DECLINED = "declined"'
  code.member: 'const val JOINED = "joined"'
# The cell is read by stage: proposal, acceptance and widening are confirmed; decline and
# resignation are not (the pinned `confirm.stages`). The card's writes name their stage.
- act: 'membership:{stage} attest'
  roles: 'founder member self'
  policy: 'cosigned'
  confirm: 'true'
- act: 'membership:{stage} withdraw'
  roles: 'member'
  policy: 'cosigned'
  confirm: 'false'
```

### 2.2 On a 0.6 node (edition 2)

A 0.6 node says `"edition": 2` on `GET /v1/federation/conformance`; the client
reads it in `NodeEdition` and gates v62 paths on it, never on a version string.
Everything below was **read from the 0.6 source** (CIRISServer `eb88049b`,
`src/membership_invites.rs`, `src/communities.rs`, `src/family_api.rs`,
`src/rooms.rs`, and its `FSD/SERVER_0_6_REV6_ROOMS_CHAT.md` and
`SERVER_0_6_REV14_COSIGN_TRACES.md` §3). **None of it was observed on a running
node.** The exact shapes are §3.2.

* **An invitation is a sealed envelope, not a row to list.** The inviter's node
  signs a `membership:proposal:v1` row and mails the invitee's devices an
  envelope that holds for two hours; it keeps no list of what it sent. So on a
  room's roster `GET /v1/communities/{id}/invites` always answers `invites: []`:
  an inviter on 0.6 sees no "Invited: waiting for them to accept" row and has no
  Withdraw (the route is not mounted). The notice after sending ("Invitation
  sent. They join only if they accept.") is the only trace.
* **The inbox row is thinner.** `group_kind` is always `community`; `role` is
  always null (the row says "{who} invited you", never "as Member"); there is no
  `tier`, so a row is drawn on both community hubs; the household hub never
  has one. `proposal_id` is the room's id, and `proposer_key_id` is the inviting
  voice: in a private room (the default) a room key, not the person, so "Who
  invites you" names a short key unless a contact holds that key. A pair room's
  row also carries `chat_with` (the opener's person key), `superseded` and
  `private`, and `contact_requests` is an empty list. **Open (CIRISServer):**
  whether a group invitation will carry the inviting person's key.
* **Two clocks, and the sheet comes before both.** Read from CIRISServer
  e06b8e71 (`src/communities.rs` `invite`, `src/rooms.rs` `INVITE_TTL_S` /
  `PROPOSAL_TTL_MS`, `src/membership_invites.rs`): the invite's 202 carries
  `expires_at` = now + 7200 s, how long the SEALED invitation is carried to the
  invitee's device; the inbox row's `expires_at` is the held proposal's own
  expiry, else arrival + 7 days, how long they have to accept once it reaches
  them. The old "14 days" is a client display default
  (`DEFAULT_INVITE_DAYS`, which the inbox no longer sends) and is on neither.
  On the next wheel (not in a wheel we hold; CIRISServer, 2026-12-05) the 202
  renames its member `carry_expires_at` and adds `proposal_expires_at`; the
  client reads either name, never a fixed lifetime, and draws no date for a
  clock it was not given. **The confirm sheet precedes the send, so it has no
  answer to read** (there is no preview on the invite route): it states no
  number. It says what is true of any invitation, in words: they can accept for
  some days once it reaches their device, and if their device is not reached
  soon it can be sent again. The numbers come AFTER the send, from the 202: the
  notice says "Sent. If their device isn't reached by {time}, send it again."
  (`carry_expires_at`, else `expires_at`), and the pending row says "They can
  accept until {date}" from `proposal_expires_at` only when it was sent.
* **A delegated session cannot read the inbox.** Every route of this card passes
  the node's `pen` check, which refuses a delegate `403
  membership.delegate_may_not_answer`, reads included. 0.5.218 let a delegate read.
* **Accepting in a private room offers a key; it does not sign the acceptance
  yet.** In a private room (the default) the answer envelope carries the
  person's new room key, and the acceptance row is signed by that key later,
  when the inviter proposes it. A public room's accept signs the acceptance at
  the press. The notice is the same (`awaiting: "the group's widening"`).
  Declining signs the `membership:decline:v1` row at the press in both.
* **Seating needs a second voice, and the queue moved.** On a room the invitation
  list is empty (above), so an accepted invitee is not a row of it: they are a
  pending `widening` of `GET /v1/chat/{id}/pending`, and a member adds their voice
  with `POST /v1/chat/{id}/pending/{row}/voice` (§3.2 R7, R8). On edition 2 the
  roster's accepted rows therefore come from that list: `may_voice` offers
  Approve, `voiced` says "You approved", and the node sends the keys that have
  voiced and no count the rule needs, so no "{signed} of {required}" is drawn
  there. The person a change names cannot voice it. `GET /v1/self/decisions` is
  not in 0.6.0 (501 `self.decisions_not_in_0_6` on the next wheel) (open question 3). The client reads the pending list on edition 2 (`listRoomPending`), draws each held widening as its own row (`RoomPendingRows`) and sends the voice with `voiceRoomPending`.
* **A household cannot be invited into on 0.6.** `POST /v1/families/{id}/invites`,
  its `/members` alias, `DELETE …/invites/{id}`, `…/changes/cosign` and
  `…/changes/assemble` answer 501 `families.awaits_persist_family_scope`
  (CIRISServer: persist 62 has no family scope yet); `…/changes/envelope` still
  builds an envelope, and `GET …/invites` answers a list of held widenings with
  no state, invitee or proposer (R5). Each held change is drawn as its own row,
  "A change to this household is waiting for more approvals" (`invites_pending_held`),
  with no invitee, no expiry and no Withdraw; it is a change waiting, never an
  invitation waiting. On edition 2 the household roster draws no Invite door and
  says the node's own sentence for that id (`families.not_in_0_6`).
* **A room is no longer capped at two.** `max_people` is null, and
  `community.two_people_only` is not sent. The cap in §6 is a 0.5.246 rule.
* **A pair room's invitation is sent by `POST /v1/chat`** (CSD-091): it founds
  the two-person room and invites in one call, and a person who already asked
  you is accepted instead. If both press before either holds the other's
  invitation, the nodes keep one room, the lower id, and the other is hidden
  from `GET /v1/communities`; its row says `superseded: true` in the inbox.
  `invitation_refused` in a 200 answer is how the opener learns the invitation
  did not leave. An invitee whose device the inviter's node has no key for is
  refused `membership.invitee_has_no_binding_key` until the invitee's device rows
  (R6) reach the inviter as `introduction`. The client sends no `introduction`
  today (open question 4).

```yaml csd:code_gaps
- id: decline-confirmed
  card: 'declining an invitation is a way out and takes one step (CC 4.5.13, 2026-12-02; the pinned cell is confirm false at stage decline); only accepting is confirmed'
  code: 'Decline opens AnswerConfirm with three facts and a Decline button, as Accept does: request() asks a confirm whatever the answer (the draft fence above has the block)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InvitesScreens.kt
  open_while: 'onDecline = \{ viewModel\.request\(inv, accept = false\) \}'
- id: withdraw-confirmed
  card: 'withdrawing an invitation you sent is a way out and takes one step (the pinned cell is membership:{stage} withdraw, confirm false)'
  code: 'the household roster and the community roster each open a three-fact ConfirmSheet before Withdraw sends (the draft fence above has the block)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/*.kt
  open_while: 'onWithdraw = \{ inv -> (viewModel\.request\(HouseholdAct\.Withdraw|withdrawing = room to inv)'
- id: affiliation-confirm-never-opens
  card: 'pressing Accept on an invitation opens its confirm, whatever its group kind'
  code: 'the confirm is drawn only if the asked row''s raw group_kind equals the hub''s kind; an `affiliations` row (0.5.222+) is drawn on the community hub by hubKindOf, so its press asks and nothing opens'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InvitesScreens.kt
  open_while: 'if \(ask\.invite\.groupKind == kind\)'
- id: not-asked-drawn-as-loading
  card: 'before the inbox is asked for it is in its own idle state; loading is only while a read is in flight (CSD/5 L3)'
  code: 'the inbox draws invitations_loading for InboxRead.NotAsked as well as for Loading (the draft fence above has the block)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InvitesScreens.kt
  open_while: 'InboxRead\.NotAsked, InboxRead\.Loading ->'
- id: roster-draws-nothing
  card: 'a roster says where its invitations stand in every state of the read: not asked, loading, not on this node and empty each draw a line, so nothing is left blank (CSD/5 L2)'
  code: 'PendingInvites draws nothing for a roster that is not asked, is loading, is not on this node, or has no rows (the draft fence above has the block)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InvitesScreens.kt
  open_while: 'else -> \{\}'
- id: reread-keeps-rows
  card: 'asking again drops the last answer first: the inbox and a roster''s invitations draw loading while they are re-read, not the rows they drew before'
  code: 'each view model sets Loading only when the read is not already Loaded, so a re-read after an answer or a withdrawal keeps the old rows on screen until the new answer'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/*.kt
  open_while: '\.value(\[communityId\])? !is (InboxRead|GroupInvitesRead|DecisionsRead)\.Loaded'
- id: seat-removed
  card: 'member.stage has removed: a cosigned removal acts on the seat after joined; it is drawn on the roster, not as an invitation state'
  code: 'the invitation models have no removed stage; a removed member is simply absent from the effective roster the node returns, so the screen shows no removal'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/models/federation/MembershipInvite.kt
  open_until: 'REMOVED|"removed"'
  model: member.stage.removed
  blocked_on: 'the roster covers it in the next group:roster version (CC 3.2 T6, CIRISConstitution 2026-12-05)'
  decides: 'CIRISConstitution'
  asked: 2026-12-05
- id: seat-resigned
  card: 'member.stage has resigned: the member''s own resignation acts on the seat after joined; it is drawn on the roster, not as an invitation state'
  code: 'the invitation models have no resigned stage; a member who resigned is simply absent from the effective roster the node returns, so the screen shows no resignation'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/models/federation/MembershipInvite.kt
  open_until: 'RESIGNED|"resigned"'
  model: member.stage.resigned
  blocked_on: 'the roster covers it in the next group:roster version (CC 3.2 T6, CIRISConstitution 2026-12-05)'
  decides: 'CIRISConstitution'
  asked: 2026-12-05
- id: invite-lifetime-text
  card: 'the sheet before an invitation is sent states no lifetime (it has no answer to read); every date after the send comes from the answer, never a fixed lifetime: carry_expires_at (else expires_at) in the 202 for how long the sealed invitation is carried, proposal_expires_at (inbox expires_at) for how long they have to accept'
  code: 'invites_household_invite_what and invites_community_invite_what say "an invitation that lasts 14 days" on every node'
  where: client/desktopApp/src/main/resources/localization/en.json
  open_while: 'an invitation that lasts 14 days'
```

## 3. Contracts (who)

Node-owned, at the node URL (`nodeBaseUrl`, as CSD-100..103 call theirs),
never `$baseUrl`: on a with-AI install that is the agent, which does not proxy
them (CIRISAgent#1213). CIRISServer **0.5.218**: `src/membership_invites.rs`, `src/family_api.rs`,
`src/communities.rs`; design and as-built notes in its
`FSD/MEMBERSHIP_INVITES.md` §7. **0.6** (CIRISServer `eb88049b`, read from source, not
observed on a node): `src/membership_invites.rs`, `src/communities.rs`,
`src/family_api.rs`, `src/rooms.rs`. **The client picks the shape by `edition` on
`GET /v1/federation/conformance`** (`2` is 0.6, no member is 0.5.x), never by a
version string. The last column says, for a 0.6 node, whether the route has the same
shape, a different one (§3.2), or `0.6: pending (CIRISServer)` (then the screen draws its
`not_on_this_node` state: the sentence for a bare 404, or the node's own sentence for
the reason id it answers).

| value | endpoint | owner | 0.5 state | 0.6 (edition 2) |
|---|---|---|---|---|
| the inbox | `GET /v1/self/invites` → `{invitee_key_id, invites: [{proposal_id, group_kind, group_id, group_name, is_pair_room, role, proposer_key_id, proposed_at, expires_at}]}` | CIRISServer | **live at 0.5.218** (`membership_invites.rs::inbox` :801). Live, unanswered, unwithdrawn proposals naming the owner; a delegate may read. Read by `InvitationsViewModel` through `ClientMembershipInvites` | served, **different shape**: R1 |
| accept | `POST /v1/self/invites/{proposal_id}/accept` → `{state: "accepted", proposal_id, reply_id, group_kind, group_id, awaiting}` | CIRISServer | **live at 0.5.218** (`answer` :840). The owner's own session signs with the person key; `awaiting` says the group still seats them | served, same members, other values: R2 |
| decline | `POST /v1/self/invites/{proposal_id}/decline` → the same, `state: "declined"` | CIRISServer | **live at 0.5.218**. Terminal. **Two doors on purpose, one client method (`declineInvite`):** group invitations (a household or community the invitee is not in yet) are declined here on the hubs; pair-room invitations (one contact asking to talk) are declined on that contact's People row (CSD-005), where Accept lives too. Recorded as a deliberate duplicate in `packaging/csd_routes_baseline.json` | served: R2 |
| invite (household) | `POST /v1/families/{id}/invites {key_id, role?, expires_in_days?}` → **202** `{state: "invited", proposal_id, group_kind, group_id, invitee_key_id, role, expires_at}` | CIRISServer | **live at 0.5.218** (`family_api.rs::invite` :1121). A founder under `founder_only`, any member under a quorum; the invitee must be a registered key and not active. Called from CSD-101 | 0.6: pending (CIRISServer): 501 `families.awaits_persist_family_scope` |
| a household's invitations | `GET /v1/families/{id}/invites` → `{family_id, invites: [{proposal_id, invitee_key_id, role, proposer_key_id, proposed_at, expires_at, state, reply_id}], seated_now, dek_rewrap}` | CIRISServer | **live at 0.5.218** (`list_invites` :1195). Members only. Reading it is also when a `founder_only` founder's node seats an accepted invitee and re-wraps the household's content to them. Called from CSD-101, and re-read after the hub's acts | served, **different shape**: R5 |
| withdraw (household) | `DELETE /v1/families/{id}/invites/{proposal_id}` → `{state: "withdrawn", proposal_id, withdrawal_id}` | CIRISServer | **live at 0.5.218** (`withdraw_invite` :1269). The proposer only. Called from CSD-101 | 0.6: pending (CIRISServer): 501 `families.awaits_persist_family_scope` |
| invite (community) | `POST /v1/communities/{community_id}/invites` | CIRISServer | **live at 0.5.218** (`communities.rs::invite` :1725). A contact grant is NOT required to invite. Called from CSD-103 | served, **different shape**: R3 |
| a room's invitations | `GET /v1/communities/{community_id}/invites` | CIRISServer | **live at 0.5.218** (`list_invites` :1808). Called from CSD-103; the GET also follows the hub's governed writes (CSD-102) | served, **always empty**: R4 |
| withdraw (community) | `DELETE /v1/communities/{community_id}/invites/{proposal_id}` | CIRISServer | **live at 0.5.218** (`withdraw_invite` :1888). Called from CSD-103 | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05), with no withdraw verb: a sent invitation lapses (the 2-hour envelope, the 7-day proposal) or is declined. The next wheel answers 501 `community.invite_withdraw_not_in_0_6`, and the client hides the Withdraw door |
| the `…/members` alias | `POST /v1/{families,communities}/{id}/members` answers the same 202 `{state: "invited"}` | CIRISServer | **live at 0.5.218**. The client reads it as an invitation (`InviteSent`, `CommunityChangeOutcome.Invited`), never an applied add | household: 501 as above; community: the same as `…/invites` (R3) |
| seating under a quorum | `POST /v1/families/{id}/changes/envelope {action: add, key_id}` → cosign → assemble, now a co-signed widening | CIRISServer | **live**; persist refuses it at assemble without the joiner's acceptance (`membership.awaiting_acceptance`). The household roster's "Propose adding" on an accepted row starts it (CSD-100 §2.2's ceremony). The community equivalent (`…/changes/envelope {op: add}`) is **not called** by this client (§6) | 0.6: pending (CIRISServer): the household envelope still builds one; `…/changes/cosign` and `…/changes/assemble` answer 501 `families.awaits_persist_family_scope`. A room's seat is R7, R8 |
| founding | `POST /v1/families`, `POST /v1/communities` with `members` naming anyone but the founder | CIRISServer | **refused 409 `membership.founding_member_unsigned`** at 0.5.218. The founding cards stop offering member chips on a node that carries invitations | same on 0.6 (both routes) |
| refusals | 18 `membership.*` ids (`refused` and the flow's own, `membership_invites.rs` :105-300) | CIRISServer | **live**. Rendered by id through `NodeRefusal`; the bundle entries are the server-strings PR's (`feat/server-0.5.218-parity`); without them the node's English shows | the 0.6 ids are listed under each of R1 to R9; four have no English in `en.json` (§3.2) |
| the rows | `membership:proposal:v1`, `membership:acceptance:v1`, `membership:decline:v1` | CIRISPersist#955 (v52) / CIRISEdge (v38 `membership`) | **shipped**; the admission rule is persist's alone | the same rows, put by `src/rooms.rs` through persist 62 |
| who "you" are, for Withdraw | `GET /v1/setup/owned-nodes` → `owner` | CIRISServer | **live**, loopback. Read by the household roster already (CSD-101); the community roster reads it once, only when a list arrives without `viewer_key_id` | served `{owner, nodes}` (`auth/bootstrap.rs` :1732); nothing to withdraw on 0.6 |
| a room's seat decisions | `GET /v1/self/decisions?circle={community_id}` → `{decisions: [{decision_id: "quorum_cosign:{proposal_id}", kind, circle, subject, role, proposed_by, proposed_at, expires_at, acceptance_id, consensus_protocol, required, eligible, my_answer, signed, reason_id, says}], count}` | CIRISServer | **live at 0.5.246; `signed` and the held cosignature at 0.5.247** (`communities.rs::list_decisions` / `seat_decisions`). The node's own queue, not the agent's `/v1/wa/deferrals`. Read per room beside its invitations by `CommunitiesViewModel.loadDecisions`; an accepted row is matched to its decision by `decision_id`, never by person. Who may approve and how many voices the rule needs are the node's answer (`eligible`, `required`, `signed`); this card computes neither. A member sees the decision only once the inviter's proposal is held on their node, so the row says "waiting" until then. The same list carries `kind: deferral` (the agent's), which this card ignores | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05, read off the 0.6 source): the next wheel answers 501 `self.decisions_not_in_0_6`. A person's waiting items on 0.6 are two reads, a room's `GET /v1/chat/{room}/pending` with `POST /v1/chat/{room}/pending/{attestation_id}/voice`, and the invitations `GET /v1/self/invites` with `POST /v1/self/invites/{proposal_id}/accept` or `/decline`; a 0.6 decision inbox is built client-side from both, with no single queue route. Whether either comes into 0.6.0 is Eric's scope call. The room's reads are R7, R8 |
| approve a seat | `POST /v1/self/decisions/{decision_id}/answer {answer: "approve"}` → 200 `{state: "applied", seated}` or **202** `decisions.awaiting_members` `{state: "awaiting_members", required, signed}` | CIRISServer | **live at 0.5.247** (`answer_decision`). Behind a confirm: seating widens the room. One approval seats only that person (0.5.247). The 202 is a recorded answer, not a refusal and not a seat. `decisions.not_found` when it closed meanwhile. Called by `CommunitiesViewModel.approveSeat`. Decline is not offered here | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05, read off the 0.6 source): 501 `self.decisions_not_in_0_6` on the next wheel. A room's approval is R8 |
| the invitee's device rows | `GET /v1/self/device-rows` | CIRISServer | not on 0.5 | served: R6. **Not called by this client** |
| a room's pending seats | `GET /v1/chat/{id}/pending` · `POST /v1/chat/{id}/pending/{row}/voice` | CIRISServer | not on 0.5 | served: R7, R8. Called on edition 2 by the roster (`listRoomPending`, `voiceRoomPending`) |
| a pair room's invitation | `POST /v1/chat` (CSD-091) | CIRISServer | (CSD-091) | R9 |
| a public room's door | `POST /v1/communities/{id}/join` | CIRISServer | not called | served, never joins: a public room 409 `membership.join_by_vouch_only`, a private room 403 `community.private_room`, an unknown room 404 `community.not_found`, plus the writer gate of R3. No screen (§1) |

### 3.1 Additions planned for 0.5.219 (parsed now, optional)

| value | where | what the client does |
|---|---|---|
| `viewer_key_id` | beside `invites` on `GET /v1/{families,communities}/{id}/invites` | `GroupInviteList.viewerKeyId`. Preferred over the owner read for "is this my invitation?" (`viewerOf`); absent on 0.5.218, where `owned-nodes` stands in |
| `tier` (`community` \| `affiliations`; null for families and pair rooms) | each `GET /v1/self/invites` row | `InboxInvite.tier`. When present, each community hub shows only its own tier's rows; a row without it (0.5.218) is shown on both community hubs |


### 3.2 The 0.6 contracts (edition 2)

Read from CIRISServer `eb88049b`; none observed on a node. `reason_id`s are the node's; the
sentence is in `error` or `detail`. The **owner gate** (every route below that is not
marked) answers: 401 `auth.owner_gate.missing_bearer`, 401 `auth.owner_gate.invalid_session`,
403 `auth.owner_gate.not_owner`, 403 `auth.owner_gate.node_unowned`, 503
`auth.owner_gate.store_unavailable`, 503 `auth.owner_gate.no_self_identity`. The routes of
`membership_invites.rs` also refuse a delegated session 403
`membership.delegate_may_not_answer` and a node that cannot sign for the owner 403
`membership.author_signer_unavailable`; the routes of `communities.rs` refuse a writing delegate 403
`community.delegate_may_not_author` (a reading one 403 `community.delegation_denied`) and 403
`community.author_signer_unavailable`.

* **R1 `GET /v1/self/invites`.** No request. 200 `{invitee_key_id, invites: [{proposal_id, group_kind, group_id, group_name, is_pair_room, chat_with, superseded, private, role, proposer_key_id, proposed_at, expires_at}], contact_requests}`.
  `proposal_id` and `group_id` are both the room's id; `group_kind` is always `"community"`; `role` is always null; `proposer_key_id` is the inviting voice (a room key in a private room, the person in a public one); `chat_with` (the opener's person key) is set on a pair room's row only; `superseded` is true on a pair invitation that lost a both-opened race; `proposed_at` is the arrival time, `expires_at` that plus 14 days; there is no `tier`. `contact_requests` is `[]`. Refusals: the owner gate, `membership.delegate_may_not_answer`, `membership.author_signer_unavailable`, 503 `chat.store_unavailable` ("The inbox is not readable.").
* **R2 `POST /v1/self/invites/{proposal_id}/accept` and `…/decline`.** `{proposal_id}` is the room id. No body. 200 `{state: "accepted"|"declined", proposal_id, reply_id, group_kind: "community", group_id, awaiting}`; `awaiting` is `"the group's widening"` on accept and null on decline. Refusals: the owner gate, `membership.delegate_may_not_answer`, `membership.author_signer_unavailable`, 404 `membership.invite_not_found`, 409 `rooms.person_record_not_held`, 400 `membership.binding_key_malformed`, 413 `mailbox.envelope_invalid`, 503 `membership.no_mesh`, 503 `membership.mailbox_unavailable`, 502 `chat.write_failed`, 503 `chat.store_unavailable`.
* **R3 `POST /v1/communities/{id}/invites`** (and `…/members`). Request `{key_id, role?, introduction?: [hex]}`; `introduction` is the invitee's `rows_hex` from R6. 202 `{state: "invited", proposal_id, group_kind: "community", group_id, invitee_key_id, role, expires_at}`: `proposal_id` is the envelope's id, `role` is echoed, `expires_at` is two hours out. Refusals: the owner gate, `community.delegate_may_not_author`, `community.author_signer_unavailable`, 400 `community.malformed`, 404 `community.not_found`, 400 `membership.invitee_malformed`, 409 `membership.invitee_has_no_binding_key`, 400 `membership.binding_key_malformed`, 413 `mailbox.envelope_invalid`, 503 `membership.no_mesh`, 503 `membership.mailbox_unavailable`, 409 `rooms.person_record_not_held`, 502 `chat.write_failed`, 503 `chat.store_unavailable`.
* **R4 `GET /v1/communities/{id}/invites`.** 200 `{community_id, invites: []}`, always empty: an invitation is an envelope the inviter's node does not keep. Refusals: the owner gate, 403 `community.delegation_denied`, 404 `community.not_found`.
* **R5 `GET /v1/families/{id}/invites`.** 200 `{family_id, invites: [{proposal_id, voices}], total}`: the household's held widenings, each with the keys that have voiced it. No `state`, `invitee_key_id`, `proposer_key_id`, `expires_at`, `seated_now`, `viewer_key_id`. Refusals: 503 `family.store_unavailable`, 404 `family.not_found` for a non-member; the household routes' own gate (CSD-100). `POST …/invites`, `POST …/members`, `DELETE …/invites/{id}`, `POST …/changes/cosign`, `POST …/changes/assemble`: 501 `families.awaits_persist_family_scope`.
* **R6 `GET /v1/self/device-rows`.** 200 `{key_id, rows_hex: [hex]}`: the signed rows that introduce this person's device to another node. Refusals: the owner gate, `membership.delegate_may_not_answer`, `membership.author_signer_unavailable`, 503 with the rooms layer's reason id ("No device rows.").
* **R7 `GET /v1/chat/{id}/pending`.** 200 `{community_id, pending: [{row, leaf, member, voices, voiced, may_voice}], waiting_on_you}`; `leaf` is `widening` or `removal` (the invitation screen draws `widening` only), `member` the key it names (nullable; in a private room it is the person's room key, so the row names a short key unless a contact holds it), `may_voice` is true when this person has not voiced it and is not its subject. Refusals: the owner gate, `community.delegate_may_not_author`, `community.author_signer_unavailable`, 404 `community.not_found`, 404 `community.not_a_member`, 503 `community.undecided`.
* **R8 `POST /v1/chat/{id}/pending/{row}/voice`.** No body. 200 `{community_id, attestation_id, leaf, concluded, voices}`: `concluded` true seats (or removes) the person, and the client then reads the room (`GET /v1/communities/{id}`) and the pending list again. Refusals: R7's, 409 `community.not_pending`, 409 `community.already_voiced`, 409 `community.subject_may_not_voice`.
* **R9 `POST /v1/chat`** (CSD-091 draws it). Request `{key_id, introduction?: [hex], dry_run?: bool}`. 200: opened `{community_id, community_name, member_key_ids, cohort_scope, freshly_created, already_member, invitation_id, invitation_refused}` where `invitation_refused` is null or `{reason_id, error}` (the invitation did not leave); the other person had already asked `{state: "accepted", community_id, community_name, reply_id, awaiting, …}`; `dry_run` `{dry_run: true, state: would_found|would_invite|would_accept|already_member, community_id, …}`. Refusals: the writer set of R3 and 400 `chat.with_self`.

**Refusal ids with no English in `en.json`:** `membership.binding_key_malformed`, `mailbox.envelope_invalid`, `membership.mailbox_unavailable`, `rooms.person_record_not_held`. All other ids above have text there.

## 4. Flow (how)

`testing/flows/drafts/csd-106-membership-invites.yaml`, floor `unreleased`.
On a single node it asserts what one person sees: the household hub composes
an inbox state (empty on a fresh node, never the error), the roster's add
control is "Invite someone" on a ≥ 0.5.218 node, and the picker opens. Sending
and answering an invitation needs **two persons on two nodes**: Ada invites
Cy, Cy's node receives the proposal by replication and accepts.
`testing/gate/two_node.py` stands up the second node and peers the two; it
seeds a chat room, not a household, so it needs one more step (Cy's owner key
registered on Ada's node, which its peering already replicates) before the
optional steps can run. Those steps are marked `optional_step` until it does.

## 5. QA plan

`commonTest` `InvitationsViewModelTest` (the inbox: read, a bare 404 is an
older node not an empty inbox, a refusal with an id decides nothing about
support, accept and decline each wait for the confirm, accepted carries
`awaiting` and is never joined, all 18 refusal ids render by id; the pure
rules: hub split, pair rooms out, roster states, who may withdraw, routeOf);
`HouseholdsViewModelTest` (invite on a 0.5.218 node, a bare 404 keeps the
direct add, a confirmed invitation that meets no route sends nothing else,
`membership.consent_required` re-reads the route and switches to Invite, a 202
from the alias is an invitation, withdraw, quorum seating proposed, a
non-founder of a founder_only household invites nobody); `desktopTest`
`MembershipInvitesWireTest` over a real socket (every path and body, the 202
never decoded as an applied add, every refusal id with its status, all calls
to the node URL, the three view models' detection).

**The CSD/5 model (§2.1).** `check_csd5.py` reaches **24,178 states** and finds no law
broken. TLC on `formal/csd5/CSD106.tla` must reach the same count and no violated
invariant (CI runs it). The model has no write in flight, so no Stop.

**Read from source, not observed on a node:** every `where:` clause, every 0.6
shape and refusal in §2.2 and §3.2, and the 0.5 shapes read from CIRISServer
0.5.218 and 0.5.246/7. **Observed on a node over HTTP:** only the 0.5.246 room
limit of §6 (2026-11-12). Nothing about 0.6 invitations was run: a two-person 0.6
fixture (an inviter's node, an invitee's node, the invitee's `device-rows` handed
across) is the flow that would. The `decline-confirmed` and `withdraw-confirmed`
gaps change the unit tests that press Decline and Withdraw.

**Not guaranteed here.** Delivery of a proposal to the invitee's node, and of
the acceptance back, is persist's replication, which a single-node fixture
cannot observe.

## 6. Delta — card vs API vs CC

* **`membership.consent_required` is handled, not expected.** At 0.5.218
  (persist v52) `POST …/members` is an alias for `…/invites`
  answering 202 `{state: "invited"}`, a quorum `add` is admitted only on the
  joiner's acceptance, and a founding roster beyond the founder is refused
  `membership.founding_member_unsigned`, not `consent_required`. The client
  handles `consent_required` (an unreleased node build sends it); no released
  node sends it.
* **Accepted is not joined.** Under `quorum:M/N` an invitee can accept and
  still not be admitted if the quorum never assembles. The inbox's notice and
  the roster's "Accepted: waiting…" never report the acceptance as
  membership; only the node's `joined` (accepted AND on the fold) does, and
  that row is the member row.
* **The inbox row does not carry the room's tier at 0.5.218.** It sends
  `group_kind: community` for both `community` and `affiliations` rooms, and
  the invitee's node may not hold the room's record. 0.5.219 adds `tier` to
  each row (§3.1); the client filters by it when present, and draws an
  untiered community invitation on both community hubs.
* **A room holds two people for now (server 0.5.246; Eric, 2026-11-11). Not on 0.6:
  `max_people` is null and `community.two_people_only` is not sent (§2.2).**
  Two members' approvals given on their own nodes do not combine until quorum
  rooms land in 0.6 (CIRISPersist#1252), so a third person could be invited,
  accept, and never be seated. The node therefore refuses a third:
  `POST /v1/communities/{id}/invites` (and its `/members` alias) answers 409
  `community.two_people_only` once members plus open invitations (pending or
  accepted, not yet seated) make two; a declined or expired invitation frees
  the seat. Each room then carries `max_people: 2`. The roster hides Invite on
  a full room and draws the node's sentence in its place
  (`txt_community_room_full_{id}`): full is `member_count` + open invitations
  >= `max_people`, with the open invitations counted from
  `GET /v1/communities/{id}/invites`. A node that sends no `max_people` and
  has refused nothing keeps Invite, because an older node's rooms take more;
  after one `community.two_people_only` the limit is remembered for the
  session. **Households are not limited** (a household defaults to
  `founder_only`, where the founder alone seats a member), and a pair room is
  two people by construction. **Observed over HTTP, not through this screen**
  (2026-11-12, a node built at `release/0.5.246` `2bfb48a7`): a new room
  answers `max_people: 2`, as does every room in `GET /v1/communities`, a pair
  room included; with one member and one pending invitation the next
  `POST …/invites`, and the `/members` alias, answered 409
  `community.two_people_only` `{max_people: 2, members: 1, open_invitations: 1}`.
  Those answers are a test fixture (`CommunitiesLogicTest`). The refusal on
  `…/changes/envelope` was not reached: the probe's key was refused first as
  `community.not_a_contact`.
* **A quorum ROOM cannot seat an accepted invitee from this client.** The
  server seats them through `…/changes/envelope {op: add}` → cosign →
  assemble; this client does not call the community envelope route. The
  accepted row says so ("this app can't start that yet") rather than offering
  a control. The household equivalent works (the roster calls its envelope
  route).
* **"Your own invitation" is the viewer's key against `proposer_key_id`.**
  0.5.219 sends `viewer_key_id` on the list (§3.1); on 0.5.218 both rosters
  read the owner from `owned-nodes`. Only with neither readable is Withdraw
  offered on every pending row, and the node refuses non-proposers by id.
* **Pair rooms are out of scope.** A two-person chat's invitation also arrives
  in `GET /v1/self/invites` (`is_pair_room: true`); it is answered by opening
  the chat (CSD-091), and this inbox leaves it out.

**Open questions**

1. **Is a lapsed proposal its own state? Answered** (CIRISConstitution,
   2026-12-05, CC 3.1.3.2): no. `expired` is the proposal's `expires_at` window
   closing, with no row marking it.
2. **Are `removed` and `resigned` invitation states? Answered**
   (CIRISConstitution, 2026-12-05, CC 3.1.3.2): no, they are roster facts that
   end a seat (§2.1).
3. **Do `GET /v1/self/decisions`, `DELETE …/invites/{id}` and
   `…/changes/*` return for 0.6.0? Answered** (CIRISServer, 2026-12-05, from the
   0.6 source): no. `GET /v1/self/decisions` and `POST /v1/self/decisions/{id}/answer`
   are not in 0.6.0 (next wheel: 501 `self.decisions_not_in_0_6`); a person's
   waiting items are a room's `GET /v1/chat/{room}/pending` with
   `POST /v1/chat/{room}/pending/{attestation_id}/voice`, and the invitations
   `GET /v1/self/invites` with `…/accept` or `…/decline`, and a 0.6 decision inbox
   is built client-side from both. `DELETE …/invites/{proposal_id}` is not in
   0.6.0 and has no withdraw verb (a sent invitation lapses, 2 h carry and 7-day
   proposal, or is declined; next wheel: 501 `community.invite_withdraw_not_in_0_6`).
   `…/changes/cosign` and `…/changes/assemble` are replaced: removing a member is
   `DELETE /v1/communities/{id}/members/{key_id}` (the first voice), others voice
   it through `…/pending/{id}/voice`, the room JSON's `removal`
   `{voices_needed, floor, counted_over}` says how many, leaving is
   `POST /v1/communities/{id}/leave`, and role change and dissolve are not in
   0.6.0 (next wheel: 501 `community.changes_not_in_0_6`). Households:
   501 `families.not_in_0_6`. Whether any comes into 0.6.0 is Eric's scope call;
   the server lists them to him as not in the cut. The client draws none of those doors on edition 2 and says so (`community_governed_pending`).
4. **An invitee whose device the inviter's node has no key for.** Tracked as
   CIRISServer#921 (fix: persist 62.0.3, an edge roll and a server re-pin). It
   is not a client question: the client sends nothing extra for it, and
   `introduction` stays as R3 and R9 describe it.
