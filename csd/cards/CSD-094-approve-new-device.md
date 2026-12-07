# CSD-094 — Approve a new device (the device you already have)

**CSD**: CSD-094 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: CIRISServer 0.6 `FSD/SERVER_0_6_REV19_ADD_DEVICE.md` and `REV20` §8 (edge 47's held join); CIRISServer#177 for the idea (a peer-to-peer join, not a QR scan that drives `claim-remote` at the new device)
**Pairs with**: CSD-093 (Add this device to an existing CIRIS ID, on the new device) · CSD-133 (My devices, where the new device is listed) · CSD-037 (My keys, the page this card sits on)
**Flow**: `testing/flows/drafts/csd-094-approve-new-device.yaml` (floor `unreleased`; it is the 0.5 flow and is replaced with the code, §4)
**Card**: `ui/screens/AddDeviceScreens.kt` (`ApproveDeviceCard`, `AddDeviceTags`), placed on `ui/screens/IdentityManagementScreen.kt` above the roster's older "add a key" card; `viewmodels/ApproveDeviceViewModel.kt`; wire `api/AddDeviceApi.kt` (`DeviceRequestsApi`) + `CIRISApiClient`; shapes `models/federation/AddDevice.kt`

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

`building`. **The code does not do this on a 0.6 node.** 0.5 is retired and 0.6
removed the `/v1/self/device-requests` routes this card's code calls; it serves
`/v1/self/add-device` in a different shape (§3), so every read of the screen
today is a bare 404 and the screen does not work. This card is the 0.6 contract
read from CIRISServer commit `e06b8e71` (the 0.6 candidate); every
`csd:code_gaps` entry below says what the code lacks. Nothing here was observed
on a running node (§5). No client release carries the card (flow floor
`unreleased`).

## 1. Mission (why)

**From a device they already use, a person can let a new device join their
CIRIS ID: open "add a device", give the new device a code, see a code both
screens show, and confirm it or deny it, the confirm after a sheet that says
what the act does.**

Serves **Integrity** through CC 3.4.5: the owner's own signature is what adds
the device, and the person's key never leaves this device. The confirm keeps the
person's pen for that one join; the node then puts the new device's `key:record`
(issued by the person) and the person's voice of the device's
`identity:occurrence`, signs the owner binding of the new device's node, and the
new device adds its own voice (`FSD/SERVER_0_6_REV19_ADD_DEVICE.md` §1,
`REV20` §8a). It serves CC 3.3.6: the new device becomes another occurrence of the
same self, not a second person. And it serves the matching code's one job: both
screens show the same digits and words for the same link, so a person comparing
them knows the device asking is the one in their hand.

## 2. Surface (what)

```yaml csd:surface
surface: identity-management
screen: IdentityManagement
```

**Where it lives, decided by routes.** The page `nav_map` derives as
`btn_my_things -> nav_instrument_devices_keys -> nav_epistemic_identity_management`
(My things › Devices & keys › My keys) already holds the person's key roster
(`GET /v1/self/occurrences`, CSD-037) and the older "add a key a device already
made" card (`POST /v1/self/occurrence`). It sits directly above that card, which
is named by what the person holds ("Add a key a device already made",
`mobile.identity_add_key_title`) so the two are not two buttons called "Add a
device". My devices (CSD-133) links here for "Add a device" and calls none of
these routes.

**The window gates what is shown, not what is held.** "Add a device" is a window
the person opens (`POST /v1/self/add-device`: ten minutes by default, thirty at
most; the answer carries the length). While it is open, a code the new device
shows becomes a row here that the person can decide. A code shown while the
window is **closed** is denied by the node at once, so no row is made for it and
nothing waits for a person who is not looking. The window closes by itself, and
"Stop accepting" (`DELETE /v1/self/add-device`) closes it now; rows already held
stay listed and decidable either way.

**What opening gives the person.** The answer to the open press carries the
person's **contact code** (`code`, and `qr_payload` for the same code as a QR):
the new device needs it to find this device. The card draws both while the window
is open, with "Give your new device this code". The list read does not carry the
code, so a screen that holds none (the window was opened from another device, or
the person left and came back) offers "Show the code again", which is the same
open POST and restarts the window. The code is held in memory only and is never
logged.

**One row per code on screen.** `GET /v1/self/add-device` lists them newest
first: the digits and the words that both screens show, the seconds since the
code was shown, and where it stands (`state`). A row is `held` until the person
decides, and only a `held` row offers Confirm and Deny. After a decision it stays
listed, as a chip, for up to an hour (`sweep`, `src/add_device.rs:323-340`): `confirmed`
(released, the seat follows), `awaiting_voice` (seated here, the new device's own
answer is awaited), `seated` (a live device of the person), `denied`, `expired`
(nobody decided in time), `gone` (the link went away) or `failed` (by reason id).
`confirmed` and `awaiting_voice` are resting states, not progress: a new device
that never answers leaves its row there, so the chip draws no spinner. **The row
has no device name and no device type.** The new device sends a `label` and a
`device_class` in its join, but the owner's node reads neither before the
confirm and the row does not carry them (`src/add_device.rs:541-565`, `:633-670`),
so the row says "Add this device?" with the two codes and no name, and never
"Unnamed device" as if the person had chosen not to name it. The node does not
send a code's lifetime either, so the row draws "Shown 42 s ago" and the node's
own `expired`, and no countdown from a constant the wire does not carry.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:add_device_window
    use: display-only
    type: int
    example: 582
    renders: "'Accepting new devices: 9:42' while `window_secs_left` is a number, counted down locally between reads; 'Not accepting new devices. Devices already asking can still be decided.' when `open` is false. With 'Add a device' (`btn_identity_management_device_open`) while it is closed and 'Stop accepting' (`btn_identity_management_device_close`) while it is open"
    tag: txt_identity_management_device_window
    assert:
      one_of: {txt_identity_management_device_window: [open, closed]}
  - ceg: x_private:add_device_contact_code
    use: display-only
    type: string
    example: "CIRIS-V4-…"
    renders: "while the window is open and this screen holds the open answer: the person's contact code as text and `qr_payload` as a QR, with 'Give your new device this code'. A screen that holds none offers 'Show the code again' (`btn_identity_management_device_show_code`, the same POST, which restarts the window)"
    tag: txt_identity_management_device_contact_code
  - ceg: x_private:add_device_match_code
    use: display-only
    type: string
    example: "482913 · river lamp …"
    renders: "'These must be the same on your new device:' and the row's `digits` large, with its `words` beside them. Edge's pairing code for that link; nothing assumes a length of either"
    tag: "code_identity_management_device_match.*"
  - ceg: x_private:add_device_request_state
    use: display-only
    type: "enum[held,confirmed,awaiting_voice,seated,denied,expired,gone,failed]"
    example: "held"
    renders: "the row's `state` as a chip: Asking · Confirmed · Waiting for the new device · Added · Said no · Timed out · No longer asking · Could not be added. Confirm and Deny only on `held`. `failed` also draws the row's `reason_id` from the bundle, never `detail`, and an id the bundle lacks as the generic sentence"
    tag: "chip_identity_management_device_state.*"
  - ceg: x_private:add_device_shown_secs_ago
    use: display-only
    type: int
    example: 42
    renders: "'Shown 42 s ago' from `shown_secs_ago`, aged locally between reads. No countdown"
    tag: "txt_identity_management_device_shown.*"
  - ceg: x_private:add_device_confirm
    use: emit
    type: bool
    example: true
    renders: "'Confirm' (`btn_identity_management_device_approve.<link>`, enabled while the row is `held`) raises a ConfirmSheet with three facts: Matching code (digits and words), Adding ('Makes it another device of your CIRIS ID, with its own key, and lets it open your private files.' - the second half only where the card's §6 question 4 is answered yes), Signing ('Your other device signs for you; your key stays on this one.'). Confirm sends `POST …/{link}/confirm`. The answer is 'Confirmed. Waiting for the new device.', never 'Added': the device is added when its row reads `seated`"
    tag: "btn_identity_management_device_approve.*"
  - ceg: x_private:add_device_deny
    use: emit
    type: bool
    example: true
    renders: "'Deny' (`btn_identity_management_device_deny.<link>`) takes one step: it writes nothing about the device and is a way out (CC 4.5.13). The answer is 'Said no. The new device is told.' (`POST …/{link}/deny`)"
    tag: "btn_identity_management_device_deny.*"
  - ceg: x_private:refusal_reason_id
    use: display-only
    type: "enum[add_device.request_unknown,add_device.not_waiting,add_device.delegated_session,add_device.owner_pen_unavailable,add_device.no_transport,add_device.malformed_code,auth.owner_gate.missing_bearer,auth.owner_gate.invalid_session,auth.owner_gate.not_owner,auth.owner_gate.node_unowned,auth.owner_gate.store_unavailable,auth.owner_gate.no_self_identity]"
    example: "add_device.not_waiting"
    renders: "a refusal of the open, the close, the confirm or the deny, by id: the bundle's sentence, never the status or `detail` (§3.2 lists which routes can answer which). A request that got no answer is not a refusal: 'No answer. It isn't known whether this was done. This list is read again.'"
    tag: txt_identity_management_device_result
```

```yaml csd:states
populated: {tag: state_identity_management_device_requests, renders: "the window line, and one row per code on screen: its digits and words, when it was shown, its state, and Confirm and Deny while it is held"}
empty:     {tag: state_identity_management_device_requests, renders: "'No device is asking to join.' under the window line. With the window closed the line says so and 'Add a device' is the way on; with it open the contact code is drawn so the new device can ask"}
loading:   {tag: state_identity_management_device_requests, renders: "the card frame and the window control before the first list answers; no rows, no window line and no empty sentence until the node has said"}
error:     {tag: state_identity_management_device_requests, renders: "a list that got no answer, or an answer with no reason id (a bare 404 or a 5xx): the card frame, 'This list could not be read.' and Try again (`btn_identity_management_device_retry`); no rows, no window line (gap `failed-read-keeps-rows`). Every node serves these routes, so a bare 404 is never drawn as a fact about the node. A list read that the node refused by reason id is the `refused` state: the reason's sentence and Try again. A refused or unanswered decision does not hide the list"}
```

### 2.1 The screen as a function of its inputs (CSD/5)

One read of the list, a few local values, and the presses. `packaging/check_csd5.py`
walks every state they allow and checks the thirteen laws in each (`FSD/CSD5.md`).
They describe what the card says; where the code differs, `csd:code_gaps` says
where. `kotlin:` names `AddDeviceScreens.kt`, which draws the card
(`ApproveDeviceCard`); the file also draws the NEW device's half (CSD-093) and
those tags are CSD-093's. The tags:

| derived (this model) | the Kotlin today |
|---|---|
| `state_identity_management_device_requests` (value: the state) | `approve_device_empty` only; none for loading, error, refused |
| `card_identity_management_device_card` | `card_approve_device` |
| `txt_identity_management_device_window` | `text_approve_device_window` (value `open` or `closed`) |
| `btn_identity_management_device_open`, `btn_identity_management_device_close` | `btn_approve_device_open`; no Stop accepting |
| `btn_identity_management_device_show_code`, `txt_identity_management_device_contact_code`, `qr_identity_management_device_contact` | none (gap `open-shows-contact-code`) |
| `btn_identity_management_device_retry` | none (gap `failed-read-no-retry`) |
| `row_identity_management_device_request.<link>` | `approve_device_request_<id>` |
| `code_identity_management_device_match.<link>` | `text_approve_device_code_<id>` (digits only) |
| `chip_identity_management_device_state.<link>`, `txt_identity_management_device_shown.<link>` | none (gap `six-row-shape`) |
| `btn_identity_management_device_approve.<link>`, `btn_identity_management_device_deny.<link>` | `btn_approve_device_<id>`, `btn_deny_device_<id>` |
| `sheet_identity_management_device_approve__confirm`, `__cancel` | `btn_confirm_device_request_confirm`, `btn_confirm_device_request_cancel` (`tagPrefix = CONFIRM_PREFIX`) |
| `txt_identity_management_device_result` | `text_approve_device_outcome` (value `approved`, `denied`, `held`) and `approve_device_refusal` |
| `btn_identity_management_device_poll` | no control: the 3 s read is a timer, nothing is drawn for it |

```yaml csd:inputs
local:
  # The last act's outcome line. A refusal is an answer and is keyed on its reason id; no answer is `no_answer`:
  # "No answer. It isn't known whether this was done", and the list is read again. The ids are every one the four
  # owner routes can refuse with (§3.2); each has an English sentence in the bundle (the card's §6 table).
  result: {type: enum, values: [none, confirmed, denied, closed, refused, no_answer], keyed_on: reason_id, reasons: [add_device.request_unknown, add_device.not_waiting, add_device.delegated_session, add_device.owner_pen_unavailable, add_device.no_transport, add_device.malformed_code, auth.owner_gate.invalid_session, auth.owner_gate.not_owner, auth.owner_gate.node_unowned]}
  # The contact code the open press answered with. The list never carries it, so it is held from that answer only;
  # kept while the list is asked again and let go once the node answers that the window is closed.
  code:   {type: bool, lives_while: "requests != ok or requests.open"}
reads:
  # GET /v1/self/add-device (src/add_device.rs:1378, rows :541-565). `failed` is nothing readable: a transport failure,
  # or a status with no reason id (a bare 404 or a 5xx). `listed` is a 2xx; `refused` a non-2xx with a reason id.
  requests:
    via: {verb: GET, path: /v1/self/add-device}
    of: []
    carries:
      kind:   {type: enum, values: [listed, refused], keyed_on: reason_id}
      any:    {type: bool}
      # `open` is the node's own member; `window_secs_left` is a number exactly when it is true.
      open:   {type: bool}
      # One row's state (src/add_device.rs:186-206). `confirmed` and `awaiting_voice` are resting states: nothing moves
      # a row on if the new device never answers.
      phase:  {type: enum, values: [held, confirmed, awaiting_voice, seated, denied, expired, gone, failed]}
    where:
      # Only a list holds rows or an open window.
      - "requests.kind = listed or (not requests.any and not requests.open)"
      # A row's phase is a row's: no row, the resting value.
      - "requests.any or requests.phase = held"
writes:
  # POST /v1/self/add-device (open, :1350): opens the window and answers the contact code. Puts no row. One step: opening
  # widens nothing. A second POST while the window is open re-issues the code and restarts the window, so "Show the code
  # again" is this write.
  open_window:
    via: {verb: POST, path: /v1/self/add-device}
    sends: []
    row: null
    confirm: false
  # DELETE /v1/self/add-device (close, :1390): closes the window now. Puts no row, takes back nothing already held.
  # An open window is a way in for a device the owner did not mean to admit: a late stop costs more than a mistaken one,
  # so it is one step wherever it is drawn (CC 4.5.13).
  close_window:
    via: {verb: DELETE, path: /v1/self/add-device}
    sends: []
    row: null
    confirm: false
    delay_harms: true
  # POST /v1/self/add-device/{link}/confirm (confirm, :1406; AddDevice::confirm, :573). Keeps the person's pen for the
  # link; the seat (src/rooms/device_add.rs) puts the device's key:record issued by the person and the person's voice of
  # identity:occurrence, and the owner binding of the new node follows (REV20 §8a). The row is the occurrence. CC's cell:
  # attest, confirm always, policy two_path (self_roster_add). 0.6's confirm answers no held-for-agreement (§3.2, §6.1).
  approve:
    via: {verb: POST, path: "/v1/self/add-device/{link}/confirm"}
    sends: []
    row: {family: "identity:occurrence", verb: attest, scope: self}
    confirm: true
  # POST /v1/self/add-device/{link}/deny (deny, :1424): nothing about the device is written (deny_pairing).
  deny:
    via: {verb: POST, path: "/v1/self/add-device/{link}/deny"}
    sends: []
    row: null
    confirm: false
defs:
  listed:   "requests = ok and requests.kind = listed"
  has_rows: "listed and requests.any"
  # Only a held code can be decided.
  held_row: "has_rows and requests.phase = held"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/AddDeviceScreens.kt
instances:
  # Instance ids carry `device_` because the surface id `identity_management` is shared with CSD-037 and CSD-095
  # (CSD5 §8); each card declares only what it draws.
  - {id: device_card, primitive: CardShell, was: card_approve_device}
  - id: device_requests
    primitive: StateBlock
    of: requests
    states:
      idle:             "requests = idle"
      loading:          "requests = pending"
      error:            "requests = failed"
      refused:          "requests = ok and requests.kind = refused"
      empty:            "listed and not requests.any"
      populated:        has_rows
    was: {empty: approve_device_empty}
  - {id: device_window, primitive: FieldRow, of: requests, present: listed, was: text_approve_device_window}
  # The contact code and its QR, from the open answer.
  - {id: device_contact_code, primitive: FieldRow, present: "code and listed and requests.open"}
  - {id: device_contact, primitive: QrCode, prefix: qr, present: "code and listed and requests.open"}
  - {id: device_request, primitive: ItemRow, of: requests, per: request, present: has_rows, was: "approve_device_request_$id"}
  # The code both screens show: the digits and the words the row carries.
  - {id: device_match, primitive: CodeCompare, of: requests, per: request, present: has_rows, was: "text_approve_device_code_$id"}
  # How long ago the code was shown, and where the join stands (a resting state, no progress).
  - {id: device_words, primitive: FieldRow, of: requests, per: request, present: has_rows, was: "txt_identity_management_device_words.$id"}
  - {id: device_shown, primitive: FieldRow, of: requests, per: request, present: has_rows, was: "txt_identity_management_device_shown.$id"}
  - {id: device_state, primitive: Chip, of: requests, per: request, present: has_rows, was: "chip_identity_management_device_state.$id"}
  # A failed row's own reason id, drawn from the bundle.
  - {id: device_reason, primitive: FieldRow, of: requests, per: request, present: "has_rows and requests.phase = failed", was: "txt_identity_management_device_reason.$id"}
  - {id: device_result, primitive: FieldRow, present: "result != none", was: [text_approve_device_outcome, approve_device_refusal], was_why: "the last act's outcome is one line; the code draws an outcome line for a decision that was answered and a separate refusal block for one that was not, and the model keeps one value (result)"}
  - id: device_approve
    primitive: ConfirmSheet
    while: held_row
    shows: []
    was: [sheet_confirm_device_request, confirm_device_request_note, btn_confirm_device_request_confirm, btn_confirm_device_request_cancel, confirm_device_request_fact_1, confirm_device_request_fact_2, confirm_device_request_fact_3]
    was_why: "one sheet: the derived sheet tag, its note, its confirm and cancel and its three facts are the slots the code names by prefix (CONFIRM_PREFIX)"
    confirm:
      - issue: approve
        # The code re-reads the list on every branch.
        on_ok:      [{set: {result: confirmed}}, {ask: requests}]
        on_refused: [{set: {result: refused}}, {ask: requests}]
        on_fail:    [{set: {result: no_answer}}, {ask: requests}]
```

```yaml csd:acts
acts:
  # The card's own 3 s read (awaited, never overlapping); it is not a control and no tag is drawn for it. NOTE: the model's
  # `ask` drops the old answer, so as modelled a read empties the list and closes the sheet. The code keeps the rows and the
  # sheet across a read, and that is what to build (gap `poll-keeps-answer`; a model limit, CSD5 §6).
  - {id: device_poll, effect: [{ask: requests}]}
  # Try again: a list that got no answer, or none with a reason id, is read again by hand.
  - {id: device_retry, present: "requests = failed or (requests = ok and requests.kind = refused)", effect: [{ask: requests}]}
  - id: device_open
    was: btn_approve_device_open
    present: "listed and not requests.open"
    effect:
      - issue: open_window
        on_ok:      [{set: {result: none}}, {set: {code: true}}, {ask: requests}]
        on_refused: [{set: {result: refused}}]
        on_fail:    [{set: {result: no_answer}}, {ask: requests}]
  # The window is open and this screen holds no code (opened from another device, or the person left and came back).
  # Same POST; it restarts the window.
  - id: device_show_code
    present: "listed and requests.open and not code"
    effect:
      - issue: open_window
        on_ok:      [{set: {result: none}}, {set: {code: true}}, {ask: requests}]
        on_refused: [{set: {result: refused}}]
        on_fail:    [{set: {result: no_answer}}, {ask: requests}]
  # Stop accepting: DELETE closes the window now; rows already held stay.
  - id: device_close
    present: "listed and requests.open"
    effect:
      - issue: close_window
        on_ok:      [{set: {result: closed}}, {ask: requests}]
        on_refused: [{set: {result: refused}}]
        on_fail:    [{set: {result: no_answer}}, {ask: requests}]
  - {id: device_approve_open, per: request, was: "btn_approve_device_$id", present: held_row, effect: [{set: {result: none}}, {open: device_approve}]}
  - id: device_deny
    per: request
    was: "btn_deny_device_$id"
    present: held_row
    effect:
      - issue: deny
        on_ok:      [{set: {result: denied}}, {ask: requests}]
        on_refused: [{set: {result: refused}}, {ask: requests}]
        on_fail:    [{set: {result: no_answer}}, {ask: requests}]
```

**What the model says about the person's act.** Confirm is the one write that
widens: it makes another device of the person, with its own key and a seat at the
person's private files, and CC's cell for `identity:occurrence` attest is confirmed
at every scope (`confirm: true, when: always`, CC 3.3.6.4, 4.5.13), so it is sent
only from the sheet's confirm. Deny puts nothing on the node (`deny_pairing`) and
is a way out, so it takes one step, as CC 4.5.13 settled for declining an
invitation (CSD-110 §2.1). The code asks a confirm before Deny today: gap
`deny-confirmed`; Eric decides whether the card keeps the sheet (§6.2). Open and
Stop accepting put nothing on the node and take one step each.

**Every write outcome is drawn.** Applied: `Confirmed. Waiting for the new
device.` / `Said no. The new device is told.` / `Not accepting new devices now.`
(the open's own answer is the window line and the code). Refused: the reason id's
sentence, from the answer's `reason_id` (§3.2). No answer (a transport failure, or a
5xx with no reason id): `No answer. It isn't known whether this was done.` and the
list is read again, which settles it, since a confirm that happened shows as a
`confirmed`, `awaiting_voice` or `seated` row and one that did not as `held`.

**Observed on a node and read from source.** Everything in §3 is read from the
server source at `e06b8e71`, its `FSD/SERVER_0_6_REV19_ADD_DEVICE.md` and `REV20`
§8; nothing here was observed on a 0.6 node. The `where:` clauses are read from
the source cited beside them.

```yaml csd:code_gaps
- id: poll-keeps-answer
  card: 'a re-read drops the old answer first (CSD/5 L3, and the model''s `ask`); the model therefore draws loading and closes the sheet on every read'
  code: 'refreshNow sets only loading = true and keeps the rows and the open confirm across a read. The code is right for a 3 s read; the model cannot say so. Build the code''s behaviour, not the flicker; raised with CIRISConstitution (CSD5 §6)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/ApproveDeviceViewModel.kt
  open_while: '_state.value = _state.value.copy\(loading = true\)'
```

## 3. Contracts (who)

**Who may call.** Every route of this card is `/v1/self/add-device…`, the owner's own
surface: a `SYSTEM_ADMIN` session with `FullAccess` on a node that has a responsible
party (`require_owner`, `src/contacts_chat.rs:299`), with the bearer, on the node the
card is showing. `ClientDeviceRequests` reads the ACTIVE node's URL on every call
(`effectiveNodeUrl`, as contacts do), because the view model outlives a node-profile
switch and a URL captured at construction would confirm on the previous node
(`AddDeviceWireTest.afterANodeSwitchTheApprovalGoesToTheNewNode`). A **delegated**
session passes `require_owner` but is refused 403 `add_device.delegated_session` on
open, confirm and deny; list and close take it (`list` and `close` call only
`require_owner`, `:1378`, `:1390`). A refusal body is `{error, reason_id}` from the
owner gate, and `{error, reason_id, detail}` from `by_id`; the client keys on
`reason_id`, never on the status or `detail`.

### 3.1 Owner gate, on every route

| id | status | when |
|---|---|---|
| `auth.owner_gate.missing_bearer` | 401 | no bearer |
| `auth.owner_gate.invalid_session` | 401 | the session is unknown or expired |
| `auth.owner_gate.not_owner` | 403 | a session that is not the owner's |
| `auth.owner_gate.node_unowned` | 403 | the node has no responsible party |
| `auth.owner_gate.store_unavailable` | 503 | the session store could not be read |
| `auth.owner_gate.no_self_identity` | 503 | the node cannot name itself |

### 3.2 The five routes (CIRISServer `e06b8e71`, `src/add_device.rs`, router `:1527-1560`)

| value | endpoint | request | answer | refusals |
|---|---|---|---|---|
| open and get the code | `POST /v1/self/add-device` (`open`, `:1350`) | `{seconds?}` (the node's default and cap; an unreadable or empty body is `{}`). A second POST while the window is open re-issues the code and restarts the window | 200 `{open: true, window_secs, code, qr_payload, person, node_key_id, destination}`. `code` is the person's CIRIS-V4 contact code naming this node; `qr_payload` is the same ungrouped, for the QR | gate; 403 `add_device.delegated_session`; 403 `add_device.owner_pen_unavailable` (the pen is acquired before anything else, `:1299`); 409 `add_device.malformed_code` (the code could not be built); 503 `add_device.no_transport` |
| the codes on screen and the window | `GET /v1/self/add-device` (`list`, `:1378`; rows `:541-565`) | none | 200 `{open, window_secs_left, requests: [{link, digits, words, shown_secs_ago, state, device_key_id?, reason_id?, detail?}]}`, newest first. `link` is a number (the id in the confirm and deny paths). `digits` is a string and `words` an array of strings, edge's pairing code for the link (build nothing that assumes their lengths). `window_secs_left` is a number when `open` is true and null otherwise. `state` is `held`, `confirmed`, `awaiting_voice` (with `device_key_id`), `seated` (with `device_key_id`), `denied`, `expired`, `gone` or `failed` (with `reason_id` and `detail`); a non-`held` row is kept for an hour (`sweep`, `:323-340`) | gate; 503 `add_device.no_transport` |
| stop accepting | `DELETE /v1/self/add-device` (`close`, `:1390`) | none | 200 `{open: false}`. Held codes stay | gate; 503 `add_device.no_transport` |
| confirm (the two screens match) | `POST /v1/self/add-device/{link}/confirm` (`confirm`, `:1406`; `AddDevice::confirm`, `:573`) | none; `link` is a number, any other text answers 404 `add_device.request_unknown` | 200 `{confirmed: true, link, digits}`. This is not "added": the join is released and the seat follows (`confirmed`, then `awaiting_voice`, then `seated`, or `failed` by id), read from the list | gate; 403 `add_device.delegated_session`; 403 `add_device.owner_pen_unavailable`; 404 `add_device.request_unknown` (no such link, or edge no longer holds it: the row is then `gone`); 409 `add_device.not_waiting` (already decided); `add_device.no_transport` as 503 when no mesh is installed and as **404** when the mesh stops mid-confirm (`:589`, mapped by the status rule `:1419`); a failure after the confirm is a row's, below |
| deny | `POST /v1/self/add-device/{link}/deny` (`deny`, `:1424`; `AddDevice::deny`, `:606`) | none | 200 `{denied: true, link}`; nothing is written about the device | gate; 403 `add_device.delegated_session` (deny does not take the person's pen, so never `owner_pen_unavailable`); 404 `add_device.request_unknown`; 409 `add_device.not_waiting`; `add_device.no_transport` as 503 or 404 as above. The row reads `denied` before edge is told (`:617`), so a refusal can arrive for a row the list then shows `denied` |
| the new device in the roster | `GET /v1/self/occurrences` (CSD-037, CSD-133) | | the confirm's seat puts the person's voice of the device's `identity:occurrence` (`RoomsHost::seat_device`, `src/rooms/device_add.rs`); the device's `device_class` is the one it sent | |

**A row's own reason id.** After the confirm a row can still end `failed`, and its
`reason_id` is the seat's own: `add_device.not_this_person`,
`add_device.malformed_body`, `add_device.record_malformed`,
`add_device.record_not_issued_by_the_person`, `add_device.record_not_a_device_key`,
`add_device.occurrence_refused`, `add_device.voice_malformed`,
`add_device.voice_not_the_devices`, `add_device.seat_failed`, and persist's own ids
(`chat.write_failed`, `chat.store_unavailable`) with no English in the row;
`detail` is a diagnostic. Draw the id from the bundle and never `detail`, and an id
the bundle lacks as `add_device.seat_failed`'s sentence. A row can also stay
`confirmed` (the new device never sent its join) or `awaiting_voice` (no voice came);
nothing moves it on and it is not an error. Each `add_device.*` id has English in
`add_device::TEXTS` (`:93-136`); the bundle's English is the card's §6 table.

**What the node signs with.** The confirm acquires the person's pen under the owner
session without releasing the key (`owner_signer_capsule`, `src/add_device.rs:1299`).
Where the node cannot (a key it cannot open from this session) it answers 403
`add_device.owner_pen_unavailable` before anything is done. e06b8e71 serves no
bind-draft or tap round trip for this route (no `bind_drafts` in `src` or `FSD`): a
person whose key lives on a phone's YubiKey is refused here, and no second step is
offered by the node. §6 question 5 asks.

**Not this card's** (classified from the route table and handlers at `e06b8e71`):
`POST /v1/setup/add-device[/session]` and `GET`/`DELETE /v1/setup/add-device` are the new
device's (CSD-093). `GET /v1/self/roster/proposals` and its `assent`/`object` are the
self roster's held changes (CSD-095): **0.6's confirm never makes a proposal**, so
adding a device does not reach them. `GET /v1/self/device-rows` answers the person's own
introduction rows for an inviter (CSD-091, CSD-106). `GET /v1/self/owner-requests`,
`…/apply`, `…/sign`, `POST /v1/setup/sign-owner-binding` and `POST /v1/setup/root` are
claiming a node (CSD-085). `GET /v1/self/identity` is the agent's probe of which node
answers (unauthenticated). `GET /v1/self/sessions` says which of the person's devices is
answering each exchange (`src/session_claims.rs:996`); it is a possible line on a device
in CSD-133 (§6 question 6) and is not part of adding.

## 4. Flow (how)

Two nodes, one person; this client is device A, signed in as the owner of a claimed
node, and device B is a first-run node with a mesh transport A can reach. The fixture
drives B's `POST /v1/setup/add-device {code}` by API (CSD-093 §4 drives it from B's
wizard). On A, open My things › Devices & keys › My keys.

```yaml
expect:
  visible: [card_identity_management_device_card, btn_identity_management_device_open]
```

Add a device, read the contact code, give it to B, and approve the code both screens
show through the confirm:

```yaml
expect:
  visible: [txt_identity_management_device_contact_code, qr_identity_management_device_contact]
  one_of: {txt_identity_management_device_window: [open]}
```

After the confirm the row passes `confirmed` and `awaiting_voice` and ends `seated`; My
devices (CSD-133) then lists the device. The drafted flow is in the lead's report (it
cannot run until the fixture's unclaimed-peer mode exists).

## 5. QA plan

**Unit** (each marks its case with `// csd-case:`; the ids come from
`check_csd5.py --cases`). `ApproveDeviceViewModelTest` (commonTest) is rewritten for the
0.6 shape: the open answer's code is held and a second press restarts it; the list's
rows with digits and words and no label; a closed window still lists a held row; a
`held` row alone offers Confirm and Deny (red on a planted "offer on every row"); the
confirm sends nothing before the sheet; confirm and deny each answer `confirmed` and
`denied`, never `added`; each owner route's refusal drawn by id; a bare 404 and a 5xx as
a failed read with Try again; no answer after a confirm as `no_answer` and the list read
again. `AddDeviceWireTest`: every owner route carries the bearer; confirm and deny
carry the link as a number; the node switch sends the next confirm to the new node.

**The CSD/5 model (§2.1).** `check_csd5.py` walks the card's states and finds no law
broken. It leaves out what it cannot see (CSD5 §6): the Kotlin tie, the 3 s read's
timing, and what an answer says beyond done, refused or unanswered. Read from source, not
observed on a node: every `where:` clause and all of §3.

**A real run** is CSD-093 §5's: two nodes, A claimed and signed in on this client, B
first-run.

## 6. Delta — card vs API vs CC

1. **No held-for-agreement answer on 0.6** (CIRISServer asked; the card shows none). 0.5
   held an approval from two devices as a roster proposal (202 `held`); `add_device.rs` at
   `e06b8e71` has no such arm and the confirm touches no roster proposal. Whether the self
   roster's two-path rule (`identity:occurrence` attest, `self_roster_add` in CC's table)
   should hold a confirm from two devices is `0.6: pending (CIRISServer / CIRISConstitution)`.
2. **Eric.** Whether Deny keeps its confirm (the card says one step, as a declined
   invitation, CC 4.5.13; the code and the card's first text asked one). Whether to offer
   "Stop accepting": the card offers it (the route is served and was uncalled), and it is a
   way out that takes one step.
3. **CIRISServer.** (a) Can a list row carry the new device's `label` and `device_class` (the
   join payload has both, `:948`) and a lifetime for the held code, so the owner can tell two
   devices apart and the row can count down? Today the owner compares only the codes, and
   the label is not stored on A either (`on_join` never reads it), so My devices has a class
   and no name until the person names the device (CSD-133). (b) Can `GET /v1/self/add-device`
   carry the contact code while the window is open? The card holds it from the open answer
   and offers "Show the code again" otherwise, a second POST that restarts the window.
   (c) `add_device.no_transport` is 503 from the owner routes when no mesh is installed
   and 404 from confirm and deny when it stops mid-call: is the 404 meant (the card reads
   the id, so it draws it either way)?
4. **CIRISConstitution.** Whether the 0.6 confirm's row is the person's `identity:occurrence`
   attest alone (this card) or also the owner binding of the new node, an `ownership:` row at
   `federation` scope (`REV20` §8a), which the confirm also signs. The card models one row per
   write, and the sheet's second fact says "lets it open your private files" only once this is
   answered (no source line at `e06b8e71` re-wraps the self files at the confirm).
5. **CIRISServer.** What a person whose key is not in a software seed or a desktop YubiKey
   (a phone's tapped key) is offered: `add_device.owner_pen_unavailable` is all the source
   has. Is a round trip planned for this route, and in what shape (the earlier agreement
   covers login's `bind_drafts`, not add-device)?
6. **Client, if it can tell.** A delegated session is refused `add_device.delegated_session`
   on open, confirm and deny. If the client can tell such a session, Open, Confirm and Deny
   should be absent for it (CSD/5 L5); the card does not say how the client knows. And whether
   My devices should say which device is answering (`GET /v1/self/sessions`).

**English for every id** the owner routes and a row can return is in the strings table of
the lead's report and goes to the four `en.json` copies with the Kotlin; person-facing text
says "this device" and "your other device", never "node".
