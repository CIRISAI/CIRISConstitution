# CSD-093 — Add this device to an existing CIRIS ID (the new device, first run)

**CSD**: CSD-093 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: CIRISServer `FSD/SERVER_0_6_REV19_ADD_DEVICE.md` (edge 47's held join): a peer-to-peer join request, not a QR of this node's code and claim PIN
**Pairs with**: CSD-094 (Approve a new device, on the device the person already has). This card asks; that one consents
**Flow**: `testing/flows/drafts/csd-093-add-this-device.yaml` (floor `unreleased`)
**Card**: `ui/screens/AddDeviceScreens.kt` (`IdentityPathChoice`, `AddThisDeviceSection`, `AddDeviceProgressBlock`, `AddDeviceWaiting`, `AddDeviceTags`), wired into `ui/screens/SetupScreen.kt` (`YouStep`, `CompleteStep`); state `viewmodels/SetupState.kt` (`IdentityPath`, `AddDeviceSetupState`, `AddDevicePhase`); behaviour `viewmodels/SetupViewModel.kt` (the add-device section, `completeAddDevice`, `finishAgentSetup`); wire `api/AddDeviceApi.kt` + `CIRISApiClient.addDevice*`; tests `AddDeviceSetupTest` (commonTest), `AddDeviceWireTest` (desktopTest, a real socket)

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

`building`, not `testable`: the card is built against the 0.6 routes read from
CIRISServer `e06b8e71` (`src/add_device.rs`, `src/bootstrap.rs`), but no client
release carries it and no two-device run has driven it, so the flow's floor stays
`unreleased`. 0.5 is retired (Eric, 2026-12-05): there is no 0.5 path, no edition
read and no claim PIN on this card, and a bare 404 from a route is a failed read.
The routes were read from source, not run on a node.

## 1. Mission (why)

**Someone who already has CIRIS on one device can set up another as the same
person: the new device's first question is "new CIRIS ID, or add this device to
one you have?", and on the second path it never mints an identity, never asks
for a fedID name, and joins only after the other device consents to a code both
screens show.**

Minting a second identity for the same person is the failure this card exists
to prevent. CC 3.3.6 (`identity_occurrence`) is how one self lives on several
devices; a second fedID is a second person as far as the federation is
concerned. So the choice is the wizard's FIRST step, with neither answer
preselected (`identityPath: null` keeps Next shut): a default would quietly be
the wrong answer for exactly the person this card serves.

Serves **Autonomy** and **Integrity** through CC 3.4.5: `ownership:*` is
owner-only. The binding that makes this device's node the person's is signed on the
device that holds their key (CSD-094), and this device only proves it is the device
being joined, by the keys its own node minted for the join. No key material crosses
in either direction.

The act is made over edge 47's held join
(`FSD/SERVER_0_6_REV19_ADD_DEVICE.md` §1): this device mints its own key for the
person the code names, sends a join to the code's node, and both screens show the
same digits and words. On the owner's confirm the person's device adds the
`key:record` and the person's voice of the `identity:occurrence`, and this device
adds its own voice (CC 3.3.6, 3.4.5). The person's key never leaves their other device.

## 2. Surface (what)

```yaml csd:surface
surface: null
screen: Setup
flow_only: true
entry: "Setup's YOU step on a first-run node (reached as in CSD-082: Login `btn_local_login`, Startup under the HA addon, or ServerConnection after a node switch). The first question renders first: `btn_setup_new_identity` (the CSD-082/083 path, unchanged) or `btn_setup_add_this_device` (this card)"
exit: "The join ends at `seated`; the wizard collects an owner session once through `POST /v1/setup/add-device/session {pickup}` and hands it to the app like any sign-in (`SetupViewModel.takeCollectedSession`); on an agent build the agent's own setup-complete runs after. When the node did not become the person's (`owned_by_another`, `refused`) there is no session: the device is seated, and the ending says the node is not theirs (`mobile.add_device_session_unavailable`, §6)"
```

**Where it lives, decided from the code.** Setup's YOU step, behind the first
question. It is not a new Screen and not `Screen.ClaimNode`: a first-run device
has no session and no identity, which is exactly the Setup wizard's situation
(CSD-082 §2). Setup is `FLOW_ONLY` (`screen_atlas.py`), so this is
`flow_only: true` with Setup's entry and a different exit.

**What the add-device path asks, and what it does not.** It asks this
device's name (optional, `input_add_device_name`, sent as the request's
`label`) and the code the person's other device shows under Add a device: the QR
(`btn_add_device_scan`, the `QrScanAction` primitive feeding the same handler as the
paste field, so a scan fills and never sends) or the code pasted
(`input_add_device_contact`). It does NOT ask a fedID name (`input_fedid_label` is
absent on this path), an age band (the age is the identity's, already recorded where
it was minted), nor a local account: the join writes the owner's account on this
device, so a password here would be stored nowhere.

**The request is sent at the LAST step of the wizard** (Eric, 2026-12-04: "the
device should always send its request at the end, that is how it is supposed to
work"). YOU asks the name and the code; the consent and AI steps run first; the
request is sent when the person reaches the last step, and the digits, words, state
line and Cancel are drawn there, so edge's short pairing window is spent waiting for
the person, not for the wizard. YOU draws a line saying so (`mobile.add_device_send_last`).

**A live request locks the first question.** While the request is being sent, dialling
or waiting, "Set up a new CIRIS ID" is disabled with 'A request to your other device is
still open. Cancel it below…' (`txt_setup_identity_path_locked`), and
`chooseIdentityPath` refuses the switch for a driver that ignores the disabled
control: the final step would otherwise mint and self-claim a SECOND identity over a
live join. The way out is **Cancel this request** (`btn_add_device_cancel`):
`DELETE /v1/setup/add-device` stops this device's side and tells the other device
nothing (§2.2), so that device still lists the code until it expires and the person
must deny it there. Once the other device has confirmed (`seating`) no Cancel is
offered. Outcomes (`text_add_device_cancel_outcome`): 200, "Request cancelled on this
device. Your other device is not told…" and the first question unlocks; 409
`add_device.already_owned`, "there is no request left to cancel"; anything else, the
request stays live and the reason shows (`add_device_cancel_error`); no answer is
`cancel_unsure` and the wizard re-reads.

**`add_device.unreachable` and `add_device.owner_route_pending`** on the POST are
re-sent by the wizard every 10 s for up to 5 minutes in a `retrying` state ("Can't
reach your other device yet — still trying.") with Cancel available, then show the
refusal by id with Try again. A POST with no answer, or 409 `add_device.join_in_flight`,
is never re-sent: the wizard re-reads (UNSURE) and the read decides.

**A disabled Next always says why.** The add-device path asks no account, so
the reason shown is the missing code (`mobile.add_device_contact_first`).

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:identity_path
    use: emit
    type: "enum[new,existing]"
    example: "existing"
    renders: "the first question, two options and neither preselected: 'Set up a new CIRIS ID' (`btn_setup_new_identity`) and 'Add this device to an existing CIRIS ID' (`btn_setup_add_this_device`). Nothing else on YOU renders until one is chosen. A 404 with no reason id on `GET /v1/setup/add-device` is a read that failed, as no answer is: every node serves the route, so neither option is disabled for it"
    tag: setup_identity_path
    assert:
      one_of: {setup_identity_path: [NEW, EXISTING]}
  - ceg: x_private:device_label
    use: emit
    type: string
    example: "S23 Phone"
    renders: "'Name this device (optional)', placeholder 'e.g. S23 Phone, 2023 Laptop'. Sent as `label`; the only naming question on this path"
    tag: input_add_device_name
  - ceg: x_private:add_device_contact
    use: emit
    type: string
    example: "CIRIS-V3-…"
    renders: "'Your CIRIS ID' with 'On your other device, open Share my ID. Scan its QR code, or paste the long or short form here.' The scan fills this field and does not send; `btn_add_device_send` sends"
    tag: input_add_device_contact
  - ceg: x_private:match_code
    use: display-only
    type: string
    example: "482 913"
    renders: "while `waiting_for_owner`: 'Check that this number and these words match the ones on your other device:' and the digits large, as the node sends them (nothing assumes how many). Derived on both devices from the join's keys, so a copied code shows a different one. Not shown once the other device has confirmed"
    tag: text_add_device_match_code
  - ceg: x_private:add_device_state
    use: display-only
    type: "enum[dialling,requested,seating,applied,denied,expired,failed,interrupted,retrying]"
    example: "requested"
    renders: "one line per state: `dialling` 'Reaching your other device…' / `waiting_for_owner` (shown as `requested`) 'Waiting for your other device to confirm. This request runs out if it is not confirmed soon, and you can send a new one.' / `seating` 'Your other device confirmed. Adding this device…' / `seated` (shown as `applied`) 'This device has joined your CIRIS ID.' / `denied`, `expired`, `failed` the node's reason id with its English, then 'Send a new request' (`btn_add_device_new_request`) / `interrupted` 'This device restarted before your other device answered, so the request was lost.' (the node's `idle` after a sent request)"
    tag: text_add_device_status
  - ceg: "ownership:{relation}:{target_kind}:{version}"
    bind: {relation: responsible_party, target_kind: node, version: v1}
    use: display-only
    type: string
    example: "eric-moore-v1"
    renders: "'Joining eric-moore-v1' from the first answer (`person`): the identity is SHOWN, never asked for. The client shows the claim; it cannot make it (CC 3.4.5)"
    tag: text_add_device_owner
  - ceg: x_private:refusal_reason_id
    use: display-only
    type: "enum[add_device.malformed_body,add_device.malformed_code,add_device.code_too_old,add_device.not_a_person_code,add_device.code_names_no_node,add_device.own_node,add_device.device_class_unknown,add_device.join_in_flight,add_device.no_transport]"
    example: "add_device.malformed_code"
    renders: "the refusal of the POST by id, the node's English beneath; 'Try again' resends. The ids are the server's (§3); the bundle carries each"
    tag: txt_add_this_device_refusal
  - ceg: x_private:match_words
    use: display-only
    type: string
    example: "harbor lantern quartz willow ember"
    renders: "beside the digits, while `waiting_for_owner`: the words edge shows on both screens, as the node sends them. 'Check that this number and these words match…' covers both"
    tag: text_add_device_match_words
  - ceg: x_private:node_owner
    use: display-only
    type: "enum[bound,already_owned,owned_by_another,refused]"
    example: "bound"
    renders: "under the status once `seated`: `bound` and `already_owned` say nothing more; `owned_by_another` ('This device joined your CIRIS ID, but it keeps its own owner.') and `refused` ('This device joined your CIRIS ID, but could not be made yours.') are drawn once. The device is joined in all four"
    tag: text_add_device_node_owner
```

```yaml csd:states
populated: {tag: card_add_this_device, renders: "the name and code fields and the scan action; once sent (on the last step), the digits, words and the state line"}
empty:     {tag: setup_identity_path, renders: "the first question unanswered: two options, nothing preselected, Next disabled with 'Choose first: set up a new CIRIS ID, or add this device to one you already have.'"}
loading:   {tag: btn_add_device_send, renders: "'Asking your other device…' on the disabled send button while `POST /v1/setup/add-device` is in flight "}
error:     {tag: txt_add_this_device_refusal, renders: "the refusal by id with the node's English, and Try again. Distinct from `denied`/`expired`/`failed`, which are answers about a request that WAS sent and say 'Send a new request'"}
```

**COMPLETE on this path** is the wizard's last step: the rest of setup is done and the
other device has not confirmed yet (`setup_add_device_waiting`). It is not an error and
does not auto-leave; it shows the digits, words and state line, the wizard polls, and it
finishes by itself when the join reads `seated` (`retryAddDeviceFinish`); 'Check again'
(`btn_add_device_finish_retry`) is one more read. Nothing is applied here: the join
seats itself. **No countdown**: the node does not send edge's window length (§6).
COMPLETE hands off by itself only once the join is seated (`shouldAutoFinishSetup`).

### 2.1 The screen as a function of its inputs (CSD/5)

The three blocks below are the first question, the add-device section and its
cancel step, as one read of the join, a handful of local values and the presses.
`packaging/check_csd5.py` walks every state they allow and checks the thirteen laws
(`FSD/CSD5.md`). The card has no surface of its own (its choices are drawn on the
wizard CSD-082 and CSD-083 draw), so its flow id, `add_this_device`, takes the place
of a surface id in every derived tag.

**What the model leaves out, and why.** (1) What 'Check again' does beyond one more
read of the join, and the claim, which are CSD-082/083's. (2) The re-send loop on
`add_device.unreachable` (`RETRYING`) and the Cancel it offers, which asks the node
nothing, is time (`CSD5.md` §6 item 1). (3) Next's enabling is the wizard's. (4)
`waiting_on`, the node's name for what a contact-code dial waits on, is not drawn.

**The tie to the Kotlin.** `AddDeviceScreens.kt` draws this screen and builds its
tags from `AddDeviceTags` constants; the gate now reads them through constants,
helpers and prefix callees, so the block names that file and the tags this screen
draws sit under `was:`. The same file draws CSD-094's tags (`approve_device_*`),
which that card claims, not this one. Tags the model has and the Kotlin does not
yet are in the table below with the gap that owns each.

| derived (this model) | the Kotlin today (`AddDeviceTags`) |
|---|---|
| `txt_add_this_device_path` (value: `unset`, `new`, `existing`) | `setup_identity_path` (value `NEW` or `EXISTING`, absent when unanswered) |
| `btn_add_this_device_choose_new`, `btn_add_this_device_choose_existing` | `btn_setup_new_identity`, `btn_setup_add_this_device` |
| `txt_add_this_device_locked_note` | `txt_setup_identity_path_locked` |
| `card_add_this_device_card` | `card_add_this_device` |
| `input_add_this_device_name`, `input_add_this_device_contact`, `scan_add_this_device_code` | `input_add_device_name`, `input_add_device_contact`, `btn_add_device_scan` |
| `btn_add_this_device_send`, `btn_add_this_device_new_request` | `btn_add_device_send` (also the disabled 'Asking your other device…' and the refusal's Try again), `btn_add_device_new_request` |
| `txt_add_this_device_asking` | none: the label of the disabled `btn_add_device_send` |
| `btn_add_this_device_collect`, `txt_add_this_device_signed_in`, `txt_add_this_device_session_unavailable`, `txt_add_this_device_collect_refusal` | none: the wizard's one collect (no control); the ending's lines show in the wizard's ownership-claim panel by reason id (`mobile.add_device_session_unavailable`, `mobile.add_device_sign_in_with_key`) |
| `btn_add_this_device_probe` | no control: the wizard's one read when it opens (`probeAddDevice`); no poll is modelled |
| `btn_add_this_device_next`, `btn_add_this_device_back` | the wizard's own Next and Back (CSD-082/083); not this card's tags |
| `txt_add_this_device_status` (value: the phase) | `text_add_device_status` (value `requested`, `approved`, … `interrupted`) |
| `code_add_this_device_match` | `text_add_device_match_code` |
| `txt_add_this_device_match_words`, `txt_add_this_device_node_owner`, `txt_add_this_device_failure` | `text_add_device_match_words`, `text_add_device_node_owner`, `txt_add_device_failure` |
| `txt_add_this_device_owner` | `text_add_device_owner` |
| `btn_add_this_device_cancel`, `txt_add_this_device_cancel_line` | `btn_add_device_cancel`, `text_add_device_cancel_outcome` and `add_device_cancel_error` |

```yaml csd:inputs
context: []
terminal: "step = complete and join = ok and join.kind = joined and join.phase = joined"
terminal_why: "section 2, COMPLETE on this path: the join is seated, so the wizard finishes by itself (shouldAutoFinishSetup), or offers Continue to sign in when no session could be collected (CSD-082/083, the wizard's own COMPLETE actions); nothing here is left to press"
local:
  # The first question. `unset` is the wizard's own start: Next stays shut until it is answered.
  path:        {type: enum, values: [unset, new, existing]}
  # The wizard's step for this path: the fields are asked on YOU, and the request is sent at the LAST step (Eric, 2026-12-04).
  step:        {type: enum, values: [you, last, complete]}
  # The code field (the code the other device shows under Add a device) and the device's name. Kept when the person switches path.
  contact:     {type: text}
  name:        {type: text}
  # A request was sent from this wizard and has not been cancelled. The node's `idle` after
  # that is an interruption (the node restarted and lost it), not a fresh start.
  sent:        {type: bool}
  # The last send got no answer (or 409 join_in_flight): the wizard re-reads and never re-sends.
  unsure:      {type: bool}
  # The last send: refused by id. A send with no answer is not a result: the wizard asks the node where the request stands.
  result:      {type: enum, values: [none, refused]}
  # The line a cancel leaves: the node answered, refused it, or nothing came back.
  cancel_line: {type: enum, values: [none, answered, refused, failed, unsure]}
  # The session pickup (0.6): signed in, or the pickup was refused or got no answer. The pickup itself is held in memory only.
  signed_in:   {type: bool}
  collect_result: {type: enum, values: [none, refused, failed]}
reads:
  # GET /v1/setup/add-device (CIRISServer `e06b8e71`, src/add_device.rs `status`, shape Progress).
  # `failed` is nothing readable (a transport failure, or a bare status with no reason id: a bare 404
  # is a failed read, 0.5 being retired). `resting` is the node's `idle` (also `cancelled`, which this
  # device's own DELETE leaves). `joined` is any other state. `refused` is a non-2xx with a reason id
  # (503 add_device.no_transport when the mesh is not running); nothing is drawn for it, as for `failed`.
  join:
    of: []
    carries:
      kind:   {type: enum, values: [resting, joined, refused]}
      # Where it stands: dialling, waiting_for_owner (waiting), seating (approved), seated (joined).
      phase:  {type: enum, values: [dialling, waiting, approved, joined, denied, expired, failed]}
      # the match code arrived (digits and words)
      code:   {type: bool}
      # the identity being joined is named (`person`, from the first answer)
      person: {type: bool}
      # whether this device's NODE became the person's (src/add_device.rs `node_owner`, REV20 §8a)
      node:   {type: enum, values: [none, bound, already_owned, owned_by_another, refused]}
      # `session` on the progress. `waiting` and `collected` only
      # when the node is the person's; `unavailable` also when it is not (owned_by_another, refused).
      session: {type: enum, values: [none, waiting, collected, unavailable]}
    where:
      # A resting or refused read holds none of a join's members.
      - "join.kind = joined or (join.phase = dialling and not join.code and not join.person and join.node = none)"
      # The digits arrive with the pairing event, after `dialling` (0.6, :393-397).
      - "join.phase != dialling or not join.code"
      # The progress names the person from the first answer.
      - "join.kind != joined or join.person"
      # `node_owner` is set when the join ends `seated` (0.6, :989-996).
      # (a join that did not seat here ends `failed` with node_owner `refused`: src/add_device.rs:978-999)
      - "join.node = none or (join.kind = joined and join.phase in [joined, failed])"
      - "join.phase != joined or join.node != none"
      - "join.session = none or (join.kind = joined and join.phase = joined)"
      - "(join.session != waiting and join.session != collected) or join.node = bound or join.node = already_owned"
      - "join.session != unavailable or join.node != none"
writes:
  # POST /v1/setup/add-device {code, label?, device_class?, via?}, 202 Progress. In flight from the press until the node answers. The POST itself puts no row; the join it starts does, on
  # the other device when it confirms and on this device when the join seats (§3.2, open question C1).
  send:        {sends: [contact, name], row: null, confirm: false, in_flight: true}
  # DELETE /v1/setup/add-device: it stops this device's task and tells nobody.
  cancel_join: {sends: [], row: null, confirm: false, reach: navigated}
  # POST /v1/setup/add-device/session {pickup}: the node issues a session; this device puts no row.
  # The pickup is not a value the person sees or types: it is the 202's, held in memory.
  collect_session: {sends: [], row: null, confirm: false}
defs:
  joined:      "join = ok and join.kind = joined"
  # A request is out and alive: the first question is locked (Codex, PR #189). `join = pending and sent` is
  # SENDING: the press was answered and the node is being asked where it stands.
  live:        "joined and join.phase in [dialling, waiting, approved, joined]"
  # A send that got no answer (or 409 join_in_flight) is UNSURE: locked and cancellable until the re-read
  # decides, and never re-sent. A refusal by id replaces the phase (REFUSED) and unlocks.
  unsure_now:  "path = existing and step in [last, complete] and unsure and not joined and not (join = ok and join.kind = resting and sent)"
  locked:      "(live and result = none) or send = pending or (join = pending and sent) or unsure_now"
  # Over, and not joined: the only way on is a new request (fresh keys on the node).
  over:        "joined and join.phase in [denied, expired, failed]"
  interrupted: "join = ok and join.kind = resting and sent"
  form:        "path = existing"
  editable:    "form and not locked"
  # COMPLETE holds the wizard on "waiting for your other device" after the request was sent at the last step; nothing is applied there (§2.2).
  complete:    "form and step = complete"
  last:        "form and step in [last, complete]"
  # A refused send REPLACES what the last step drew (the code's phase becomes REFUSED): the
  # status, match code, owner line and Cancel are gone and Try again is drawn alone.
  shown:       "last and result = none"
  can_ask:     "last and not locked and join != pending and (result != none or (not over and not interrupted))"
  # While it dials or waits; once the other device has confirmed (`approved`) the cancel only stops this
  # device's task and leaves the person's rows, so none is offered (§2.2).
  cancellable: "unsure_now or shown and joined and join.phase in [dialling, waiting]"
  shows_code:  "shown and joined and join.code and join.phase = waiting"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/AddDeviceScreens.kt
flow: add_this_device
instances:
  # The first question: its value is the answer, and neither is preselected.
  - {id: path, primitive: FieldRow, was: setup_identity_path}
  - {id: locked_note, primitive: FieldRow, present: locked, was: txt_setup_identity_path_locked}
  - {id: card, primitive: CardShell, present: form, was: card_add_this_device}
  - {id: name, primitive: Field, var: name, present: form, enabled: editable, was: input_add_device_name}
  - {id: contact, primitive: Field, var: contact, present: form, enabled: editable, was: input_add_device_contact}
  # A scan fills the field and never sends.
  - {id: code, primitive: QrCode, prefix: scan, present: "form and editable", was: btn_add_device_scan}
  # The write in flight's progress: drawn only while it is pending (L3). The disabled Send reads 'Asking your other device…'.
  # The line on YOU: the request is not sent here, it goes on the last step.
  - {id: send_last, primitive: FieldRow, present: "form and step = you", was: txt_add_device_send_last}
  - {id: unsure_line, primitive: FieldRow, present: unsure_now, was: txt_add_device_unsure}
  - {id: cancel_unsure, primitive: FieldRow, present: "last and cancel_line = unsure and join != ok", was: txt_add_device_cancel_unsure}
  - {id: cancel_still_live, primitive: FieldRow, present: "last and cancel_line = unsure and live", was: txt_add_device_cancel_still_live}
  - {id: asking, primitive: FieldRow, of: send, present: "last and send = pending"}
  - {id: refusal, primitive: FieldRow, present: "last and result = refused"}
  # Its value is the phase (`interrupted` is the client's reading of `idle` after a send).
  - {id: status, primitive: FieldRow, of: join, present: "shown and (joined or interrupted)", was: text_add_device_status}
  # COMPLETE: the rest of setup is done and the other device has not confirmed yet.
  - {id: complete_waiting, primitive: CardShell, present: "complete and shown and joined", was: setup_add_device_waiting}
  - {id: match, primitive: CodeCompare, of: join, present: shows_code, was: text_add_device_match_code}
  # Edge's pairing code is digits AND words.
  - {id: match_words, primitive: FieldRow, of: join, present: shows_code, was: text_add_device_match_words}
  # The identity is SHOWN, never asked for.
  - {id: owner, primitive: FieldRow, of: join, present: "shown and joined and join.person and join.phase in [dialling, waiting, approved, joined]", was: text_add_device_owner}
  # Whether this device's node became the person's.
  - {id: node_owner, primitive: FieldRow, of: join, present: "shown and joined and join.phase = joined and join.node != none", was: text_add_device_node_owner}
  # An end carries its reason by id with the node's English.
  - {id: failure, primitive: FieldRow, of: join, present: "shown and joined and join.phase in [denied, expired, failed]", was: txt_add_device_failure}
  # The ending: signed in, or seated with the node not the person's.
  - {id: signed_in, primitive: FieldRow, present: "last and signed_in"}
  - {id: session_unavailable, primitive: FieldRow, of: join, present: "shown and joined and join.phase = joined and join.session = unavailable"}
  - {id: collect_refusal, primitive: FieldRow, present: "last and collect_result != none"}
  - {id: cancel_line, primitive: FieldRow, present: "last and cancel_line != none", was: [text_add_device_cancel_outcome, add_device_cancel_error], was_why: "the cancel's outcome is one line; the code draws the answered or refused outcome in one tag and a failed cancel in another, and the model keeps one value (cancel_line)"}
```

```yaml csd:acts
acts:
  # The wizard asks once when it opens (`probeAddDevice`). Not a control. The section's own 2.5 s poll is NOT
  # modelled: the grammar drops an answer when it asks again, and the code keeps the last answer (phase, match
  # code, owner) through a poll that is pending or fails (`startAddDevicePolling` `continue`s). §2.1 says so.
  - {id: probe, present: "join = idle", effect: [{ask: join}]}
  - {id: choose_new, enabled: "not locked", reason: mobile.setup_path_locked, effect: [{set: {path: new}}], was: btn_setup_new_identity}
  - {id: choose_existing, effect: [{set: {path: existing}}], was: btn_setup_add_this_device}
  - id: send
    present: can_ask
    was: btn_add_device_send
    effect:
      - set: {result: none}
      - set: {unsure: false}
      - set: {cancel_line: none}
      - issue: send
        on_ok:      [{set: {sent: true}}, {ask: join}]
        on_refused: [{set: {result: refused}}]
        on_fail:    [{set: {sent: true}}, {set: {unsure: true}}, {ask: join}]
  - id: new_request
    present: "shown and (over or interrupted)"
    was: btn_add_device_new_request
    effect:
      - set: {result: none}
      - set: {unsure: false}
      - set: {cancel_line: none}
      - issue: send
        on_ok:      [{set: {sent: true}}, {ask: join}]
        on_refused: [{set: {result: refused}}]
        on_fail:    [{set: {sent: true}}, {set: {unsure: true}}, {ask: join}]
  # The wizard's own Next and Back around this step. Next on YOU needs the fedID (a disabled state the model does not follow, below); the request is sent at the last step.
  - {id: next, present: "form and step = you", effect: [{set: {step: last}}]}
  # The wizard's final step, after the request was sent and answered at the last step. Not a press of this card's.
  - {id: to_complete, present: "form and step = last and joined", effect: [{set: {step: complete}}]}
  # 'Check again' on COMPLETE is one more read of the join.
  - {id: finish_retry, present: "complete and shown and joined and join.phase in [dialling, waiting, approved]", effect: [{ask: join}], was: btn_add_device_finish_retry}
  - {id: back, present: "form and step = last", enabled: "not locked", reason: mobile.setup_path_locked, effect: [{set: {step: you}}]}
  # Fired by the wizard while the node says `waiting`, once; not a control.
  - id: collect
    present: "shown and joined and join.session = waiting and not signed_in"
    effect:
      - set: {collect_result: none}
      - issue: collect_session
        on_ok:      [{set: {signed_in: true}}]
        on_refused: [{set: {collect_result: refused}}]
        on_fail:    [{set: {collect_result: failed}}, {ask: join}]
  - id: cancel
    present: cancellable
    was: btn_add_device_cancel
    effect:
      - issue: cancel_join
        on_ok:      [{set: {sent: false}}, {set: {cancel_line: answered}}, {ask: join}]
        on_refused: [{set: {cancel_line: refused}}]
        on_fail:    [{set: {cancel_line: unsure}}, {ask: join}]
```

**What the model says about the person's acts.** Sending writes nothing: the
request is a held ask, and the rows are put on the person's other device only when
that device confirms (CC 3.4.5, 3.3.6). It is therefore one step. Cancel puts no
row either and stops this device's side only, so the model has it as one step. There is no sheet (Eric, 2026-12-05, L6).

**Where the model follows the code, and where it is only a model.**
* **The poll is not modelled.** The grammar drops an answer when it asks again, so a
  modelled poll would blank the status line, the match code and Cancel, close an
  open Cancel sheet and unlock the first question, none of which the code does:
  `startAddDevicePolling` keeps the phase, the match code and the owner through a
  poll that is pending or fails, and `pathLocked` depends on the phase, not on the
  last read. That is the code's right behaviour; the model's blanking would be a
  model limit, not behaviour to build, and is why `poll` is left out. Raised with
  CIRISConstitution (§6): a re-read that keeps the answer drawn.
* **A refused send replaces what the last step drew** (the code's phase
  becomes REFUSED): the status, the match code, the owner line and Cancel go, and
  Try again is drawn alone, the model's `shown` guard. After a refused 0.6 send
  with `add_device.join_in_flight` is not a refusal: a join is live, so it is UNSURE
  like a send with no answer (re-read, never re-sent).
* **While the POST is in flight** the first question is locked and the button reads
  'Asking your other device…' (`send = pending`).
* **Cancel's answer.** The model re-reads after a cancel's answer; the code clears
  locally. A bare 404 or 405 is a cancel with no answer: the request stays live.
* **A disabled Send, Send a new request and Next say nothing about why.** L5 asks a
  disabled act to name its reason, and the only text that exists is the line above
  the field, which is always on screen. So the model does not follow the disabled
  state on a blank field, and the gap `send-disabled-no-reason` stays open until a
  reason is drawn beside the button only while it is disabled (new key,
  `mobile.add_device_send_needs_code`, §6).

### 2.2 What the 0.6 join does

**Read from CIRISServer `e06b8e71`** (`src/add_device.rs`, `src/bootstrap.rs`,
`FSD/SERVER_0_6_REV19_ADD_DEVICE.md`, `REV20` §8). No node was run for this card. The
owner's half is CSD-094 §3.

* **0.6.0, observed on a running pair (2026-12-06), a stated limit: a new device starts with its owner only
  when the owner already has a contact.** The seat lands and the device is the owner's (Contacts and chat open, no
  "claim it first"), but the owner's existing contacts and rooms do not arrive on it, and My devices on it is empty
  (CSD-133 §2.2): a row the owner's node addressed to a contact reaches the new device unreadable, and persist's
  readings over the owner's lane wait (CIRISPersist#1315). An owner with no contact yet adds a device with nothing
  missing. Steward's ruling, 2026-12-06: 0.6.0 ships with this limit; the fix is persist's.
* **What the field takes.** The code the person's other device shows under Add a
  device (CSD-094): pasted, or its QR through the same scan action. The node reads one
  thing, a person's contact code that names a node, and refuses the rest by id
  (`add_device.malformed_code`, `.code_too_old`, `.not_a_person_code`,
  `.code_names_no_node`, `.own_node`). The hint beside the field says so
  (`mobile.add_device_contact_hint_6`).
* **What the request carries.** `code`, `label`, and `device_class`, which the client
  sends: a node that is not told states `server` on the person's device occurrence. The
  class is what this app runs on: `phone` on Android and iOS, `laptop` on desktop.
  `via` stays absent (the mesh path). `via: contact_code` does not complete on this
  server yet (REV19 §6), so it is `0.6: pending (CIRISServer)` and not offered.
* **Where it stands.** `dialling`, then `waiting_for_owner` once the pairing code is
  shown, then `seating` after the person's confirm, then `seated`, which is the end:
  no apply step, no claim PIN. `denied`, `expired` and `failed` end it by reason id, with
  the node's English. The progress names the person from the first answer, so the
  identity is shown from `dialling` on.
* **The match code is digits and words.** Both screens show the same digits and words;
  the person compares both, and the screen draws what arrives and checks no length.
  The node does not send the wait's length, so the screen draws no countdown; if nobody
  confirms in time the join ends `expired`.
* **The window is short, so the request goes last.** A request outlives edge's window
  only briefly; sending at the last step is what makes that fit. If it expires, "Send a
  new request" writes nothing, so nothing is lost.
* **Cancel is only this device's.** `DELETE /v1/setup/add-device` stops this device's
  task and sets the join `cancelled`; it sends nothing to the other device
  (`cancel_join`), so that device still lists the code until it expires and the person
  must deny it there. Once the other device has confirmed (`seating`), a cancel would
  stop this side and leave the person's rows on the other, so no Cancel is offered from
  `seating` on. `cancelled` after this device's own cancel reads as resting.
* **The node becomes the person's too** (REV20 §8a). On the confirm the owner's device
  also signs the owner binding of this device's node, and this device applies it. The end
  carries `node_owner`: `bound`, `already_owned`, `owned_by_another` (the node keeps its
  own owner; the join still succeeded) or `refused`, with `node_owner_reason_id`.
* **After `seated`, the node hands this device an owner session.** The 202 of
  `POST /v1/setup/add-device` carries `session_pickup`, an opaque string shown only in
  that answer; the client holds it in memory only and never stores it, logs it or puts it
  in the wizard's saved state. The progress carries `session`: absent until the node is
  the person's, then `waiting`, `collected` or `unavailable`. While `waiting` the wizard
  calls `POST /v1/setup/add-device/session {pickup}` once, and gets the body
  `/v1/auth/login` answers. **The ending:** a collected session means signed in;
  `unavailable`, or `node_owner` `owned_by_another` or `refused`, means seated and not
  signed in, and the ending says so (`mobile.add_device_session_unavailable`). A lost
  pickup (the app restarted, or the one collect was used) is not a failure to repeat: the
  join wrote the owner's account on the new node, so the person signs in with their key
  (`mobile.add_device_sign_in_with_key`). Nothing here tells the person to set the device
  up again, which would start a second join.
* **A second request** while one is live is refused 409 `add_device.join_in_flight`. A
  request that cannot reach the other device is not refused at the POST: it ends `failed`
  with `add_device.unreachable`. The node's `add_device.unreachable` and
  `add_device.owner_route_pending` on the POST are re-sent by the wizard (bounded, §2).
* **A restart loses the request.** It lives in the node's memory only, so `idle` after a
  sent request is `interrupted`.
* **Not on 0.6, `0.6: pending (CIRISServer)`:** a held-for-agreement approval from two
  devices (CSD-095, CSD-094 §6); and a fed-ID resolved to a node by the canonical.

```yaml csd:code_gaps
- id: send-disabled-no-reason
  card: 'a disabled Send, Send a new request and Next say why, in a line drawn beside the button only while it is disabled'
  code: 'they are disabled while the fedID is blank and draw no reason; the only text is the hint above the field, which is always drawn'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/AddDeviceScreens.kt
  open_until: 'mobile\.add_device_send_needs_code'
```

## 3. Contracts (who)

The new device's three routes are on THIS device's own node, over loopback, with no session. Read from CIRISServer `e06b8e71`.

### 3.1 The routes (CIRISServer `e06b8e71`, `src/add_device.rs`)

Read from source, not run on a node. Every route here is on THIS device's own node
over loopback with no session (`require_loopback`, `:1444`): a caller that is not
loopback is refused 403 with plain text and no reason id. Every refusal below is
`{error, reason_id, detail}` (`by_id`, `:1207`; the 503 below is `{error, reason_id}` only, `no_mesh` `:1199`), `error` being the node's English
from `add_device::TEXTS` (`:93-131`); the bundle carries every id . With
no mesh transport running, all three routes answer 503 `add_device.no_transport`.

| value | endpoint | request | answer | refusals |
|---|---|---|---|---|
| ask the other device | `POST /v1/setup/add-device` (`join`, `:1379`; `session_pickup` is in the 202 only) | `{code, label?, device_class?, via?}`. `code` is required: the person's contact code the other device shows. `device_class` is one of `phone`, `laptop`, `server`, `embedded`, `service`; absent, the node states `server`. `via` is `mesh` (default) or `contact_code` | 202 Progress (below), `{state: "dialling", person, owner_node, via}` plus `session_pickup` (opaque, only in this answer) | 400 `add_device.malformed_body` (not JSON, no `code`, or a `via` that is neither); 400 `add_device.malformed_code` (detail: Verify's token), `.code_too_old`, `.not_a_person_code`, `.code_names_no_node`, `.own_node`, `.device_class_unknown`; 409 `add_device.join_in_flight` (one is live); 503 `add_device.no_transport` |
| where the request stands | `GET /v1/setup/add-device` (`status`, `:1411`) | none | 200 Progress: `state` is `idle`, `dialling`, `waiting_for_owner`, `seating`, `seated`, `denied`, `expired`, `failed` or `cancelled`; `digits` and `words` (arrays of what edge shows), once the pairing code is shown; `person`, `owner_node`, `device_key_id`, `via`, `link`, `waiting_on` (a named wait on the contact-code path), `seated_at_owner`, `node_owner` (`bound`, `already_owned`, `owned_by_another`, `refused`) with `node_owner_reason_id` and `node_owner_detail`, `session` (absent until the node is the person's, then `waiting`, `collected` or `unavailable`), and on an end `reason_id`, `error` (English) and `detail`. Members that do not apply are absent | 503 `add_device.no_transport` |
| cancel | `DELETE /v1/setup/add-device` (`cancel`, `:1419`; `cancel_join` `:829`) | none | 200 Progress. A live join: `state: "cancelled"`, `reason_id: add_device.cancelled`. Nothing is sent to the other device. A join that already ended, or none: the progress as it stands (with no join at all, `{"state": ""}`, the unset default) | 503 `add_device.no_transport` |
| apply the approval | none: `POST /v1/setup/add-device/complete` is gone (REV19 §2) | | A 0.6 node answers a bare 404 | |
| this device's owner session | `POST /v1/setup/add-device/session` (loopback, no bearer) | `{pickup}`, the `session_pickup` the 202 carried. Once, within 15 minutes of the seat | 200 with the body `/v1/auth/login` answers: `access_token`, `token_type`, `expires_in`, `role`, `user_id` | 401 `add_device.session_pickup_invalid`; 409 `add_device.session_not_ready`; 404 `add_device.session_collected` (taken, or timed out) |
| the person's other device | CSD-094 §3.2 | | | |

The reason ids a join ends with (`state` `denied`, `expired` or `failed`) are
`add_device.denied`, `.expired`, and for `failed`: `.unreachable`, `.owner_busy`,
`.refused`, `.no_transport`, `.contact_dial_waiting`, `.contact_dial_refused`,
`.seat_failed`, `.unexpected`, and the ones the other device refuses with when its
side of the seat fails (`.not_this_person`, `.record_malformed`,
`.record_not_issued_by_the_person`, `.record_not_a_device_key`,
`.occurrence_refused`, `.voice_malformed`, `.voice_not_the_devices`,
`.join_pending`, `.not_awaiting`; an id the node does not know is `.refused`,
`edge_reason`, `:144`), and also `.not_confirmed_here`, `.malformed_body` and
`.device_class_unknown`, which the other device's join and seat handlers answer
(`:615`, `:619-764`, `:631`). `edge_reason` passes ANY id in `TEXTS` through, so the
card resolves whatever `add_device.*` id arrives in the bundle and falls back to the
node's English. `node_owner_reason_id` is `.node_owned_by_another`,
`.node_owner_refused`, `.owner_binding_unavailable`, `.no_transport` or
`.seat_failed`. Every id named in this section has English in `en.json` (checked,
2026-12-04) except the three session ids above (`add_device.session_pickup_invalid`, `.session_not_ready`, `.session_collected`), whose English is new keys in the strings table (§6).

**One request at a time.** A second POST while one is `dialling`, `waiting_for_owner`
or `seating` is refused; after one ends (or is cancelled) a new POST replaces it.
The request lives in the node's memory only, so a restart answers `idle`: `probeAddDevice` reads it, and a wizard that had sent a request reads that as `interrupted`.

### Restart-resume

On opening the wizard, `probeAddDevice` asks `GET /v1/setup/add-device` once:

* `dialling`, `waiting_for_owner` or `seating` (the app restarted, the node did not):
  the wizard resumes the add-device path and keeps polling.
* `seated`: it resumes at the seat; the session is collected only while the pickup is
  still held, which a restart loses (§2.2).
* `idle`: nothing outstanding; the first question is asked.
* a bare 404, or no answer: a read that failed. Nothing is concluded, and neither option
  is disabled for it.

The request lives in the node's memory only, so a node restart before the other device
answers loses it and GET answers `idle`. The wizard reads `idle` for a request it had sent
as `interrupted` ("send a new request"), never as a fresh start.

## 4. Flow (how)

On a first-run node, reach Setup's YOU step.

```yaml
expect:
  state: empty
  visible: [btn_setup_new_identity, btn_setup_add_this_device]
  absent: [input_fedid_label, input_add_device_contact]
```

Choose `btn_setup_add_this_device`, name the device, paste the code the other device
shows under Add a device, and go on to the last step, which sends the request.

```yaml
expect:
  state: populated
  visible: [card_add_this_device, text_add_device_match_code, text_add_device_match_words, text_add_device_status]
  absent: [input_fedid_label, age_band_adult]
```

The other device's person confirms (CSD-094). This device's line goes `seating`, then
`seated`, and the wizard collects its session and leaves signed in; no apply step. The
draft flow (`testing/flows/drafts/csd-093-add-this-device.yaml`) needs the two-node mode
in §5 before it can run.

## 5. QA plan

**Unit (commonTest, written against the 0.6 routes, not yet run by the author).**
`AddDeviceSetupTest`: the first question and no default; the add-device path asks no fedID
name, no age and no account; the request's code, label and device class; the digits and
words shown; each refusal by id and Try again; `denied`, `expired` and `failed` offering a
new request; `idle` after a sent request as interrupted; the other device's confirm
(`seating`) as a live request with Cancel withdrawn; `seated` with `session` waiting
collecting once with the pickup and handing the session to the app once; `seated` with no
session to collect saying so without telling the person to set up again; a refused collect;
the live join holding the last step; Cancel stopping this device's side only, and a bare 404
on it keeping the request live; restart-resume from `seating` and from `waiting_for_owner`;
`unreachable` re-sent until answered, bounded, and Cancel while re-sending asking the node
nothing. `AddDeviceWireTest` (desktopTest, a real socket) repeats the request, a refusal,
the bare 404, the cancel and the session collect on the wire.

**A real two-device run, and what it needs.** `testing/flows/drafts/csd-093-add-this-device.yaml`.
The other device must be a CLAIMED node with an owner fedID and a mesh transport, and this
leg's node must be first-run and able to reach it. `testing/gate/two_node.py` stands up a
claimed peer, but today it also peers it with the leg's node using the leg's owner
credentials, which a first-run leg does not have. A real run needs a two_node mode that
claims the peer only, opens its window with the peer's owner session
(`POST /v1/self/add-device`), exports the peer's code to the flow, and confirms the pending
code from the peer's side by API (`POST /v1/self/add-device/{link}/confirm`) while the flow
waits on this device. Until then the flow stays a draft.

**The CSD/5 model (§2.1).** `check_csd5.py` finds no law broken. It does not follow the
poll (the code keeps the last answer), the re-send loop, the claim, or what a cancel's answer
says beyond answered. Read from source and not observed on a node: every `where:` clause and
all of §3.

**Not tested here.** Any run against a 0.6 node. The camera (QrScanAction's double stands
in). NAT traversal between the two devices (edge's first contact on the opaque plane,
CIRISEdge#683).

## 6. Delta — card vs API vs CC

* **The agent hand-off.** On an agent build, setup-complete (CIRISAgent) reloads the
  runtime, which kills the session the add-device calls ride. The client runs the join, the
  session collect and the node options, THEN `POST /v1/setup/complete`, the same order the
  self-claim uses. The agent's setup-complete should not assume the node was self-claimed
  with the account's password: on this path the binding came from the other device.
* **A pickup that never answers settles as seated and not signed in**, with the stated reason (`mobile.setup_claim_timed_out`, Try again collects once more); setup then finishes and the agent's completion is its own outcome.
* **No account on this path.** The join writes the owner's account on this device, so the
  path asks no password. Signing in later is with the person's own key.
* **0.6.** The request body is `{code, label, device_class, via}`; there is no `complete`,
  no claim PIN and no held approval; the pairing code is digits and words; the node's own
  ownership by the person (`node_owner`); a cancel that tells the other device nothing; states
  `dialling`, `waiting_for_owner`, `seating`, `seated`, `cancelled`; and the progress carries the
  reason id and English of an end. There is no fed-ID resolver (a bare fedID or the short
  form), no held-for-agreement answer, and no request that survives a restart.
* **CC.** CC 3.4.5 holds: this device signs nothing that claims anything; the owner-binding and
  the occurrence are signed on the approving device. CC 3.3.6 holds: the new device becomes
  an `identity_occurrence` of the same self, not a second identity.

### Strings the 0.6 path needs

None exists in `en.json` yet; the ids of the server's own refusals do (they are the
node's English, §3.2). Proposed English, for the code writer:

| key | English |
|---|---|
| `mobile.add_device_contact_hint_6` | On your other device, open My things › Devices & keys and choose Accept new requests. It shows a code and a QR code. Scan the QR code, or paste the code here. |
| `mobile.add_device_match_title_6` | Check that this number and these words match the ones on your other device: |
| `mobile.add_device_dialling` | Reaching your other device… |
| `mobile.add_device_requested_6` | Waiting for your other device to confirm. This request runs out if it is not confirmed soon, and you can send a new one. |
| `mobile.add_device_seating` | Your other device confirmed. Adding this device… |
| `mobile.add_device_node_bound` | This device is now yours too. |
| `mobile.add_device_cancel_other_6` | Nothing is sent to your other device. If it still shows this code, deny it there. |
| `mobile.add_device_session_unavailable` | This device joined your CIRIS ID, but you are not signed in on it. If its node is not yours, that is why. If it is yours, sign in here with your key. |
| `add_device.session_not_ready` | This device isn't yours yet, so there is no sign-in to collect. |
| `add_device.session_pickup_invalid` | That sign-in can only be collected by the app that asked to join. |
| `add_device.session_collected` | This device's sign-in was already collected, or its time ran out. Sign in with your key. |
| `mobile.add_device_send_last` | The request goes to your other device on the last step, once you have answered everything else. |
| `mobile.add_device_contact_first` | Enter your CIRIS ID first. |
| `mobile.add_device_unsure` | No answer yet. Checking whether your other device received the request. |
| `mobile.add_device_cancel_unsure` | No answer to the cancel. Checking whether the request was withdrawn. |
| `mobile.add_device_cancel_still_live` | The request is still open. The cancel did not go through; you can cancel again. |
| `mobile.add_device_send_needs_code` | Paste or scan the code from your other device first. |
| `mobile.add_device_cancelled_6` | Request cancelled on this device. Your other device is not told: if it still shows the code, deny it there. |

The three `add_device.session_*` rows are new `en.json` keys, named for the ids and
worded as the server owner gave them in `error` (2026-12-04). A lost pickup ends with
`mobile.add_device_session_unavailable`, which says to sign in with the key.
`joined` on 0.6 reuses `mobile.add_device_applied`; `denied`, `expired` and `failed`
show the node's reason id through the bundle (`add_device.denied`, `.expired`,
`.unreachable`, …), then 'Send a new request'.

### Open questions

* **CIRISServer.** (1) Closed by the server owner (2026-12-04, wheel pending): the session pickup above. Closed (2026-12-04): the lost-pickup fallback (the owner's key sign-in) and the English for the three session ids. Open: the `session` member and `session_pickup` are not in the source worktree. (2) Is Share my ID's code
  (CSD-092) also a person's contact code that `target_of` reads, so the new device
  can take either; or only the code Add a device shows? (3) Should the node state
  this device's own class (`backend::host_device_class`, `src/backend.rs:157`) when
  `device_class` is absent, as 0.5 did, instead of `server`? The client will send
  it either way. (4) What does a cancel leave on the other device: its held code
  until it expires, and, if the owner confirms after, a device in `awaiting_voice`
  with no voice coming? Is `DELETE` during `seating` safe, or should the server
  refuse it? (5) `DELETE` with no join answers `{"state": ""}`; is `idle` meant?
  (6) The English for `waiting_on` and `node_owner_detail` (the card draws neither).
  (7) When do `via: contact_code` and the held-for-agreement answer return (REV19 §6,
  `SERVER_ANSWERS.md`: not stated)? Until then they are `0.6: pending (CIRISServer)`.
  (8) How long is edge's pairing window, and may the progress carry it
  (`expires_in_secs`), so the wizard can count down? (9) The owner's node denies a
  code shown while its Add a device window is closed and it has no join of its own
  (`pump`, `:430-446`), so this device ends `denied` with 'Your other device said no:
  the codes didn't match, or you declined.' though nobody declined. Can that be a
  distinct id ('not accepting new devices')?
* **Eric.** (1) Closed (2026-12-05): Cancel is one step, no sheet. (2)
  Whether Cancel is withheld from `seating` on (this card says so, §2.2).
* **CIRISConstitution.** (C1) This device puts its OWN voice of the
  `identity:occurrence` (`device_voice`, `src/add_device.rs:933`; applied by
  `accept_seat`, `:965`) with no confirm on this device. The pinned cell reads
  `identity:occurrence` attest, roles `self`, policy `two_path` / `self_roster_add`,
  `confirm: {value: true, when: always}`. The only confirm is the owner's, on the
  other device. This card treats that one confirm as covering both voices; the cell
  does not say so. (C2) This node's ownership binding is signed by the person's pen
  alone and applied here (`bind_node`, `:1017-1072`; REV20 §8a). The pinned
  `ownership:{relation}:{target_kind}:{version}` authorize cell reads roles
  `owner`, policy `cosigned` / `cosigned_act`, `confirm: if_widens`, yet its case
  list gives `cosigned_act` only for `act=group & group=affiliations`. Is one
  signature enough for a person's own node, or does CC need a cosigner? The card
  models neither row: the POST puts none (`row: null`).
