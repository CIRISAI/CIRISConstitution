# CSD-107 — Where is this file (file custody, one card from every file surface)

**CSD**: CSD-107 · **Standard**: CSD/3 (`CSD.md`) + the CSD/4 `topology:` block (`FSD/CSD4_EVALUATION.md`; CIRISServer `FSD/TOPOLOGY.md`) · **Origin**: CIRISServer#704 — "every file a person can open shows which of their devices it is on"
**Pairs with**: CSD-007 (Files — the drive, and a chat room's files panel), CSD-008 (Notes to self), CSD-091 (a file in chat, and the room's files). Each of those surfaces reaches THIS card from its row's hamburger; none builds its own.
**Flow**: `testing/flows/drafts/csd-107-file-custody.yaml` (floor `unreleased`)
**Card**: built — `ui/screens/files/FileCustodySheet.kt` (the card, `CustodyTags`), `viewmodels/FileCustodyViewModel.kt` (the states), `models/drive/Custody.kt` (the provisional wire and every rendering decision as a pure function), `FileCustodyTest` / `FileCustodyViewModelTest` / `DriveWireTest`


```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

`building`, not `testable`: the card is built and every §3 row is answered
(the route, CIRISServer#704, needs ciris-server 0.5.218), but the flow's floor
is still `unreleased`, so the matrix does not run it yet.

## 1. Mission (why)

**Every file a person can open says which of their devices it is on: here,
received by another device, not on a device (only when that device said so),
or unknown — and never "not there" when the honest answer is "can't tell".**

A person with a laptop and a phone writes a file on one and wants to know if
the other has it. Today nothing answers. The drive row says only whether the
bytes open HERE (`bytes: here | not_fetched | not_granted`, CSD-007); it cannot
say whether the phone received them.

Three limits shape what the card may say, and each is a sentence on it rather
than a silence:

* **A receipt proves delivery, not current holding.** A device that received a
  file may have evicted it since, and eviction does not retract the receipt yet.
  So "received" is a past event with a time, never "has it".
* **Small files carry no receipts before persist v52 / edge v38.** Without
  them an inline file (1 MiB or less) is `receipts_supported: false`, and
  another device's copy is **unknown**, never "not on".
* **Copies of your own and family files can't be counted, by design.** CC 5.2
  forbids a `holds_bytes` directory row for `cohort_scope: self | family`
  (the same absence CSD-027 §2 reads as load-bearing). With
  `copies_observable: false` the card says copies elsewhere can't be counted,
  and shows no number at all: the one number available (what this node can
  see) would read as "the only copy".

Serves **Contextual Integrity**: the card answers "where is my file" without
making a device roster any wider than the file's own audience.

## 2. Surface (what)

```yaml csd:surface
surface: files
screen: Files
```

One card, `FileCustodySheet` (a bottom sheet around one CardShell), reached
from the row hamburger on every file surface. It is placed on Files because
that is where most files are; the same composable and the same view model
(`FileCustodyViewModel`, one per app) serve the other two.

| surface | CSD | the entry | tag |
|---|---|---|---|
| Files (the drive, every circle) | CSD-007 | the row's receipt hamburger (`btn_receipt_<id>`) → the receipt's acts → **Where is this file** | `btn_receipt_act_where_<attestation_id>` |
| Notes to self | CSD-008 | each note carries the same receipt hamburger ItemRow gives a drive row (`btn_receipt_<id>`) → **Where is this file** | `btn_receipt_act_where_<attestation_id>` |
| A file in chat | CSD-091 | the message card's `⋮` (`card_menu_<id>`) → **Where is this file**, after the uniform ops | `mi_op_where_<attestation_id>` |
| A chat room's files | CSD-091, CSD-110 | `btn_chat_files` → the room's files panel (CSD-007 in room mode) → the row's receipt → **Where is this file** | `btn_receipt_act_where_<attestation_id>` |

**The chat entry is dormant, and says so.** The chat plane carries text only:
`POST /v1/chat/{id}/messages` refuses any other content type
(`chat.unsupported_content_type`, CIRISServer `src/contacts_chat.rs:2921` on
`main`, `:3606` on `integ/0.5.218`). The item is added to a message's menu only
when its `content_type` is not `text/*` (`isFileContentType`,
`chatCustodyTarget`), so on every row a node sends today it is absent. It
appears with the first file row, at no further client change. The uniform
`AttOp` menu is unchanged for every other card: the item is an `ExtraOp`
appended after it.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:custody_summary
    use: display-only
    type: int
    example: 2
    renders: "'On 2 of your 2 devices' — N counts devices whose holds is here or received; M is `devices_total` (else the rows listed). Any unknown device, or one counted but not listed, turns it into 'On at least 1 of your 2 devices. For 1 of them, this device has no way to know yet.' (`custodySummary`)"
    tag: text_custody_summary
    assert:
      matches: {text_custody_summary: "^On (at least )?[0-9]+ of your [0-9]+ devices"}
  - ceg: x_private:custody_device
    use: display-only
    type: "list[string]"
    example: ["Laptop", "D2…"]
    renders: "one ItemRow per `devices[]` entry: its `label`, else its `node_key_id` middle-truncated; a 'This device' chip on `this_device: true`"
    tag: "row_custody_device_*"
  - ceg: x_private:custody_holds
    use: display-only
    type: "enum[here,received,none,unknown]"
    example: "received"
    renders: "'Holds it here' / 'Received it 2026-09-30 10:11' (from `received.at`; 'Received it' with no time while `at` is null, until persist v52) / 'Not on this device' ONLY for `none` (the device said it has no copy; the server lets that override an older receipt, the client does not re-derive it) / 'Unknown' for `unknown`, a token this client does not know, and a `received` claim while `receipts_supported` is false (`custodyHolds`). When a device's `reported_at` is present: 'The device reported this at <time>' (`custody_reported_<key>`) — the `custody:ack:v1` report, CC 3.1.3.3, null until persist v53"
    tag: "custody_holds_*"
  - ceg: x_private:custody_can_open
    use: display-only
    type: bool
    example: true
    renders: "'Can open it: yes' / 'no' / 'can't tell' — `can_open: null` (e.g. on a device with no copy) is can't tell, never no"
    tag: "custody_can_open_*"
  - ceg: x_private:custody_held_here
    use: display-only
    type: bool
    example: true
    renders: "FieldRow 'Held here — Yes'; absent reads 'This node did not send this.' in the error tone"
    tag: custody_held_here
  - ceg: x_private:custody_copies
    use: display-only
    type: int
    example: 2
    renders: "FieldRow 'Copies — 2 known', ONLY when `copies_observable` is true. Otherwise (false, or not sent): 'Copies elsewhere can't be counted for your own and family files. That is by design, and it doesn't mean there is only one copy.' (`custodyCopies`)"
    tag: custody_copies
  - ceg: x_private:custody_receipts_supported
    use: display-only
    type: bool
    example: false
    renders: "when false: the footnote 'Small files (1 MiB or less) don't carry receipts yet, so another device's copy shows as unknown, not as missing.' Absent is not false: no footnote"
    tag: custody_footnote_receipts_unsupported
  - ceg: x_private:custody_author
    use: display-only
    type: string
    example: "D1"
    renders: "FieldRow 'Device that wrote it — This device. It collects the receipts, so this is the fullest answer.' (`this_device_is_author`), or '<label>. That device collects the receipts, so it has the fullest answer.' (`author_device`)"
    tag: custody_author
  - ceg: x_private:custody_why
    use: display-only
    type: "list[string]"
    example: ["custody.receipt_is_delivery_not_holding"]
    renders: "one footnote per `why[]` entry `{reason_id, detail}`: the reason id localized from the bundle, the node's `detail` under it in mono small print (`txt_files_why_detail.<id>`); with no key, the detail, else the raw id (`custodyWhyLines`)"
    tag: "txt_files_why.*"
```

**The card's own footnotes.** The receipt footnote
(`custody_footnote_receipts`, dropped when the node sends `custody.receipt_is_delivery_not_holding` itself: a receipt shows delivery, not that the device
still has it, and removing a file does not take its receipt back yet) and the
Remove footnote (`custody_footnote_remove`: when Remove arrives it will refuse
to take away the last copy of a file you haven't withdrawn).

**The next cut, shown disabled.** Under each device row, "Copy to <device>:
coming next" (`txt_custody_copy_<key>`, on a device that does not hold it
here) and "Remove from <device>: coming next" (`txt_custody_remove_<key>`, on a
device that holds or received it). Both are `testableClickable(enabled =
false)`: no click handler is registered, so `/click` is refused as it would be
for a person. This follows the existing disabled pattern
(`bindClickHandler`, CIRISClient#69). `<key>` is the device's
`node_key_id`, or `idx<n>` when the node sent none.

```yaml csd:states
populated: {tag: card_file_custody, renders: "the summary, a row per device, Held here, Copies, the footnotes, and btn_custody_close"}
empty:     {tag: custody_empty, renders: "'This node named none of your devices for this file.' — `devices_total` 0 and no rows (0.5.x). On 0.6 `devices: []` is the same tag with 'No device has said it holds this file yet.' (§3.1)"}
loading:   {tag: custody_loading, renders: "the card frame with a progress affordance; no summary and no rows"}
error:     {tag: custody_error, renders: "'Couldn't find out where this file is.' with the node's reason by id (0.6: the ids of §3.1; a 404 with a body is one of them; a 404 with no reason id is this state as a read that failed, with no reason, because every node serves the route). A device with the row and not the bytes is NOT this state: it answers 200 with its own `holds: none` and `custody.no_copy_here`, and renders as a populated card with access, size and can-open unknown (§7). A device that holds the bytes and not yet its per-epoch key (ciris-server 0.5.220, `409 drive.awaiting_key`) is NOT this state either: custody_awaiting_key, 'This file's key hasn't reached this device yet, so it can't say where the file is. It comes on its own; check again shortly.' with btn_custody_check_again, a wait in the neutral tone, never the error"}
```

### 2.1 The screen as a function of its inputs (CSD/5)

CSD/5 (`FSD/CSD5.md`) models the card as built, on a 0.6 node (edition 2) and on a
0.5.x node. The edition is the app's cached capability probe (`NodeEdition`), not a read the sheet makes on the press; the model asks it there so the gate explores both editions, and an unprobed edition uses the 0.5 reader. On edition 2 the sheet reads the answer as its own type (`FileCustodyV62`) and draws `PopulatedV62` (§3.1); every other edition draws the 0.5 card. The
press that opens this card sits on another card's screen (the receipt act of a drive
or notes row, CSD-007 and CSD-008; a chat message's menu, CSD-091); the `where` act
below is that press as far as this card is concerned, and its tag is not claimed here.

```yaml csd:inputs
reads:
  # GET /v1/federation/conformance: `"edition": 2` is a 0.6 node, no member is 0.5.x (NodeEdition.kt).
  edition:
    via: {verb: GET, path: /v1/federation/conformance}
    of: []
    carries:
      two: {type: bool, facet: data}
  # GET /v1/files/{id}/custody. 0.5: src/drive.rs (§3). 0.6: src/communities.rs
  # `file_custody_by_row` (§3.1). A 404 with no reason id is `failed`: every node serves the route. `awaiting_key` is 0.5's
  # 409 drive.awaiting_key; `refused` is any other non-2xx with an answer (the read
  # outcome `failed` is no answer at all).
  custody:
    via: {verb: GET, path: "/v1/files/{id}/custody"}
    of: []
    carries:
      kind:         {type: enum, values: [answered, awaiting_key, refused]}
      # `devices[]` has an entry.
      rows:         {type: bool, facet: data}
      # `devices_total` is above zero, whether or not the rows are listed.
      counted:      {type: bool, facet: data}
      # the one element's `holds`, as `custodyHolds` reads it.
      holds:        {type: enum, values: [here, received, none, unknown]}
      # the one element's `reported_at` is present.
      reported:     {type: bool}
      # `receipts_from_other_keys[]` has an entry.
      other_keys:   {type: bool}
      # `why[]` has an entry; an entry's detail is drawn under its id; the node itself
      # sent the id the card would otherwise add by its own footnote.
      why:          {type: bool}
      detail:       {type: bool}
      why_delivery: {type: bool}
      why_inline:   {type: bool}
      # `receipts_supported` is false (absent is not false).
      unsupported:  {type: bool}
    where:
      # Only an answer carries members.
      - "custody.kind = answered or (not custody.rows and not custody.counted and custody.holds = unknown and not custody.reported and not custody.other_keys and not custody.why and not custody.detail and not custody.why_delivery and not custody.why_inline and not custody.unsupported)"
      # A device's members are a device's.
      - "custody.rows or (custody.holds = unknown and not custody.reported)"
      # A receipt is not a claim of holding on a file that carries none.
      - "not custody.unsupported or custody.holds != received"
      # A detail and the ids the node sent are entries of `why[]`.
      - "custody.why or (not custody.detail and not custody.why_delivery and not custody.why_inline)"
      # A 0.6 node (src/communities.rs `file_custody_by_row`) sends no `devices_total`, `holds`,
      # `receipts_from_other_keys`, `why` or `receipts_supported`; `reported` is a report's `at`.
      # It has no 409 drive.awaiting_key and is not a node without the route.
      - "edition != ok or not edition.two or custody != ok or (custody.kind in [answered, refused] and custody.holds = unknown and not custody.other_keys and not custody.why and not custody.unsupported and not custody.counted)"
defs:
  answered:   "custody = ok and custody.kind = answered"
  v62:        "edition = ok and edition.two"
  summarised: "custody = ok and custody.kind = answered and (custody.rows or custody.counted)"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/files/FileCustodySheet.kt
instances:
  # The bottom sheet around the card, drawn in every state but closed.
  - {id: sheet, primitive: CardShell, present: "custody != idle", was: sheet_file_custody}
  - id: custody
    primitive: StateBlock
    of: custody
    present: "custody != idle"
    states:
      loading:          "custody = pending"
      error:            "custody = failed"
      refused:          "custody = ok and custody.kind = refused"
      waiting:          "custody = ok and custody.kind = awaiting_key"
      populated:        answered
    was: {loading: custody_loading, error: custody_error, refused: custody_error, waiting: custody_awaiting_key}
  # The card frame: its own tag is drawn only for an answer.
  - {id: card, primitive: CardShell, present: answered, was: card_file_custody}
  - id: devices
    primitive: StateBlock
    of: custody
    present: "answered and not v62"
    states:
      empty:     "not custody.rows and not custody.counted"
      populated: "custody.rows or custody.counted"
    was: {empty: custody_empty}
  # 0.6 (the Kotlin draws these with their own tags, not the 0.5 ones): what devices reported.
  - id: devices_v62
    primitive: StateBlock
    of: custody
    present: "answered and v62"
    states:
      empty:     "not custody.rows"
      populated: "custody.rows"
    was: {empty: state_custody_v62_empty}
  - {id: summary_v62, primitive: FieldRow, of: custody, present: "answered and v62 and custody.rows", was: txt_custody_v62_summary}
  - {id: device_v62, primitive: ItemRow, of: custody, per: device, present: "answered and v62 and custody.rows", was: "row_custody_v62_device_$key"}
  - {id: holds_v62, primitive: FieldRow, of: custody, per: device, present: "answered and v62 and custody.rows", was: "txt_custody_v62_state_$key"}
  - {id: reported_v62, primitive: FieldRow, of: custody, per: device, present: "answered and v62 and custody.rows and custody.reported", was: "txt_custody_v62_reported_$key"}
  - {id: foot_v62, primitive: FieldRow, of: custody, present: "answered and v62", was: txt_custody_v62_footnote}
  - {id: summary, primitive: FieldRow, of: custody, present: "summarised and not v62", was: text_custody_summary}
  - {id: device, primitive: ItemRow, of: custody, per: device, present: "answered and custody.rows and not v62", was: "row_custody_device_$key"}
  - {id: holds, primitive: FieldRow, of: custody, per: device, present: "answered and custody.rows and not v62", was: "custody_holds_$key"}
  - {id: can_open, primitive: FieldRow, of: custody, per: device, present: "answered and custody.rows and not v62", was: "custody_can_open_$key"}
  - {id: reported, primitive: FieldRow, of: custody, per: device, present: "answered and custody.rows and custody.reported and not v62", was: "custody_reported_$key"}
  - {id: author, primitive: FieldRow, of: custody, present: "answered and not v62", was: custody_author}
  - {id: held_here, primitive: FieldRow, of: custody, present: "answered and not v62", was: custody_held_here}
  - {id: copies, primitive: FieldRow, of: custody, present: "answered and not v62", was: custody_copies}
  - {id: other_keys, primitive: FieldRow, of: custody, present: "answered and custody.other_keys and not v62", was: custody_receipts_other_keys}
  - {id: why, primitive: FieldRow, of: custody, per: why, present: "answered and custody.why and not v62", was: "txt_files_why.$key"}
  - {id: why_detail, primitive: FieldRow, of: custody, per: why, present: "answered and custody.why and custody.detail and not v62", was: "txt_files_why_detail.$key"}
  - {id: foot_receipts, primitive: FieldRow, of: custody, present: "answered and not v62 and not custody.why_delivery", was: custody_footnote_receipts}
  - {id: foot_unsupported, primitive: FieldRow, of: custody, present: "answered and custody.unsupported and not custody.why_inline and not v62", was: custody_footnote_receipts_unsupported}
  - {id: foot_remove, primitive: FieldRow, of: custody, present: "answered and not v62", was: custody_footnote_remove}
  # 0.5 only. The next cut: a line of text with no handler (`testableClickable(enabled = false)`), so a
  # line and not an Action. "Copy to <device>: coming next" is drawn while the device does not
  # hold the file here; "Remove from <device>: coming next" while it holds or received it.
  - {id: copy_next, primitive: FieldRow, of: custody, per: device, present: "answered and custody.rows and custody.holds != here and not v62", was: "txt_custody_copy_$key"}
  - {id: remove_next, primitive: FieldRow, of: custody, per: device, present: "answered and custody.rows and custody.holds in [here, received] and not v62", was: "txt_custody_remove_$key"}
```

```yaml csd:acts
acts:
  # The press that starts the read, drawn on the opening card's screen (§2).
  - {id: where, effect: [{ask: edition}, {ask: custody}]}
  - {id: custody_check_again, present: "custody = ok and custody.kind = awaiting_key", effect: [{ask: custody}], was: btn_custody_check_again}
  - {id: custody_close, present: "custody != idle", effect: [{drop: [custody]}], was: btn_custody_close}
```

## 3. Contracts (who)

The route is **CIRISServer#704**: `src/drive.rs` (the handler),
`src/file_custody.rs` (the reasons), `FSD/FILE_CUSTODY.md` (the contract). It
is in ciris-server 0.5.218 (`src/drive.rs:3921`, handler `:2548`, the same
`FileQuery` as every per-file route); the floor stays `unreleased` (above).
The model cites it in its KDoc (`models/drive/Custody.kt`).
Every field is optional and parsed by hand over a `JsonObject`: a renamed or
retyped member reads as absent (then "not sent"), never as a crash.

**Doors.** #704 §1.1: the same auth and cohort handling as
`/v1/files/{id}/meta`, and the same doors as the byte read in the same order —
owner session, cohort named and membership-checked, the row through edge's
gated reader, `410 drive.withdrawn`, then persist's custody door as the
drive's viewer key. A viewer who cannot open the bytes gets the byte read's own
refusal (`drive.not_granted`, `drive.evicted`, …). No new refusal id. A device
that holds the row and not the bytes is NOT refused: it answers 200 with its own entry `holds: "none"` +
`checked_at`, `held_here: false`, and `access`, `size_bytes`, `can_open` null,
with `custody.no_copy_here` in `why`. Byte reads there still answer
`409 drive.not_fetched`, which is not this card's concern.

**A key not yet here (ciris-server 0.5.220).** Persist v53 (#969) seals a
self/family file's chunks under per-epoch keys, and a device can hold the
bytes before its key arrives. The custody door then answers through the same
`refuse_state` as the byte read: `409 drive.awaiting_key` (`src/drive.rs`).
The card renders it as `CustodyState.AwaitingKey` — a named wait
with "Check again" (`FileCustodyViewModel.checkAgain`, which re-asks the same
target), never `custody_error`. Pinned: `FileCustodyViewModelTest.aKeyNotYetHereIsAWaitWithCheckAgainNotAnError`,
`DriveWireTest.aKeyNotYetHereComesBackAsTheAwaitingKeyIdNotABare409`.

**The host rule, mirrored from the drive.** The client does not call
`GET /v1/files/{id}/meta` (CSD-007 §3: "live, not called"), so this mirrors the
per-file drive reads it does make (`readFile`): the NODE URL through `ClientDrive` (the active node, read at
call time; never `$baseUrl`, CIRISAgent#1213), the owner bearer, and the
per-file `FileQuery` every `/v1/files/{id}/…` handler takes — `cohort`
(`self | family | community`, `Cohort::parse`, `src/drive.rs:107`) and
`room_id` for family and community (`room_for`, `:373`), omitted for self
(`CustodyTarget.queryRoom`).

<!-- generated: python3 packaging/check_csd_routes.py --print CSD-107 (screen Files; heuristic) — the custody row; the other rows it prints are CSD-007's -->
| value | endpoint | owner | state |
|---|---|---|---|
| where the file is | `GET /v1/files/{id}/custody?cohort&room_id` | CIRISServer#704, released from ciris-server 0.5.218, `src/drive.rs:3921` (handler `:2548`; same auth and `FileQuery` as `/v1/files/{id}/meta`) | called — `api/DriveApi.kt:60` (`ClientDrive.readCustody` → `CIRISApiClient.readFileCustody`, query from `CIRISApiClient.fileQuery`: `cohort` always, `room_id` unless `self`), opened from `ui/screens/files/FilesScreen.kt:332` (drive), `ui/screens/files/NotesScreen.kt:138` (notes), `ui/screens/ChatScreen.kt:397` (chat); live; a 404 with no reason id is a read that failed, rendered as `custody_error`. Also opened from a chat room's files panel (CSD-091) |
| the response | `{attestation_id, cohort, room_id, tier, size_bytes\|null, at_rest_sha256, author_device, this_device_is_author, checked_at, devices_total, devices[{node_key_id, label?, this_device, can_open\|null, received{epoch,k,at\|null}\|null, holds: here\|received\|none\|unknown, checked_at (this device), reported_at\|null}], held_here, copies_known, copies_observable, announced_holders[{node_key_id,size_bytes}], access[{person_key_id,devices,via}]\|null, receipts_supported, receipts_unsupported_reason, receipts_from_other_keys[], why[{reason_id,detail}]}` | CIRISServer#704 `d1a15286`, `FSD/FILE_CUSTODY.md` §1.1 | parsed leniently by `FileCustody.fromWire`. Rendered: every device row, held here, copies (§1), the author device ("Device that wrote it", `custody_author`), the count of receipts from keys that aren't your devices (`custody_receipts_other_keys`, when > 0), every `why[]`. Read and not rendered: `announced_holders`, `access`, `tier`, `size_bytes`, `at_rest_sha256`, `checked_at` |
| a remote device saying it has no copy | `holds: "none"` + `reported_at` from `custody:ack:v1` (here\|none, live for the report window) | CC 3.1.3.3 (CIRISConstitution#130), the family `custody:{kind}` (kind `ack`) in the pinned namespace registry, an `attest` whose row is read here and never written by the client; CIRISPersist v53. On 0.6 the same rows are what the route reads (§3.1) | today only THIS device can say `none`; other devices read `unknown` with `custody.no_copy_reports_pending`. The row shows 'The device reported this at <time>' once `reported_at` arrives |
| the receipt time | `received.at` | CIRISPersist v52 | `null` until then; the row says "Received it" with no time, never a blank or an epoch |
| the drive row's hint | `GET /v1/drive` rows gain `custody: {devices_total, received_on}` (`received_on: null` for inline) | CIRISServer#704 §1.2 | **not rendered** on the drive row this cut (optional); the card is the answer. When it is, a null `received_on` is "unknown", never 0 |
| receipts for inline files | `receipts_supported: false` for files of 1 MiB or less | CIRISPersist v52 / CIRISEdge v38 | the card says unknown, never "not on" |
| copies of self and family files | `copies_observable: false` through 0.5.219; **`true` from 0.5.220** (persist v53 S2: every device files its own `custody:ack:v1`, so `custody.copies_unobservable_by_design` no longer fires) | CC 5.2 (no `holds_bytes` row below community); CC 6.1.5.3 | read off the wire, never assumed from the cohort (`custodyCopies`): a 0.5.219 node's card says they can't be counted, a 0.5.220 node's counts them |
| copy to a device / remove from a device | none yet | CIRISServer (next cut) | shown disabled, "coming next"; Remove will refuse the last copy of an unwithdrawn file |

**`why[]`: ids, localized, with the node's detail as small print.** At #704
each entry is `{reason_id, detail}` (`src/file_custody.rs`, one `msg` per id).
The client localizes `reason_id` as a key, keyed as server reason ids
already are (`custody.inline_no_receipt` is `{"custody": {"inline_no_receipt":
…}}`, like `membership.consent_required`, #137), and shows `detail` under it in
mono small print (`txt_files_why.<id>`, `txt_files_why_detail.<id>`). With no key
in the bundle it shows `detail`, else the raw id (`custodyWhyLines`). All
ten ids are in the bundle: `custody.inline_no_receipt`,
`custody.copies_unobservable_by_design`,
`custody.receipt_is_delivery_not_holding`, `custody.receipt_time_unknown`,
`custody.receipts_admitted_on_author_device`,
`custody.receipt_signer_not_your_device`, `custody.receipts_unreadable`,
`custody.commons_readable_by_holders`, `custody.no_copy_reports_pending`,
`custody.no_copy_here`. A pre-#704 bare string still parses (an
id-shaped one as the id, a sentence as the detail). The card's own receipt and
small-file footnotes are dropped when the node sent the same thing by id
(`custodyWhyHas`), so nothing is said twice.

**The author device.** Receipts are collected on the device that wrote the
file (#704 §3), so that device's view is the fullest. The card says which
device wrote it (`author_device`, by label when it is one of the listed
devices); on any other device the node sends
`custody.receipts_admitted_on_author_device`, which says why this view is
partial.

### 3.1 On 0.6 (edition 2)

Gate every line below on `"edition": 2` from `GET /v1/federation/conformance`, never
on the server's version string; a 0.5.x node has no `edition` member and keeps every
row of §3. Read from the 0.6 server source (`src/communities.rs`
`file_custody_by_row`, commit `eb88049b`; FSD `SERVER_0_6_REV17_ROUTES_STUBS.md`).
**Not yet observed on a real 0.6 node.** The route is served and **its shape is not
the 0.5 shape**: the 0.5 members below are not sent, and the client reads a 0.6 answer as its own
type.

| value | 0.6 |
|---|---|
| whether the file opens on other devices | not custody's to say. `bytes_in_row` on the file's row (`GET /v1/drive`, `GET /v1/chat/{room}/files`, `GET /v1/files/{id}/meta`) and `files_cross_devices_max_bytes` on `GET /v1/media/policy` decide the line "This file may not open on other devices yet.", which CSD-007 §3.1 draws on the file's row. This card draws no such line: it reports which devices said they hold the file, and a device that has not said so is unknown, not unable |
| where the file is | `GET /v1/files/{attestation_id}/custody`, owner session (a delegate needs `chat_read`). **No query**: the route takes neither `cohort` nor `room_id`; the row is found in whichever of the person's rooms holds it, by the row's id or its original's. The node URL, as every drive route |
| the 200 answer | `{attestation_id, sha256, size, devices[{device_key_id, state, reported, size, at, live, attestation_id}], copies_here, receipts_consulted}`. `state` is `here`, `none` or `stale`: a device's newest `custody:ack:v1` report about this file's bytes, `stale` when that report is older than its live window (CC 3.1.3.3; the answer says `live: false`, not the window); `reported` is what the report said (`here` or `none`); `size` is the byte length a `here` report carried; `at` is the report's own signed instant; `copies_here` counts the devices whose live report is `here`; `receipts_consulted` is always `false` |
| a file no device has reported | `200` with `devices: []` and `copies_here: 0`: the node says only that nothing has reported, and invents no device (CIRISPersist#1286: nothing produces the report on a file write yet, so this is every file for now) |
| what 0.6 does NOT send | `devices_total`, `this_device`, `label`, `can_open`, `received`, `holds`, `reported_at`, `author_device`, `this_device_is_author`, `held_here`, `copies_known`, `copies_observable`, `receipts_supported`, `receipts_from_other_keys`, `why[]`, `access`, `announced_holders`, `tier`, `at_rest_sha256`, `checked_at`: **0.6: pending (CIRISServer)** for each. So on 0.6 the card has no "this device" chip, no "device that wrote it", no "held here", no can-open line, no receipt line and no `why[]` |
| what the 0.6 card says | A summary, "Devices that said they hold it: N" (N is `copies_here` as sent), or "No device has said it holds this file yet." for an empty list; one row per `devices[]` entry named by its short key (`device_key_id`; the answer carries no label), with the entry's state in words ("Said it holds it", "Said it has no copy", "Its last report is too old to rely on, so it can't say now") and the report's time (`at`); one footnote, "This list is what devices have reported. A device that has not reported is not shown as lacking the file; this node does not know." **"Not on" is never drawn from `stale` or from a device missing from the list.** `none` is drawn as "Said it has no copy" because that device said so. Copy to and Remove from are not drawn: 0.6: pending (CIRISServer) |

Refusals (each a status and a reason id; a 404 **with** a body is a refusal; a
404 with no reason id is a read that failed, drawn as `custody_error`). Every id has English
in `en.json`; the wording is the node's, drawn by id (`localizedString(reasonId)`), with the node's
detail under it:

| status | reason id | when |
|---|---|---|
| 401 | `auth.owner_gate.missing_bearer`, `auth.owner_gate.invalid_session` | no session, or an expired one |
| 403 | `auth.owner_gate.not_owner`, `auth.owner_gate.node_unowned` | not the owner; a node with no responsible party |
| 503 | `auth.owner_gate.store_unavailable`, `auth.owner_gate.no_self_identity` | the node cannot tell who asks |
| 403 | `community.delegation_denied` | a delegate without `chat_read` |
| 404 | `files.not_found` | the id is in none of the person's rooms, is a row that is not a file (a file sent inside a chat message is a chat row, so it answers this), or is a row the node has no file record for |
| 409 | `files.custody_of_a_stream` | a file kept in parts (above the inline cap): "A large file is kept in parts, so there's no single list of who keeps it." |
| 501 | `files.custody_awaits_persist` | the node's directory cannot list the reports |
| 503 | `files.blob_plane_failed`, `files.custody_read_failed` | file storage or the report read failed |
| 503 | `community.undecided`, `chat.room_keys_unavailable`, `chat.store_unavailable` | reading the rooms failed |

There is no 0.6 `drive.awaiting_key`, `drive.not_granted`, `drive.withdrawn` or
`drive.evicted` on this route (its handler does not read the bytes), so
`custody_awaiting_key` is a 0.5 state. A timeout or a 5xx with no body is `failed`,
drawn as "couldn't find out", never as an empty list.

## 3a. Topology (CSD/4)

The fixture the server harness builds for this card: one person, two devices,
peered, sharing a self room, and a 24 MiB file (above the inline cap, so
receipts are supported) written on D1.

```yaml csd:topology
topology:
  roots: [{id: R, kind: key, holders: 1, custody: software_test, lifecycle: {recipe: {}, verdict: rooted}}]
  canonicals: [{id: C, holds: R, serves: [infra:serve, infra:attest]}]
  nodes: [{id: D1, dials: [C], accepts: R, announced: true}, {id: D2, dials: [C, D1], accepts: R, announced: true}]
  persons: [{id: one, owns: [D1, D2], accepts: R}]
  relations: [{rel: peered, between: [D1, D2]}, {rel: room, kind: self, person: one}, {rel: file, person: one, device: D1, size: 25165824}, {rel: custody, person: one, device: D1, file: last}]
  actor: {person: one, device: D1}
  negatives: [{check: no_wider_self_rows, person: one}]
```

**0.6.** The relation and the harness fixture below are the 0.5 route's: on a 0.6 node the route answers `devices: []` until the report is produced on a file write (CIRISPersist#1286), and the 0.6 answer has no `received`, so this fixture's "D2 received" has no 0.6 reading yet (0.6: pending (CIRISServer)).

**`custody` is a `FSD/TOPOLOGY.md` relation** (§2.5, CIRISServer#704), and
the server ships the same fixture as
`harness/native/topologies/csd-107-file-custody.yaml` (with a `name:` on the
file relation). It asserts that, from the author device D1's view,
`GET /v1/files/{last}/custody?cohort=self` names **D2 as `received`** and
reports **`devices_total == 2`**. The builder runs `no_wider_self_rows` (`selffiles.yaml`), though
TOPOLOGY.md §2.6 lists only `cannot_list_room` and `holds_no_row`: a self file
leaves no row wider than self. Realizability rule 4 holds: D2 dials D1, the
author, so the self room's body reaches it directly.

**How the checker treats it.** `packaging/check_csd_v3.py` validates a
`csd:topology` block **structurally** (`check_topology`): known layers only;
every id a layer names is declared; each relation and negative is one
TOPOLOGY.md names (both `custody` and `no_wider_self_rows` are listed from
CIRISServer v0.5.218), or one listed in
`TOPOLOGY_PENDING` with the CSD that asked for it; realizability rule 2;
and the actor on a device their person owns. It does NOT check rules 1 and 3-7
or buildability, which are the builder's. `testing/test_csd_topology.py`
plants eight breaks against this block and each fails.

## 4. Flow (how)

When the read gets no answer, or a 404 with no reason id: write a note, open its
receipt, choose **Where is this file**.

```yaml
expect:
  state: error
  visible: [sheet_file_custody, custody_error, btn_custody_close]
  absent: [card_file_custody, text_custody_summary]
```

On a node with the route, built from §3a (actor `one` on D1):

```yaml
expect:
  state: populated
  visible: [card_file_custody, text_custody_summary, custody_held_here, custody_copies, custody_author, txt_files_why.custody_receipt_is_delivery_not_holding, custody_footnote_remove]
  matches: {text_custody_summary: "^On (at least )?[0-9]+ of your [0-9]+ devices"}
  count: {of: "row_custody_device_*", eq: 2}
  text: {custody_copies: "can't be counted"}
```

Pressing a next-cut control does nothing, and `/click` on it is refused
(no handler): `txt_custody_copy_*`, `txt_custody_remove_*`.

**On a 0.6 node** (edition 2; no flow drives it yet, so it is not `testable`): open the
receipt of a file in Just me, choose **Where is this file**. The sheet draws the
summary, a row per reporting device and the one footnote of §3.1, and none of
`custody_author`, `custody_held_here`, `custody_copies`, `txt_custody_copy_*`,
`txt_custody_remove_*`. Needs a flow step and a 0.6 fixture: a file written on a 0.6 node
with a device report for it (CIRISPersist#1286).

## 5. QA plan

Spec complete and flow written (`testing/flows/drafts/csd-107-file-custody.yaml`,
floor `unreleased`). It becomes `testable` when the route is on a released
node and the populated steps run on the matrix against the §3a fixture.

**Pinned in Kotlin.** `FileCustodyTest`: the full #704 body (why objects, author, device lists), a receipt with `at: null`, the reason-id / detail / raw-id fallback, a `none` device (the only "not on", counted as known), a no-copy-here 200 (access, size and can-open null; a card, not an error), `can_open: null`, a partial
and a retyped body, the §3a actor view (D2 received, 2 of 2),
`receipts_supported: false` → unknown (never "not on") and the footnote,
counted-but-unlisted devices → "at least", `copies_observable: false` → no
count, the `why[]` id/sentence split, and the chat file test.
`FileCustodyViewModelTest`: bare 404 → a read that failed, with no reason; 404 with an id → refused
by name; the query carries cohort and room, and self names no room.
`DriveWireTest`: the call leaves for the node URL with `cohort` and `room_id`,
and the api base sees nothing. Two of those tests were shown red against a
planted break (a count shown when not observable; `received` rendered while
receipts are unsupported) before being believed.

**Not tested here.** Whether a receipt is ever retracted on eviction (it is
not, yet; the footnote says so). The chat entry on a real file row (the chat
plane carries none). Copy and Remove (not built).

## 6. Delta — card vs API vs CC

* **0.5 vs 0.6.** Same route and verb, two shapes (§3.1). The 0.6 answer is the node's
  fold of `custody:ack:v1` reports and nothing else; the 0.5 answer also folds delivery
  receipts and says who may open the file. The card does not carry the 0.5 sentences
  over to 0.6: a member 0.6 does not send is `0.6: pending (CIRISServer)`, not a default.
  Edition 2's `receipts_consulted: false` is the node saying it did not read receipts.

* **Card vs API.** Field names on CIRISServer#704 may change. The lenient
  parse and the KDoc citation are the client's side of that. `announced_holders` is parsed and not shown: the card has no sentence
  for it that isn't a guess.
* **API vs CC.** `copies_observable: false` for self and family is CC 5.2 working
  as intended, not a gap: the card must never turn it into "1 copy".
* **Card vs card.** One card from three doors. The drive's receipt and the
  notes' new receipt reach it through the same `ReceiptAct`; the chat card
  through an `ExtraOp` on the uniform menu. A fourth file surface adds a door,
  not a card.

## 7. Known gaps

* **Other devices say "none" only from persist v53.** That needs
  `custody:ack:v1` (CC 3.1.3.3) reports; without them they read `unknown` and
  the node says so (`custody.no_copy_reports_pending`).
* **Receipt times** are null until CIRISPersist v52; **inline files** carry no
  receipt at this pin (CIRISPersist#953); **eviction** does not withdraw a
  receipt yet. Each is a sentence on the card, not a silence.

**Open questions.**

1. **Which devices the 0.6 list names.** The answer carries no `this_device` and no label,
   so the 0.6 card says "devices that said they hold it", and names each
   by its short key; the answer does not say whose device it is. Who decides what the list should say about a device: CIRISServer.
2. **When a report is produced on a file write** (CIRISPersist#1286). Until then `devices`
   is empty for every file and the 0.6 card says no device has said it holds the file.
   Who decides: CIRISServer, CIRISPersist.
3. **The members 0.6 does not send** (§3.1: author device, held here, copies known,
   can open, receipts): wanted back, or retired with the 0.5 card's sentences? Who
   decides: Eric, CIRISServer.
4. **Chunked files.** `files.custody_of_a_stream` says a file above the inline cap has no
   single list; whether 0.6.0 serves one once chunked files are served (CIRISServer#896).
   Who decides: CIRISServer.
5. **The 0.6 wording** in §3.1 (the summary, the three states, the footnote) is the
   client's proposal and has no native or owner review. Who decides: Eric.
