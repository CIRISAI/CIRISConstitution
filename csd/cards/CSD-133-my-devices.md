# CSD-133 — My devices (My things › Devices & keys)

**CSD**: CSD-133 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: the steward's ruling of 2026-11-04: self keys, devices and agents are three rosters, so three cards, because removing an occurrence is destructive and belongs on its own card
**Reads with**: CSD-037 (My keys: the self-key roster, and the release confirm this card shares), CSD-132 (Agents you own), CSD-085 (claim), CSD-094 (approve a new device, on the owner's device), CSD-093 (add this device to an existing CIRIS ID, on the new device)
**Flow**: none yet — release is driven under CSD-037's tags
**Built**: `ui/screens/MyDevicesScreen.kt`, `NavSurface.MyDevices`, `ownedDevices()` (`models/federation/NodeCode.kt`); tested by `OwnedAgentsTest`. Read against the 0.6 candidate, CIRISServer `e06b8e71`; 0.5 is retired and this card has no 0.5 path

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**A person can see every device bound to them that does not run an agent, and
release one.** Devices (owned nodes) were a section of the self-key screen, so
two kinds of removal sat together: revoking a key and releasing a device. Each
roster now has its own card and its own remove. Serves **Integrity**: release is
the roster's decision, held for its quorum (CSD-037).

## 2. Surface (what)

```yaml csd:surface
surface: my-devices
screen: MyDevices
```

**Its own row under My things › Devices & keys,** between My keys and Agents
you own. Every owned node is on exactly one of My devices and Agents you own, by
`ownedAgents()`. "Your nodes" is gone as a term: a node you own is a device.
**Add a device** goes to My keys (`Screen.IdentityManagement`), where the owner's
side of adding one lives: CSD-094 opens the window and approves or denies the
request, and CSD-093 is the new device's side. This card shows neither; it is the
list the flow starts from and the place the new device is meant to appear (§2.2,
open question 1). **Claim a device** is CSD-085.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:owned_device
    use: display-only
    type: string
    example: "Kitchen laptop · 3f9a…c21e · This device"
    renders: "one card per owned device: its label when it has one, the shortened key, and 'This device' on the one serving you"
    tag: "identity_node_row_*"
  - ceg: x_private:owned_device_release
    use: emit
    type: string
    example: "3f9a…c21e"
    renders: "Release, behind CSD-037's three-fact confirm; held for the roster's quorum"
    tag: "btn_identity_release_*"
```

```yaml csd:states
populated: {tag: identity_node_list, renders: "one card per device"}
empty:     {tag: identity_nodes_empty, renders: "'No devices are bound to you yet, apart from any that run an agent.'"}
loading:   {tag: screen_my_devices, renders: "the intro and the two actions; the cards fill in when the owned nodes are read"}
error:     {tag: state_my_devices_list__error, renders: "a read of the owned nodes that got no answer, said as such and never as the empty sentence; a refusal is `state_my_devices_list__refused` (the node's reason sentence). A 404 with no reason id is the same failed read: the node serves this route, so it is never drawn as a fact about the node. The failed read offers Retry (`btn_my_devices_list_retry`). A release refusal is drawn by `identity_release_outcome`"}
```

**Another node you own, from here: not on 0.6.** The View act (Eric, 2026-11-05) opened
`RemoteNode`, a snapshot of another owned node read through this one over
`POST /v1/mesh/relay`. The relay is not served on 0.6 (a bare 404, observed on candidate
`25e82372`; absent from the wheel's route list), so the card has no View and the code does not
offer it. Row: `0.6: pending (CIRISServer)`; §6.3 asks.

### 2.1 The screen as a function of its inputs (CSD/5)

The blocks below are the list of devices as a function of two reads: the owned nodes and the
person's key roster. The gate (`packaging/check_csd5.py`) walks every state they allow and checks
the thirteen laws in each (`FSD/CSD5.md`). What it walks is the list, its rows, Add a device and
Claim a device. **Release is not walked**: it is a withdraw, one step in CC's table, where this
screen puts a confirm in front of it. The block that says what the screen does is under a draft
fence with the reason beside it (§2.3).

**Where the screen begins.** `MyDevicesScreen` calls `IdentityManagementViewModel.load()`
when it is composed (`LaunchedEffect(Unit)`), which reads the owned nodes and then
the roster. CSD/5 has no read a screen starts by itself, so the model starts them
with `entry`, an act with no button.

```yaml csd:inputs
reads:
  # GET /v1/setup/owned-nodes at the node's own address, no session (src/auth/bootstrap.rs `owned_nodes_of`; loopback
  # only: a caller off the device is refused 403 auth.loopback_only). {owner, nodes: [{key_id, is_self, roster_member,
  # announced?, label?, agents?}]}. `rows` is a device when `ownedDevices` keeps it: every node not known to run an agent, so a node that only may run one is here too.
  # The route is served, so an answer with no reason id (a bare 404, a 5xx) is `failed`.
  owned:
    via: {verb: GET, path: /v1/setup/owned-nodes}
    of: []
    carries:
      refused:  {type: bool}
      rows:     {type: bool, facet: data}
      labelled: {type: bool, facet: data}
      is_self:  {type: bool, facet: data}
    where:
      - "not owned.refused or not owned.rows"
      - "owned.rows or (not owned.labelled and not owned.is_self)"
  # GET /v1/self/occurrences?identity_key_id=...&include_revoked=true (src/auth/occurrence.rs, OccurrenceView:
  # occurrence_key_id, device_class, has_encryption_pubkeys, hardware_attestation?, asserted_at, revoked, agreed, label?).
  # `revoked` is always sent; the owner's session adds each label. This screen draws nothing from it today.
  roster:
    via: {verb: GET, path: /v1/self/occurrences}
    of: []
defs:
  listed:   "owned = ok and not owned.refused"
  has_rows: "listed and owned.rows"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/MyDevicesScreen.kt
instances:
  - {id: page, primitive: CardShell, was: screen_my_devices}
  - id: list
    primitive: StateBlock
    of: owned
    states:
      idle:      "owned = idle"
      loading:   "owned = pending"
      error:     "owned = failed"
      refused:   "owned = ok and owned.refused"
      empty:     "listed and not owned.rows"
      populated: has_rows
    was: {empty: identity_nodes_empty, populated: identity_node_list}
  - {id: device, primitive: ItemRow, of: owned, per: device, present: has_rows, was: "identity_node_row_${node.keyId}"}
  - {id: label, primitive: FieldRow, of: owned, per: device, present: "has_rows and owned.labelled"}
  - {id: this_device, primitive: FieldRow, of: owned, per: device, present: "has_rows and owned.is_self"}
```

```yaml csd:acts
acts:
  # The screen's composition: no button (see above).
  - {id: entry, effect: [{ask: owned}, {ask: roster}]}
  # Under a read that failed (no answer, or a status with no reason id): ask again. `load()` reads the roster too.
  - {id: list_retry, present: "owned = failed", effect: [{ask: owned}, {ask: roster}]}
  # Add a device: opens My keys, where CSD-094 starts the owner's side. Nothing is sent from here.
  - {id: add, effect: [{leave: true}]}
  # Claim a device: opens CSD-085's screen.
  - {id: claim, effect: [{leave: true}]}
```

### 2.2 What the list holds after a device is added

Read against CIRISServer `e06b8e71` (`src/auth/bootstrap.rs` `owned_nodes_of`,
`src/add_device.rs`), not observed on a running node.

* **A list that is not read yet, is being read, got no answer or was refused is drawn as
  that.** The empty sentence is only for an answered list with no device (CSD/5 L3). A
  re-read, after a release or on a visit, clears the rows and draws loading; a failed
  re-read draws the error with Try again, never the old rows or the empty sentence.
* **A device added with CSD-094/093 appears here.** The join makes the new device's node the person's
  (`REV20` §8a; the server's word, 2026-12-05: a seated device is a node the person owns, read from
  `GET /v1/setup/owned-nodes`). Its `roster_member` may be false and its `agents` absent, which is also how a node
  that may run an agent looks, so `ownedDevices()` keeps every node not known to run an agent, and the same node
  may also sit on Agents you own as "May run an agent". The server has not checked this on a running pair; a
  two-device run decides (CSD-094 §5). `GET /v1/self/device-rows` is not a list and is not read here.
* **0.6.0, observed on a running pair (2026-12-06), a stated limit: a device added for an owner who already
  has a contact lists no devices here.** On that new device `GET /v1/setup/owned-nodes` answers the owner with
  `nodes: []`, because a row the owner's node addressed to the contact reaches it unreadable and every reading over
  the owner's lane waits (CIRISPersist#1315; CIRISServer, 2026-12-06). The screen draws the answered empty list,
  which is what the node said. The owner's first device lists both. An owner with no contact yet adds a device
  that lists both on each side. Steward's ruling, 2026-12-06: 0.6.0 ships with this limit; the fix is persist's.
* **The device has a class and, until the person names it, no name.** The join carries a
  `label`, but the owner's node never stores it (`on_join` reads only person, record,
  binding and class), so the roster row (`device_class`, `label?`) has a class and the row
  here has its short key; renaming is CSD-037's label route
  (`POST /v1/self/occurrence/label`).

### 2.3 Release, under a draft fence

Release is the act this card exists for, and the gate does not walk it, for one
reason that is CC's and Eric's to settle. `POST /v1/self/nodes/{node_key_id}/release`
puts a **withdraw**: the owner's signed withdrawal of the owner-binding the claim
wrote and, since 0.5.218, of the node's occurrence of the owner (`evict_device`,
`src/self_devices.rs`). CC's table gives a withdraw `confirm: false` (one step,
`undo` true by an authorize), and L6 refuses a confirm in front of one. The screen
puts a confirm in front of Release (three facts: the device, what changes, who
signs) and a second one in front of releasing the device being used (its third
fact: this session ends), and Try again re-sends the act after an incomplete
release with no confirm at all. The table does not know that the node reverts to
unowned and, once the roster's quorum lands it, erases itself (CSD-037), and CC's
own caution is that "has a way back" is about the row, not the world. So the
pinned cell cannot hold what the screen does, and the gate cannot hold a
`confirm: true` against it. The write stays confirmed in the model, as CSD-007's
file withdraw does (`FSD/CSD5.md` §4, "not yet held by the gate"); **open question
2** is whether Release is one step, as the table says, or confirmed, as the screen
is (Eric rules; CIRISConstitution answers whether the cell needs a stage for it).
No ruling covers it: the message-withdraw ruling (2026-12-02) is a message's.

**A release that got no answer is its own state, not a refusal.** The node signs
before it answers, so a lost answer can follow a release that happened. The outcome
block (`identity_release_outcome`, not the error container) says "The node did not
answer, so the release may or may not have happened. Your devices are read again
below." (`mobile.identity_release_no_answer`), carries no reason id, offers Dismiss
only (no Try again and no Release anyway), and the list is read again
(`ReleaseState.NoAnswer`). In the model it is `release_result: failed`, whose
`on_fail` asks `owned`.

The refusals are one outcome in the model, because the gate cannot tell one refusal
from another (`FSD/CSD5.md` §6 item 2). The built screen draws four: a refusal by
id (`identity_release_message`), the offer to release the device being used after
`self.release_self_requires_force` (`btn_identity_release_force`), the part-by-part
account with Try again after `self.release_incomplete` or `self.evict_incomplete`
(`identity_release_*`). A 404 with no reason id on the release is no answer
(`release_result: failed`, `ReleaseState.NoAnswer`, the devices read again). The model draws the offer and Try again after any refusal, a
superset of the code, and says so here.

```yaml csd5-draft
local:
  confirming:     {type: enum, values: [none, first, force]}
  release_result: {type: enum, values: [none, refused, failed]}
writes:
  # POST /v1/self/nodes/{node_key_id}/release {force_self?}. Puts the owner's withdraw of the
  # owner-binding(s) on that node and, where the node holds an occurrence of the owner, of its
  # identity:occurrence row (src/self_devices.rs, evict_device). Which namespace family the
  # owner-binding rows are is not stated in the source: `ownership:*` is the family CC 3.4.5
  # reserves for the claim that wrote them. The row stands at the cohort scope of the binding it
  # withdraws (self, or federation once announced); the cell does not read the scope.
  # Confirmed by the screen; the pinned cell reads false. Held for the self roster's quorum
  # when the roster has more than one key (`held`), which the screen draws as held, never as released.
  release: {sends: [], row: {family: "ownership:{relation}:{target_kind}:{version}", verb: withdraw, scope: federation}, confirm: true, in_flight: true}
acts:
  - {id: release, per: device, present: "has_rows", enabled: "release != pending", reason: mobile.common_loading, effect: [{set: {confirming: first}}, {open: release_sheet}], was: "btn_identity_release_${node.keyId}"}
  - {id: release_force, present: "release_result = refused", effect: [{set: {confirming: force, release_result: none}}, {open: force_sheet}], was: btn_identity_release_force}
  - {id: release_dismiss, present: "(release_result != none or release = done) and release != pending", effect: [{set: {release_result: none}}, {drop: [release]}], was: btn_identity_release_dismiss}
view:
  - {id: release_outcome, primitive: FieldRow, present: "release = pending or release = done or release_result != none", was: identity_release_outcome}
  - id: release_sheet
    primitive: ConfirmSheet
    while: "confirming = first"
    shows: []
    confirm:
      - set: {confirming: none}
      - issue: release
        on_ok: [{set: {release_result: none}}, {ask: owned}]
        on_refused: [{set: {release_result: refused}}]
        on_fail: [{set: {release_result: failed}}, {ask: owned}]
  - id: force_sheet
    primitive: ConfirmSheet
    while: "confirming = force"
    shows: []
    confirm:
      - set: {confirming: none}
      - issue: release
        on_ok: [{set: {release_result: none}}, {ask: owned}]
        on_refused: [{set: {release_result: refused}}]
        on_fail: [{set: {release_result: failed}}, {ask: owned}]
```

Promoted into a scratch copy of the card with the other blocks, the fenced block
walks 11,265 states and breaks one law, L6, and only for the confirm (the write's
`confirm: true` against the cell's false, or the two sheets against `confirm: false`);
no other law is broken. Its disabled Release says why with `mobile.common_loading`,
which the outcome block draws only while the release is pending.

The model has no `release_hidden`: every node serves the release. The model also
leaves out that the offer to force is drawn by the code only after `self.release_self_requires_force`, that the code reads the list again after `self.release_incomplete` and `self.evict_incomplete` (the model's refusal does not).

## 3. Contracts (who)

Local node, the address the client always uses for these: `GET /v1/setup/owned-nodes`
needs no session and is loopback only; the writes need the owner's session. Source: CIRISServer
`e06b8e71`, `src/`, unless a row says otherwise. There is one contract; 0.5 is retired.

| value | endpoint | answer | refusals |
|---|---|---|---|
| the owned nodes | `GET /v1/setup/owned-nodes` | 200 `{owner, nodes: [{key_id, is_self, roster_member, announced?, label?, agents?}]}`; `announced`, `label`, `agents` are left out when unknown, and `agents` absent means unknown, never none | 403 `auth.loopback_only` `{error, reason_id}` from a caller off the device |
| release | `POST /v1/self/nodes/{node_key_id}/release` `{force_self?: bool}` (an empty body is no force) | 200 `{node_key_id, released, held, released_self, nodes, withdrawn, occurrences_revoked, occurrences_already_revoked, occurrences_held, bindings_pending_quorum, failed, replication_kicked, nodes_owned_by, history}`; `held` true is a proposal waiting for the roster, never done | `{error, reason_id, detail}`: 401 and 403 `self.owner_session_required`, 403 `self.delegate_may_not_author`, 403 `self.author_signer_unavailable`, 400 `self.bad_request`, 403 `self.not_your_node` (also for a node it never heard of), 409 `self.release_self_requires_force`, 503 `self.store_unavailable`, 500 `self.release_incomplete` and 500 `self.evict_incomplete` (both carry the report) |
| the roster | `GET /v1/self/occurrences?identity_key_id=…&include_revoked=true` | 200 `{identity_key_id, audience, occurrences: [{occurrence_key_id, device_class, has_encryption_pubkeys, hardware_attestation?, asserted_at, revoked, agreed, label?}]}`; the owner's session adds labels, anyone else sees only announced devices | `{error}` 500 on a store failure |
| shared reads of the view model (CSD-037), not drawn here | `GET /v1/federation/self-key-record` (a node with no minted record answers `200 null`), `GET /v1/system/health` | read on entry by `IdentityManagementViewModel.load()` | |
| another owned node's metrics and logs | `POST /v1/mesh/relay` | **0.6: pending (CIRISServer).** Not served: a bare 404 | |

The routes behind **Add a device** (`POST/GET/DELETE /v1/self/add-device`, `…/{link}/confirm`,
`…/{link}/deny` on the owner's device; `POST/GET/DELETE /v1/setup/add-device` and
`POST /v1/setup/add-device/session` on the new one) are CSD-094's and CSD-093's. This card
calls none of them.

## 4. Flow (how)

1. My things › Devices & keys › My devices: `card_my_devices_page`.
2. After CSD-094's confirm, the new device is listed (see §2.2 for what blocks that today).
3. `btn_identity_release_{key}` opens CSD-037's release confirm.
4. A held release reads as held, never as done.

## 5. QA plan

`OwnedAgentsTest.everyOwnedNodeIsOnExactlyOneCardSoEachReleaseHasOneHome`, and the nav test that
keys, devices and agents are three cards in that order. Release itself is pinned under CSD-037.
`check_csd5.py` walks the gated part (the list, its rows, Add and Claim) and finds no law
broken; Release is under the fence (§2.3). **Read from source, not observed on a node:** every
row of §3 and §2.2. Observed on candidate `25e82372` (2026-12-04): the bare 404 of the relay.

## 6. Delta — card vs API vs CC

1. **CIRISServer.** Does a device added by add-device carry `roster_member: true` in
   `GET /v1/setup/owned-nodes` (a row linking the device's key to its node, CIRISPersist#1158)? If
   not, My devices never lists it. Also: does Release of that node withdraw the device's own
   `identity:occurrence` (`evict_device` takes the keys `occurrence_keys_of_node` finds for the node)?
2. **Release's confirm** against CC's cell (§2.3): Eric rules whether it is one step or confirmed;
   CIRISConstitution answers whether the cell needs a stage for it. CC's cell for the release
   withdraws reads `selfAct` while the server holds the occurrence withdraw for the self roster's
   quorum: which policy is right.
3. **View** is absent on 0.6; whether the relay or another read of a second owned node returns
   for 0.6.0 (Eric, CIRISServer). `GET /v1/self/sessions` says which of the person's devices answers
   each exchange (`this_device`, `handler_label`) and could mark "This device" in the roster; not drawn.
4. **Rename** is on Agents you own only; offering it here waits on a release that names plain devices.
