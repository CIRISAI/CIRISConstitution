# CSD-102 — Communities and affiliations: the community itself (Rules)

**CSD**: CSD-102 · **Standard**: CSD/5 (`FSD/CSD5.md`; the CSD/3 sections below are kept) · **Origin**: the Locked Spec, B6 Local community / B7 Communities and affiliations
**Companion**: CSD-103 (who is in it, in People; the rooms you talk in, in Chats) — one view model per tier serves both.
**Flow**: `testing/flows/drafts/csd-102-communities.yaml` (floor `unreleased`)

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**Standing in Communities and affiliations, a person can found a
group, see the rule it declared for who may change it, change a member's role,
see who holds the moderation duty, finish a change the rule is holding for more
signatures, and leave or dissolve it — and every act that stands behind a confirm says,
before it is signed, who signs it. Leaving is one step: it is the person's own
way out.** Serves **Contextual Integrity** and **Justice**, on CC 4.4.3.2:

* **CC 4.4.3.2.3** — a membership change is admitted under the room's CURRENT
  `consensus_protocol`. The rule is on the record, so it is on the card, and a
  change it holds is shown as held, never as failed.
* **CC 4.4.3.2.1 / .2** — a community is a bounded roster under one DEK, rotated
  on removal. So "remove" and "dissolve" are forward-only, and the confirm says
  what the removed person keeps.
* **CC 4.4.3.2.8** — an *affiliation* is the same machinery gathered by
  necessity, with one declared config record visible to members on joining. That
  record has no route (CIRISServer#649), and the card says so instead of implying
  there is nothing to declare.
* **CC 4.5.5** — moderation is a duty, never a role. The roles list and the
  moderators list are two lists.

**Placement, and why there is no new Rules card.** The circle's Rules tab
already opens with its hub — `LayerGlobalCommunities` / `LayerAffiliations`,
the card CSD-050 describes as "who is in it … and the standing rules". The
community IS that circle's group, so the governance section is mounted on the
hub (`LayerHubScreen.kt`, the scope-specific slot where Environment already
sits) rather than as a second card that would be the same card under another
name. Both tiers are one circle, each with its own hub in Rules: `tier: community`
is Communities (not place-bound, pro-social by assumption) and `tier:
affiliations` is Affiliations (not assumed pro-social). **Chats and rooms are in
Communities**, and rooms are founded there; nothing is marked local on a device.

**Local community is a different thing, and it is not available yet.** It is
place-bound: the people near you, for a person who shares their rough location
**and is sharing it now**. The share is a `location_proof:v1` row, a `scores` row
the subject signs alone, its cell at resolution 7 or coarser (CC 3.3.3, 4.5.9.1,
2.6.6.1; `transitions.json` carries `attest`, which widens by scope and is
confirmed, and `withdraw`, one step). It is not a consent row. As a choice it
falls under CC 4.5.13: the person's own data leaving their circle starts
unanswered and is never preselected.

*On 0.6 nothing place-bound is served* (CIRISServer e06b8e71): no route records
a location share, no cell is read from the device, `cohort_subkind` is ignored
today and refused (400 `community.cohort_subkind_not_in_0_6`) on the next wheel,
and any tier but `community` is refused. A node says it carries geographic
communities by naming `communities.geographic` in `data.capabilities` of
`GET /v1/federation/identity` (**0.6: pending (CIRISServer)**: not in a wheel we
hold). The client gates on that member, never on a version, and reads it where
`NetworkIdentityViewModel` already reads that route
(`CIRISApiClient.getFederationIdentity`, `FederationIdentity.capabilities`).
Absent means not available.

* **The surface today.** `LayerLocalCommunity` draws its explainer and nothing
  else: what it is, that it is coming soon, what the person asked for if they
  said yes at setup, and that chats and rooms are in Communities. No founding,
  no list of rooms, no People or Chats tab, no control that would do nothing.
* **The opening asks, and keeps an intent.** First run asks Eric's question
  (CSD-082 / CSD-083 / CSD-088): "Local communities tied to your geographic
  location are available if you share your rough location", with a plain note
  that they are coming soon and that nothing is shared until they exist. It
  starts unanswered and is never preselected. The answer is an **intent**, an
  app preference **kept on this device only**: nothing is written to the node,
  nothing at all for a no. CC 4.5.13 treats "an item that writes nothing
  outward" as applying at once, because applying it leaks nothing (the sentence
  is in the CC text; `packaging/model/` carries tables only, so it is not in the
  pin and is flagged for re-pin).
* **The intent is not the `location_proof` answer.** It never stands in for that
  item's confirmation and it never mints or sends anything later. When a node
  advertises `communities.geographic`, a device holding a yes puts the real
  `attest` in front of the person as its own item, confirmed, showing how coarse
  the cell is and who sees it. The intent decides only that the item is shown,
  never its answer; it lapses with no effect if the person never confirms. A
  device holding no answer, or a no, shows nothing unasked; the Local community
  surface can still offer the item.
* **When a member stops sharing** (withdraws, or the proof expires): membership
  stays and new admissions stop (CC 4.4.3.3 Policy M; CC 4.5.9.3 "forward
  visibility"). A seat ends only by `membership:removal` cosigned under the
  room's protocol or the member's own resignation (CC 3.1.3.2).
* **Where the person changes it.** Settings, the location row, shows the intent
  and lets it be changed or cleared. The row is **needed**: Settings location
  today is agent-only (`mobile.settings_location_needs_agent`).
* A geographic room a node one day sends is `tier: community` and is listed
  under Communities like any other. 0.6 is a clean mesh, so no room from an
  earlier mesh needs migrating.

## 2. Surface (what)

```yaml csd:surface
surface: layer-global-communities
screen: LayerGlobalCommunities
scopes: [layer-global-communities, layer-affiliations]
```

`nav_map` derives `circle_global_communities -> tab_rules ->
nav_epistemic_layer_global_communities`; the affiliations twin derives
`circle_global_communities -> tab_rules -> nav_epistemic_layer_affiliations`.
The section is `CommunityGovernanceSection` (`ui/screens/CommunitiesScreens.kt`)
over `CommunitiesViewModel(tier)`, and every tag is the same at both tiers.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:community_name
    use: emit
    type: string
    example: "Allotment"
    renders: "one row per room at this tier, 'Allotment' with '3 members · your role: founder' under it; pair rooms are NOT here (their roster is their identity — community.pair_room_fixed)"
    tag: "community_row_*"
  - ceg: x_private:cohort_scope
    use: emit
    type: "enum[community,affiliations]"
    example: "community"
    renders: "not a control: the circle you found it from IS the tier. the Communities list and hub found `community`, the Affiliations ones found `affiliations`"
    tag: section_communities
  - ceg: x_private:consensus_protocol
    use: emit
    type: string
    example: "quorum:2/3"
    renders: "'Rule — quorum:2/3' with the plain sentence for its family under it ('That many members sign a change. It must be more than half…'). At founding on a 0.5 node: four choices (The founder / Everyone / Most / A set number); a set number asks for M, and N is the founding roster. On a 0.6 node the rule is the node's own (its `consensus_protocol`; `majority` at eb88049b), no choice is drawn, and the sentence under it says the node counts a removal over the other members, never the person it is about, and holds it until enough of them add their voice"
    tag: txt_community_protocol
  - ceg: x_private:community_my_role
    use: display-only
    type: string
    example: "founder"
    renders: "'Your role — founder'"
    tag: txt_community_my_role
  - ceg: x_private:community_member_role
    use: emit
    type: string
    example: "treasurer"
    renders: "one row per member with its role word and a 'Change role' chip; the role body says a role is not a duty"
    tag: "row_community_role_*"
  - ceg: "duty:{kind}"
    bind: {kind: moderate}
    use: display-only
    type: "list[string]"
    example: ["wa-mem-9b02"]
    renders: "'Moderators' — appointed `moderate` duty holders (founder-rooted delegates_to); or 'No appointed moderator is on record.' when the node read the chain and found none; or, in the danger tone, 'This node could not read who holds the moderation duty here. That is not a report that nobody does.' when it says it could not (`moderators_readable: false`, CIRISServer#688); or 'This node did not send who holds the moderation duty here.' when the list is absent. On a 0.6 node the holders are the keys of the room's `duty_holders.moderate`, and a private room's keys are named by short key. Then 'Open Moderation', which goes to CSD-065 with this room picked"
    tag: "row_community_moderator_*"
  - ceg: x_private:community_pending_change
    use: emit
    type: string
    example: "1 of 2 signatures"
    renders: "'Waiting for signatures — 1 of 2 signatures', the rule, who may sign, the change as text to copy, a field for a signature someone sent back, and 'Apply the change' (enabled once the count is met)"
    tag: txt_community_pending_count
  - ceg: x_private:community_cosignature
    use: emit
    type: string
    example: "{\"signer\":\"k-ann\",…}"
    renders: "'Sign a change someone sent you' — paste it, the node checks it still describes the room, and the signature comes back to copy. Nothing is applied on this node"
    tag: txt_community_cosignature
  - ceg: x_private:affiliations_declared_record
    use: display-only
    type: unconfirmed
    blocked_by: CIRISServer#649
    example: "affiliation_archetype: informal_adhoc"
    renders: "affiliations only: 'What this body has declared it can do with what you put here … has no route yet (CIRISServer#649). Joining does not show it, and this app will not guess it.'"
    tag: txt_affiliations_terms_unavailable
  - ceg: x_private:membership_invitation
    use: display-only
    type: string
    example: "You found it on your own. Once it exists, invite each person from People; they join only by accepting."
    renders: "on a node that carries invitations (GET /v1/self/invites answers, ≥ 0.5.218) the founding card drops its member chips and says this instead, and the create sends no `members`: the node seats only the founder (`membership.founding_member_unsigned` otherwise). On an older node the chips stay. The invitee's inbox for community invitations sits at the top of this section (CSD-106)"
    tag: community_create_found_alone
```

```yaml csd:states
populated: {tag: communities_list, renders: "the rooms at this tier as rows; tapping one opens card_community_detail"}
empty:     {tag: communities_empty, renders: "You are not in any community yet. Found one and add the people you already have as contacts."}
loading:   {tag: communities_loading, renders: "the loading block, never the empty sentence"}
error:     {tag: communities_error, renders: "Could not read your communities. When the node did not answer: 'The node was asked and did not answer. This is not a report that you have none.' When the node answered with a refusal: its reason id, localized, with its English under it, and no 'did not answer' sentence"}
```

Two further states, each its own tag, because each is a different fact:

* **`communities_not_on_this_node`** — a 404 with no `reason_id`. Every refusal
  `communities.rs` authors carries an id, so an id-less 404 is the route not
  mounted: "This node doesn't serve communities yet. It needs CIRISServer
  0.5.216 or later." A fact about the node, never "you are in none".
* **`community_detail_not_found`** — one room answered `community.not_found`.
  The node gives that answer for a room that does not exist AND for one you are
  not in, on purpose (`communities.rs:238`, "hidden, not refused"), so the card
  says both: dissolved, or you were removed.

**The acts and their confirms.** CC's cells decide which acts stand behind a
sheet (§2.1). Founding (`group:roster` attest, confirmed at every scope) and
dissolving (`membership:{stage}` attest at stage `removal`, confirmed) each go
behind a ConfirmSheet with exactly three facts: *which room*, *what changes*
(dissolve: every member removed, the key rotated, nobody left who can change
it; found: a roster of one, the founder), and *who signs* (dissolve: "You …
under the room's rule. If the rule needs more signatures, nothing changes until
they are collected"; found: "You, with your own key"). Leaving (stage
`resignation`, `confirm: false`) is one step with no sheet: it is always the
person's own act and never waits on the rule, and once it is done the room
leaves the list. A role change is one step too (`confirm: false`).

### 2.1 The screen as a function of its inputs (CSD/5)

This section models `CommunityGovernanceSection` and what it draws in
`CommunitiesScreens.kt`: the list of rooms at this tier, the founding card, the
open room's card with its roles and moderators, the change its rule is holding,
the card that signs a change someone sent, and what the last act said. The
roster (CSD-103), the chats list (CSD-110), the invitee's inbox (CSD-106) and
Moderation's community picker (CSD-065) are other screens that share the file;
their tags are not claimed here. `packaging/check_csd5.py` walks every state the
blocks allow and checks the thirteen laws in each (`FSD/CSD5.md`); the same
model is `formal/csd5/CSD102.tla`.

**What the blocks describe: the right behaviour, on a 0.5 node and on a 0.6
node.** Where the Kotlin does something else, the block says what the card wants
and the difference is a `csd:code_gaps` entry (below); nothing is bent to pass.
The edition is a read, `edition`, taken from `GET /v1/federation/conformance`
(`NodeEdition`); an edition that is not answered is drawn as neither one, and
the controls only a 0.5 node serves wait for the answer (the client fails
closed).

* **Three confirms, decided by CC's cells.** Founding is a `group:roster` attest
  (the roster's first version), confirmed at every scope, so it stands behind a
  sheet (`found_sheet`; gap `found-unconfirmed`). Dissolving is a
  `membership:{stage}` attest at stage `removal`, confirmed
  (`dissolve_sheet`). Leaving is the same family at stage `resignation`, whose
  pinned cell is `confirm: false` (CC 4.5.13: a way out), so it takes one step:
  the gate refuses a sheet in front of it (gap `leave-confirmed`). A role change
  is a `group:roster` supersede, one step (`confirm: false`); undoing it is
  another supersede, under the room's rule (CC's cell is `cosigned`, not a
  self-act), so it is not a thing the same hand always can put back.
* **A held change is a read of the app's own store.** The node keeps nothing
  between the envelope and the assemble (§3), so `held` is `via: local`: after
  a write the node refused, the screen asks its store whether this room has a
  change waiting, and draws that change's card instead of a refusal line. The
  store is read, never invented: `held.any` is a fact the node's 409 body made.
* **Two rule branches on founding.** On edition 2 the node founds every room under
  its own rule and names nobody but the founder; the card draws no rule choice
  and no member chips, and `found_node` sends the name alone. On any other
  edition the card offers the four rules and (on a node that does not carry
  invitations) the contacts. `consensus_protocol` is `quorum:M/N` over the
  founding roster only on 0.5.
* **Who the moderators are** is four facts (`detail.mods`): `unreadable` (the
  node said it could not read the chain, 0.5, CIRISServer#688), `not_sent`
  (0.5 only: no `moderators` member), `none` and `some`. On edition 2 the node
  sends `duty_holders`, and the list is the keys of `duty_holders.moderate`
  (§3.1): `some` when it names any, `none` when the map has no such entry.
* **The last act's result is two lines and a third, never one.** A refusal is
  an answer and says what the node said by its reason id (`refusal`); no answer
  at all, or a 5xx (the node failed part way, so the change may have been made),
  is `unknown_result`, which says it is not known whether the change was made,
  with the node's reason id under it when it sent one; a change that did apply
  says `applied`. A bare empty 404 on a write is not a refusal and not an
  unknown: it says this node does not serve that act. A 409
  `community.quorum_pending` is a held change, drawn by the held card.

**Old tags.** `CommunityTags` builds every tag from constants and one-line
builders, which the scan reads (`FSD/CSD5.md` §3), so each old tag is under
`was:`. The tables below are the output of
`python3 packaging/check_csd5.py --tags CSD-102`, grouped.


```yaml csd:inputs
context: [circle]
# Communities and Affiliations are the two circles this card draws in (§1: each tier is one circle with its own hub).
# Just me, Family and the federation have no community hub, so the card ends there on purpose (CSD/5 L14).
terminal: "circle in [self, family, federation]"
terminal_why: "CSD-102 section 1: each tier is one circle (Communities, Affiliations) with its own hub; Just me, Family and the federation have no community hub, so the card has nothing to press there"
local:
  found_open:  {type: bool, lives_while: hub}
  found_name:  {type: text, lives_while: found_open}
  found_rule:  {type: enum, values: [founder_only, unanimous, majority, quorum], lives_while: "found_open and edition_one"}
  opened:      {type: bool, lives_while: hub}
  role_for:    {type: bool, lives_while: governed}
  role_text:   {type: text, lives_while: role_for}
  env_text:    {type: text, lives_while: "governed and not cosigned"}
  cosigned:    {type: bool, lives_while: governed}
  result:      {type: enum, values: [none, applied, refused, failed], lives_while: hub}
reads:
  # GET /v1/federation/conformance: `"edition": 2` is a 0.6 node, no member is 0.5.x (NodeEdition.kt).
  edition:
    via: {verb: GET, path: /v1/federation/conformance}
    of: []
    carries:
      two: {type: bool}
  # GET /v1/communities at the node URL (src/communities.rs list_communities :1418 on 0.5, :280 on 0.6).
  # listed: 200. refused: a non-2xx with a reason id, or another non-2xx. not_mounted: a bare 404
  # (every refusal communities.rs authors carries a reason id, so an id-less 404 is no route).
  # `any` is a room at this tier that is not a pair room (roomsFor, includePairs = false).
  rooms:
    via: {verb: GET, path: /v1/communities}
    of: []
    carries:
      kind: {type: enum, values: [listed, refused, not_mounted]}
      any:  {type: bool}
    where:
      - "rooms.kind = listed or not rooms.any"
  # GET /v1/communities/{id} for the room opened. 0.5 room_json(detail = true) :1351; 0.6 room_json :190.
  # not_found is community.not_found, which the node answers for a room that does not exist AND for one
  # the caller is not in (0.5 communities.rs :238; 0.6 room_as_member :166). `mods` is how the code
  # reads the moderators (ModeratorsShown): unreadable = `moderators_readable: false` (0.5), not_sent = no
  # `moderators` member (0.5 only). On edition 2 `mods` is read from `duty_holders.moderate`: some for a
  # non-empty list, none when the map has no `moderate` entry; never not_sent (§3.1).
  detail:
    via: {verb: GET, path: "/v1/communities/{community_id}"}
    of: [opened]
    carries:
      kind: {type: enum, values: [loaded, not_found, refused, not_mounted]}
      mods: {type: enum, values: [unreadable, not_sent, none, some]}
      # `removal.voices_needed` on the room row (edition 2), drawn as the node sent it: sent is a number
      # or null (a removal cannot be decided in this room; both draw this one line, with different words), unsent is
      # an older node (the words-only line stays). Never computed here.
      voices: {type: enum, values: [sent, unsent]}
    where:
      - "detail.kind = loaded or detail.voices = unsent"
      - "detail.kind = loaded or detail.mods = not_sent"
      - "detail.mods != not_sent or not edition.two"
  # GET /v1/self/invites answered: the node carries invitations (0.5.218 and every 0.6 node, CSD-106), so
  # a room is founded by its founder alone. A bare 404 is an older node, where the chips stay. Read by
  # InvitationsViewModel.support, not by this section.
  support:
    via: {verb: GET, path: /v1/self/invites}
    of: [found_open]
    carries:
      invites: {type: bool}
  # The change the room's rule is holding (CommunitiesViewModel.pending): the envelope and the signatures
  # collected. The node keeps nothing (0.5), so this is a read of the app's own store: `any` is a held
  # change for the room opened, `here` is a change this app holds the envelope for (a 0.5 change; a 0.6
# removal is held by the node and has none), `met` is a count that meets the rule's `required`. A 409
  # community.quorum_pending is how the node says it (§3). On 0.6 the node sends one without an envelope, for a removal (CSD-103's); `here` is false then.
  held:
    via: local
    of: [opened]
    carries:
      any: {type: bool}
      here: {type: bool}
      met:  {type: bool}
    where:
      - "held.here or not held.met"
writes:
  # POST /v1/communities {name, members, tier, consensus_protocol?}. The founding record is the roster's
  # first version; CC's cell for group:roster attest is confirm true at every scope (always widens).
  # 0.5. Behind a sheet (the code sends it from the button: gap `found-unconfirmed`).
  found:
    via: {verb: POST, path: /v1/communities}
    sends: [found_name, found_rule]
    row: {family: "group:roster", verb: attest, scope: circle}
    entered_at: circle
    confirm: true
    observed_by: rooms.any
  # The same route on a 0.6 node: no rule is sent or chosen, no member is named (§3.1).
  found_node:
    via: {verb: POST, path: /v1/communities}
    sends: [found_name]
    row: {family: "group:roster", verb: attest, scope: circle}
    entered_at: circle
    confirm: true
    observed_by: rooms.any
  # POST /v1/communities/{id}/leave: the leaver's own resignation, membership:{stage} attest at stage
  # resignation. The pinned cell is confirm false there (CC 4.5.13: a way out).
  leave:
    via: {verb: POST, path: "/v1/communities/{community_id}/leave"}
    sends: []
    row: {family: "membership:{stage}", verb: attest, scope: circle}
    entered_at: circle
    stage: resignation
    confirm: false
    observed_by: rooms.any
  # POST /v1/communities/{id}/members/{key_id}/role {role}. 0.5 only. A role is the roster's word, so the
  # change is a new version of the roster; undoing it is another supersede under the room's rule.
  role:
    via: {verb: POST, path: "/v1/communities/{community_id}/members/{key_id}/role"}
    sends: [role_text]
    row: {family: "group:roster", verb: supersede, scope: circle}
    entered_at: circle
    confirm: false
    observed_by: detail.kind
  # DELETE /v1/communities/{id}. 0.5 only: every member removed. membership:{stage} attest at removal.
  dissolve:
    via: {verb: DELETE, path: "/v1/communities/{community_id}"}
    sends: []
    row: {family: "membership:{stage}", verb: attest, scope: circle}
    entered_at: circle
    stage: removal
    confirm: true
    observed_by: rooms.any
  # POST /v1/communities/{id}/changes/cosign {change_envelope}: this owner signs a change someone else built.
  # It returns the signature and puts no row on the node. 0.5 only.
  cosign:
    via: {verb: POST, path: "/v1/communities/{community_id}/changes/cosign"}
    sends: [env_text]
    row: null
    confirm: false
  # POST /v1/communities/{id}/changes/assemble {change_envelope, signatures}: the held change, with the
  # signatures collected, counted by the node against the rule. The row is the roster's new version.
  # Provisional (§3). 0.5 only.
  assemble:
    via: {verb: POST, path: "/v1/communities/{community_id}/changes/assemble"}
    sends: []
    row: {family: "group:roster", verb: supersede, scope: circle}
    entered_at: circle
    confirm: false
    observed_by: held.any
defs:
  hub:         "circle in [community, affiliations]"
  edition_two: "edition = ok and edition.two"
  edition_one: "edition = ok and not edition.two"
  listed:      "rooms = ok and rooms.kind = listed and rooms.any"
  loaded:      "opened and detail = ok and detail.kind = loaded"
  governed:    "loaded and edition_one"
  alone:       "support = ok and support.invites"
  chips:       "found_open and edition_one and not alone"
  held_card:   "opened and held = ok and held.any"
  held_here:   "held_card and held.here"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
instances:
  - {id: section, primitive: CardShell, present: hub, was: section_communities}
  # ── the list ──
  - id: rooms
    primitive: StateBlock
    of: rooms
    present: hub
    states:
      idle:             "rooms = idle"
      loading:          "rooms = pending"
      error:            "rooms = failed"
      refused:          "rooms = ok and rooms.kind = refused"
      not_on_this_node: "rooms = ok and rooms.kind = not_mounted"
      empty:            "rooms = ok and rooms.kind = listed and not rooms.any"
      populated:        listed
    was: {loading: communities_loading, error: communities_error, refused: communities_error, not_on_this_node: communities_not_on_this_node, empty: communities_empty, populated: communities_list}
  - {id: room, primitive: ItemRow, of: rooms, per: room, present: listed, was: "community_row_$id"}
  # ── found one ──
  - {id: found, primitive: CardShell, present: found_open, was: card_community_create}
  - {id: found_name, primitive: Field, var: found_name, present: found_open, was: input_community_name}
  - {id: found_alone, primitive: FieldRow, present: "found_open and (alone or edition_two)", was: community_create_found_alone}
  - {id: found_member, primitive: Chip, per: contact, present: chips, was: "chip_community_create_member_$key"}
  - {id: found_rule, primitive: Choice, var: found_rule, present: "found_open and edition_one", was: "opt_community_protocol_$p"}
  - {id: found_node_rule, primitive: FieldRow, present: "found_open and edition_two", was: txt_community_found_node_rule}
  - {id: found_m, primitive: Field, untracked: true, present: "found_open and edition_one and found_rule = quorum", was: input_community_quorum_m}
  - id: found_sheet
    primitive: ConfirmSheet
    while: "found_open and edition_one"
    shows: [found_name, found_rule]
    confirm:
      - issue: found
        on_ok:      [{set: {found_open: false, result: applied, opened: true}}, {drop: [support]}, {ask: rooms}, {ask: detail}, {drop: [held]}]
        on_refused: [{set: {found_open: false, result: refused}}, {drop: [support]}]
        on_fail:    [{set: {found_open: false, result: failed}}, {drop: [support]}, {ask: rooms}]
  - id: found_node_sheet
    primitive: ConfirmSheet
    while: "found_open and not edition_one"
    shows: [found_name]
    confirm:
      - issue: found_node
        on_ok:      [{set: {found_open: false, result: applied, opened: true}}, {drop: [support]}, {ask: rooms}, {ask: detail}, {drop: [held]}]
        on_refused: [{set: {found_open: false, result: refused}}, {drop: [support]}]
        on_fail:    [{set: {found_open: false, result: failed}}, {drop: [support]}, {ask: rooms}]
  # ── one room ──
  - {id: detail_card, primitive: CardShell, present: opened, was: card_community_detail}
  - id: detail
    primitive: StateBlock
    of: detail
    present: opened
    states:
      loading:          "detail = pending"
      error:            "detail = failed"
      refused:          "detail = ok and detail.kind = refused"
      gone:             "detail = ok and detail.kind = not_found"
      not_on_this_node: "detail = ok and detail.kind = not_mounted"
      populated:        loaded
    was: {loading: community_detail_loading, error: community_detail_error, refused: community_detail_error, gone: community_detail_not_found, not_on_this_node: community_detail_not_on_this_node}
  - {id: detail_name, primitive: FieldRow, of: detail, present: loaded, was: txt_community_name}
  - {id: detail_rule, primitive: FieldRow, of: detail, present: "loaded and not edition_two", was: txt_community_protocol}
  # Edition 2: the node's own rule in words (the threshold is the kernel's and the client keeps none).
  - {id: detail_removal, primitive: FieldRow, of: detail, present: "loaded and edition_two and detail.voices != unsent", was: txt_community_removal_voices}
  - {id: detail_rule_node, primitive: FieldRow, of: detail, present: "loaded and edition_two", was: txt_community_rule_node_body}
  - {id: detail_my_role, primitive: FieldRow, of: detail, present: loaded, was: txt_community_my_role}
  - {id: detail_count, primitive: FieldRow, of: detail, present: loaded, was: txt_community_member_count}
  - {id: affiliations_terms, primitive: FieldRow, present: "loaded and circle = affiliations", was: txt_affiliations_terms_unavailable}
  - {id: role_row, primitive: ItemRow, of: detail, per: member, present: loaded, was: "row_community_role_$key"}
  - {id: role_field, primitive: Field, var: role_text, present: role_for, was: input_community_role}
  - {id: governed_pending, primitive: FieldRow, present: "loaded and edition_two"}
  - {id: moderators_unreadable, primitive: FieldRow, of: detail, present: "loaded and detail.mods = unreadable", was: txt_community_moderators_unreadable}
  - {id: moderators_not_sent, primitive: FieldRow, of: detail, present: "loaded and detail.mods = not_sent", was: txt_community_moderators_not_sent}
  - {id: moderators_none, primitive: FieldRow, of: detail, present: "loaded and detail.mods = none", was: txt_community_moderators_none}
  - {id: moderator, primitive: ItemRow, of: detail, per: holder, present: "loaded and detail.mods = some", was: "row_community_moderator_$key"}
  - {id: appoint_unavailable, primitive: FieldRow, present: loaded, was: txt_community_appoint_unavailable}
  - id: dissolve_sheet
    primitive: ConfirmSheet
    while: governed
    shows: []
    was: {root: "sheet_community_$which", note: "community_${which}_note", confirm: "btn_community_${which}_confirm", cancel: "btn_community_${which}_cancel"}
    confirm:
      - issue: dissolve
        on_ok:      [{set: {result: applied, opened: false}}, {drop: [detail, held]}, {ask: rooms}]
        on_refused: [{set: {result: refused}}, {ask: held}]
        on_fail:    [{set: {result: failed}}, {ask: rooms}]
  # ── the change the rule holds, and a change someone sent ──
  - {id: held, primitive: CardShell, present: held_card, was: card_community_pending}
  - {id: held_count, primitive: FieldRow, of: held, present: held_here, was: txt_community_pending_count}
  - {id: held_rule, primitive: FieldRow, of: held, present: held_here, was: txt_community_pending_protocol}
  - {id: held_eligible, primitive: FieldRow, of: held, present: held_here, was: txt_community_pending_eligible}
  - {id: held_envelope, primitive: FieldRow, of: held, present: held_here, was: txt_community_pending_envelope}
  # 0.6: a removal under the room's rule is held by the node and carries no envelope (held.here false):
  # the card says the signature was sent and the removal waits; nothing to copy, sign or assemble.
  - {id: held_removal, primitive: FieldRow, of: held, present: "held_card and not held.here", was: txt_community_removal_held}
  - {id: held_signature, primitive: Field, untracked: true, present: held_here, was: input_community_pending_signature}
  - {id: cosign, primitive: CardShell, present: governed, was: card_community_cosign}
  - {id: cosign_envelope, primitive: Field, var: env_text, present: "governed and not cosigned", was: input_community_cosign_envelope}
  - {id: cosignature, primitive: FieldRow, present: "governed and cosigned", was: txt_community_cosignature}
  # ── what the last act said ──
  - {id: refusal, primitive: FieldRow, present: "hub and result = refused", was: txt_community_refusal}
  - {id: unknown_result, primitive: FieldRow, present: "hub and result = failed", was: txt_community_roster_write_unknown}
  - {id: applied, primitive: FieldRow, present: "hub and result = applied", was: txt_community_applied}
```

```yaml csd:acts
acts:
  # The section asks on its own when composed (LaunchedEffect); the model writes that as a press.
  - {id: load, present: "hub and rooms = idle and edition = idle", effect: [{ask: rooms}, {ask: edition}]}
  - id: found_open
    present: "hub and not found_open"
    effect: [{set: {found_open: true, result: none}}, {ask: support}]
    was: btn_community_create_open
  - {id: found_cancel, present: found_open, effect: [{set: {found_open: false}}, {drop: [support]}], was: btn_community_create_cancel}
  - id: found_submit
    present: "found_open and edition_one"
    enabled: "found_name != blank"
    reason: community.name_empty
    effect: [{open: found_sheet}]
    was: btn_community_create_submit
  - id: found_node_submit
    present: "found_open and not edition_one"
    enabled: "found_name != blank"
    reason: community.name_empty
    effect: [{open: found_node_sheet}]
  - {id: room_open, per: room, present: listed, effect: [{set: {opened: true}}, {ask: detail}, {ask: held}]}
  - {id: detail_close, present: opened, effect: [{set: {opened: false}}, {drop: [detail, held]}], was: btn_community_detail_close}
  - {id: role_edit, per: member, present: governed, effect: [{set: {role_for: true}}], was: "btn_community_role_edit_$key"}
  - id: role_submit
    present: role_for
    enabled: "role_text != blank"
    reason: mobile.community_role_blank
    shows: [role_text]
    effect:
      - set: {result: none}
      - issue: role
        on_ok:      [{set: {result: applied, role_for: false}}, {ask: detail}, {ask: rooms}]
        on_refused: [{set: {result: refused, role_for: false}}, {ask: held}]
        on_fail:    [{set: {result: failed, role_for: false}}, {ask: rooms}, {ask: detail}]
    was: btn_community_role_submit
  - id: leave
    present: loaded
    effect:
      - set: {result: none}
      - issue: leave
        on_ok:      [{set: {result: applied, opened: false}}, {drop: [detail, held]}, {ask: rooms}]
        on_refused: [{set: {result: refused}}]
        on_fail:    [{set: {result: failed}}, {ask: rooms}]
    was: btn_community_leave
  - {id: dissolve, present: governed, effect: [{set: {result: none}}, {open: dissolve_sheet}], was: btn_community_dissolve}
  - {id: open_moderation, present: loaded, effect: [{leave: true}], was: btn_community_open_moderation}
  - {id: held_copy, present: held_here, effect: [], was: btn_community_pending_copy}
  - {id: held_add_signature, present: held_here, effect: [{ask: held}], was: btn_community_pending_add_signature}
  - id: held_assemble
    present: held_here
    enabled: "held.met"
    reason: mobile.community_pending_short
    effect:
      - set: {result: none}
      - issue: assemble
        on_ok:      [{set: {result: applied}}, {ask: detail}, {ask: rooms}, {drop: [held]}]
        on_refused: [{set: {result: refused}}, {ask: held}]
        on_fail:    [{set: {result: failed}}, {ask: rooms}, {ask: held}]
    was: btn_community_pending_assemble
  - {id: held_discard, present: held_here, effect: [{drop: [held]}], was: btn_community_pending_discard}
  - id: cosign_submit
    present: "governed and not cosigned"
    enabled: "env_text != blank"
    reason: mobile.community_cosign_blank
    shows: [env_text]
    effect:
      - set: {result: none}
      - issue: cosign
        on_ok:      [{set: {cosigned: true}}]
        on_refused: [{set: {result: refused}}]
        on_fail:    [{set: {result: failed}}, {ask: rooms}]
    was: btn_community_cosign_submit
  - {id: cosignature_copy, present: "governed and cosigned", effect: [], was: btn_community_cosignature_copy}
  - {id: cosign_close, present: "governed and cosigned", effect: [{set: {cosigned: false, env_text: blank}}], was: btn_community_cosign_close}
```

| the Kotlin today | derived (this model) |
|---|---|
| `section_communities` | `card_layer_global_communities_section` |
| `communities_loading` / `_error` / `_not_on_this_node` / `_empty` / `_list` | `state_layer_global_communities_rooms`, value `loading` / `error` and `refused` / `not_on_this_node` / `empty` / `populated`; `idle` has no tag today (gap `communities-not-asked-drawn-as-loading`) |
| `community_row_<slug>` | `row_layer_global_communities_room.<room>` |
| `btn_community_create_open`, `_create_cancel`, `_create_submit` | `btn_layer_global_communities_found_open`, `_found_cancel`, `_found_submit` |
| `card_community_create`, `input_community_name`, `input_community_quorum_m` | `card_layer_global_communities_found`, `input_…_found_name`, `input_…_found_m` |
| `opt_community_protocol_<p>`, `chip_community_create_member_<key>` | `opt_…_found_rule.<option>`, `chip_…_found_member.<contact>` |
| `community_create_found_alone` (`InviteTags.FOUND_ALONE_COMMUNITY`) | `txt_layer_global_communities_found_alone` |
| `card_community_detail`, `community_detail_loading` / `_error` / `_not_found` / `_not_on_this_node` | `card_…_detail_card`; `state_…_detail`, value `loading` / `error` and `refused` / `gone` / `not_on_this_node` |
| `txt_community_name` / `_protocol` / `_my_role` / `_member_count` | `txt_…_detail_name` / `_detail_rule` / `_detail_my_role` / `_detail_count` |
| `row_community_role_<key>`, `btn_community_role_edit_<key>`, `input_community_role`, `btn_community_role_submit` | `row_…_role_row.<member>`, `btn_…_role_edit.<member>`, `input_…_role_field`, `btn_…_role_submit` |
| `txt_community_moderators_none` / `_not_sent` / `_unreadable`, `row_community_moderator_<key>` | `txt_…_moderators_none` / `_moderators_not_sent` / `_moderators_unreadable`, `row_…_moderator.<holder>` |
| `txt_community_appoint_unavailable`, `txt_affiliations_terms_unavailable`, `btn_community_open_moderation` | `txt_…_appoint_unavailable`, `txt_…_affiliations_terms`, `btn_…_open_moderation` |
| `btn_community_leave` | `btn_…_leave`; its sheet (`sheet_community_leave`) is gone: one step |
| `btn_community_dissolve`, the sheet `sheet_community_dissolve` and its `btn_community_dissolve_confirm` / `_cancel` / `community_dissolve_note` | `btn_…_dissolve`, `sheet_…_dissolve_sheet` and its slots |
| `btn_community_detail_close` | `btn_…_detail_close` |
| `card_community_pending`, `txt_community_pending_count` / `_protocol` / `_eligible` / `_envelope`, `input_community_pending_signature`, `btn_community_pending_copy` / `_add_signature` / `_assemble` / `_discard` | `card_…_held`, `txt_…_held_count` / `_held_rule` / `_held_eligible` / `_held_envelope`, `input_…_held_signature`, `btn_…_held_copy` / `_held_add_signature` / `_held_assemble` / `_held_discard` |
| `card_community_cosign`, `input_community_cosign_envelope`, `btn_community_cosign_submit`, `txt_community_cosignature`, `btn_community_cosignature_copy`, `btn_community_cosign_close` | `card_…_cosign`, `input_…_cosign_envelope`, `btn_…_cosign_submit`, `txt_…_cosignature`, `btn_…_cosignature_copy`, `btn_…_cosign_close` |
| `txt_community_refusal`, `txt_community_applied` | `txt_…_refusal`, `txt_…_applied` |

**Tags this card does not claim, and whose they are.** The file also draws other screens, and their tags are theirs.
CSD-103 (the roster): `screen_community_roster`, `community_roster_*`, `btn_community_roster_refresh`,
`community_roster_section_<id>`, `btn_community_add_member_*`, `input_community_add_member`,
`chip_community_add_contact_<key>`, `btn_community_member_remove_*`, `community_remove_*`,
`txt_community_limit_widened_reads`, `txt_community_group_book_unavailable`,
`txt_community_room_full_*`, `btn_invitation_seat_reload_*`, `txt_invitation_seat_read_failed`, and the invite
and withdraw sheets (`sheet_community_invite*`, `community_invite_*`).
CSD-110 (the chats list): `screen_community_chats`, `community_chats_*`, `community_chat_row_<id>`,
`btn_community_chats_refresh`, `txt_community_chats_not_a_contact.*`.
CSD-065 (Moderation's picker, drawn here but opened from there): `community_moderation_picker`,
`chip_community_moderation_<id>`, `txt_community_moderation_pick_none`, `txt_community_moderation_pick_unreadable`.
CSD-106 (the inbox) draws in `InvitesScreens.kt`; its tags are not in this file.

### 2.2 What the model leaves out

The checks in `FSD/CSD5.md` §6 apply. In addition, on this screen:

* **Which room.** `opened`, `detail` and `held` follow one room; a list row, a
  role row and a moderator row are checked for one element (§6 item 3).
* **The founding card's pending state.** The code closes the card when the
  button is pressed and reports at the answer; the model closes it at the answer
  (`found_open` is set false by each branch). A write is instant in the model
  (§6 item 1).
* **What the member chips carry.** The chips are drawn when the node does not
  carry invitations, once per contact; the model draws the instance and does not
  keep who is picked, because the picked set is sent only on such a node and
  every pick is drawn. Whether this person has any contact is not a model value
  (the code draws `community_create_members_none`, which has no tag, in its
  place).
* **The number a "set number" rule needs.** `found_m` is drawn when that rule
  is chosen and its text is not kept; the code also disables Found it until the
  number parses (a second cause for one disabled button, whose single reason
  here is the missing name).
* **A re-read in flight.** The list and a room's read keep their last answer on
  screen while they are asked again after a write; `ask` drops the answer first
  (§6), so the model draws loading in that window.
* **Disabled, and why.** Change role, Apply the change and Sign it say why
  while they are disabled (`community_role_blank`, `community_pending_short`,
  `community_cosign_blank`), and the model draws that. Add signature is
  disabled while its field is blank too; its field is not tracked, so it is
  modelled enabled.
* **A held answer is drawn as a refusal here.** A 409 `community.quorum_pending`
  is a held change, and the code draws the held card and no refusal line for
  it; the model's refused branch asks the held store and draws the refusal line
  as well, so it draws one line more than the code for that answer. A real
  refusal of an assemble (for example a stale change) leaves the held card on
  screen with the refusal line over it, which the model draws exactly.
* **After a write nobody answered,** the screen re-reads what the write may have
  changed: every `on_fail` here asks `rooms`, and a role change also asks the
  room (`detail`) and an assemble also asks the held store (`held`).
* **Both result lines.** The code keeps "Done: create" on screen until the
  founding card opens again, even when a later act is refused (both lines are
  drawn); the model keeps the latest result only.
* **The edition, once known, never changes.** `load` asks it once per run. Until the read answers the edition is unknown: no rule choice and no member chips are offered, no members are sent, and the model founds with the name alone (`found_node`).
* **Whether a signature satisfies the rule.** The node's `tally` decides (§5).

### 2.3 Where the code differs from the blocks

Each difference is a gap in the block below, and the checked blocks above draw
the right behaviour. When a gap closes, its entry is deleted in the same commit.

```yaml csd:code_gaps
- id: local-community-availability-not-read
  card: 'Local community is available only when the node names communities.geographic in GET /v1/federation/identity capabilities and the person has confirmed a location_proof; until then the hub says it is coming soon, and shows the person''s held intent if there is one (section 1)'
  code: 'the hub reads no capability and holds no intent: LocalCommunityExplainer is static text'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/commons/LayerHubScreen.kt
  open_while: 'localizedString\("mobile\.local_community_body"\)'
  blocked_on: 'CIRISServer#852'
- id: found-unconfirmed
  card: 'founding a community is a roster attest that CC confirms at every scope: Found it opens a sheet with three facts (which room, what changes, who signs) and the node is asked only from its confirm'
  code: 'Found it sends the founding from the button; there is no sheet'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'onClick = \{ onCreate\(name, foundMembers'
- id: leave-confirmed
  card: 'leaving is the person''s own resignation and a way out (CC 4.5.13: membership:{stage} attest at stage resignation is confirm false): one step, no sheet'
  code: 'Leave opens a three-fact ConfirmSheet and sends from its confirm'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'onClick = \{ confirm = "leave" \}'
- id: communities-not-asked-drawn-as-loading
  card: 'before the rooms are asked for, the list is in its own idle state; loading is only while a read is in flight (CSD/5 L3)'
  code: 'roomsOrState draws communities_loading for CommunityListRead.NotAsked as well as for Loading'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'CommunityListRead\.NotAsked, CommunityListRead\.Loading ->'
- id: communities-failure-drawn-as-refusal
  card: 'a refusal (the node answered no) and a failure (nothing readable arrived) are two states, refused and error'
  code: 'classify folds a transport failure into CommunityReadFailure.Refused(null, message), so both draw the same block'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/CommunitiesViewModel.kt
  open_while: 'else -> CommunityReadFailure\.Refused\(null'
- id: refused-read-says-no-answer
  card: 'a read the node refused draws its reason id and no "did not answer" sentence; only a read nothing came back for says that'
  code: 'the refused block always carries community_read_failed_body ("The node was asked and did not answer")'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CommunitiesScreens.kt
  open_while: 'body = s\("community_read_failed_body"\)'
```

## 3. Contracts (who)

**Route check, 2026-12-05, against CIRISServer e06b8e71 and the wheel's `routes.tsv`
(communities, chat without calls, `/v1/self/invites`).** Called and served:
`GET`/`POST /v1/communities`, `GET /v1/communities/{id}`, `POST …/invites` and
`…/members`, `GET …/invites`, `DELETE …/invites/{proposal_id}`,
`DELETE …/members/{key_id}`, `POST …/leave`, `POST …/changes/cosign` and
`…/assemble`, `POST /v1/chat`, `GET`/`POST …/messages`,
`POST …/messages/{row}/{action}`, `GET …/pending`, `POST …/pending/{row}/voice`,
`GET …/files`, `POST …/files`, and the three `/v1/self/invites` routes. Served
and not called: `POST …/join` (below, by ruling) and `GET /v1/chat/{id}/files/{row}`
(files: CSD-007's); `GET /v1/self/device-rows` is the add-a-device flow's
(CSD-093/094). Called and **not served** by this wheel (404): `DELETE /v1/communities/{id}`,
`POST …/members/{key_id}/role`, `GET …/messages/{row}/history`, and
`POST /v1/chat/{id}/items/{id}/{clear,flag,reconsider,rule,reveal}`. The first two
are carded as not in 0.6.0 below; the last two are Moderation's and the chat card's
to say (reported, not carded here).

**What a Join affordance can honestly be on 0.6 (CIRISServer e06b8e71: there
is no request-to-vouch route).** Joining a room is a member inviting the person
(`POST /v1/communities/{id}/members`) and the person accepting (CSD-106). So
wherever the client shows a room the person is not in, the affordance is **"Ask
a member to invite you"**, and where one of the room's members is a contact of
the person (the room row's `members[].person`, or `chat_with`, matched to
`GET /v1/contacts`), a button **"Message {name}"** that opens the chat with them
(CSD-091). There is no join-request row, no pending state of the person's own,
and `POST …/join` is never called. A node that answers the three named refusals
anyway is drawn in the person's words (strings in the 2026-12-05 report):
`community.not_found`, `community.private_room`, `membership.join_by_vouch_only`.
Today no screen of the client names a room the person is not in (there is no
room directory route), so the affordance has no surface yet; it is carded so the
first screen that shows such a room (a shared link, a code) draws it and not a
Join button (`mobile.invites_ask_member_to_invite`).

**Who can be invited, and how the person picks.** The invite card lists the
person's contacts (`GET /v1/contacts`, CSD-005) not already in the room and not
already asked, each by name with its short key under it. A name is the contact's
own alias when the person set one, else the short key alone (a 0.6 contact row
carries a key and a node, no name). Typing a full key stays as a fallback beneath
the list, for someone who is not yet a contact. A contacts read that failed says
so on the card; it never leaves a bare text field that reads as "type it". A pair
room has no invite (its roster is fixed). The invite action is on each room's
People list (CSD-103); the founding card says so.

Two shapes, one screen. **The client picks by `edition` on
`GET /v1/federation/conformance`** (`"edition": 2` is a 0.6 node, no `edition`
member is 0.5.x), never by a version string. The 0.5 column is CIRISServer
0.5.217 (the routes exist from 0.5.216), `src/communities.rs`. The 0.6 column
is CIRISServer `eb88049b` (`src/communities.rs`, `src/rooms.rs`,
`FSD/SERVER_0_6_REV6_ROOMS_CHAT.md` §3), read from source, not run, except where
a cell says *observed on candidate 25e82372*. A route 0.6 does not serve is
`0.6: pending (CIRISServer)`; a node that has not mounted it answers a bare empty
404 (observed), and the screen then draws `communities_not_on_this_node` or, for
a write, that this node does not serve that act (the generic "The node did not
make that change." today; on edition 2 those controls are not drawn and the card says so,
`community_governed_pending`). Every call goes to the NODE URL
(`nodeBaseUrl`, the local node), never `baseUrl` — on a with-AI install that is
the agent, which proxies these only from agent 2.12.1 (CIRISAgent#1213). The
direct node URL works on every agent version.
`CommunitiesViewModelTest.every_call_goes_to_the_node_url_not_the_base_url`
pins it.

| value | route | 0.5 (`communities.rs`) | 0.6 (edition 2) |
|---|---|---|---|
| my rooms | `GET /v1/communities` | `list_communities` :1418 → `{communities: [room], total, resume}`; a room is `room_json` :1351 — `community_id, name, kind: pair\|room, tier, cohort_scope, consensus_protocol, founded_at, member_count, my_role, members: [{key_id, role, joined_at}] (member_json :1106), roles: {role: [key_id]}` | served, **different shape** (`list_communities` :280, `room_json` :190): the same `{communities, total, resume: null}`, and a room adds `private`, `my_key_id`, `duty_holders: {duty: [key_id]}`, `call`; `kind` is always `room` (a pair chat is a private room named `chat`), `tier` is always `community`, `consensus_protocol` is `majority`, `my_role` is `founder` or `member`, `joined_at` and `max_people` are null, `members[].key_id` of a private room are room keys, not people. **No `moderators`, `widenings` or `revocations`** |
| one room | `GET /v1/communities/{id}` | `read_community` :1497 → `room_json(detail = true)`: adds `moderators: [key_id]`, `widenings`, `revocations`; `community.not_found` 404 for a non-member (:238) | served, same room as the list row (`read_community` :303); 404 `community.not_found` for a room that does not exist and for one the caller is not in (`room_as_member` :166) |
| found | `POST /v1/communities` `{name, members?, tier?, consensus_protocol?}` | `create_community` :1220 → 201 + `room_json`; `community.name_empty`, `.bad_tier`, `.bad_consensus_protocol` (a quorum's N must equal the founding roster, :1276), `.not_a_contact`; `membership.founding_member_unsigned` 409 for a `members` naming anyone but the founder (§3.3) | served, **different shape** (`create_community` :245): request `{name, members?, tier?, private?}`; `private` defaults true, so a room is private unless asked. The request has no rule and no `cohort_subkind` member: **the node founds every room under its own rule, `majority`** (`rooms.rs` `CONSENSUS`). 201 + `room_json`. Refusals: 400 `community.malformed`, `community.name_empty` (1 to 200 characters), `community.tier_unknown` (a `tier` other than `community`: **nothing can be founded at `affiliations`**); 409 `membership.founding_member_unsigned`; 403 `community.delegate_may_not_author`, `community.author_signer_unavailable`; 409 `rooms.person_record_not_held`; 502 `chat.write_failed`; 503 `chat.store_unavailable` |
| role | `POST /v1/communities/{id}/members/{key_id}/role` `{role}` | `change_role` :1584 → `applied()` :1114 `{community_id, op, applied, members}` or `community.quorum_pending` | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05): no role change; the next wheel answers 501 `community.changes_not_in_0_6` |
| dissolve | `DELETE /v1/communities/{id}` | `dissolve_community` :1673 → the same two outcomes | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05): no dissolve; 501 `community.changes_not_in_0_6` on the next wheel |
| leave | `POST /v1/communities/{id}/leave` | `leave_community` :1616 → `leave_room` :1632 → `{community_id, op: "leave", applied, key_id}`; `community.last_founder`, `.pair_room_fixed` | served, **different shape** (`leave_community` :431): 200 `{community_id, op: "leave", attestation_id}`, no `applied`, no `key_id`. 404 `community.not_found`; 403 `community.author_signer_unavailable`; 502 `chat.write_failed`. There is no last-founder or pair-room check |
| held change | any governed write | `quorum_pending` :1180 → **409** `{error, reason_id: "community.quorum_pending", change_envelope, signing_bytes_base64, signatures, valid, required, eligible_signers, consensus_protocol}` | a removal under the room's rule (CSD-103's) answers 409 `community.quorum_pending` with `{error, reason_id}` and **no envelope** (`rooms.rs` `remove`); this card sends no write that can be held on 0.6, but the held removal still shows on its hub (`held_removal`: the signature was sent and the removal waits for the room's rule, with no count, rule or signer row and nothing to copy, sign or apply, because the node sent none of them) |
| envelope | `POST /v1/communities/{id}/changes/envelope` `{op, key_id?, role?}` | `change_envelope` :1693 → the same body at 200. **Not called**: every direct write already returns it when held (below) | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05): replaced; 501 `community.changes_not_in_0_6` on the next wheel (not called) |
| cosign | `POST /v1/communities/{id}/changes/cosign` `{change_envelope}` | `change_cosign` :1764 → `{community_id, op, signature}` — stateless | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05): replaced: others voice a removal through `POST /v1/chat/{room}/pending/{attestation_id}/voice`; 501 `community.changes_not_in_0_6` on the next wheel |
| assemble | `POST /v1/communities/{id}/changes/assemble` `{change_envelope, signatures}` | `change_assemble` :1815 → `applied()`, or `quorum_pending` again with the count | 0.6: not in 0.6.0 (CIRISServer, 2026-12-05): replaced: removing a member is `DELETE /v1/communities/{id}/members/{key_id}` (the first voice) and the room JSON's `removal` {voices_needed, floor, counted_over} says how many; leaving is `POST /v1/communities/{id}/leave`; 501 `community.changes_not_in_0_6` on the next wheel |
| a room's invitations | `GET /v1/communities/{id}/invites` | `list_invites` :1808 (read after a governed write that came back as an invitation, and by the roster, CSD-103) | served, **always empty** (`list_invites` :378): `{community_id, invites: []}`. CSD-106's R4 |
| names, and who can be founded with | `GET /v1/contacts` | `list_contacts`, `src/contacts_chat.rs` (CSD-005): the founding card's member chips are the caller's contacts (a room member must be a contact whose grant covers `chat:`), and every key on the card is titled by the contact's alias when this node has one. Best effort: a failed contacts read hides nothing the node said about the room | served (CSD-005 §3.1 has its 0.6 rows); on 0.6 a room member is a room key, which no contact carries, so a private room's members are named by short key |
| whether this node carries invitations | `GET /v1/self/invites` | answers from 0.5.218; the founding card drops its member chips on it (§3.3) | served (CSD-106 R1) |
| a public room's door | `POST /v1/communities/{id}/join` | not called | served, **never joins**: a public room answers 409 `membership.join_by_vouch_only`, a private room 403 `community.private_room`, an unknown room 404 `community.not_found`. **No control on this card** (owner's ruling: no self-join of a public room on 1.0; "Join" is a request to a member to vouch, CSD-106). Read at CIRISServer e06b8e71 (`communities.rs::join_community` → `rooms.rs::join_public`): any owner session with the write pen may call it; it writes nothing: a private room 403, an unknown one 404, and `join_public` refuses every public room 409 `membership.join_by_vouch_only` by design ("no self-admit path is built", rev 8). The handler's doc comment ("asks a founder's node to seat them") is stale. It matches the ruling and is not a vouch request or its acceptance, so the client builds nothing for it, and the route goes on the "not a client route" list for that reason (it exists so an older client gets a named answer). |
| appointing a moderator | `POST /v1/accord/duty/propose` | **not called by this screen.** Persist's appointed set is a founder-rooted `delegates_to` scoped `moderate`; the accord's route confers no room duty (§3.1) | the loopback accord router still mounts `…/duty/propose` and `…/duty/cosign` (server owner, 2026-12-04): "mounted, loopback; per-route status pending the server's run". Not a screen of this card |
| rename a community | none | **not built** (CIRISServer#687): no rename route for communities or households. No Rename control is drawn until the route exists; the server lists it next | none |

Refusal bodies are `{error, reason_id}` (`src/auth/refusal.rs:52`), with
`refuse_with` merging the extra members (:35). The client reads them into
`NodeRefusal`, except `community.quorum_pending`, which
`CIRISApiClient.communityChangeOutcome` returns as
`CommunityChangeOutcome.Pending` — reading it as a refusal would drop the only
copy of the change, because **the node keeps nothing between the envelope and
the assemble**. Every reason id the routes above can answer has English in the
bundle (`community.*`, `membership.founding_member_unsigned`, `auth.owner_gate.*`,
`chat.store_unavailable`, `chat.write_failed`) except one: `rooms.person_record_not_held`
(founding on 0.6, 409). Until it has English the node's own sentence shows.

**Why no `…/changes/envelope` call.** A direct write under a protocol one
signature does not meet answers `quorum_pending` WITH the envelope and the
caller's own signature (`direct_change` :1133), which is exactly what the
envelope route returns. Calling both would sign the same change twice.

### 3.1 What the node does not say, and what the card does instead

* **The node reads an unreadable moderator chain as none; the card tells them
  apart when the node says so.** On 0.5 `room_json` fills `moderators` with
  `appointed_moderators_of(…).unwrap_or_default()` (:1384), so a persist error
  and "no moderator appointed" are the same `[]` (CIRISServer#688 asks for
  `moderators_readable: false` or a failed read). The client decodes
  `moderators_readable` and `moderatorsShown()` renders four facts four ways:
  `txt_community_moderators_unreadable` (danger tone) when the node says it
  could not read, `txt_community_moderators_not_sent` when the list is absent,
  `txt_community_moderators_none` when it read none, and a row per holder
  (`ModeratorsShownTest`, red against a plain `moderators.orEmpty()` reading).
  From a node that does not send the flag, an unreadable chain arrives as `[]`
  and reads "No appointed
  moderator is on record" — true in both cases — and the card sends the person
  to Moderation, whose named-moderator verdict
  (`operate`/`auto_promote`/`quiesce`, CSD-065) is the read that fails secure.
* **On 0.6 the holders of the moderation duty are `duty_holders.moderate`.** The
  room read carries `duty_holders: {duty: [key_id]}` (`rooms.rs`
  `FOUNDING_DUTY = "moderate"`; the founding row names the founder's key), and
  no `moderators`. A room read on 0.6 says who holds the duty, so the card says
  it: one row per key in `duty_holders.moderate`, or the "none on record" line
  when the map has no such entry. In a private room
  those keys are room keys, so they are named by short key, never by a
  contact's alias. Whether the node's `duty_holders` is the whole appointed set
  or only the founding one is not stated in the source (open question for
  CIRISServer).
* **Appointing a moderator is not on this card.** Persist's appointed set is
  founder-rooted `delegates_to` scoped `moderate`. On v62 the accord confers no
  duty: a community's duties come from its own authority set (CC 3.4.7.3 "Who
  confers"); the trust-root community's authority set (`ciris-canonical`'s)
  covers only `infra:serve`, `infra:attest` and the root's own room, CC 4.5.4
  iv–v (O14, ruled by Eric 2026-11-21). CSD-090's accord route
  (`/v1/accord/duty/propose`) is retired for this purpose and that card is to be
  re-homed (O3); the accord router still mounts the route on a 0.6 node,
  loopback only, and nothing here calls it. A minor cannot be appointed: a
  delegation onto a minor-band user confers no duty (CC `bf02d42`,
  `minor_cannot_hold_duty`). No route confers a room-scoped duty from its founder
  yet. Stated on the card (`txt_community_appoint_unavailable`).
* **The removal count is the node's, drawn as sent.** The room row's
  `removal.voices_needed` is shown exactly (`community_removal_voices_needed`,
  `txt_community_removal_voices`); null says a removal cannot be decided in
  this room (`community_removal_cannot_conclude`); an older node sends none and
  the words-only line stays. The number is the kernel's, read from the node and
  never computed here.
* **On 0.6 the rule is told in words, with no number.** The node sends
  `majority` and no threshold, and the removal floor is the node's kernel rule
  (a removal is counted over the other members, never the person it is about,
  and there is a floor of voices besides), so the card gives no count for it:
  the detail card says it in a sentence (`community_protocol_majority_node_body`,
  `txt_community_rule_node_body`), founding says the rule is the node's own
  (`community_found_node_rule`, `txt_community_found_node_rule`), and a dissolve
  fact on edition 2 says who signs without a rule or a number
  (`community_confirm_signs_node`). The edition read is unknown until it
  answers, and no rule choice is offered then. A write answered by a bare empty
  404 says this node does not serve it (`community_write_not_served`); Found it,
  disabled while the name is blank, says why (`community.name_empty`).
* **The affiliations record** (CC 4.4.3.2.8) has no route — CIRISServer#649.
* **On 0.6 nothing is founded at `affiliations`.** `create_community` answers
  400 `community.tier_unknown` for any `tier` but `community`, and every room
  the node lists says `tier: community`. The Affiliations hub therefore lists
  no room on a 0.6 node and its Found one is refused with the node's sentence
  (English "Only community rooms can be created."); whether affiliations come
  back for 0.6.0 is open (CIRISServer, Eric).
* **On 0.6 a two-person chat is listed as a room.** The wire's `kind` is always
  `room` (`room_json`), and a pair chat is a private room named `chat`
  (`start_chat`), so the screen cannot leave pair rooms out of Communities as it
  does on 0.5 (§3.2). Open for CIRISServer: send `kind: pair`, or a member the
  client can tell a chat by.
* **A private room's roster is room keys.** In a private room the node's
  `members[].key_id` are room keys held by each person's node, not the
  people's keys (`REV6` §3), and `private` defaults true on 0.6. A role row, a
  moderator row and a member count are what the node sent; the names they get
  are the short key.

### 3.2 Moderation takes the room (CSD-065)

`ModerationScreen` takes a `communityPicker`. From Moderation
the picker (`CommunityModerationPicker`, `community_moderation_picker`) lists
the person's rooms of more than two at both tiers as chips
(`chip_community_moderation_<id>`), read through the same two tier view models
this card uses — no second read. Picking one fills Moderation's community
field and the quarantine rung's `community_id` with the room's id, which IS the
`community_key_id` those routes take (`communities.rs:1308`,
`new_room_community_key_id`). From a room's card, `btn_community_open_moderation`
opens Moderation with that room already picked (handed back once, so Moderation
opened later from the nav arrives empty). A failed rooms read says so
(`txt_community_moderation_pick_unreadable`) and leaves the typed field as the
way in; no rooms says so (`txt_community_moderation_pick_none`). Pair rooms are
left out: a two-person chat has no moderation duty to look up.
* **The group book** — who admitted whom, when, and the change history — is
  CSD-103's, and is CIRISServer#650.

### 3.3 Nobody joins without their own consent

**Adding someone to a family or a community requires their consent, including
founding members named at create** (CIRISConstitution#133). Persist enforces
it (CIRISPersist#955, v52): one inviter proposes, the invitee accepts or
declines, the quorum stays on the admitting record, and an invitation expires
in 30 days or less. Reverse quorum is not a membership rule; it stays
CSD-070's commons brake.

**CIRISServer 0.5.218** carries it. No released node sends the 409
`membership.consent_required` of CIRISServer#700. On this card (CSD-106):

* **the invitee's inbox** for community invitations is drawn at the top of the
  section (`GET /v1/self/invites`, Accept / Decline behind a three-fact
  confirm). A row's `tier` (sent from 0.5.219) places it on this tier's hub
  only; an untiered community invitation (0.5.218 sends none) is shown on
  **both** community hubs (CSD-106 §3.1, §6).
* **found with members**: a create naming anyone but the founder is refused
  `membership.founding_member_unsigned`. On a node that carries invitations the
  founding card offers no member chips (`community_create_found_alone`).
  Founding a room of one still works (§4's flow does exactly that).
* **a held add** finished here (cosign, assemble) is admitted only when the
  joiner has accepted (`membership.awaiting_acceptance` otherwise). A governed
  write that comes back as an invitation (`CommunityChangeOutcome.Invited`)
  re-reads the room's invitations (`GET /v1/communities/{community_id}/invites`).

Unaffected: role changes, leave, dissolve, re-adding someone already active
(still `community.already_member`), and pair rooms (the contact grant each
side authors).

## 4. Flow (how)

The draft is `testing/flows/drafts/csd-102-communities.yaml`. Land on
`LayerGlobalCommunities` (the runner walks the derived hop).

```yaml
expect:
  visible: [section_communities, btn_community_create_open]
```

Open the founding card, name it, keep the default rule (the founder), found it.
A room of one needs no contact, so this runs on a single node.

```yaml
do:
  - click: btn_community_create_open
  - input: {input_community_name: "Flow allotment"}
  - click: opt_community_protocol_founder_only
  - click: btn_community_create_submit
expect:
  visible: [card_community_detail, txt_community_protocol, txt_community_my_role]
```

Leave is one step: it is the person's own way out (CC: `membership:{stage}`
attest at stage `resignation`, `confirm: false`), so there is no sheet, and the
room leaves the list.

```yaml
do:
  - click: btn_community_leave
expect:
  visible: [state_layer_global_communities_rooms]
```

Founding stands behind a sheet (CC: `group:roster` attest, confirmed at every
scope), so on a node that has the sheet the flow's `click:
btn_community_create_submit` is followed by a click on the sheet's confirm. The
flow file `testing/flows/drafts/csd-102-communities.yaml` is not edited by this
card; it follows the code change (gap `found-unconfirmed`).

*Cannot assert without a second person:* a held change (`card_community_pending`)
needs a room whose rule one signature does not meet — two nodes and a contact.

## 5. QA plan

**Platforms.** All five; the hop is derived and identical.

**Acceptance — functional**
1. A node without `/v1/communities` says so (`communities_not_on_this_node`) and
   never reads as "you are in none".
2. A change the rule holds is shown held, with its count, and survives moving
   between Rules and People (one view model per tier, app-scoped).
3. Assemble sends back the node's envelope unchanged and every signature
   collected (`CommunitiesViewModelTest.a_quorum_pending_add_is_held_then_assembled`).
4. Founding and dissolving name who signs before the signature; leaving is one step and does not.
5. On a 0.6 node the screen draws no rule choice, no member chips, no Change role, no Dissolve and no card to copy, sign or apply a held change (the node does not serve them yet); a held removal is shown as waiting for the room's rule; and a room's moderators are its `duty_holders.moderate`.

**Open dependencies.** CIRISServer#688 (the node sends `[]` for an unreadable
chain; no founder-rooted appoint route; no row envelope) and CIRISServer#649
(the affiliations record). The card stays `building`
(`affiliations_declared_record` is `blocked_by: CIRISServer#649`). The
unreadable-moderators rendering is red-tested; Moderation's community picker
(§3.2) is UI wiring, verified by compile.

**Not tested here.**
* Whether a signer satisfies the rule — the node's `tally` decides, and a client
  fixture that admitted a non-holder would test the wrong machine.
* Persist re-verifying a quorum supersede (`verify_membership_quorum`).
* The envelope's lifetime: it lives in the app process. An app restart before
  assembly drops it; it can be rebuilt by making the same change again, and the
  node's `community.change_stale` refuses one that no longer fits.
* Anything but English: every new string is `draft` until a translation run,
  which is machine-translated and machine-reviewed, not native.
