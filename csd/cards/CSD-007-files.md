# CSD-007 — Files (the drive plane)

**CSD**: CSD-007 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: the Locked Spec, B3 ("Files holds files")
**Pairs with**: CSD-107 (Where is this file — the custody card every row's receipt opens) · CSD-008 (notes to self, the chat of one in Just me › Chats) · CSD-100 (the household whose files Family › Files lists) · `FSD/MEDIA_EDGE.md` (the renderer stack)
**Flow**: `testing/flows/drafts/csd-007-files.yaml` (staged; floor `unreleased`)

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**A person can see the files in a circle, open one, save a copy, and add one —
and every row says where its bytes are, and every opened file is what the node
said it sent.** Files holds files and nothing else: audit entries and the
memory graph are records *about* a person, not files they keep. The drive
plane (ciris-server 0.5.215+, `src/drive.rs`) serves the files.

A file whose bytes are on another device, or that this device holds no grant
for, is still listed. The row says so ("On another device", "This device
can't open it"). It is not hidden, and it is not shown as openable. Serves
**Contextual Integrity**: a file's audience is its room, and the receipt names
it.

An opened file's bytes are hashed and compared to the digest the node states
with them (CIRISServer 0.5.217, CC 5.3.2.5) before any renderer sees them. A
mismatch is **unreadable** — said as such, in the error tone, neither shown
nor saved — never an empty preview and never a failed open. Where the node
sends no digest, the sheet says nothing was verified rather than implying it
was.

Notes to self live in **Just me › Chats** (CSD-008), not in Files. The
server's model is that a note is a message in the self room, and the design's
is that a chat is a group of two; a note to self is the group of one.

## 2. Surface (what)

```yaml csd:surface
surface: files
screen: Files
```

`nav_map` derives:

- `circle_agent -> tab_files` (Just me: the self room)
- `circle_family -> tab_files` (Family: the room of the household picked in the Family hub)
- `circle_local_community -> tab_files` and `circle_global_communities -> tab_files` (every community room the person is in, grouped by room)

The same card lists a different cohort per circle (`FilesCohort`: `self`,
`family`, `community`); one view model per cohort, so one circle's files
never show in the next. **Everyone › Files** is the generic empty tab: the
drive has no room for it.

**Family › Files** lists ONE household's room: the one picked in the Family
hub's switcher (CSD-100, `HouseholdsViewModel.selectedId` — the same view
model, so the household you chose there is the one whose files you see here).
The tab shows which (`files_household`) and keeps three zeroes apart:

| the person has… | state | tag | says |
|---|---|---|---|
| no household at all | `NoRoom` | `files_no_household` | "You're not in a household yet. Form one in Family › Rules…" |
| households, none picked | `NoRoom` | `files_no_household` | "No household is picked. Choose one in Family › Rules…" |
| a household with no files | `Empty` | `files_empty` | "This household has no files yet…" |
| a household read that failed | (the households' failure) | `files_households_error` / `files_households_not_on_this_node` | the node's refusal, or that this node has no household routes |

With no room nothing is asked of the node (`FilesViewModel.refresh(null)`);
"no files" is only ever said about a room that was read.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: "file:{version}"
    use: display-only
    type: unconfirmed
    example: "unconfirmed"
    renders: "What it is: a file (rc22 retired holds_bytes:sha256:{prefix}; the row is file:{version}, CC 3.1.3.4) — This node did not send this (the LISTING carries no content hash; the opened file's digest is checked on the sheet, not here)"
    tag: receipt_dimension
    blocked_by: CIRISEdge#638
  - ceg: x_private:attesting_key_id
    use: display-only
    type: string
    example: "b3-scratch-node-o5u6o24243"
    renders: "Who sent it — b3-scrat…4243"
    tag: receipt_attester
  - ceg: x_private:cohort_scope
    use: display-only
    type: "enum[self,family,community]"
    example: "self"
    renders: "Who can see it — Just me"
    tag: receipt_scope
  - ceg: x_private:byte_state
    use: display-only
    type: "enum[here,not_fetched,not_granted,awaiting_key,unreadable,unopened]"
    example: "here"
    renders: "the row's third line: On this device / On another device / This device can't open it / Waiting for this file's key / Opened, but not readable text / Can't be opened here"
    tag: "files_row_*"
```

`bytes` is read through `ByteState.of`, and **an unknown token is never
`here`**. From 0.5.217 the token list is one word per fact across every drive
surface (`drive::BYTE_STATES`, `src/drive.rs:193-201`, CIRISServer#644):
`here`, `not_fetched`, `not_granted`, `withdrawn`, `evicted`, `seal_mismatch`.
The client names the first three, `unreadable` (the one note-only fact: the
bytes opened and are not UTF-8 text, `:2945`) as "Opened, but not readable
text", and renders the rest as "Can't be opened here" with the node's own
`detail`. From 0.5.220 (persist v53) there is also `awaiting_key`: the bytes are on this
device and its per-epoch key for them has not arrived yet. The row says
"Waiting for this file's key" (`ByteState.AWAITING_KEY`), and an open answered
`409 drive.awaiting_key` is `OpenState.AwaitingKey` — `file_awaiting_key`, a
named wait with `btn_file_check_again`, never `file_not_opened`. The key
follows on its own; asking again is the whole remedy. A 0.5.215/216 node's
`/v1/notes` says `open` for `here`; `Note.byteState` maps it.

**A note is not a file.** `/v1/drive?cohort=self` lists notes too. The client
applies the node's own predicate from `read_notes`: an unnamed `text/plain`
row in the self room is a note, and Files leaves it out
(`DriveEntry.isNote`). A named `.txt` stays a file.

```yaml csd:states
populated: {tag: files_list}
empty:     {tag: files_empty, renders: "Nothing here yet — files you add to Just me stay on your own devices (family: This household has no files yet; community: nothing has been shared in these rooms yet)"}
loading:   {tag: files_loading, renders: "the frame with a progress affordance and NO sentence"}
error:     {tag: files_error, renders: "a refusal: 'Files could not be listed' with the node's reason by its id. A read that failed (no answer, a 5xx, or a 404 with no reason id): 'This node didn't answer for these files' with Retry (`btn_files_list_retry`). Never the empty sentence, and no version of any server"}
```

### What an opened file shows (CC 5.3.2.5 and 5.3.2.6)

**First the digest (CC 5.3.2.5).** `GET /v1/files/{id}` carries
`content_digest` (lowercase hex SHA-256 of the PLAINTEXT) and
`content_digest_alg: "sha-256"` (CIRISServer `src/drive.rs:2088-2089`;
`plaintext_digest` at `:173`). `DigestCheck.of` hashes the decoded bytes
(`platform/util/Sha256.kt`, the same implementation the node code uses) and:

| the node sent | the sheet |
|---|---|
| a matching digest | opens; `file_digest_verified` says "Verified: SHA-256 2cf24dba5fb0…" |
| a digest the bytes do not hash to | **`file_unreadable`**: "Unreadable — the bytes this node sent don't match the digest it sent with them. They aren't shown or saved." No preview, no Save a copy. |
| no digest (a 0.5.215/216 node) | opens; `file_digest_not_sent` says "Not verified: this node sent no digest with the bytes. That needs ciris-server 0.5.217 or newer." |
| a digest in another algorithm | opens; `file_digest_not_sent` says which algorithm, and that this app can't check it |

The digest is over the plaintext this node opened. It is the node's word, not
a signature: a digest SIGNED into the row itself waits on CIRISEdge#638
(`src/drive.rs:170-172`), and the LISTING (`GET /v1/drive`) carries none, so
the receipt's `receipt_dimension` still says the node did not send it.

**Then the tier (CC 5.3.2.6).** The sheet never decides from the declared
`media_type`. `RenderTier.decide` works from the bytes:

1. Sniff the first 2 KB with a masked-prefix table and the `ftyp` brand.
2. Refuse a **polyglot**: a ZIP end-of-central-directory record in the last 64 KB, or bytes after PNG `IEND` or JPEG `FFD9`.
3. Require the sniffed essence to **equal** the declared one. A mismatch is a refusal, not a correction.
4. Apply the policy table.

**The policy table is the node's.** `GET /v1/media/policy` (0.5.217,
CIRISServer#643; handler `src/drive.rs:2978`, body `src/media_gate.rs:294`)
publishes `tier_a` with per-essence caps, `inline_max_bytes`,
`whole_read_max_bytes` and `renditions`. The client reads it once per Files
model and uses `MediaPolicy.RECOMMENDED.narrowedBy(node)`: the formats BOTH
tables allow, at the smaller cap. A node may narrow the recommended set (CC
5.3.2.6, `FSD/MEDIA_EDGE.md` §3) and nothing it publishes can widen this
client. Where the node has no such route (404, no id) or the read fails, the
compiled-in table stands and the sheet says so (`file_policy_builtin`). The
upload gate is the node's alone (Eric, 2026-11-09: the node supports large
files and the refusals come from it). Files › Add streams the file as
`multipart/form-data`: every field, then `size` (the exact length), then the
`file` part, read from disk as it goes (`StreamedFilePickerDialog`,
`PickedFileStream`, `writeFileStreamed`). The node seals it in chunks up to
2,560 MiB and refuses above that, or a body of another length, by name
(`drive.too_large`, `drive.declared_length_mismatch`, `drive.field_after_file`);
the screen shows the node's words. The client checks no size, shows progress
against the file's own length (`mobile.files_uploading_progress`), and can stop
an upload (`btn_files_add_cancel`). No overall time limit; a connection that
moves nothing for two minutes fails. `StreamedUploadWireTest` pins the field
order and the length on a real socket. Web has no picker yet.

**What is declared downstream is the sniffed type, never the label.** The
sheet's header and the platform's "Save a copy" get `RenderTier.typeToDeclare`
(the sniffed essence); the row's `media_type` is only ever compared against it.

| sniffed | shows | save a copy |
|---|---|---|
| `text/plain`, valid UTF-8, ≤ the cap | the text, with every bidi control shown as a mark (`⟨RLO⟩`) | yes |
| `text/plain`, not UTF-8 | "not shown", no guessed rendering | yes |
| Tier A image / audio / video | **waiting for the node's rendition**: a client renders only bytes a memory-safe encoder we control produced (MEDIA_EDGE §7); the node says `renditions: false` (CIRISServer#614) | yes |
| PDF, Tier B raw (HEIC, AVIF, WebM, MOV, Ogg, FLAC, WAV), over-cap, unknown binary | no preview | yes |
| HTML, SVG, archives, executables, scripts | refused | no if it runs code (sniffed, or by the saved name's extension) |
| mismatch or polyglot | refused, in the error tone | **no** |

Tags: `file_preview_text`, `file_not_rendered`, `file_save_blocked`,
`file_unreadable`, `file_digest_verified`, `file_digest_not_sent`,
`file_policy_builtin`.

**The receipt's acts.** Every file row's receipt offers Open and *Where is this
file* (CSD-107), its details (§2.1), then the author's act: **Withdraw**
(`dialog_file_withdraw`). The node allows it to the author only and refuses anyone
else by id; the outcome is a named line (`dialog_file_act_result`), never a silent
success. Rename, move and replace are not offered: the node refuses all three for now
(§3.2), and the receipt says so in one line (`txt_files_revision_unavailable.<id>`).
The client has no call to any of the three. In a room (the files panel
of CSD-091 and CSD-110) the receipt adds the moderation acts on the file's
AUTHOR (CSD-065: *Moderate the author*; unavailable with
"only a moderator of this room" for anyone else), a moderator's flag and clear
on the FILE (server 0.5.246, CSD-065 §2.4: `btn_file_act_flag_reported_{id}`,
`btn_file_act_flag_infohazard_{id}` behind a confirm,
`POST /v1/chat/{room}/items/{attestation_id}/flag`; `btn_file_act_clear_flag_{id}`
in one step, `POST /v1/chat/{room}/items/{item_attestation_id}/clear`; drawn for a
moderator only) and two acts drawn
unavailable with their blockers: *Take down (legal basis)* (CIRISPersist#1160)
and *Report to the room's moderators* (CIRISServer#665). An unavailable act is a
dim chip that says why when tapped (`receipt_act_unavailable`); it never acts.

**One room's files.** The same card, in room mode, is the files panel of a chat
room: it lists exactly that room (`cohort=community&room_id`) and adds into it.

**In a room (server 0.5.243).** A row a moderator of the room flagged carries
`moderation`. While `withheld` it shows "Withheld by a moderator" (`files_withheld_{id}`);
tapping it, or Reveal under its menu (`btn_file_act_reveal_{id}`), opens the
reveal confirm, and the bytes otherwise answer 403 `drive.withheld_by_moderation`.
Moving a live-flagged file answers 409 `drive.flagged_by_moderation`, by id. The
listing's `viewer_duties` settles the moderator's acts on the panel.

### 2.1 The screen as a function of its inputs (CSD/5)

The three blocks below are the Files tab in its three circles: what it holds, what
it draws from that, and what the person can do (`FSD/CSD5.md`, how-to in
`FSD/CSD5_GUIDE.md`). `packaging/check_csd5.py` walks every state they allow and
checks the thirteen laws in each; `formal/csd5/CSD007.tla` is the same model for TLC.
Where the blocks and `FilesScreen.kt` disagree, the blocks say what the screen must
do and §6 lists the difference as a code gap.

**One surface, two cards.** `files` is shared with CSD-107 (Where is this file),
whose sheet is drawn by `FileCustodySheet.kt`. This card takes the reading that they
are one screen whose parts are drawn by different files: this card models
`FilesScreen.kt`, and CSD-107 adopts for its own file. That reading is CIRISClient's
to confirm (§6, open questions).

**What the model covers, and what it leaves out.** The circle is the context:
`self` is Just me, `family` one household's room, `community` and `affiliations`
every community room the person is in. Everyone has no Files tab, so nothing is
drawn there. The listing, opening a file, its details, adding one and withdrawing one
are modelled. Rename, move and replace are **0.6: pending (CIRISServer, persist)**: the
three routes are mounted and answer 501 `files.revision_awaits_persist` to every call
(§3.2), so they are not acts on this screen. The receipt draws one line,
"Renaming, moving or replacing a file isn't available yet." (the bundle's sentence
for that id), and sends nothing. When persist has a revision form for a file row, they
come back as writes; a rename is then a supersede whose widening is `by_scope_change`,
and a move signs at a room the person picks, which can be Just me, so the gate cannot
hold either until `confirm:` grows a `when` (`CSD5.md` §4).

**The receipt's details are read, not remembered.** Opening a receipt asks
`GET /v1/files/{id}/meta` for that one row: its size, type, fingerprint (`sha256`),
when it was added and whether it is still live. While the read is out the details are
loading; a read that failed (no answer, a 5xx, a status with no reason id) says so with
a retry; a refusal is drawn by its id (404 `files.not_found`: the file is in none of the
person's rooms any more). It is one row, so there is no empty state. The row's name and
its acts do not wait for it. The
moderation acts are CSD-065's, the custody sheet CSD-107's, and the picker mode
(choosing a file for a chat message) and the room panel (CSD-091, CSD-110) are not
modelled. The screen asks its reads when it opens, so `idle` lasts only until then;
CSD/5 has no read a screen starts by itself, and the model starts them from Refresh.
The households read is the Family hub's (CSD-100); the model asks it in every
circle and draws it only in Family.

**The picker is modelled by a stand-in act.** When a chat's Attach opens this panel to
choose a file (`onPick`), the screen draws `files_pick_hint` and a tap on a row returns
it. The opener is another screen's act (CSD-091, CSD-110), so the model has a local
`picker` and an act `picker_open` that sets it. `picker_open` is NOT a control on this
screen: its derived tag `btn_files_picker_open` must never be driven by a flow, and it
exists only so the gate reaches the hint. A row tap in picker mode is not modelled.

**Two limits of the stand-in and the edition conjuncts.** In picker mode the receipt's
Open still opens the file, which the model allows, and `btn_files_picker_open` exists in no
Kotlin: a flow or atlas that enumerates acts must skip it. `withheld` and `written_nobody`
are modelled only where the edition read says 0.5, while the code draws them from the
row's `moderation` and the answer's `crossed` without reading the edition; where that
read failed on a 0.5 node the code draws them and the model does not.

**A digest mismatch is a failed read.** `failed` is "no answer, or one that could
not be read" (`CSD5.md` §1). Bytes that do not hash to the digest sent with them are
an answer that could not be read, so the sheet draws `error`, in the words
"Unreadable", and nothing from the bytes.

**The upload is a write in flight** (registry draft 4, `write_outcomes`). A file
goes up as one streamed request, so the write `add` declares `in_flight: true`: it is
`pending` from the press, and then `done` (the node answered, a refusal included) or
`failed` (no answer). The line "Uploading…" is drawn from its progress, only while
it is pending (L3). Stop (`add_cancel`) is its Stop: present only while it is
pending, one step, no confirm (L13). **What a Stop leaves.** A Stop before the last
byte leaves nothing: the node seals nothing it did not receive whole. A Stop after it
cannot recall the file; if the node kept it, it is a row of the list, which is read
again, and it is withdrawn from its receipt like any other. On 0.6 the whole file goes
in one request, so a Stop can come after the last byte (read from source, not observed).

**A write with no answer is not known.** An add or a withdraw that gets no answer, or a
5xx, is `failed`: the sheet says "No answer from the node, so it isn't known whether
{name} was added" (or "withdrawn"), and the list is read again. It is never drawn as
"it did not happen". On 0.6 the node admits the file's row before it keeps the bytes, so
a 500 `files.bytes_not_kept` or a 503 `files.blob_plane_failed` can come with the row
already in the room: that too is `failed`, and the read shows what stands.

**The number in the progress line is this device's own count** (L3; CIRISConstitution,
2026-12-02). A number drawn while a write is pending is either what the node
answered, or a count of what this device itself has sent, drawn as that: "sent",
never received, stored or delivered. Nothing about what the node holds is drawn
until the node answers. "Sent of total" (`mobile.files_uploading_progress`) is the
second kind, so it stands, and the model draws it as a Metric that counts what was
sent (`count: sent`), shown only while the write is pending. The registry text
pinned today still has the older sentence ("a number in it is drawn only from what
the node answered"); CIRISConstitution is rewording it, and the pin carries the new
words at the next re-pin. What the upload's answer says is open question 2 in §6.

**Every write here is checked against CC's table at the pinned commit**
(`packaging/model/PIN.tsv`). A file is a `file:{version}` attest, whose cell is
`confirm: if_widens` with `widens: by_scope`. Under `by_scope` a row placed at
`self`, or at the scope of the surface it is entered on, does not widen (the table's
`widens_when`, CC 4.5.13; L6). Every add on this tab places the row in the room whose
tab the person is on: Just me on Just me, the household's room on Family, a
community's room on its own group of the Communities tab. So the write's scope and
the surface it is entered on are the same circle (`scope: circle`,
`entered_at: circle`), it does not widen, and it is one step. The code adds with one
press and is right. The gate compares circles. That the row lands in the same room,
and not another room of the same circle, is this card's claim (`CSD5.md` §6).

Withdrawing is confirmed in the model, and stays a draft. On 0.6 at persist 62.0.2 a
withdraw or recant of a file row cuts the blob's bytes on the author's node (persist
`cut_if_withdrawn`), and on 0.5 the local copy is evicted unless another live row
binds the same bytes; at persist 62.0.3 the signer's copy is kept. Which of the two
a node does is what `withdraw_effect.file` says (CSD-091 §2.3.1). A confirm that
depends on a served value comes after the cut (CIRISConstitution, 2026-12-02). Until
then one boolean stands and it never under-states, so the file withdraw is confirmed
in the model on every node. That is known over-confirmation on a 62.0.3 node,
accepted for this cut. The pinned `file:{version}` withdraw cell reads `false`, so
the gate cannot hold a confirmed withdraw, and it sits in the draft block below for
exactly that reason. The sheet must say, before the press, what the node does with the
bytes as `withdraw_effect.file` says: on 0.6 `bytes_removed_except_signer` (removed from
every holder but the author's own node, which keeps its copy and shows it to no one); on
0.5 this node's copy is deleted unless another live file uses the same bytes; and the
file on the person's own disk, outside CIRIS, is untouched. It says nothing about
destruction that the node did not say. Today it says only that the others here will no longer see it
(§6: `withdraw-wording`).

```yaml csd:inputs
context: [circle]
# Everyone has no Files tab, so the card ends there on purpose (CSD/5 L14).
terminal: "circle = federation"
terminal_why: "CSD-007 section 2.1, What the model covers: Everyone has no Files tab, so nothing is drawn there and there is nothing to press"
local:
  add_result:      {type: enum, values: [none, refused, failed]}
  receipt_open:    {type: bool, lives_while: has_rows}
  # How the screen was opened: to choose a file for a chat message (`onPick`). The opener sets it, not a control
  # on this screen; the model starts it from `picker_open` only so the gate reaches the hint (see the card text).
  picker:          {type: bool}
  # The room chooser an add opens when the person is in more than one room (FilesScreen `choosingRoomFor`).
  choosing:        {type: bool, lives_while: has_rows}
reads:
  # GET /v1/federation/conformance: `"edition": 2` is a 0.6 node, no member is 0.5.x (NodeEdition.kt).
  edition:
    of: []
    carries:
      two: {type: bool, facet: data}
  # GET /v1/families, the Family hub's model (CSD-100 §3). `picked`: a household is chosen.
  households:
    of: []
    carries:
      refused: {type: bool}
      picked:  {type: bool, facet: data}
    where:
      - "not households.refused or not households.picked"
  # GET /v1/drive, served by every node. The read is `failed` when nothing readable
  # arrived: no answer, a 5xx, or a status with no reason id. A 404 with no body is one
  # of those; it is a read that failed, and no state of this screen.
  # Answers: {self_rooms, files, total}, files being file:v1 rows in rooms (observed on a
  # 0.6 node, 2026-12-02); there is no drive object.
  drive:
    of: []
    carries:
      refused: {type: bool}
      rows:    {type: bool, facet: data}
      withheld: {type: bool, facet: data}
      # A row says `bytes_in_row: false` while the policy names `files_cross_devices_max_bytes`
      # (§3.2). Either member absent, or the limit null, and this is false.
      limited:  {type: bool, facet: data}
    where:
      - "not drive.refused or not drive.rows"
      - "not drive.withheld or drive.rows"
      - "not drive.limited or drive.rows"
  # GET /v1/files/{id}. 0.5: 409 drive.awaiting_key is `waiting`; 409 drive.not_fetched,
  # 403 drive.not_granted, 413 drive.too_large_for_whole_read are refusals by id.
  # 0.6: {name, format, size, sha256, data_base64} (observed on a 0.6 node, 2026-12-02).
  file:
    of: []
    carries:
      outcome: {type: enum, values: [opened, waiting, refused]}
      digest:  {type: enum, values: [verified, not_sent]}
      # The node's media policy could not be read, so the compiled-in table decides (file_policy_builtin).
      builtin: {type: bool}
    where:
      - "file.outcome = opened or file.digest = not_sent"
      - "file.outcome = opened or not file.builtin"
  # GET /v1/files/{attestation_id}/meta: one file's row without its bytes, found in any room
  # the person is in: {attestation_id, community_id, author, name, format, size, sha256,
  # digest, status, unopened_reason, asserted_at} (§3.2). Asked when a receipt opens, so the
  # receipt says what the node holds NOW (a file withdrawn since the list was read says so).
  # One row, so it has no empty state.
  meta:
    via: {verb: GET, path: "/v1/files/{attestation_id}/meta"}
    of: []
    carries:
      refused: {type: bool}
writes:
  # One streamed request, in the room of the tab it is pressed on. Just me: POST /v1/files with
  # no room (0.6 founds the self room on the first write). A household's or a community's room:
  # POST /v1/files with that room; 0.6: POST /v1/chat/{room}/files. The row is placed at the
  # surface's own scope, so it does not widen (L6). Stop leaves nothing before the last byte
  # and cannot recall the file after it, so the declared leaves is `remain` (L13).
  add:
    sends: []
    row: {family: "file:{version}", verb: attest, scope: circle}
    entered_at: circle
    confirm: false
    in_flight: true
    stop: {by: add_cancel, leaves: remain}
    # The listing is read again after the write (FilesViewModel: refresh after writeFileStreamed),
    # and the new file is a row of it.
    observed_by: drive.rows
defs:
  on_screen: "circle != federation"
  has_room:  "circle in [self, community, affiliations] or ((households = ok and not households.refused) and households.picked)"
  listed:    "drive = ok and not drive.refused"
  has_rows:  "on_screen and has_room and listed and drive.rows"
  can_add_household: "circle = family and (households = ok and not households.refused) and households.picked"
  can_add_room:      "circle in [community, affiliations] and has_rows"
  opened:    "file = ok and file.outcome = opened"
```

`picked` stands for "a household was chosen in the hub, or there is one to fall back
to"; with none, the tab says so and asks the node nothing (`FilesViewModel.refresh(null)`).
A community tab adds only where it lists a room to add to.

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/files/FilesScreen.kt
instances:
  - id: household
    primitive: StateBlock
    of: households
    present: "circle = family"
    was: {root: files_household, empty: files_no_household, error: files_households_error, refused: files_households_not_on_this_node}
    states:
      idle:      "households = idle"
      loading:   "households = pending"
      error:     "households = failed"
      refused:   "households = ok and households.refused"
      empty:     "(households = ok and not households.refused) and not households.picked"
      populated: "(households = ok and not households.refused) and households.picked"
  - id: list
    primitive: StateBlock
    of: drive
    present: "on_screen and has_room"
    was: {root: files_list, loading: files_loading, error: files_error, refused: files_error, empty: files_empty}
    states:
      idle:             "drive = idle"
      loading:          "drive = pending"
      error:            "drive = failed"
      refused:          "drive = ok and drive.refused"
      empty:            "listed and not drive.rows"
      populated:        "listed and drive.rows"
  # The three rows below are the PICKER and the community groups; see "what the model covers".
  - {id: pick_hint, primitive: FieldRow, present: "on_screen and picker", was: files_pick_hint}
  - {id: room_header, primitive: FieldRow, per: room, present: "has_rows and circle in [community, affiliations]", was: "files_room_$roomId"}
  - {id: file_row, primitive: ItemRow, per: file, present: has_rows, was: "files_row_$attestationId"}
  # 0.5 only: a moderator withheld the row (`moderation`); a 0.6 listing carries no `moderation`.
  - {id: withheld, primitive: FieldRow, of: drive, per: file, present: "has_rows and drive.withheld and edition = ok and not edition.two", was: "files_withheld_$attestationId"}
  - {id: bytes, primitive: FieldRow, of: drive, per: file, present: has_rows}
  # "This file may not open on other devices yet.", only where the node said both things.
  - {id: other_devices, primitive: FieldRow, of: drive, per: file, present: "has_rows and drive.limited", was: "txt_files_other_devices.$attestationId"}
  - {id: receipt, primitive: ReceiptSheet, per: file, present: "has_rows and receipt_open"}
  # The receipt's details, from the meta read: size, type, fingerprint, when it was added and
  # whether it is still live. A failed read has its retry; a refusal is drawn by its id.
  - id: details
    primitive: StateBlock
    of: meta
    present: "has_rows and receipt_open"
    states:
      loading:   "meta = pending"
      error:     "meta = failed"
      refused:   "meta = ok and meta.refused"
      populated: "meta = ok and not meta.refused"
  # Rename, move and replace are not acts here: the node refuses all three (501
  # files.revision_awaits_persist, §3.2). The receipt says so in one line and calls nothing.
  - {id: revision_unavailable, primitive: FieldRow, per: file, present: "has_rows and receipt_open", was: "txt_files_revision_unavailable.$attestationId"}
  - id: file
    primitive: StateBlock
    of: file
    present: "file != idle"
    states:
      loading:   "file = pending"
      error:     "file = failed"
      refused:   "file = ok and file.outcome = refused"
      waiting:   "file = ok and file.outcome = waiting"
      populated: opened
    was: {root: sheet_file, loading: file_opening, error: [file_not_opened, file_unreadable], refused: file_too_large, waiting: file_awaiting_key}
    was_why: "the sheet drew a failed open and bytes that do not hash to the digest (file_unreadable) as two tags; both are a read that could not be used, so the model has one error state"
  - {id: digest, primitive: FieldRow, of: file, present: opened, was: [file_digest_verified, file_digest_not_sent], was_why: "the sheet drew one tag for a matching digest and another for none sent; the model has one line whose words follow file.digest"}
  - {id: policy, primitive: FieldRow, of: file, present: "opened and file.builtin", was: file_policy_builtin}
  - {id: add_status, primitive: CardShell, present: "on_screen and (add_result != none or add != idle)", was: files_add_status}
  # The progress of the write in flight: drawn only while it is pending (L3).
  - {id: uploading, primitive: FieldRow, of: add, present: "on_screen and add = pending"}
  # "Sent of total": this device's own count of the bytes it has sent, drawn as sent (L3).
  - {id: sent, primitive: Metric, of: add, count: sent, present: "on_screen and add = pending", shown: "on_screen and add = pending"}
  - id: written
    primitive: FieldRow
    present: "on_screen and add = done and add_result = none"
    was: [txt_files_add_other_devices]
    was_why: "the add's answer can carry `bytes_in_row: false`; the card then adds the line 'This file may not open on other devices yet.' under 'Added' (§3.2). The model keeps one written line and does not say which answer carries it"
  # 0.5 only: the answer may say the file reached nobody (`crossed` false, the local tier).
  # Which answer says so is not modelled; that a 0.6 node never draws it is.
  - {id: written_nobody, primitive: FieldRow, present: "on_screen and add = done and add_result = none and edition = ok and not edition.two"}
  - {id: add_refusal, primitive: FieldRow, present: "on_screen and add_result != none"}
```

```yaml csd:acts
acts:
  - {id: refresh, present: on_screen, effect: [{ask: households}, {ask: drive}, {ask: edition}]}
  # The retry a failed listing is drawn with, inside its error state.
  - {id: list_retry, present: "on_screen and has_room and drive = failed", effect: [{ask: drive}]}
  - id: add
    present: "circle = self"
    effect:
      - set: {add_result: none}
      - issue: add
        on_ok: []
        on_refused: [{set: {add_result: refused}}]
        on_fail: [{set: {add_result: failed}}, {ask: drive}]
  - id: add_household
    present: can_add_household
    effect:
      - set: {add_result: none}
      - issue: add
        on_ok: []
        on_refused: [{set: {add_result: refused}}]
        on_fail: [{set: {add_result: failed}}, {ask: drive}]
  - id: add_room
    present: can_add_room
    effect:
      - set: {add_result: none}
      - issue: add
        on_ok: []
        on_refused: [{set: {add_result: refused}}]
        on_fail: [{set: {add_result: failed}}, {ask: drive}]
  # Stands for the chat's Attach opening this panel in picker mode (CSD-091). No such control is drawn here.
  - {id: picker_open, present: "on_screen and not picker", effect: [{set: {picker: true}}]}
  # More than one room: the chooser opens first (FilesScreen `choosingRoomFor`); exactly one room is `add_room`.
  - {id: add_room_choose, present: can_add_room, effect: [{set: {choosing: true}}]}
  - id: pick_room
    per: room
    present: "has_rows and choosing"
    was: "btn_files_room_$roomId"
    effect:
      - set: {choosing: false}
      - set: {add_result: none}
      - issue: add
        on_ok: []
        on_refused: [{set: {add_result: refused}}]
        on_fail: [{set: {add_result: failed}}, {ask: drive}]
  # The Stop of the write in flight: present only while it is pending, one step (L13).
  - {id: add_cancel, present: "on_screen and add = pending", effect: [{drop: [add]}]}
  - {id: add_status_close, present: "on_screen and (add_result != none or add in [done, failed])", effect: [{drop: [add]}, {set: {add_result: none}}]}
  - {id: open, per: file, present: has_rows, effect: [{ask: file}]}
  - {id: check_again, present: "file = ok and file.outcome = waiting", effect: [{ask: file}], was: btn_file_check_again}
  - {id: close, present: "file != idle", effect: [{drop: [file]}], was: btn_file_close}
  - {id: receipt, per: file, present: has_rows, effect: [{set: {receipt_open: true}}, {ask: meta}]}
  - {id: receipt_close, present: "has_rows and receipt_open", effect: [{set: {receipt_open: false}}, {drop: [meta]}]}
  # The retry a failed details read is drawn with.
  - {id: details_retry, present: "has_rows and receipt_open and meta = failed", effect: [{ask: meta}]}
```

**Draft, not gated: the withdraw.** This fence is not a `csd:` block, so
`check_csd5.py` does not read it. The room adds that sat here are gated above. The
withdraw stays for one reason: a confirm that depends on a served value
(`withdraw_effect.file`) comes after the cut, and until then the boolean stands and
never under-states, so the withdraw is confirmed in the model (CIRISConstitution,
2026-12-02). That is known over-confirmation on a 62.0.3 node, accepted for this cut.
The pinned cell reads `false`, so the gate cannot hold it. Its result line and its
close go with it.

```yaml csd5-draft
local:
  withdraw_result: {type: enum, values: [none, answered, refused, failed]}
writes:
  # DELETE /v1/files/{id}?cohort&room_id, author only. Confirmed: it removes the bytes as
  # withdraw_effect.file says (0.6: bytes_removed_except_signer). Confirmed on
  # every node until a confirm can depend on withdraw_effect.file (after the cut): the boolean
  # stands and never under-states. The pinned cell reads false. 0.6: pending (CIRISServer).
  withdraw:      {sends: [], row: {family: "file:{version}", verb: withdraw, scope: self}, confirm: true}
acts:
  - {id: withdraw, per: file, present: "has_rows and receipt_open", effect: [{open: withdraw_sheet}]}
  - {id: act_result_close, present: "withdraw_result != none", effect: [{set: {withdraw_result: none}}], was: btn_file_act_result_close}
view:
  - {id: withdraw_result, primitive: FieldRow, present: "withdraw_result != none", was: dialog_file_act_result}
  - id: withdraw_sheet
    primitive: ConfirmSheet
    while: "has_rows and receipt_open"
    was: dialog_file_withdraw
    confirm:
      - set: {receipt_open: false}
      - issue: withdraw
        on_ok: [{set: {withdraw_result: answered}}, {ask: drive}]
        on_refused: [{set: {withdraw_result: refused}}]
        on_fail: [{set: {withdraw_result: failed}}, {ask: drive}]
```

**Old tags.** Two tags on this screen are already the derived ones
(`btn_files_add_cancel`, `btn_files_add_status_close`), and the literals the scan can
read are under `was:`. The rest are built from `FilesTags` constants, which the tag
scan cannot read (it reads only a literal at the call), so they are listed here.
Nothing is renamed with this card.

| today | derived |
|---|---|
| `files_loading` / `files_error` / `files_empty` / `files_list` | `state_files_list`, value `loading` / `error` (or `refused`) / `empty` / `populated`. A 404 with no reason id is `error`: a read that failed, with `btn_files_list_retry` |
| `files_no_household`, `files_households_*`, `files_household` | `state_files_household`, value `empty` / `error` / `refused` / `populated` |
| `files_row_<id>` | `row_files_file_row.<id>`, with `txt_files_bytes.<id>` for its third line |
| `btn_files_add`, `btn_files_refresh` | the same names; in a household or a room the add is `btn_files_add_household` / `btn_files_add_room`, one step |
| `files_add_status` | `card_files_add_status`, with `txt_files_uploading` (today the card's own text while the bytes go), `txt_files_written`, `txt_files_written_nobody`, `txt_files_add_refusal` |
| `sheet_file`, `file_opening` / `file_not_opened` / `file_unreadable` / `file_too_large` / `file_awaiting_key` | `state_files_file`, value `loading` / `error` / `error` / `refused` / `waiting` |
| `file_digest_verified` / `file_digest_not_sent`, `btn_file_check_again`, `btn_file_close` | `txt_files_digest`, `btn_files_check_again`, `btn_files_close` |
| `btn_receipt_<id>`, `btn_receipt_act_withdraw…` | `btn_files_receipt.<id>`, `btn_files_withdraw.<id>`, which opens the confirm (`dialog_file_withdraw`, under `was:`) |

## 3. Contracts (who)

**The contract a node serves today is §3.1 and §3.2.** 0.5 is retired (2026-12-05):
every node is edition 2, and the table directly below describes routes as 0.5 served
them. It stays until the card's next pass removes it; where it and §3.1 or §3.2
disagree, they win.

Sources of the table below: CIRISServer `v0.5.217` and `v0.5.218`, `src/drive.rs` and
`src/media_gate.rs`. Every drive route is the node's and every call goes to the
node URL (`ClientDrive`, read at call time; never `$baseUrl`): an agent older
than 2.12.1 does not forward them, and the node URL works on every agent
version. Rows marked "not called" are live on the node and not wired here.

| value | endpoint | owner | state |
|---|---|---|---|
| the listing: self; ONE family room; or the whole drive, which the community tab reads | `GET /v1/drive?cohort&room_id&limit&after` | CIRISServer `src/drive.rs:3006` (handler `:1656`) on v0.5.217, `:3912` (handler `:2155`) on v0.5.218 — the same contract: no `cohort` = the whole drive (every room persist admits the caller to, CIRISServer#628); `family`/`community` REQUIRE `room_id` (`room_for`, 400 `drive.family_id_required` / `drive.community_id_required`, `:379`/`:388` and `:433`/`:440`); `limit` is one budget across all rooms, self first, continued by `resume` → `after`; owner session only | called — `viewmodels/FilesViewModel.kt:134` (self: `cohort=self`), `:135` (family: `cohort=family&room_id=<household>`), `:164` (community: no cohort, every page — `cohort=community` without a room is the 400 above). A `room_id` without `family`/`community` would be dropped by the node silently, so `CIRISApiClient.readDrive` refuses it before sending |
| one file's bytes, with the plaintext digest | `GET /v1/files/{id}?cohort&room_id` | CIRISServer `src/drive.rs:3011` (handler `:2052`; `content_digest` `:2088-2089`; `Repr-Digest` on a raw read `:2136`) on v0.5.217, `:3916` (handler `:2814`) on v0.5.218. `FileQuery` (`room_from_query`): `cohort` defaults to `self` (`Cohort::parse`, `None \| Some("self")`), `room_id` is the family id or community room and is required for those; a row asked in the wrong room is 404 `drive.not_in_room`. 409 `drive.not_fetched`, 403 `drive.not_granted` are answers, not failures | called — `viewmodels/FilesViewModel.kt:205` with the ROW's own `cohort` and `room_id` as the listing named them (`CIRISApiClient.fileQuery`: `cohort` always, `room_id` unless `self`). `?room_id=` alone is asked in the self room and answered `404 drive.not_in_room`; `DriveWireTest` pins the query per cohort on both versions. The digest is checked before render |
| add a file | `POST /v1/files` | CIRISServer `src/drive.rs:3005` (handler `:1551`); refuses over `WHOLE_READ_CAP` as `drive.too_large` (`:728`); since 0.5.217 the write gate requires an RFC 6838 type whose leading bytes agree (`drive.bad_media_type` 400, `drive.format_mismatch` 415) and a filename cleaned per RFC 6266 §4.3 (`drive.bad_filename`), CIRISServer#642 | called — `viewmodels/FilesViewModel.kt:204`; the size gate runs here first, with the node's cap, and the type declared is the SNIFFED one (`FilesViewModel.typeToDeclare`): a picker that reports no type never makes the node refuse a real PNG as `octet-stream` |
| the node's render policy | `GET /v1/media/policy` | CIRISServer `src/drive.rs:3009` (handler `:2978`, body `src/media_gate.rs:294`; `inline_max_bytes` `:323`, `whole_read_max_bytes` `:324`, `renditions: false` `:325`); public, CIRISServer#643 | called — `viewmodels/FilesViewModel.kt:156`, once per model; narrows `MediaPolicy.RECOMMENDED` |
| the households, for which room Family › Files lists | `GET /v1/families` | CIRISServer `src/family_api.rs` (CSD-100 §3) | called — `viewmodels/HouseholdsViewModel.kt:136`, the shared household model |
| the contacts the household model names people from | `GET /v1/contacts` | the api base (CSD-005, CSD-100 §3) | called — `api/HouseholdsApi.kt:85`, by the shared household model; Files reads nothing from it |
| this owner's key, so the roster can say "you" | `GET /v1/setup/owned-nodes` | CIRISServer (CSD-100 §3) | called — `api/HouseholdsApi.kt:86`, by the shared household model |
| which of the person's devices the file is on | `GET /v1/files/{id}/custody?cohort&room_id` | CIRISServer v0.5.218 `src/drive.rs:3921` (handler `:2548`, the same `FileQuery`); 0.5.217 answers a bare 404 | called — `ui/screens/files/FilesScreen.kt:332`, from the row receipt's **Where is this file** act (`btn_receipt_act_where_<id>`), with the same `fileQuery`; the card is CSD-107's |
| everything about a file except its bytes, **including `content_digest`** | `GET /v1/files/{id}/meta` | CIRISServer `src/drive.rs:3017` (handler `:1872`; digest `:1917-1921`, `:1951-1952`; costs a whole read, so it is computed here and on open, never per listed row) | live, **not called** — the card opens the bytes to learn what a meta read would say |
| replace a file's bytes | `PUT /v1/files/{id}` | CIRISServer `src/drive.rs:3013` (handler `:2186`) — publishes the new row THEN withdraws the old | live, **not called** |
| fetch content from a named peer by SHA-256 | `POST /v1/federation/content/{content_id}` | CIRISServer `src/federation_surface.rs:699`, owner-gated | live — called from the network hub's Content tile (`NetworkContentViewModel`, CSD-051 §3), not from Files. CIRISServer#651's "fetch" half; the directory half is the filed gap |
| a digest signed into the row; the listing's descriptor (digest, size, renditions, placeholder) | `GET /v1/drive` rows | CIRISEdge `blocked_by: CIRISEdge#638` (`src/drive.rs:170-172`) | blocks `receipt_dimension` on the receipt; the opened file is verified without it |
| renditions (display / thumb / poster) | the ingest pipeline; `derived_from` index (V149) | CIRISServer `blocked_by: CIRISServer#614`; the node says so itself (`renditions: false`) | Tier A media waits on it, and the sheet says so |
| a file above the whole-read cap (0.5.218) | `GET /v1/files/{id}` → 413 `drive.too_large_for_whole_read` (above `WHOLE_READ_CAP`, 64 MiB) | CIRISServer (`src/drive.rs::too_large_for_whole_read`) | **0.5.218, rendered** as a named state, not an error: `OpenState.TooLarge` → `file_too_large`, "This file is too large to open on this device yet." The bytes are there and open for this viewer; the client reads files whole and has no streaming read (`?raw=1`, which the server serves with `Range`) — not built here. Pinned: `FilesViewModelTest.aFileAboveTheWholeReadCapIsNamedTooLargeNotAFailure` |
| a file whose key has not arrived (0.5.220) | `GET /v1/drive` row `bytes: "awaiting_key"`; `GET /v1/files/{id}` → 409 `drive.awaiting_key` | CIRISServer `src/drive.rs` (`BYTE_STATES`, `blob_state`: persist `ChunkKeyNotYetGranted`, edge `UnopenedReason::AwaitingKey`; `refuse_state`) | **rendered** as a named wait, not an error: the row's line "Waiting for this file's key"; the sheet `file_awaiting_key`, "Waiting for this file's key" + "Its bytes are on this device, but the key that opens them hasn't arrived yet. It comes on its own; nothing is wrong.", with `btn_file_check_again` re-opening the file. Pinned: `FilesViewModelTest.aFileWhoseKeyHasNotArrivedIsAWaitingStateAndCheckAgainOpensIt`, `DriveWireTest.aKeyNotYetHereComesBackAsTheAwaitingKeyIdNotABare409` |
| rename a file you wrote | `POST /v1/files/{id}/rename {filename}` | CIRISServer `src/drive.rs` `rename_file` | 0.5 only, and 0.5 is retired. Every node now answers 501 (§3.2); the client has no call and no control for it |
| move (or copy) a file you wrote ("going out asks": this call IS the ask) | `POST /v1/files/{id}/move {cohort, room_id?, keep_source}` | CIRISServer `move_file` | 0.5 only, and 0.5 is retired. Every node now answers 501 (§3.2); the client has no call and no control for it |
| withdraw a file you wrote | `DELETE /v1/files/{id}?cohort&room_id` | CIRISServer `withdraw_file` | **live**, called. Author only; persist then refuses every read of the bytes (CC 2.3) and holders drop it on their next pass. The confirm (`dialog_file_withdraw`) says the others in the room no longer see it |
| a moderator's takedown of a FILE by legal basis | none yet | CIRISPersist · CIRISServer | **blocked_by CIRISPersist#1160** (persist's signer check cannot authorize a fed-ID moderator); drawn as the unavailable `btn_file_act_takedown_{id}` with that reason |
| report a file to the room's moderators | none yet | CIRISServer | **blocked_by CIRISServer#665**; drawn as the unavailable `btn_file_act_report_{id}` (CSD-128 is the protected reporter channel) |
| a moderator flags a room file | `POST /v1/chat/{room}/items/{attestation_id}/flag {class?: reported\|infohazard}` | CIRISServer `src/contacts_chat.rs` (`adopt/edge-v45` `05cbe665`, for 0.5.246) | called — `api/DriveApi.kt` `moderateItem`. Behind `sheet_moderation_flag`; drawn for a holder of `moderate` only (CSD-065 §2.4). Not on a tag yet; not observed on a node |
| a moderator clears a file's live flag | `POST /v1/chat/{room}/items/{item_attestation_id}/clear` | CIRISServer, as above | called — `api/DriveApi.kt` `moderateItem`. One step, by the version that carries the flag |
| appeal a file's flag | `POST /v1/chat/{room}/items/{item_attestation_id}/reconsider {grounds}` | CIRISServer `src/contacts_chat.rs` (`adopt/edge-v45` `e9866938`, for 0.5.246) | called — `api/DriveApi.kt` `appealItem`. Behind `sheet_moderation_appeal`; offered on any flagged file, and the node names who has standing (CSD-065 §2.4). Not on a tag yet; not observed on a node |
| a reviewer rules on a file's filed appeal | `POST /v1/chat/{room}/items/{item_attestation_id}/rule {outcome}` | CIRISServer, as above | called — `api/DriveApi.kt` `appealItem`. Behind `sheet_moderation_rule`; drawn for a holder of `review` only |
| see one flagged room file | `POST /v1/chat/{room}/items/{item_attestation_id}/reveal` | CIRISServer (0.5.243) | called — `api/DriveApi.kt` `revealItem`; the viewer's own consent |

Refusals arrive as `{error: <id>, detail: <english>}`; `NodeRefusal.fromBody`
reads the id from `error` when it is dotted. The `drive.*` ids are localized.

### 3.1 On 0.6 (edition 2)

Gate every line below on `"edition": 2` from `GET /v1/federation/conformance`,
never on the server's version string; a 0.5.x node has no `edition` member and
keeps every row of §3. Observed on a real 0.6 node, 2026-12-02. As of 2026-12-02
the client does the first seven rows: `ClientDrive` (`api/DriveApi.kt`) reads the
node's edition at each call and, on edition 2, calls the 0.6 routes and maps their
answers onto the models the screen already reads (`models/drive/DriveV62.kt`), so
the view models do not branch. Each row says how. Anything else the client does not
do is a code gap in §6.

| value | 0.6 |
|---|---|
| the listing, `GET /v1/drive` | there is no drive object. The answer is `{self_rooms, files, total}`, and a file is a `file:v1` row in a room. The client reads it so (`readDriveV62`). A room's files are read with `GET /v1/chat/{room}/files` (`listRoomFilesV62`), and only its live rows are listed. 0.6 pages nothing, so asking for a next page answers an empty one without a request |
| one file, `GET /v1/files/{id}` | `name`, `format`, `size`, `sha256` and `data_base64`. The digest to check is `sha256`. The client reads it so (`readFileV62`, `V62FileBytes.toOpened`) |
| add to Just me, `POST /v1/files` with no `community_id` | founds the self room on the first write. The client sends it so: a Just me add names no room (`writeRoomFileV62` with no room), body `{name, format, data_base64}` |
| add to a room | `POST /v1/chat/{room}/files`, same body. The client sends it so (`writeRoomFileV62`) |
| which files open on other devices (the server's freeze commit; additive, absent on an older node) | `bytes_in_row: true\|false` on the answer of `POST /v1/chat/{room}/files`, on every row of `GET /v1/chat/{room}/files` and `GET /v1/drive`, on `GET /v1/files/{id}/meta` and on a message's `file`: true means the bytes travel with the row and open on every device that has the row. `files_cross_devices_max_bytes` on `GET /v1/media/policy`: a number while only such files are known to cross, null once larger files do. The client draws "This file may not open on other devices yet." on a file exactly when its `bytes_in_row` is false and the policy's member is a number (`mayNotOpenOnOtherDevices`); either member absent, or a null limit, draws nothing. The number is never compared and never shown. Drawn under the file's row in Files and in a room's files panel (`txt_files_other_devices.<id>`) and under the add's result (`txt_files_add_other_devices`). Read from the server's statement of the contract, not from a wheel and not observed. Not drawn on a chat message's file card yet (parsed on `ChatInlineFile`; CSD-091's screen) |
| a file over 1 MB | 413 `files_chunked_not_served`. The node's limit is on stored bytes (1 MiB), so a file of up to 1 MB is sent; the sentence is "Files over 1 MB can't be sent yet." (was "Files larger than 1 MB can't be sent yet."). Interim: CIRISServer#896 removes it. The bundle has the string under that id. The Files screen picks every file as a stream, so on edition 2 the client reads the file whole and sends one write; a file over the cap is refused on the device with the same id before anything is sent (`ClientDrive.writeFileStreamed`) |
| where a write lands | there is no local tier, so a write is never "only on this device". The client maps a 201 to a write that crossed (`V62FileWritten.toWritten`), so the add line says "Added" and claims no reach |
| notes, `GET /v1/notes` | `{self_rooms, notes}`, each note in the message shape (CSD-008). The client reads it so: an answer that has `self_rooms` is decoded as `V62Notes` (`readNotes`) |
| a body and a file in one message | server bug CIRISServer#922: the body is lost. Open, owner CIRISServer |
| custody, `GET /v1/files/{id}/custody` | served, in its own 0.6 shape (CSD-107 §3.1) |
| withdraw, `DELETE /v1/files/{id}` | served: no request body and no query is read; the row is found in any room the person is in and its author's withdraw is written. Answers `{withdrawn, status_attestation_id}`. Refusals: the owner gate's 401 and 403; 403 `community.delegate_may_not_author`; 403 `community.author_signer_unavailable`; 404 `files.not_found` (an id no room holds, or a row that is not a file); 403 `files.not_yours`; 404 `chat.message_not_found`; 403 `chat.not_the_author`; 502 `chat.write_failed`; 503 `chat.store_unavailable`. A 502 or 503, or no answer, is "not known" and the list is read again. The `chat.*` sentences in en.json are about messages and one is an internal sentence; a file needs its own words (code work list) The client sends it as on 0.5 (`fileAct`, with a `cohort` query the node ignores), so the call works; it is confirmed (owner's ruling, §2.1) |
| the file's row without its bytes, `GET /v1/files/{id}/meta` | served: `{attestation_id, community_id, author, name, format, size, sha256, digest, status, unopened_reason, asserted_at}`, the same member set as a row of the listing. Called when a receipt opens (§3.2) |
| rename, move, replace: `POST /v1/files/{id}/rename`, `POST /v1/files/{id}/move`, `PUT /v1/files/{id}` | answer 501 `files.revision_awaits_persist` ("Renaming, moving or replacing a file isn't available yet."). The sentence is in en.json. The receipt says so in one line and calls nothing (§3.2) |
| the bytes, refusals of `GET /v1/files/{id}` | 404 `files.not_found`; 409 `files.bytes_not_held` (the row did not open); 410 `files.withdrawn`; 404 `files.bytes_not_held` (this node holds no blob at the row's digest); 409 `files.key_not_held` (a private room's key for the file has not arrived: a named wait, like 0.5's `drive.awaiting_key`; §6: `v62-key-not-held`); 500 `files.digest_mismatch`; 503 `files.blob_plane_failed`; 409 with the wait token as the id (not dotted, so the node's own English is shown); 404 `files.not_found` also for a row that is not a file |
| a write's refusals, `POST /v1/files` | 400 `files.empty`; 413 `files_chunked_not_served`; 400 for a body that is not `{community_id?, name, format?, data_base64}` or whose base64 is bad; 500 `files.bytes_not_kept` and 503 `files.blob_plane_failed`, both AFTER the row is admitted, so the file may stand in the room; the writer's 403s (`community.delegate_may_not_author`, `community.author_signer_unavailable`); the room refusals of chat (a non-member of `community_id`). A 5xx or no answer is "not known" and the list is read again |
| the listing's refusal | 403 `drive.delegated_session` ("A delegated sign-in can't open the drive or notes.") |
| media policy, the moderation acts on a file | 0.6: pending (CIRISServer). The client asks `GET /v1/media/policy`, gets a bare 404, and shows the built-in table (`file_policy_builtin`). The moderation routes are CSD-065's and CSD-091's |

### 3.2 File management, route by route (CIRISServer e06b8e71)

Read from the server source at e06b8e71 (`src/communities.rs`, `src/rooms.rs`) and the
wheel's `routes.tsv`; not observed on a node. A refusal is `{error: <English>,
reason_id: <id>}`. **Who may call.** A read: the owner's session, or a delegate granted
`chat_read` (403 `community.delegation_denied`). A write: the owner's own session, never
a delegate (403 `community.delegate_may_not_author`), with the person's signer openable
on this node (403 `community.author_signer_unavailable`). Before either, the owner gate:
401 `auth.owner_gate.missing_bearer`, 401 `auth.owner_gate.invalid_session`, 403
`auth.owner_gate.not_owner`, 403 `auth.owner_gate.node_unowned`, 503
`auth.owner_gate.no_self_identity`, 503 `auth.owner_gate.store_unavailable`.

| route | body | answers | refusals beyond the gate | client |
|---|---|---|---|---|
| `GET /v1/files/{attestation_id}/meta` | none | 200 `{attestation_id, community_id, author, name, format, size, sha256, digest, status, unopened_reason, asserted_at}`. The id may be the row or the first row of its chain; found in any room the person is in | 404 `files.not_found` (no room of theirs holds it, or the row is not a file); 503 `chat.store_unavailable`; 503 `chat.room_keys_unavailable` | called when a receipt opens, `FilesViewModel.openDetails` (`readFileMeta`); the receipt draws status, size, type, `sha256` and the date, and says "not sent" for a member the node left out |
| `DELETE /v1/files/{attestation_id}` | none; no query is read | 200 `{withdrawn: <row>, status_attestation_id}`. The author's withdraw; the bytes are then removed as `withdraw_effect.file` says | 404 `files.not_found`; 403 `files.not_yours`; 404 `chat.message_not_found`; 403 `chat.not_the_author`; 404 `community.not_found`; 502 `chat.write_failed`; 503 `chat.store_unavailable`. A 502, a 503 or no answer is not known, and the list is read again | called (`withdrawFile`), behind the confirm |
| `PUT /v1/files/{attestation_id}` (replace) | any | **501 `files.revision_awaits_persist`**, always, before the gate and the body are read | none other | **0.6: pending (CIRISServer, persist).** Not called, and not to be |
| `POST /v1/files/{attestation_id}/rename` | any | **501 `files.revision_awaits_persist`**, always | none other | **0.6: pending (CIRISServer, persist).** Not called, and not to be |
| `POST /v1/files/{attestation_id}/move` | any | **501 `files.revision_awaits_persist`**, always | none other | **0.6: pending (CIRISServer, persist).** Not called, and not to be |
| `GET /v1/chat/{community_id}/files/{attestation_id}` | none | 200 `{attestation_id, community_id, name, format, size, sha256, data_base64}`: the bytes of a file row of that room | 404 `community.not_found` (not a member of that room); 404 `files.not_found`; 409 `files.bytes_not_held`; 410 `files.withdrawn`; and the byte refusals of the row above in §3.1 | not called, and not needed: `GET /v1/files/{id}` finds the row's room and answers through this same handler (`read_file_by_row` calls `download_file`), so the body and the refusals are the same |

The server's own comment gives the reason for the three 501s: a `file:v1` row names its
file once, and persist 62's room content has no rename or replace form for a file row.
Whether and when it gets one is the server's and persist's to say (open question 11).

The rows after the withdraw in §3.1 were read from the server source at eb88049b and not observed on a node. English for every id above is in en.json except `files.key_not_held` and `files.digest_mismatch` (open question 10).

## 4. Flow (how)

Sign in on a ≥0.5.217 node as its owner; open **Just me › Files**.

```yaml
expect:
  state: populated
  count: {of: "files_row_*", min: 1}
  visible: [files_list, btn_files_add, btn_files_refresh]
```

Open a file by clicking `files_row_<id>`.

```yaml
expect:
  visible: [sheet_file, file_digest_verified, btn_file_save_copy, btn_file_close]
```

A text file shows `file_preview_text`. On a 0.5.215/216 node the sheet shows
`file_digest_not_sent` instead of `file_digest_verified`, and `file_policy_builtin`.
Open its receipt with `btn_receipt_<id>`:

```yaml
expect:
  visible: [sheet_receipt, receipt_attester, receipt_scope, receipt_dimension, btn_receipt_close]
  text: {receipt_dimension: "did not send"}
```

The receipt then reads the file's details: `state_files_details__loading`, then
`state_files_details__populated` (or `__error` with `btn_files_details_retry`, or
`__refused`), and it carries `txt_files_revision_unavailable.<id>`. There is no
`btn_file_act_rename_<id>` and no `btn_file_act_move_<id>`. These steps are not in
the flow file yet, and have not run on a node.

**Family › Files**, in a household: `files_household` names it, and the list
is that room's (`GET /v1/drive?cohort=family&room_id=<household>`).

```yaml
expect:
  visible: [files_household]
  any_of: [files_list, files_empty]
```

With no household picked: `files_no_household`, and no `files_empty`.

## 5. QA plan

**Verified live** (desktop, ciris-server 0.5.215): empty state, listing,
opening a text file with preview, the receipt, writing a note from the UI and
reading it back from `/v1/notes`. Tests pin that notes are not listed as files
and that a note's `open` token reads as `here`.

**Verified by test, not live**: the digest
check (`DigestCheckTest`: the FIPS vectors, the wire shape, a mismatch is
`Unreadable`, no digest is `NotSent`), the policy read (`FilesViewModelTest`,
`RenderTierTest`: one read per model, narrows and never widens, the node's cap
gates the upload, a 404 leaves the built-in table with its reason), the family
room (`FilesViewModelTest`: no room asks nothing; the room is on the line; an
add goes there), and that every drive call reaches the node's socket while an
agent at the api base sees none of it (`DriveWireTest`, two real sockets).

**The receipt's details and the removed acts (2026-12-05): built, unit-tested, not
run.** `FilesViewModelTest` pins the details read (loading, shown, refused by id with
no retry, failed with a retry that asks again, and that an answer for a receipt that
has closed or moved on is not drawn); `DriveV62Test` pins the `/meta` row's members;
`DriveWireTest` pins that the call goes to the node. Rename and Move are gone from the
receipt, the view model and the API. None of it has been compiled by its author or run
on a node, on any platform.

**CSD/5 (§2.1): what is read from source and what was observed.** The `where:`
clauses are read from the 0.5 server source §3 cites. The 0.6 shapes in §3.1 were
observed on a real 0.6 node on 2026-12-02; nothing else in §2.1 was. `check_csd5.py`
walks the states of §2.1 and the thirteen laws hold in each (the count is in the
header of `formal/csd5/CSD007.tla` and in `formal/csd5/README.md`). TLC has not run on
the regenerated module yet: that is CI's `csd5 (TLC)`. The model is the card's ruling: §6 lists the places the
code does not draw it yet.

**Not tested here.** The native file picker (a platform dialog, not drivable
over `/act`). Upload was exercised through the view model and `POST /v1/files`
directly. Also untested: community rooms, since no community room existed on
the scratch node, and the not-fetched / not-granted states, which need a
second device (view-model tests cover them). A 0.5.217 node has not been run
against this build; the digest and policy behaviour is asserted against the
handler source cited in §3.

## 6. Delta — card vs code, and open questions

The card cites the model; it does not restate it. `packaging/check_csd_model.py`
holds these lines to the pinned `transitions.json` and `STATE_TABLE.tsv`.

```yaml csd:model
- act: 'file:{version} attest'
  roles: 'self'
  policy: 'selfAct'
  confirm: 'true'
- act: 'file:{version} withdraw'
  confirm: 'false'
- var: blob.delivery
  states: 'inline chunked'
  code: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/api/DriveApi.kt
  code.inline: 'suspend fun writeFile\('
  code.chunked: 'suspend fun writeFileStreamed\('
```

`chunked` is the model's state for a file above the inline cap. 0.6 does not
serve it yet (413 `files_chunked_not_served`, §3.1). On edition 2 the client does
not send one: `writeFileStreamed` refuses a file over the cap on the device with
that id. On a 0.5.x node it still sends in chunks.

Every place the code does not do what this card says. Each entry is checked
against the tree by `packaging/check_csd_code_gaps.py`, and is deleted in the
commit that closes it.

```yaml csd:code_gaps
- id: v62-key-not-held
  card: 'on edition 2 a 409 files.key_not_held on open is the same named wait as 0.5''s drive.awaiting_key: the sheet says the key has not arrived and offers Check again'
  code: 'FilesViewModel recognises only drive.awaiting_key, so a 0.6 key_not_held is a refusal drawn as an error with no sentence'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/**/*.kt
  open_until: 'files\.key_not_held'
- id: refusal-drawn-as-not-opened
  card: 'a refusal by id (0.5 drive.not_fetched, drive.not_granted, drive.not_in_room; 0.6 files.withdrawn, files.bytes_not_held, files.not_found, files.digest_mismatch) is the `refused` state, in the node''s words, apart from a failed read; only drive.too_large_for_whole_read is file_too_large'
  code: 'every refusal but too-large is OpenState.NotOpened, drawn under file_not_opened, the tag of a read with no answer'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/FilesViewModel.kt
  open_while: 'else -> OpenState\.NotOpened\(entry, e, e\.detail \?: entry\.detail\)'
- id: second-add-loses-first
  card: 'a second Add while one is going up is its own write: each start has its own progress, Stop and outcome drawn (CIRISConstitution, 2026-12-02)'
  code: 'FilesViewModel holds one AddState and one addJob; a second addStream overwrites both, so the first upload runs on with no line, no Stop and no outcome drawn'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/FilesViewModel.kt
  open_while: 'private var addJob: kotlinx\.coroutines\.Job\? = null'
- id: withdraw-wording
  card: 'the withdraw confirm says what the node does with the bytes, following withdraw_effect.file: on 0.6 they are removed from every holder but the author''s own node, which keeps its copy and shows it to no one; on 0.5 this node''s copy is deleted unless another live file uses the same bytes; and the file on the person''s own disk, outside CIRIS, is untouched'
  code: 'files_withdraw_explain says only "The others here will no longer see it."'
  where: client/shared/src/desktopMain/resources/localization/en.json
  open_while: '"files_withdraw_explain": "Withdraw \{name\}\? The others here will no longer see it\."'
```

**Open questions.**

10. **Two refusal ids with no English.** `files.key_not_held` and `files.digest_mismatch`
    are sent by 0.6 and have no sentence in en.json. The first is a wait, the second is
    a node fault. Owner: CIRISClient (the sentences), CIRISServer (the ids).

11. **Rename, move and replace a file.** Eric's ruling (2026-12-05): file management is
    critical. On the candidate (e06b8e71) the three routes answer 501
    `files.revision_awaits_persist`, so nothing on the client can make them work.
    Asked: which persist release gives a file row a revision form, and what the three
    routes then take and answer. **Answered by CIRISServer, 2026-12-06:** no persist
    release is planned for it. The three controls stay out of the receipt, which says
    in one line that they are not available, and a rename is not to be emulated as an
    upload and a withdraw (a new row is a different file to everyone who holds the old
    one). Still open: when. Who decides: CIRISServer and CIRISPersist.

1. **Two cards on one surface.** This card models `FilesScreen.kt` and leaves
   `FileCustodySheet.kt` to CSD-107. Who decides: CIRISClient (Eric), before CSD-107
   adopts.
2. **What an upload's answer says.** Draft 4 gives a write three outcomes and no
   content. An upload's answer says more, and the screen draws it: on 0.5, `crossed`
   false is a file that reached nobody, and `excluded` names the people it did not
   reach. A write's answer carrying members that `done` branches on comes after the
   cut (CIRISConstitution, 2026-12-02). Until then the model draws one answered line
   and bounds where "reached nobody" may be drawn (never on a 0.6 node). Open; owner:
   CIRISConstitution.
3. **Tags the scan cannot see.** `check_csd5.py` reads a tag only where it is a
   literal at the call, so the `FilesTags` constants cannot be named under `was:`.
   Who decides: CIRISClient (the checker), or the rename that inlines them.
4. **What a body and a file together become on 0.6.** CIRISServer#922: a message
   with a body and a file loses the body. Owner: CIRISServer. It is the chat's
   (CSD-091) to draw, and named here because the file plane is where it lands.
5. **What a withdraw does to the bytes.** On 0.5 the local copy is evicted unless
   another live row binds the same bytes. On 0.6 the node says
   `withdraw_effect.file: bytes_removed_except_signer`: every holder but the signer
   removes them, and the signer's own copy is kept and served to nobody. The withdraw
   stays confirmed (owner's ruling); only the words follow the node. The sheet's
   wording is `withdraw-wording` in §6.
6. **The withdraw's confirm.** The room adds are closed and gated. A confirm that
   depends on a served value comes after the cut (CIRISConstitution, 2026-12-02);
   until then the file withdraw is confirmed in the model on every node, which
   over-confirms on 62.0.3 and is accepted for this cut. It stays in the draft block
   because the pinned cell reads `false`. Open; owner: CIRISConstitution.
7. **Rename and move.** A rename is a supersede (`by_scope_change`). A decidable arm
   for it comes after the cut (CIRISConstitution, 2026-12-02); until then the gate
   reads the boolean, so a rename would be confirmed in the model. Move signs at a
   room the person picks, which can be Just me, and still waits on
   `confirm: {value, when}` (`CSD5.md` §4). Neither is modelled yet. Owner: CIRISClient.
8. **Whose number the progress is. Closed** (CIRISConstitution, 2026-12-02): L3
   admits this device's own count of what it has sent, drawn as sent. "Sent of total"
   stands (§2.1).
9. **A second Add while one is going up.** Decided once means no second
   confirmation; the same write may be started again while one is pending, and each
   start is its own press with its own outcome (CIRISConstitution, 2026-12-02). The
   code does not do that: it keeps one status and one job, so the first upload runs
   on with no line, no Stop and no outcome drawn (§6: `second-add-loses-first`). What
   the model still cannot see: it keeps one outcome for the write `add`, so once a
   second start is pressed the first one's progress, Stop and outcome are not
   followed (`CSD5.md` §6). Owner: CIRISClient.
