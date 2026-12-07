# CSD-110 — The rooms you talk in (Communities and affiliations › Chats)

**CSD**: CSD-110 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: the route-coverage gate (#111): the routes `CommunityChats` / `AffiliationsChats` call are cited by a CSD on that screen
**Covers**: `Screen.CommunityChats` and its sibling `Screen.AffiliationsChats` — one composable, `CommunityChatsScreen` (`ui/screens/CommunitiesScreens.kt`), over the tier's `CommunitiesViewModel`. CSD-103 §2.0 describes these screens, but its `csd:surface` names only the roster, and a chats screen is not a roster sibling.
**Reads with**: CSD-103 (who is in each room), CSD-102 (the community itself), CSD-091 (the chat a pair room opens)
**Flow**: none yet — every step it could take on one node is CSD-103's list-state steps under other tags; a pair room needs a second person

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**In Communities and affiliations, the Chats tab holds one list per tier. Each
says what the tier is, shows the invitations waiting, offers Found one, and
lists the rooms this person is in at that tier, as the node's fold has them. A
two-person room opens the chat.** It is where the circle opens, because a room
nobody can find without being told (Eric's first room) is not browsable. The Locked Spec gives every circle a Chats
tab; without this card the non-self circles' Chats tabs would be empty while
the conversation they are named for is reachable only from a contact (CSD-091
§2). Serves **Contextual Integrity**: the rows here are only rooms the
caller is active in, which is all `GET /v1/communities` serves (CC 2.1, a
roster is never globally enumerable).

**Pair rooms are listed with Communities, on the wire's say-so.** On 0.5 a pair room comes
back with `kind: pair, tier: community` (`src/communities.rs::room_json` :1362;
`Tier::of` :150 reads an absent policy blob as `community`). On 0.6 the row says `is_pair_room` (§2.2). Which circle a
pair room appears in is therefore not a client-side audience judgment: the
wire says `community`, and `community` is the Communities list
(`ui/nav/CohortScope.kt`). A pair room is
never an affiliations chat.

## 2. Surface (what)

```yaml csd:surface
surface: community-chats
screen: CommunityChats
scopes: [community-chats, affiliations-chats]
```

`nav_map` derives `circle_global_communities -> tab_chats`: the circle's two
tiers are its Chats cards, so the chain ends on the tab. **Chat is in
Communities.** Local community has no Chats tab: it is not available yet (CSD-102
§1), and a room is founded and talked in under Communities.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:community_room_kind
    use: display-only
    type: "enum[pair,room]"
    example: "pair"
    renders: "'Two people' under a pair room (0.5 `kind: pair`, 0.6 `is_pair_room`, §2.2), '{n} people' under a room of more than two. Rooms of more than two first, then pairs, each group by name"
    tag: "community_chat_row_*"
  - ceg: x_private:community_name
    use: display-only
    type: string
    example: "Allotment"
    renders: "a room's name; a pair room is titled by the contact it is with (alias, else the short key), because a pair room's record has no name of its own (0.5 `kind: pair`, 0.6 `is_pair_room`, §2.2)"
    tag: "community_chat_row_*"
  - ceg: x_private:pair_room_contact
    use: display-only
    type: string
    example: "wa-ann-7c31…"
    renders: "resolved, never printed: the contact whose derived `chat_community_id` IS the room's id. Tapping the row opens CSD-091's chat with that contact. A pair room with no such contact carries 'Not a contact any more. The room is still there and nothing can leave it.' and does not open (0.5 `kind: pair`, 0.6 `is_pair_room`, §2.2)"
    tag: "txt_community_chats_not_a_contact.*"
  - ceg: x_private:room_open_by_id
    use: display-only
    type: string
    example: "chat:room:v1:allotment"
    renders: "resolved, never printed: a room of more than two is opened BY ITS ID — tapping the row opens CSD-091's chat on `GET/POST /v1/chat/{id}/messages` (CIRISServer#594). `POST /v1/chat` is never asked for it"
    tag: "community_chat_row_*"
```

```yaml csd:states
populated: {tag: community_chats_list, renders: "one row per room at this tier, pair rooms included"}
empty:     {tag: community_chats_empty, renders: "`community_empty` (per tier `_affiliations`): You are not in any community yet. Found one and add the people you already have as contacts."}
loading:   {tag: community_chats_loading, renders: "the loading block, never the empty sentence"}
error:     {tag: community_chats_error, renders: "Could not read your communities. … This is not a report that you have none. — the node's reason id, localized; a refusal says the node refused, only a failure says it did not answer"}
```

`community_chats_not_on_this_node` is the fifth: an id-less 404 is the route
not mounted ("This node doesn't serve communities yet. It needs CIRISServer
0.5.216 or later."), never "no rooms".

**A room of more than two opens by its id** (CSD-091). The chat screen enters
a room by community id and reads `GET /v1/chat/{id}/messages` directly
(N-member rooms, CIRISServer#594), never through `POST /v1/chat {key_id}`, the
pair-room door; the tap hands the room to it (`onOpenRoom`), and back returns
to this tab. A pair room opens through its contact, and one whose contact is
gone says "Not a contact any more" and does not open.

**Inside a room.** A room opened from here is CSD-091's chat: its top bar
carries `btn_chat_files`, the room's own files (CSD-007 in room mode), and each
message's ⋮ carries History, the author's revisions where the node allows them,
and, on someone else's message, the moderation items (CSD-065).

### 2.1 The screen as a function of its inputs (CSD/5)

The three blocks below are the list of rooms as a function of one read and one
thing the person opens. `packaging/check_csd5.py` walks every state they allow
and checks the thirteen laws in each (`FSD/CSD5.md`); the same model is
`formal/csd5/CSD110.tla`. This screen puts no row on the node itself. Founding a
room opens CSD-102's founding card here, and that card's write (a
`membership:{stage}` founding record) is CSD-102's to model; it is drawn here as
one `CardShell` and nothing inside it is followed. The found write's refusal and applied lines (CSD-102's) are drawn above the list and are not modelled here. The invitee's inbox at the top
of the Communities and Affiliations lists is CSD-106's and is not modelled here
either.

**The tie to the Kotlin.** `CommunitiesScreens.kt` builds every tag of this
screen from `CommunityTags` constants and builders (`CHATS_LIST`, `fun chatRow(id)`),
and the gate now reads those. Each old tag is claimed under `was:` in §2.1's
`csd:view` and `csd:acts`:

| derived (this model) | the Kotlin today |
|---|---|
| `screen_community_chats` (the page) | `screen_community_chats` (`CommunityTags.CHATS`; the derived tag is the same word) |
| `state_community_chats_rooms` (value: the state) | `community_chats_loading`, `community_chats_error`, `community_chats_not_on_this_node`, `community_chats_empty`, `community_chats_list` |
| `row_community_chats_room.<room>` | `community_chat_row_<slug>` |
| `txt_community_chats_not_a_contact.<room>` | `txt_community_chats_not_a_contact.<slug>` (the same) |
| `btn_community_chats_refresh` | `btn_community_chats_refresh` (the same) |
| `btn_community_chats_found_open` | `btn_community_create_open` (`CommunityTags.CREATE_OPEN`) |
| `card_community_chats_founding` | `card_community_create` (`CommunityTags.CREATE_CARD`) |
| `btn_community_chats_open_room.<room>`, `btn_community_chats_open_pair.<room>` | the row itself is the press |

`flag_community_chat_room_unopenable_<slug>` (`chatUnopenable`) is built and
never drawn: a room of more than two opens by its id now, so no row carries it.

```yaml csd:inputs
local:
  founding: {type: bool}
reads:
  rooms:
    via: {verb: GET, path: /v1/communities}
    of: []
    carries:
      # listed: GET /v1/communities answered (list_communities, src/communities.rs:1418).
      # refused: a non-2xx with a reason id. not_mounted: an id-less 404, the route
      # is not on this node (CommunitiesViewModel.classify).
      kind:    {type: enum, values: [listed, refused, not_mounted]}
      # at least one room at this tier, pair rooms included (roomsFor, includePairs = true)
      any:     {type: bool}
      # the room is a pair room (0.5 `kind: pair`; 0.6 `is_pair_room: true`)
      pair:    {type: bool}
      # GET /v1/contacts names a contact whose chat_community_id is the room's id.
      # Best effort: a failed contacts read is no contact (CSD-110 §3).
      contact: {type: bool}
    where:
      # Only a list names rooms.
      - "rooms.kind = listed or (not rooms.any and not rooms.pair and not rooms.contact)"
      # A room's kind and contact are a room's: no room, neither.
      - "rooms.any or (not rooms.pair and not rooms.contact)"
      # Only a pair room is with a contact (pairContact).
      - "rooms.pair or not rooms.contact"
defs:
  listed: "rooms = ok and rooms.kind = listed and rooms.any"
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
    was: {loading: community_chats_loading, error: community_chats_error, refused: community_chats_error, not_on_this_node: community_chats_not_on_this_node, empty: community_chats_empty, populated: community_chats_list}
  - {id: screen, primitive: CardShell, was: screen_community_chats}
  - {id: room, primitive: ItemRow, of: rooms, per: room, present: listed, was: "community_chat_row_$id"}
  - {id: not_a_contact, primitive: FieldRow, of: rooms, per: room, present: "listed and rooms.pair and not rooms.contact", was: "txt_community_chats_not_a_contact.$id"}
  - {id: founding, primitive: CardShell, present: founding, was: card_community_create}
```

```yaml csd:acts
acts:
  - {id: refresh, effect: [{ask: rooms}], was: btn_community_chats_refresh}
  - {id: found_open, present: "not founding", effect: [{set: {founding: true}}], was: btn_community_create_open}
  - {id: found_cancel, present: founding, effect: [{set: {founding: false}}]}
  - {id: open_room, per: room, present: "listed and not rooms.pair", effect: [{leave: true}]}
  - {id: open_pair, per: room, present: "listed and rooms.pair", enabled: "rooms.contact",
     reason: mobile.community_chat_not_a_contact, effect: [{leave: true}]}
```

**CC's L6 readings (CC 4.5.13, 2026-12-02) change nothing in this model**,
because it issues no write. Two writes drawn here belong to other cards: the
founding record (CSD-102; a `membership:{stage}` attest, which the table
confirms always), and the inbox's Decline (CSD-106), which today stands behind
`AnswerConfirm`. CC settled it (CC 4.5.13, 2026-12-02): declining ANY
invitation, a community's as well as a pair room's, is a way out and takes one
step. The row is an attest on `membership:{stage}` at stage decline (the
server's `membership:decline`, `refs.answers` the proposal, signed by the
invitee). The pinned cell answers by stage (`transitions.json`, `membership:{stage}` attest): confirm
is `true`, and `false` at stages `decline` and `resignation`. The inbox drawn on
this list asks for a confirm before a decline, so that
is a code gap here (`invite-decline-confirmed`); an accept stays confirmed
(`membership:{stage}` attest, `confirm: true`).

The screen asks `rooms` on its own when it is composed (`LaunchedEffect`); the
model writes that as the refresh press, which the Kotlin also offers. A pair
room whose contact is gone is drawn with its sentence and does not open: the
model's disabled `open_pair` with that sentence as its reason is the same thing,
since the row has no press and the flag beside it is the reason.

### 2.2 On a 0.6 node (edition 2)

A 0.6 node says `"edition": 2` on `GET /v1/federation/conformance`; the client
reads it in `NodeEdition` and gates v62 paths on it, never on a version string.
Measured on a real 0.6 node (2026-12-02):

* **There is no Local list.** An invitation to any room is drawn on the
  Communities list, where `inboxFor` matches it by tier. On 0.6 an invitation
  carries no `cohort_subkind` (`src/membership_invites.rs`, the inbox) and the
  node founds no local room; **0.6: pending (CIRISServer#852)**. The code's
  `invitations?.takeUnless { viewModel.local }` goes with the local view model.
* **"The Communities hub has card rows with no tags."** Read against the code:
  every room row is an `ItemRow` that registers `community_chat_row_<slug>`
  whether or not it can be pressed (`ItemRow.kt`, the `else -> shell.testable`
  branch), the list registers `community_chats_list`, and the nav rows above
  it register `nav_epistemic_<surface>` (`TabPage.kt`). No row is drawn without
  a tag in this tree. What a tree reader would miss is that every one of those
  tags is built from a constant (the table in §2.1), which the CSD/5 scan cannot
  see. The 0.6 row shape is read from source (the bullets below).
* **A call in a public room is refused** `409 call_room_has_no_key`, en "Calls in
  public rooms wait on moderation." The room this list opens still offers Call,
  because the room's privacy is not plumbed to `ChatScreen`. That gap is CSD-134's
  (`public-room-call-shown`) and is not repeated here. The refusal's sentence is
  in the bundle now, so the call screen says it in words.
* **A pair room is one room per pair** (CIRISServer `d05e8183`). If both people
  open before either holds the other's invitation, the 0.6 node keeps the lower
  room id on both sides and leaves the other out of `GET /v1/communities`
  (`settle_pair_races`, `src/communities.rs`; the invitation is shown
  `superseded`). On this list a pair row resolves to its contact by `chat_with` on 0.6 and by
  the derived `chat_community_id` on 0.5 (`pairContact`, next bullets).

* **The 0.6 room row marks a pair room** (`src/communities.rs` `room_json` :190).
  Every row of `GET /v1/communities` says `"kind": "room"`, `"tier": "community"`,
  `"cohort_scope": "community"`, `is_pair_room` (bool) and `chat_with` (the
  contact's key, else null), and carries `community_id`, `name`, `private`,
  `consensus_protocol`, `founded_at`, `member_count`, `max_people` (null),
  `my_key_id`, `my_role`, `members`, `roles`, `duty_holders`, `call`. A row is a
  pair when `is_pair_room` is true, or `kind` is `pair` (0.5). Its contact is the
  one `chat_with` names, else (0.5) the contact whose `chat_community_id` is the
  room's id (`pairContact`). A pair row says "Two people" only when two people
  are in it: the opener's room before the other person accepts has one member and
  says so. A pair room's roster is fixed: adding a member answers `409
  community.pair_room_fixed` and the room offers no Add or Invite.
* **`GET /v1/contacts` on 0.6 has no `chat_community_id`.** Its rows are
  `{key_id, node, identity, kind, dial_hints, recorded_at, contact: true}` (the
  dial-hint records), so on 0.6 the contact comes from `chat_with` alone.

* **`POST /v1/communities` on 0.6** reads `name`, `members`, `tier`, `private`
  only; `cohort_subkind` is not read (CSD-102 §3 has the contract).

```yaml csd:code_gaps
- id: chat-roster-from-chat-answer
  card: 'a pair names the other person from the room row''s chat_with; a room says member_count and names the members whose person it knows, from members[].person (section 2.3)'
  code: 'on edition 2 the top bar reads the room row (chat_with, member_count, members[].person); before the edition is known, or on a node that names none, it still falls to the chat answer''s memberKeyIds'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ChatScreen.kt
  open_while: 'pairRoster\(community\?\.memberKeyIds'
- id: not-asked-drawn-as-loading
  card: 'before the rooms are asked for, the list is in its own idle state; loading is only while a read is in flight (CSD/5 L3)'
  code: 'roomsOrState draws community_chats_loading for CommunityListRead.NotAsked as well as for Loading'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'CommunityListRead\.NotAsked, CommunityListRead\.Loading ->'
- id: invite-decline-confirmed
  card: 'declining an invitation is a way out and takes one step (CC 4.5.13, 2026-12-02); only accepting is confirmed'
  code: 'the inbox''s Decline opens AnswerConfirm, as Accept does: request() asks a confirm whatever the answer'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/InvitationsViewModel.kt
  open_while: '_confirming\.value = InviteAnswerAsk\(invite, accept\)'
- id: failure-drawn-as-refusal
  card: 'a refusal (the node answered no) and a failure (nothing readable arrived) are two states, refused and error'
  code: 'classify folds a transport failure into CommunityReadFailure.Refused(null, message), so both draw community_chats_error'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/CommunitiesViewModel.kt
  open_while: 'else -> CommunityReadFailure\.Refused\(null'
- id: reread-keeps-list
  card: 'a re-read is pending until the node answers, and the list shows the loading block while it is (CSD/5 L3)'
  code: 'refresh leaves a Loaded list drawn while the re-read is in flight, with nothing saying a read is out'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/CommunitiesViewModel.kt
  open_while: 'if \(_rooms\.value !is CommunityListRead\.Loaded\) _rooms\.value = CommunityListRead\.Loading'
- id: refusal-body-says-no-answer
  card: 'a refusal says the node refused, in its reason''s words; only a failure says the node did not answer'
  code: 'CommunityFailureBlock draws community_read_failed_body ("The node was asked and did not answer") under every Refused, a reason id included'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'body = s\("community_read_failed_body"\),'
```

### 2.2.1 What an invitation into a room lets the new member read

An invitation sent from a room's People list (CSD-103) is confirmed on a sheet whose
*what changes* fact says "They will be able to read the messages already in this room."
This card draws the room those rows are in: a person seated later reads what was said
before they came, because read access follows the roster (CC 5.2). The sentence is
CSD-106's and CSD-103's sheet carries it; it is repeated here so the Chats reader
knows why an older message can have a reader who joined after it was sent.

### 2.3 What a room's chat says about who is in it (CSD-091's screen, ruled here)

The chat screen's top bar, its transcript and its waiting block are
`ChatScreen.kt`, CSD-091's; the rules below are the Communities side of them
(this card owns the room rows they read), and CSD-091 cites them. Read at
CIRISServer e06b8e71 (`communities.rs::room_json`): a room row carries
`is_pair_room`, `chat_with` (the OTHER person, for a pair room), `member_count`,
and `members: [{key_id, role, is_me, person?}]`. `person` is the person behind a
key and is present only where this device's node knows it: always in a public
room (the key is the person), for the reader's own entry, and for a private
room's other member only when the node opened that member's binding. So a
non-founder in a room of three may not be told who the third person is.

* **A pair names the other person from `chat_with`**, read from the room row, not
  worked out from who has written: "You and {name}", `name` the contact's name,
  else their short key. The count never appears for a pair.
* **A room of more than two says how many and who it can name:** "{count} people:
  {names}"; with some unnamed, "{count} people: {names}, and {unnamed} this
  device can't name yet"; with none named, "{count} people. You are one of them.
  This device can't name the others yet." `count` is `member_count`; a name is
  the contact whose key is the member's `person`. It never says "node".
* **Nothing known is its own line:** "This room's list of people hasn't arrived on
  this device yet." (a read pending or failed), never a count of one.
* **A sender is named when the person is a contact.** A message's author is a
  room key in a private room; it maps to a person through `members[].person`,
  and the person to the contact's name. In a pair, any message not mine is from
  `chat_with`. Where no name is known, the line says "Member {short key}" so it
  reads as a person, not as an error.
* **A pair that is not open yet says the true step**, from `PairPhase`: waiting
  for them to accept; accepted and waiting to be seated here ("Joining the
  conversation with {name}", the screen opens it by itself, there is no composer
  yet); or waiting for their side to start it. The top-bar line follows the same
  phase, never "Not started yet" after the invitation was accepted.

## 3. Contracts (who)

CIRISServer 0.5.217, `src/communities.rs`; node URL
only, as CSD-102 §3 states and pins.

| value | route | handler | notes |
|---|---|---|---|
| the rooms (0.5) | `GET /v1/communities` | `list_communities` :1418 | every room the caller is ACTIVE in, pair rooms included (`kind_of` :202); the tier filter is the client's, on the row's `tier` |
| the rooms (0.6, edition 2) | `GET /v1/communities` | `src/communities.rs::list_communities` :280 | `200 {communities: [room…], total, resume: null}`; each row as §2.2 lists, `kind` always `room`, `is_pair_room` and `chat_with` mark a pair room. A pair room of ours that lost a both-opened race is left out. Refusals, each `{error, reason_id}`: `401 auth.owner_gate.missing_bearer`, `401 auth.owner_gate.invalid_session`, `403 auth.owner_gate.not_owner`, `403 community.delegation_denied` (a delegate without `chat_read`), `503 chat.store_unavailable`, `503 auth.owner_gate.store_unavailable`, `503 auth.owner_gate.no_self_identity`, `403 auth.owner_gate.node_unowned`, `503 community.undecided`. An empty 404 is the route not mounted (`not_on_this_node`); a 404 with a body is a refusal |
| the node's edition | `GET /v1/federation/conformance` | CIRISServer (CSD-102 §3) | `CommunitiesViewModel.refresh` reads `edition` (`2` is 0.6, no member is 0.5.x) once, for the founding card; the list itself is drawn the same on both and reads no edition, so it is context, not an input |
| found a room | `POST /v1/communities` | `create_community` | sends `tier` and nothing else of place; `cohort_subkind` is **0.6: pending (CIRISServer#852)** (CSD-102 §1). The code still sends `cohort_subkind: geographic` from Local community (CSD-102 `csd:code_gaps`) |
| the room just selected | `GET /v1/communities/{id}` | `CommunitiesViewModel.select` | after founding, the list opens the new room |
| the invitee's inbox (0.6: each invitation also carries `group_kind: community`, `is_pair_room`, `chat_with`, `superseded`) | `GET /v1/self/invites` · `POST /v1/self/invites/{id}/accept` · `POST /v1/self/invites/{id}/decline` | CIRISServer (CSD-106) | drawn on Communities and Affiliations, not on Local rooms: an invitation carries no `cohort_subkind` yet |
| the contact a pair room is with | `GET /v1/contacts` | `list_contacts`, `src/contacts_chat.rs` (CSD-005) | each contact carries the derived `chat_community_id`; the pair room whose id equals it is that contact's. Best effort: a failed contacts read leaves every pair room listed as "not a contact any more", which is the honest reading of "no grant this node can see" |
| opening a pair room | `POST /v1/chat` `{key_id}` | `contacts_chat.rs::start_chat` | not called here — CSD-091's `UserChatViewModel.enter` calls it on the chat screen this row opens |
| opening a room of more than two | `GET /v1/chat/{id}/messages`, `POST /v1/chat/{id}/messages` | `contacts_chat.rs` (CIRISServer#594) | not called here — the row hands the room's id to CSD-091's chat screen, which reads and writes the room by id |
| a pair room still joining (0.5.218) | `GET /v1/communities` lists the rooms the caller is ACTIVE in | CIRISServer (`src/communities.rs::list_communities`) | **by the route, not listed here**: since 0.5.218 a pair room opens by invitation (CIRISServer#706), and until both people are seated the invitee is in no room, so the Chats list cannot show an invitation; the opener's one-member room is listed only once its record is held. An invitation to talk is shown on the contact's People row (CSD-005) and the waiting room in the chat itself (CSD-091 `chat_pair_waiting`) |
| a room's files | the files panel of CSD-091 (`btn_chat_files`), this room's drive | CIRISServer | **live** (0.5.242) — CSD-091 §3 has the routes |

## 4. Flow (how)

Land on `CommunityChats`.

```yaml
expect:
  visible: [screen_community_chats, btn_community_chats_refresh]
  absent:  [community_chats_not_on_this_node]
```

*Cannot assert on one node:* a pair row (`community_chat_row_*` with a
contact) and the chat it opens need a peered contact; a room of more than two
needs CSD-102's founding on a node with contacts.

## 5. QA plan

**Platforms.** All five; the chain ends on the tab.

**Acceptance — functional**
1. A pair room lists under Communities and never under Affiliations (`CommunitiesLogicTest.chatsShowPairRoomsAtTheCommunityTierOnly`).
2. A pair room resolves to the contact whose `chat_community_id` is its id, and
   to nobody otherwise (`CommunitiesLogicTest.aPairRoomIsWithTheContactWhosePairIdItIs`).
3. A room of more than two opens by its id, never through `POST /v1/chat`
   (`UserChatViewModelTest` pins the chat side).

**The CSD/5 model (§2.1).** `check_csd5.py` reaches **18 states** and finds no
law broken; TLC on `formal/csd5/CSD110.tla` reaches the same 18 distinct states and finds no invariant violated. It is small
because the screen is: one read, one disclosure, and presses that leave. Its tags are tied to the Kotlin by `was:` rows (§2.1). Read from source, not observed on a node: every `where:`
clause. Observed on a 0.6 node: the facts of §2.2.

**Not tested here.** The transcript — CSD-091's. Whether the fold is right —
the node's.
