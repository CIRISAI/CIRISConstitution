# CSD-005 — People (the Contacts surface, rebuilt on the primitives)

**CSD**: CSD-005 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: the Locked Spec, wave 0
**Flow**: `testing/flows/csd-005-people.yaml` (floor `>=0.5.225`)
**Reads with**: CSD-006 (the receipt it opens), CSD-091 (the chat a row opens), CSD-092 (the code card in its header), CSD-104 (the key check a row offers; blocked on CIRISServer#683)

```yaml csd:stage
stage: testable
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**A person can see who they have consented to exchange messages with, add
someone by their code, and open the receipt on any of them — and the screen
says honestly when the node cannot answer.** The screen is wave 0's proof that
the nine primitives express a real surface: a list, an empty state, a loading
state, and an error state for a read that failed, which is never drawn as an
empty list. Serves **Contextual Integrity**: on 0.5 a contact is a
`consent:replication:v1` grant, and its receipt says so. On 0.6 a contact is an entry
in this node's own directory, signed by no one, and its receipt says that.

**Adding someone takes their contact code, pasted or scanned.** The input a person
shares is their contact code (CSD-092, CC 2.6.8). **On 0.5** (0.5.218), a v3 code that
names their devices resolves with no directory, so a stranger across a table is
addable; a fed-ID also works when this node's directory already knows them; a node
code does not, because a node cannot consent: the node refuses it as
`contacts.unresolvable`, and the card turns that into "That isn't a person's code" and
points at the contact code. **On 0.6** the add takes a person's contact code or a node
code (V4), both day one; a bare federation ID is refused, known to this node or not
(404 `contacts.unknown_fed_id`, with a body), and so is any code that is not V4. Paste
is always present. The QR scan is an extra way to fill the same field, never the
only one.

## 2. Surface (what)

```yaml csd:surface
surface: contacts
screen: Contacts
```

**Contacts is placed on People in every circle, and is the whole tab in two of
them.** `CirclesNav.placements` puts `NavSurface.Contacts` on `Tab.PEOPLE` for
`ALL` circles. In Just me and Everyone it is the only card there, so `nav_map`
derives `circle_<circle> -> tab_people` and the shell shows it directly. In
Family, Local community and Communities and affiliations it is one card among siblings
— the household roster (`HouseholdMembers`, CSD-101), the community and
affiliation rosters (`CommunityRoster` / `AffiliationsRoster`, CSD-103) and, in
Communities and affiliations, `Users` — so the tab is a list and the chain is
`circle_<circle> -> tab_people -> nav_epistemic_contacts` (`docs/atlas.json`
predates the rosters and shows the two-hop chain). The visible title is
"People"; the screen class, the nav id and every `contacts_*` tag keep the
Contacts name.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: "consent:{kind}"
    bind: {kind: replication}
    use: display-only
    type: string
    example: "consent:replication:v1"
    renders: "What it is — on 0.6 a contact is an entry kept on this device, not a consent grant, so this row reads 'A contact kept on this device only. Nothing was signed.' (en mobile.receipt_contact_local) and names no consent (§3.1)"
    tag: receipt_dimension
  - ceg: x_private:subject_key_ids
    use: display-only
    type: "list[string]"
    example: ["wa-peer-4a19c2"]
    renders: "Who it is about — wa-peer-4…19c2"
    tag: receipt_subject
  - ceg: x_private:attesting_key_id
    use: display-only
    type: string
    example: "wa-self-88b1"
    renders: "Who sent it — the granting key off the wire (GET /v1/contacts carries grant_receipt since 0.5.217), glossed 'The person who consented' because since 0.5.211 that is the owner's fed-ID, not this node. On a node that sends no grant: 'This was not provided.' — never 'this node' by rule"
    tag: receipt_attester
  - ceg: x_private:cohort_scope
    use: display-only
    type: string
    example: "federation"
    renders: "Who can see it — the grant's cohort_scope off the wire, folded to a circle. It is the consent AUDIENCE the person chose (peer.rs::add_contact, default federation), NOT a constant CC 3.3.7 fixes, so a grant-less row says 'This was not provided.' rather than 'Everyone' by rule. What you send each other is not public either way."
    tag: receipt_scope
  - ceg: x_private:trust_state
    use: display-only
    type: "enum[trusted,untrusted,blocked,unknown]"
    example: "trusted"
    renders: "a chip on the row naming this node's stance on the contact's KEY: Key accepted / Key not accepted / Blocked / Key not decided — never 'trusted', because a contact is not a trust edge (CC, 2026-11-27); tagged per row (PeopleTags.rowTrust) so the state is readable without opening the receipt"
    tag: "contacts_row_trust_*"
  - ceg: x_private:contact_input
    use: emit
    type: string
    example: "CIRIS-V3-AB12-CD34-…"
    renders: "the one Add contact field, labelled for a contact code; a fed-ID is also accepted. Scanning fills this same field and does NOT submit: adding someone writes a consent grant (CC 3.3.7), so the person sees what they scanned before they grant it"
    tag: input_contacts_add_key
  - ceg: x_private:contact_add_outcome
    use: display-only
    type: "enum[added,already,pending,refused]"
    example: "already"
    renders: "'Added {who}.' on a fresh grant; 'Already in your contacts.' when the node returns freshly_emitted: false (the same person twice is a no-op, not an error); 'pending' on ANY 2xx that carries a reason_id (202 contacts.awaiting_key_body: a v3 code names a key this node does not hold yet; also contacts.unreachable / contacts.awaiting_consent) — nothing was written, the card's line (contacts_add_pending) says {who} is not a contact yet and offers no Open chat, and the code becomes a pending row (CIRISClient#188); the refusal block otherwise"
    tag: contacts_add_already
  - ceg: x_private:pending_contact
    use: display-only
    type: string
    example: "bob-x"
    renders: "a row of its own ABOVE the contacts, never a contact row: 'Waiting for {who}'s key' ({who} is the fed_id the 202 resolved, else the key it named), the node's sentence for the not-yet under it by reason_id, and a status line (contacts_pending_status_*: 'Asked {count} time(s); asks again on its own' / 'Stopped asking for now' / 'Not added: {why}' after a refusal by id). No receipt — no grant was signed — and no Chat chip: POST /v1/chat to a non-contact is chat.not_a_contact. Try again (btn_contacts_pending_retry_*) asks now; Forget (btn_contacts_pending_forget_*) drops the code and changes nothing on the node. The code is POSTed again on a bounded backoff (2 s doubling to 60 s, 20 asks, then it waits for a refresh) until the node answers without a reason_id, the key turns up in GET /v1/contacts on its own (ciris-server 0.5.231 completes it itself), or the node refuses"
    tag: "contacts_pending_*"
  - ceg: x_private:contact_reach
    use: display-only
    type: "enum[connected,sent,waiting_to_reach]"
    example: "waiting_to_reach"
    renders: "under a contact's name, from `reach` on the row and never inferred from `mutual` or a route: nothing on `connected`; 'Sent: waiting for them to answer' on `sent`; 'Waiting to reach them' on `waiting_to_reach`. A row that says either of the last two never says delivered, and a word the client does not know renders as `waiting_to_reach`"
    tag: "contacts_reach_*"
  - ceg: x_private:contact_stale
    use: display-only
    type: "enum[stale,not_stale]"
    example: "stale"
    renders: "'Not heard from since {date}' from `last_heard_at` when `stale` is true, with the removal this card already offers. Only a label: someone away and someone who reinstalled and came back as a new person look the same here, so it says neither, and the row stays. `last_heard_at: null` is not stale"
    tag: "contacts_stale_*"
  - ceg: x_private:pair_room_invitation
    use: display-only
    type: string
    example: "chat:pair:v1:3f…"
    renders: "ciris-server 0.5.218 (CIRISServer#706): a two-person room opens by invitation, and the invitation waits in `GET /v1/self/invites` (`is_pair_room: true`). It is shown on the row of the contact it comes from — matched by the invitation's `group_id`, which IS that contact's `chat_community_id`, never by `proposer_key_id` (the other person's NODE); on 0.6 by `chat_with`, the person's key, because the 0.6 row names no room id — as the flag 'Wants to talk with you', with Accept and Decline in place of the Chat chip. Tapping the row or the receipt's Chat goes to the accept confirm too, because opening the chat IS accepting it. An invitation from someone who is not a contact is not shown here (a room with a non-contact cannot carry a message, `chat.not_a_contact`); a household's or community's invitation is CSD-106's inbox"
    tag: "contacts_chat_invite_*"
  - ceg: x_private:pair_room_answer
    use: emit
    type: "enum[accept,decline]"
    example: "accept"
    renders: "each behind the shared ConfirmSheet with three facts. Accept: From (their key) · Who can read it ('You and {who}, and nobody else') · Who signs ('You. Your answer is signed for you and sent back to them.'), then the chat opens — `POST /v1/chat` accepts the held invitation from that contact (CSD-091) and the room reads 'Joining the conversation with {who}' until both devices have caught up. Decline: From · What changes ('This invitation closes. {who} can invite you again.') · Who signs ('You. The decline is signed with your own key.'), then `POST /v1/self/invites/{proposal_id}/decline`; a refusal is shown by its id (`contacts_chat_decline_refusal`) and the invitation stays"
    tag: "btn_contacts_chat_accept_*"
```

**The receipt renders all five facts every time, and reads all five off the
wire.** Since ciris-server 0.5.217, `GET /v1/contacts` attaches
`grant_receipt` per row (`src/contacts_chat.rs:1704-1712`; built at
`src/peer.rs:1524-1559`)
carrying `attestation_id`, `attesting_key_id`, `dimension`, `subject_key_ids`,
`cohort_scope`, `for_key_id`, `consent_prefixes`, `asserted_at`, `valid_until`
and `row_expires_at`; the row's key is `grant`, `null` when the node holds no
readable receipt. `models/federation/Contact.kt` decodes it as `ContactGrant`
and `ui/screens/PeopleSupport.kt::contactReceipt` reads every fact from it:
`subject_key_ids` → who it is about, `attesting_key_id` → who sent it,
`cohort_scope` → who can see it, `dimension` → what it is, `consent_prefixes`
→ the rule it follows, `for_key_id` → which of my agents it is for
(`PeopleSupportTest.aContactReceiptWithTheGrantEnvelopeFillsAllFiveFactsFromTheWire`:
`wireFacts == 5`).

**A grant-less row says "not sent", never a guessed value.** Against a node
older than 0.5.217, or a `grant: null` row, the subject is the row's own key
(wire); on 0.5 the dimension is `ByRule` — a contact IS a `consent:replication:v1`
grant (CC 3.3.7) and the route serves nothing else (on 0.6 see §3.1: no consent is named); and the attester, the scope
and the rule are `NotSent`. The scope is not `ByRule`: the grant's
`cohort_scope` is the consent audience the person chose
(`peer.rs::add_contact`: `audience … unwrap_or(FEDERATION)`), so a grant-less
row cannot know it (`aContactReceiptWithoutAGrantSaysWhatItKnowsAndWhatItDoesNot`).
A member the grant carries but leaves empty is likewise `NotSent`.

**Add contact is reachable whatever the list holds.** The header carries a
LABELLED action, `btn_contacts_add_open` ("Add contact", with the invite
glyph), in browse mode on every list — empty, populated, or holding only
pending rows. It toggles the add card. Over a list the node answered empty and
that is not searched, the card opens by itself as well, beside the empty state
(the flows depend on the card); over a populated list the header action is what
opens it. A read that failed, was refused or is still out opens nothing: nothing
is known about the list then. The populated list is the common case: the canonical shows up as
a contact on every trace-sending node (CIRISServer#775). The card stays up
while the last add's outcome is showing, so a first add from the forced card
does not vanish with its "Open chat" the moment the list stops being empty.

```yaml csd:states
populated: {tag: contacts_list}
empty:     {tag: contacts_empty, renders: "No contacts yet (or: No contacts match “q”), drawn for every list the node answered empty (L3: an answered empty is drawn as empty, never as nothing). Over an empty, unsearched list the add card (card_contacts_add) is drawn BESIDE it, under it, because that list has exactly one useful next move; a list holding only pending rows is populated, not empty"}
loading:   {tag: contacts_loading, renders: "the frame with a progress affordance and NO sentence"}
error:     {tag: contacts_error, renders: "a read that failed (no answer, a 5xx, or a 404 with no reason id): 'This node didn't answer for your contacts' with Retry (btn_contacts_list_retry). A refusal: the node's reason by its id. Never the empty state, never the add card by itself, and no version of any server"}
```

`error` and `empty` cannot look alike: `StateBlock` gives error the `danger`
tone, the `error` glyph, a hairline box and an uppercase label, and empty the
`mute` tone with none of those (`PrimitiveRulesTest.errorNeverLooksLikeEmpty`).

### 2.1 The screen as a function of its inputs (CSD/5)

The three blocks below are the People list in browse mode: what it holds, what it
draws from that, and what the person can do (`FSD/CSD5.md`, how-to in
`FSD/CSD5_GUIDE.md`). `packaging/check_csd5.py` walks every state they allow and
checks the thirteen laws in each; `formal/csd5/CSD005.tla` is the same model for TLC.
Where the blocks and `ContactsScreen.kt` disagree, the blocks say what the screen
must do and §6 lists the difference as a code gap.

**One surface, four cards.** `contacts` is shared with CSD-006 (the receipt),
CSD-092 (the code card in the header) and CSD-109 (the requests above the list).
This card takes the reading that they are one screen whose parts are drawn by
different files: this card models `ContactsScreen.kt`, CSD-092 owns
`ContactCodeCard.kt` and CSD-109 owns `ContactRequestsSection.kt`, and each adopts
for its own file. While the share-code card is open it replaces this body, so the
model is the body with that card closed. That reading is CIRISClient's to confirm
(§6, open questions). Picker mode (Delegations choosing a peer) reads another route
and is not modelled.

**What the model leaves out.** Search filters the held answer and asks nothing, so
it is an untracked field. "Added", "already a contact" and "waiting for their key"
are three words for one answered write (§6 item 2), and the add card's refusal is one
line for every refusal id. The device code is a second kind of answer to the same write: the
node answers 200 with `kind: node` when the code names a device and no person (§3.1).
The card then draws "That is a device's code, not a person's. Ask them for their contact
code: People → Share my code." (`mobile.contacts_add_device_code`,
`txt_contacts_add_device_code`), in the plain tone, with Close and with no "Open chat":
there is no person to open one with. It is an answer and never a refusal: the node did
record the device, and the list is read again. The write declares both kinds
(`answers: [user, node]`), so the model reaches `add_result = device_code` by the `node`
answer and draws that line as its own instance. A refused add and an add with no answer are two lines with
two tags, each with its Close; editing the code, Close and leaving the screen all let
go of the line. A held code (CIRISClient#188) is a code the view model
holds, not a row the node sent: the model draws it from the `held` member of the
contacts answer, as the code does (a list of only held codes is not empty), and
leaves out its timing, the bounded backoff (2 s doubling to 60 s, 20 asks;
`CSD5.md` §6 item 1), and what Try again sends (the code the person already pasted,
which no field here shows). The three small lines a row can carry under its name
(how far the add got, "not heard from since", "this grant does not cover chat") and the
line of a device's row are one `flagged` member: the model does not say which of them a
row has. A row whose every record is `kind: node` is a device this node can dial and no
person: it stays in the list, because the node holds it, says so under its name ("A
device, not a person. There is no one to chat with here.", `mobile.contacts_row_device`),
draws no Open chat on the row, and is removed from its receipt like any other row
(`DELETE /v1/contacts/{key_id}` removes the record whose node is that key, §3.1). Removal is one
answered write drawn as one of four lines. A person whose code named several nodes is one row on 0.6, its second line saying how many nodes (`contacts_nodes`, no tag of its own). Picker mode (Delegations choosing a peer,
`GET /v1/federation/peers`) is another screen, now in `PeerPicker.kt`, modelled in CSD-055;
this file no longer draws it (§6, open question 3). The
screen asks the contacts, the invitations and the peers when it opens, so `idle`
lasts only until then; CSD/5 has no read a screen starts by itself, and the model
starts the reads from Refresh.

**The list reads itself again (Eric, 2026-12-06: it is "supposed to refresh itself").**
While the list is on screen and has been answered, every 10 s the contacts
(`GET /v1/contacts`) and the invitations to talk (`GET /v1/self/invites`) are read
again. Nothing is drawn for the read: no spinner, and the rows stay. The answer is
shown only if the session and the node are still the ones on screen and it differs from
what is shown, and only when both reads answered. A quiet read that fails or is refused
draws nothing and keeps the list and its invitations; it is logged. It stands back
while the list's own read, an add, a decline or a remove is out, and while the add card,
a receipt or a confirm sheet is open, so a row is not replaced under an open sheet. One
runs at a time. Refresh remains, and is still where a failed read is reported. The
peers are not part of it.

**Every write here is checked against CC's table, read as CC reads L6 (CC 4.5.13).**

* **Adding a contact is one step, and signs no row.** On 0.6, `POST /v1/contacts`
  writes the dial hints of the nodes the code names into this node's own directory,
  signs no row and sends nothing to the peer (§3.1). It is a local value, not a
  write in the table's sense: no family, no verb, no confirm cell. So the model
  writes it with `row: null`, sent straight from Add (`CSD5.md` §5.1). The confirmed
  step is the first open of the pair room (CSD-091: a `membership:{stage}` attest,
  confirm `true`), not the add. On 0.5 the add signed a `consent:replication` grant;
  this model follows 0.6. That first open is not in these blocks: its sheet is drawn
  or not by what the dry run's answer says, and an answer carrying members that the
  screen branches on comes after the cut (CIRISConstitution, 2026-12-02; open, owner
  CIRISConstitution). It stays written in CSD-091 §2.3.1.
* **Removing a contact is a way out.** On 0.5, the grant's withdraw; on 0.6 the node
  deletes its own directory entry and signs nothing (open question 6, CIRISConstitution:
  the model keeps 0.5's withdraw row on this write). One step with no
  confirm, the way back (adding again) offered after it. CC's one condition: if the
  same press also destroyed the person's only copy of something, that part would be
  confirmed. A removal destroys no copy the person holds (on 0.6 a contact is a local
  directory entry; CC's ruling), so it is one step. The code
  puts a sheet in front of it (§6: `remove-confirmed`). What the sheet and the result line
say depends on the edition: on any edition other than 1 (0.6, or not yet read) they say the
contact is removed from this node's list and that nothing was signed or sent; on edition 1
(0.5) they say the consent is withdrawn and who signs.
* **Accepting an invitation to talk** attests a `membership:{stage}` row at stage
  `acceptance`, confirmed `always`. Provisional: the scope written for it is not read
  by an `always` cell. No `observed_by` is given for it: the press leaves this screen,
  and the read that shows the acceptance is the chat screen's (CSD-091).
* **Declining one is a way out, one step** (CC 4.5.13), as is declining any
  invitation, a community's or a pair room's (CSD-106 draws the community ones). The
  decline writes a row: a `membership:{stage}` attest at stage `decline`, its
  `refs.answers` the proposal row, signed by the person the proposal names (CC's
  ruling; CIRISServer 0.6). It is not a withdraw, which is the inviter's verb. The
  pinned attest cell answers by stage (`packaging/model/PIN.tsv`): confirm is `true`,
  and `false` at stage `decline`. The write names its stage, the gate reads the cell
  there, and the decline is sent in one step from its Action. The code puts a sheet in
  front of it (§6: `decline-confirmed`).

```yaml csd:inputs
context: [window]
local:
  add_open:       {type: bool}
  add_key:        {type: text}
  # What the last add left on the card. `refused` is the node's answer with its id
  # (`reason_id`); `failed` is no answer, and is never drawn as a refusal.
  # `answered` is the node's `kind: user` answer, `device_code` its `kind: node` answer.
  add_result:     {type: enum, values: [none, answered, device_code, refused, failed], keyed_on: reason_id}
  receipt_open:   {type: bool, lives_while: has_rows}
  forgot:         {type: bool, lives_while: "contacts = ok"}
  remove_result:  {type: enum, values: [none, answered, refused, failed], keyed_on: reason_id}
  decline_result: {type: enum, values: [none, refused, failed], keyed_on: reason_id}
reads:
  # GET /v1/contacts at the node URL, served by every node. The read is `failed` when
  # nothing readable arrived: no answer, a 5xx, or a status with no reason id. A 404 with
  # no body is one of those; it is a read that failed, and no state of this screen. A
  # non-2xx with a reason id is a refusal, which is an answer. Answers:
  # {contacts: [{contact, dial_hints, identity, key_id, kind, node, recorded_at}], total},
  # one row per node a code named, with no pubkeys.
  # `held` is the view model's own list of codes the node accepted without completing
  # (a 202 with a reason id, CIRISClient#188): drawn as rows above the contacts, never a
  # contact. `flagged` is one of the three small lines a row can carry under its name:
  # how far the add got, "not heard from since", "this contact's grant does not cover
  # chat". The model does not say which (§2.1 "What the model leaves out").
  contacts:
    via: {verb: GET, path: /v1/contacts}
    of: []
    carries:
      refused:      {type: bool}
      rows:         {type: bool, facet: data}
      keys_missing: {type: bool, facet: data}
      held:         {type: bool, facet: data}
      flagged:      {type: bool, facet: data}
    where:
      - "not contacts.refused or not contacts.rows"
      - "contacts.rows or not contacts.keys_missing"
      - "contacts.rows or not contacts.flagged"
      - "not contacts.refused or not contacts.held"
  # GET /v1/self/invites, pair-room rows only (src/membership_invites.rs::inbox, 0.5.218; served
  # on 0.6 with the same route, §3.1).
  invites:
    via: {verb: GET, path: /v1/self/invites}
    of: []
    carries:
      waiting: {type: bool, facet: data}
  # Whether this device can scan a code: a fact of the device, read from the platform and
  # from no route (QrScanPlatform.access; desktop has no camera). CSD/5 has no context key
  # for it (open question 7), so it is a local read, as CSD-134 reads its devices.
  scanner:
    via: local
    of: []
    carries:
      camera: {type: bool, facet: data}
writes:
  # POST /v1/contacts. 0.6: writes dial hints into this node's own directory
  # (CIRISServer 0.6 src/contacts_chat.rs add_contact_for_owner, persist 62
  # FederationDirectory::put_dial_hints); signs no row, sends nothing to the peer.
  add:     {via: {verb: POST, path: /v1/contacts}, sends: [add_key], row: null, confirm: false, answers: [user, node]}
  # The same route again for a held code (Try again). The code it sends is the one the person
  # already pasted and the pending row names; nothing new is typed. Writes what Add writes.
  retry:   {via: {verb: POST, path: /v1/contacts}, sends: [], row: null, confirm: false}
  # DELETE /v1/contacts/{key_id}, signed by the person (0.5.218). 0.6: removes this node's
  # dial-hint records for that key (answers {key_id, removed}); signs nothing.
  # Shows afterwards as the contact's row gone from the list the press reads again.
  remove:  {via: {verb: DELETE, path: "/v1/contacts/{key_id}"}, sends: [], row: {family: "consent:replication:{version}", verb: withdraw, scope: federation}, confirm: false, observed_by: contacts.rows}
  # POST /v1/chat {key_id} accepts the held invitation (CSD-091). Provisional. Same on 0.6 (§3.1).
  accept:  {via: {verb: POST, path: /v1/chat}, sends: [], row: {family: "membership:{stage}", verb: attest, scope: family}, stage: acceptance, confirm: true}
  # POST /v1/self/invites/{proposal_id}/decline: membership:{stage} attest at stage decline,
  # refs.answers = the proposal row, signed by the person it names. One step (CC 4.5.13;
  # the cell's `stages.decline`).
  # Shows afterwards as no invitation waiting in the inbox the press reads again.
  decline: {via: {verb: POST, path: "/v1/self/invites/{proposal_id}/decline"}, sends: [], row: {family: "membership:{stage}", verb: attest, scope: family}, stage: decline, confirm: false, observed_by: invites.waiting}
defs:
  listed:   "contacts = ok and not contacts.refused"
  has_rows: "listed and contacts.rows"
  has_held: "listed and contacts.held and not forgot"
  shown:    "has_rows or has_held"
  # Opened by the person, or by itself over a list the node ANSWERED empty, or kept up by
  # the last add's line. A failed, refused or unfinished read opens nothing.
  add_card: "add_open or (listed and not shown) or add_result != none"
  can_scan: "scanner = ok and scanner.camera"
  cannot_scan: "scanner = ok and not scanner.camera"
  invited:  "has_rows and invites = ok and invites.waiting"
```

`keys_missing` is the 0.5 arm in which the node holds a grant for a key it can no
longer project. A 0.6 row always carries `kind`, so it never has the flag, and the
code draws the flag from the row alone (`Contact.projectionMissing`), never from the
edition. The model therefore reads no edition: nothing the screen draws is chosen by
it except the wording named in §3.1, which the model does not branch on. `flagged` is
an over-approximation on 0.6, whose rows carry no reach, stale or grant.

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ContactsScreen.kt
instances:
  - id: list
    primitive: StateBlock
    of: contacts
    states:
      idle:             "contacts = idle"
      loading:          "contacts = pending"
      error:            "contacts = failed"
      refused:          "contacts = ok and contacts.refused"
      empty:            "listed and not shown"
      populated:        shown
    was: {loading: contacts_loading, error: contacts_error, refused: contacts_error, empty: contacts_empty, populated: contacts_list}
  - {id: search, primitive: Field, untracked: true}
  - {id: add, primitive: CardShell, present: add_card}
  # The card's line is about the code that was sent: a changed code lets go of it.
  - {id: add_key, primitive: Field, var: add_key, present: add_card, on_change: [{set: {add_result: none}}]}
  - {id: add_submit_reason, primitive: FieldRow, present: "add_card and add_key = blank"}
  # The scan control, only on a device that can scan. A device with no camera draws the
  # sentence that says to paste instead, and no button.
  - {id: code, primitive: QrCode, prefix: scan, present: "add_card and can_scan", was: btn_scan_contact_code}
  # The Kotlin tag is `btn_scan_contact_code_status`, built as `${tag}_status` inside QrScanAction, which
  # the gate's scan cannot read, so no `was:` claims it ("Old tags" below).
  - {id: code_paste, primitive: QrCode, prefix: scan, slots: [paste], present: "add_card and cannot_scan"}
  # Three outcomes, three lines, three tags. No answer is never drawn under the refusal's tag.
  - id: add_answered
    primitive: FieldRow
    present: "add_card and add_result = answered"
    was: [contacts_add_pending, contacts_add_already]
    was_why: "one `kind: user` answer is drawn as one of three lines on the card ('added', 'waiting for their key', 'already in your contacts'); the model keeps one answer, §6 item 2"
  # The `kind: node` answer: a device's code, not a person's. Close, and no Open chat.
  - {id: add_device_code, primitive: FieldRow, present: "add_card and add_result = device_code"}
  - {id: add_refusal, primitive: FieldRow, present: "add_card and add_result = refused", was: contacts_add_refusal}
  - {id: add_not_known, primitive: FieldRow, present: "add_card and add_result = failed"}
  - {id: pending, primitive: ItemRow, per: pending, present: has_held, was: "contacts_pending_$id"}
  - {id: pending_status, primitive: FieldRow, of: contacts, per: pending, present: has_held, was: "contacts_pending_status_$id"}
  # Pressing the row does what its chip does: Open chat, or the accept sheet while an
  # invitation waits (`contactPress`); a device's row has nothing to press.
  - {id: contact, primitive: ItemRow, per: contact, present: has_rows, was: "contacts_row_$keyId"}
  - {id: trust, primitive: Chip, of: contacts, per: contact, present: has_rows, was: "contacts_row_trust_$keyId"}
  - {id: reach, primitive: FieldRow, of: contacts, per: contact, present: "has_rows and contacts.flagged", was: "contacts_reach_$keyId"}
  - {id: stale, primitive: FieldRow, of: contacts, per: contact, present: "has_rows and contacts.flagged", was: "contacts_stale_$keyId"}
  - {id: not_covered, primitive: FieldRow, of: contacts, per: contact, present: "has_rows and contacts.flagged", was: "contacts_chat_ineligible_$keyId"}
  # A row that is a device and no person (every record `kind: node`).
  - {id: device, primitive: FieldRow, of: contacts, per: contact, present: "has_rows and contacts.flagged", was: "txt_contacts_device.$keyId"}
  - {id: projection_missing, primitive: FieldRow, of: contacts, per: contact, present: "has_rows and contacts.keys_missing"}
  - {id: chat_invite, primitive: FieldRow, of: invites, per: contact, present: invited, was: "contacts_chat_invite_$keyId"}
  - {id: receipt, primitive: ReceiptSheet, per: contact, present: "has_rows and receipt_open"}
  - id: remove_result
    primitive: FieldRow
    present: "remove_result != none"
    was: [contacts_remove_done, contacts_remove_remaining, contacts_remove_refusal]
    was_why: "one removal is drawn as one of three lines (removed from this node's list, with nothing signed or withdrawn; some grants still active; refused by its id or not known); the model keeps one answer"
  - {id: chat_decline_refusal, primitive: FieldRow, present: "decline_result != none", was: contacts_chat_decline_refusal}

  - id: accept
    primitive: ConfirmSheet
    while: invited
    was: {root: sheet_contacts_chat_accept, note: contacts_chat_accept_note, fact_1: contacts_chat_accept_fact_1, fact_2: contacts_chat_accept_fact_2, fact_3: contacts_chat_accept_fact_3, confirm: btn_contacts_chat_accept_confirm, cancel: btn_contacts_chat_accept_cancel}
    confirm:
      # Accepting opens the chat; what the node said is the chat screen's (CSD-091).
      - issue: accept
        on_ok: [{leave: true}]
        on_refused: [{leave: true}]
        on_fail: [{leave: true}]
```

```yaml csd:acts
acts:
  - {id: back, present: "window = wide", effect: [{leave: true}]}
  - {id: code_open, effect: [{leave: true}], was: btn_contact_code_open}
  - {id: refresh, enabled: "contacts != pending", reason: mobile.state_loading, effect: [{ask: contacts}, {ask: invites}, {ask: scanner}]}
  # The list reads itself again every 10 s while it is on screen. It is not a control and no tag is
  # drawn for it. NOTE: the model's `ask` drops the old answer, so as modelled a read empties the list.
  # The code keeps the rows across the quiet read, and one that fails draws nothing (gap
  # `poll-keeps-answer`; a model limit, CSD5 §6, as CSD-094 has it).
  - {id: list_poll, present: has_rows, effect: [{ask: contacts}, {ask: invites}]}
  # The retry a failed read is drawn with, inside its error state.
  - {id: list_retry, present: "contacts = failed", effect: [{ask: contacts}, {ask: invites}]}
  - {id: add_open, effect: [{toggle: add_open}]}
  - id: add_submit
    present: add_card
    enabled: "add_key != blank"
    reason: mobile.contacts_add_submit_reason
    shows: [add_key]
    effect:
      - issue: add
        on_ok:
          user: [{set: {add_result: answered}}, {ask: contacts}]
          node: [{set: {add_result: device_code}}, {ask: contacts}]
        on_refused: [{set: {add_result: refused}}]
        on_fail: [{set: {add_result: failed}}, {ask: contacts}]
  - {id: add_open_chat, present: "add_card and add_result = answered", effect: [{leave: true}]}
  - {id: add_dismiss, present: "add_card and add_result != none", effect: [{set: {add_result: none, add_key: blank}}]}
  - id: pending_retry
    per: pending
    present: has_held
    effect:
      - issue: retry
        on_ok: [{ask: contacts}]
        on_refused: []
        on_fail: [{ask: contacts}]
    was: "btn_contacts_pending_retry_$id"
  - {id: pending_forget, per: pending, present: has_held, effect: [{set: {forgot: true}}], was: "btn_contacts_pending_forget_$id"}
  - {id: chat, per: contact, present: "has_rows and not invited", effect: [{leave: true}], was: "btn_contacts_chat_$keyId"}
  - {id: chat_accept, per: contact, present: invited, effect: [{open: accept}], was: "btn_contacts_chat_accept_$keyId"}
  - id: chat_decline
    per: contact
    present: invited
    effect:
      - issue: decline
        on_ok: [{set: {decline_result: none}}, {ask: invites}]
        on_refused: [{set: {decline_result: refused}}]
        on_fail: [{set: {decline_result: failed}}, {ask: invites}]
    was: "btn_contacts_chat_decline_$keyId"
  - {id: chat_decline_refusal_dismiss, present: "decline_result != none", effect: [{set: {decline_result: none}}]}
  - {id: receipt, per: contact, present: has_rows, effect: [{set: {receipt_open: true}}]}
  - {id: receipt_close, present: "has_rows and receipt_open", effect: [{set: {receipt_open: false}}]}
  - id: remove
    per: contact
    present: "has_rows and receipt_open"
    effect:
      - set: {receipt_open: false}
      - issue: remove
        on_ok: [{set: {remove_result: answered}}, {ask: contacts}]
        on_refused: [{set: {remove_result: refused}}]
        on_fail: [{set: {remove_result: failed}}, {ask: contacts}]
  - {id: remove_dismiss, present: "remove_result != none", effect: [{set: {remove_result: none}}]}
```

The two sheets the code puts in front of one-step writes (§6: `remove-confirmed`,
`decline-confirmed`) are held in a draft fence, not gated: the gate refuses a sheet
in front of a write whose cell says one step (L6). The fence is read for the ids it
names only, so that the tags those sheets draw are reported as drafted. Each `id`
below is the instance name the gate derives from the old tag in `tag`.

```yaml csd5-draft
# Neither sheet is the card's ruling. Each goes with the gap that names it.
sheets:
  - {id: chat_decline, tag: sheet_contacts_chat_decline}
  - {id: chat_decline_confirm, tag: btn_contacts_chat_decline_confirm}
  - {id: chat_decline_cancel, tag: btn_contacts_chat_decline_cancel}
  - {id: contacts_chat_decline_note, tag: contacts_chat_decline_note}
  - {id: contacts_chat_decline_fact_1, tag: contacts_chat_decline_fact_1}
  - {id: contacts_chat_decline_fact_2, tag: contacts_chat_decline_fact_2}
  - {id: contacts_chat_decline_fact_3, tag: contacts_chat_decline_fact_3}
  - {id: remove, tag: sheet_contacts_remove}
  - {id: remove_confirm, tag: btn_contacts_remove_confirm}
  - {id: remove_cancel, tag: btn_contacts_remove_cancel}
  - {id: contacts_remove_note, tag: contacts_remove_note}
  - {id: contacts_remove_fact_1, tag: contacts_remove_fact_1}
  - {id: contacts_remove_fact_2, tag: contacts_remove_fact_2}
  - {id: contacts_remove_fact_3, tag: contacts_remove_fact_3}
```

**The decline was a draft until the pin answered by stage.** It sat under a
`yaml csd5-draft` fence while the pinned attest cell confirmed every stage. The model
is now pinned at a commit whose cell has `stages` (`packaging/model/PIN.tsv`), so the
write, its refusal line and its two Actions are in the gated blocks above.

**Old tags.** Every tag this screen draws is under a `was:` in the blocks above,
or in the draft fence for the two sheets the code puts in front of one-step writes.
Nothing is renamed with this card: the flows (`testing/flows/csd-005-people.yaml`)
and CIRISAgent's five-platform gate drive the old names.
`python3 packaging/check_csd5.py --tags CSD-005` prints old to derived. A refusal on
the list and a read that failed are both drawn under `contacts_error`: the refusal
with the node's reason, the failed read with its retry (`btn_contacts_list_retry`).
`btn_contacts_chat_decline_refusal_dismiss`, `btn_contacts_add_*`,
`btn_contacts_refresh`, `btn_contacts_back`, `btn_contacts_list_retry` and
`txt_contacts_add_not_known` are already the derived names. One tag no `was:` can
claim: on a device with no camera `QrScanAction` draws its sentence as
`btn_scan_contact_code_status`, a name it builds from its `tag` argument, which the
gate's scan does not read. The model's name for it is `scan_contacts_code_paste__paste`.

## 3. Contracts (who)

| value | endpoint | owner | state |
|---|---|---|---|
| contacts | `GET /v1/contacts` at the **node URL** | CIRISServer | live since 0.5.185. Read at the node URL, never `$baseUrl`: `listContacts(nodeUrl)`, on the same active-node provider as the add, the code and the removal (`ContactsViewModel.nodeUrl`). An agent older than 2.12.1 does not forward `/v1/contacts`, and the node URL works on every agent version. Pinned by `ContactCodeViewModelTest.theContactListIsReadFromTheNodeNotTheAgentFrontDoor` |
| the picker's identities (Delegations reaches this screen in picker mode) | `GET /v1/federation/peers` | CIRISServer | live. A delegation target need not be a contact, so the picker reads the wider peer store; cited here because this screen calls it |
| add a contact | `POST /v1/contacts` | CIRISServer | live; returns `consent_prefixes` |
| add by contact code | `POST /v1/contacts` with the code in `key_id` | CIRISServer | **live**: `AddContactRequest.key_id` takes a fed-ID **or** a fedcode and also accepts the aliases `code` and `contact` (`src/contacts_chat.rs:1732-1742`). The client sends `key_id` (`CIRISApiClient.kt:1490`), so no client change is needed to send a code |
| adding the same person twice | same route; `freshly_emitted: false` | CIRISServer | **live**: the standing grant already covers every prefix, so nothing is written (`contacts_chat.rs:1775-1778`). The card reads it as `proposed:contacts_add_already` |
| a code whose key this node does not hold yet | same route; **202** `{reason_id: contacts.awaiting_key_body, key_id, fed_id, converges_on_its_own: true}`, built by `refuse_with(StatusCode::ACCEPTED, …)` — nothing written | CIRISServer (`src/contacts_chat.rs:2499-2512`) · CIRISClient (the pending row) | **live, both halves.** A 2xx is not an add: after a 202 `listContacts` returns nothing for the code and `POST /v1/chat` fails 403 `chat.not_a_contact`. `AddContactResponse.pending` is "carries a `reason_id`", `AddContactOutcome.PENDING` never shows "added", the code is kept as a `PendingContact` row and POSTed again on a bounded backoff (`ContactsViewModel.startPendingLoop`: 2 s doubling to 60 s, 20 asks, a list refresh wakes or restarts it) until the node answers without a `reason_id` or refuses. **What the node does meanwhile depends on its version:** 0.5.221 writes nothing and never finishes the contact — the re-POST IS the contract there; from **0.5.231** (`pending_contacts`, `contacts_chat.rs:5257`, CIRISServer#777) the node holds the pasted code in memory for 24 h and re-runs the add itself every 10 s once the key is in its directory, so the contact completes with no second request — but a node restart drops that table, so the client's loop stays as the fallback. A pending whose key appears in `GET /v1/contacts` is dropped at the next list read (`settlePendingAgainst`); pinned by `PendingContactTest` and, on a real socket, `PendingContactWireTest` (202 → row → re-POST → 201 → added) |
| the person-facing copy of the contact refusals (CIRISClient#188 §2, CIRISServer#776) | the bundle's `contacts.*` entries, rendered by `reason_id` | CIRISClient (bundle) · CIRISServer (the English the node emits) | **partly blocked.** `contacts.unknown_fed_id` ("Admit the key first (peering) — an announced-but-unadmitted bookmark…"), `unreachable`, `awaiting_consent`, `consent_not_granted`, `code_commitment_mismatch` and `unresolvable` are plain (they match the server's wording, CIRISServer#776; pinned by `ContactCodeWireTest.theFedIdRefusalAndThePendingRowSpeakPlainly`). `contacts.awaiting_key_body` ("…fetched from the mesh…"), `key_pull_unavailable`, `malformed_code`, `prior_rung_incomplete` and `self_contact` are the server's operator sentence at the pin, and `check_localization_sync.py`'s `server-id-text` REQUIRES the bundle's English to equal what the server emits (a locale translated from a sentence the node does not say is the failure that check exists for) — so they change on the server first and re-sync here, `evidence/blocked_upstream.tsv` row 776. The pending row's own lines (`mobile.contacts_pending_*`, `mobile.contacts_add_pending`) are this repo's and are plain |
| the add entry point on a populated list (CIRISClient#187) | — (`btn_contacts_add_open`, header) | **CIRISClient** | **live** — a labelled text action (`CirisTextButton` with the invite glyph). Driven with one contact present by `csd-005-people.yaml::add_contact_is_still_offered_with_a_contact_listed` |
| "That isn't a person's code" | refusal `contacts.unresolvable` (400) | CIRISServer (id) · CIRISClient (copy) | the id is **live** (`contacts_chat.rs:529`); the bundle's copy is "That identifier does not resolve to a contact." (`en.json:644`). **Ask (CIRISClient card):** "That isn't a person's code. Ask them for their contact code: People › Share my contact code." |
| a code that does not decode | refusal `contacts.malformed_code` (400) | CIRISServer | live (`contacts_chat.rs:520`); bundle key present |
| a fed-ID this directory does not know | refusal `contacts.unknown_fed_id` (404) | CIRISServer | live; the bundle's copy says "Admit the key first (peering)". With codes available, the node's own detail is the better steer: "If they handed you a CODE, paste that instead" (`contacts_chat.rs:488-491`). **Ask (CIRISClient card):** point at the contact code, as for `unresolvable` |
| a pasted code on a separate node | same route, end to end | CIRISServer | **0.5.218**: `AddContactRequest.key_id` takes a fedcode and resolves it through `ciris_edge::contact::resolve` (`src/contacts_chat.rs`) |
| remove a contact | `DELETE /v1/contacts/{key_id}`, signed by the person, never the node; the response lists `remaining_grants` | CIRISServer | **0.5.218** (`src/contacts_chat.rs` router `"/v1/contacts/{key_id}"` → `remove_contact`). The client side is live: `btn_receipt_act_remove_{keyId}` on the receipt sheet behind a ConfirmSheet (`contacts_remove_confirm` / `contacts_remove_cancel`), at the node URL (`ConsentWithdrawApi`). **Grants the node wrote before the person re-signed them cannot be withdrawn and stay live.** Each one in `remaining_grants` renders as a row in `contacts_remove_remaining` reading "Still active: written by this node before you signed your contacts, so it can't be withdrawn here", and the contact is NOT reported as removed while any remain; `contacts_remove_done` says "Removed" only when `remaining_grants` is empty. A 404 with no reason id is no answer: the line says it isn't known whether they were removed (`contacts_remove_refusal`, "not known" wording) and the list is read again |
| scan a code | `QrScanAction` primitive, `btn_scan_contact_code` | CIRISClient | **live**: `ui/primitives/QrScanAction.kt`; it fills `input_contacts_add_key` and never submits. Paste does not depend on it |
| how far an add got | `GET /v1/contacts` → `reach` (`connected`, `sent`, `waiting_to_reach`) on each row | CIRISServer | **read** (0.5.245, `src/contacts_chat.rs::contact_reach`; client 0.5.239 `Contact.reachState`, flag `contacts_reach_<key>`, `ContactReachTest`). `connected` is `mutual`; `sent` means a node of theirs is known so the grant can travel, not that it arrived; `waiting_to_reach` means no node of theirs is known here and nothing has left this node |
| when they were last heard from | `GET /v1/contacts` → `last_heard_at` (RFC 3339, null when nothing is held) and `stale` (14 days) on each row | CIRISServer | **read** (0.5.245, `contacts_chat.rs::last_heard_from`; client 0.5.239 `Contact.staleSince`, flag `contacts_stale_<key>`): the newest row held here that the person or one of their devices signed. A label only: a stale contact is never removed for the person |
| a fed-ID this node has never met, that the canonical can name | same route; **202** `{reason_id: contacts.awaiting_key_body, key_id, fed_id, source: "federation", converges_on_its_own: true}`, the same pending row a code gets | CIRISServer | **read** (0.5.245): the client's pending path already took any 202 with a `reason_id`, so the fed-ID add lands as the same pending row, whose words name the person and never a code. This was the 404 below. The 404 stays for a person the canonical cannot name. It needs the canonical on 0.5.245; on an older one the add is refused as before. The row must not say "their code": this add had none |
| the grant's envelope on the list route | `GET /v1/contacts` → `grant` (built by `peer.rs::grant_receipt`) | CIRISServer | **live since 0.5.217**; `src/contacts_chat.rs:1704-1712` |
| reading that envelope into the sheet | — | **CIRISClient** | **live** — `Contact.kt` decodes `grant` and `PeopleSupport.contactReceipt` renders all five facts from it (§2); a grant-less row says "This was not provided." for the attester, the scope and the rule, never a guess |
| an invitation to talk (0.5.218) | `GET /v1/self/invites` at the node URL — the pair-room rows (`is_pair_room`, `group_id` with the `chat:pair:v1:` prefix) | CIRISServer (`src/membership_invites.rs::inbox`) | **0.5.218, called** — read after every contact list (`ContactsViewModel.refreshPairInvites`), keyed by contact. A node without the route (bare 404) means "no invitations" and the list still shows; any other failure is logged and the rows stay as they are. Read through CSD-106's ONE inbox model and client method (`InviteInbox` / `InboxInvite`, `listMyInvites`), narrowed by `InviteInbox.pairRooms` (`PairRoomInvitationTest`) |
| accept it | `POST /v1/chat {key_id}` (CSD-091) | CIRISServer (`src/contacts_chat.rs::start_chat`, step 1) | **0.5.218, called** — the person's own `POST /v1/chat` for that contact IS their consent to that pair room (`pair_intents.rs`); it accepts only an invitation whose proposer resolves to that contact. Reached only through the accept ConfirmSheet |
| decline it | `POST /v1/self/invites/{proposal_id}/decline` at the node URL | CIRISServer (`src/membership_invites.rs::answer`) | **0.5.218, called** — signed with the person's own pen; final for that invitation; the server forgets the person's standing request for that room. **Two doors on purpose, one client method (`declineInvite`):** pair-room invitations (one contact asking to talk) are declined here on that contact's row, beside Accept; group invitations (households, communities) are declined on the hubs' inbox (CSD-106). Recorded as a deliberate duplicate in `packaging/csd_routes_baseline.json`. Refusals by id (`membership.invite_expired`, `membership.already_answered`, …) |
| check a contact's key in person (CSD-104's ceremony from a People row) | `GET /v1/federation/peers/{key_id}/sas` over (my identity key, their identity key) | CIRISServer | **blocked: CIRISServer#683** (open). The node computes the code over its OWN node key and the other side's PERSON key, so two honest people never see the same code. No control is offered on the row while it is open; the row's control, once offered, sets `Screen.NetworkPeerDetail(contact.keyId)` — one line in `CIRISApp.kt`, no copy of that screen (CSD-104 §2) |

### 3.1 On 0.6 (edition 2)

Edition decides: gate every line below on `"edition": 2` from
`GET /v1/federation/conformance`, never on the server's version string; a 0.5.x node
has no `edition` member and keeps every row of §3. A member of the answer (`kind`,
`freshly_added`, `removed`) may stand in only as a fallback that claims less (a local
removal, no keys flag). Read from the 0.6 server source (`src/contacts_chat.rs`,
`src/membership_invites.rs`, `src/rooms.rs`, `src/self_devices.rs`, commit eb88049b);
nothing in this table was run on a node except the add's answer, the list row and the
requests 503 (observed 2026-12-02). Anything the client does not do is a code gap in §6.

| value | 0.6 |
|---|---|
| add a contact, `POST /v1/contacts` `{key_id}` (`code` and `contact` are accepted for it) | takes a **V4 code** (`fedcode-e2`) of kind `node` or `user`, writes the dial hint of each node the code names into this node's own directory (`FederationDirectory::put_dial_hints`), signs no row and sends nothing to the peer: a local value, one step, no confirm cell (`add_contact_for_owner`). Answers 200 `{key_id, identity, kind, nodes: [{node, dial_hints}], recorded_at, contact, freshly_added}`. There is no `freshly_emitted`, no 202 and no `reason_id` on a success. "Added" is `freshly_added`, "already" is `freshly_added: false`. The client reads it so: `AddContactResponse.readsAsAdded` is `freshly_emitted`, or `freshly_added` when the answer has it, or else whether `kind` is present (`Contact.kt`). The confirmed step is the first open of the pair room (CSD-091, `membership:{stage}` attest, confirm true) |
| add by a node code (V4, kind `node`) | the same route answers 200 with `kind: node`: the code's one endpoint becomes one dial-hint record. A node code names a device, for adding a device and for claiming one; it names no person (CIRISServer, 2026-12-05). People's add reads `kind` off the answer (`AddContactResponse.kind`) and draws the device-code line, never "is now a contact" and never "Open chat" (§2.1). The record the node wrote stays: it is in the next `GET /v1/contacts` as a row with `kind: node`, drawn as a device, and its receipt's Remove deletes it. The client does not delete it on its own: `freshly_added: false` says the record was already there, and one press sends one write. **Dated note, 2026-12-05:** this is the wheel held today (e06b8e71). From the next wheel the route refuses a device's code on a person-add, 400 `contacts.code_names_a_device`, with no row left; the add card draws that under its refusal line by id (same words as the device-code line). Both readings stand until that wheel is pinned |
| opening a chat with a device's row | refused: today 4xx `membership.invitee_has_no_binding_key`, and from the next wheel 400 `chat.contact_is_a_node` (CIRISServer, 2026-12-05). Both ids have English in the bundle. The row draws no Open chat, so the refusal is reached only from the receipt |
| add by a user's contact code (V4, kind `user`) | the same route; one record per node the code embeds, all under the person's identity (`kind: user`) |
| add by a bare fed-ID | **0.6: pending (CIRISServer).** Today the route answers 404 `contacts.unknown_fed_id` ("We can't find them yet. Ask them for their contact code and paste that instead") for every input that is not a V4 code, before any lookup: 0.6 takes no bare federation ID at all, known to this node or not. Resolving a fed-ID waits on persist 62.0.3 and the edge roll (#921, the introduction), the server owner's word, not in the source. A 404 with this body is a refusal, never "not served". Until then the screen offers the contact code and the node code |
| every refusal the add can answer | 400 `contacts.malformed_body` (empty input, or a body that is not `{"key_id": …}`, with a different detail; the bundle shows the operator sentence "key_id must be a non-empty federation key id"), 400 `contacts.code_without_pqc_commitment` (a pre-V4 code), 404 `contacts.unknown_fed_id`, 400 `contacts.malformed_code`, 400 `contacts.self_contact` (also when the code names this node among its nodes), 400 `contacts.unresolvable` (a code of an agent, a family or a community), 400 `contacts.code_names_no_node`, 403 `contacts.delegation_denied`, 503 `contacts.store_unavailable` (nothing changed); and, before any of these, 401 `auth.owner_gate.missing_bearer` / `invalid_session`, 403 `auth.owner_gate.not_owner`, 503 `auth.owner_gate.store_unavailable`. All have English in the bundle |
| the list, `GET /v1/contacts` | `{contacts: [{key_id, node, identity, kind, dial_hints, recorded_at, contact}], total}`, with no pubkeys, no `grant`, no `reach`, no `stale`, no `mutual`. **One row per node a code named**: `key_id` is the person's `identity` when the row has one, else the node, so a person added by a code that names two nodes is two rows with the same `key_id`. The client shows one row per person: records with one `key_id` are folded (`mergeContactsByKey`), keeping every node (`contacts_nodes`). A 0.6 row without keys is an ordinary row, never "can no longer resolve". The client folds the rows by `key_id` into one person row that keeps every node. It reads a row so: `Contact.projectionMissing` is true only for a row with no `kind` and no Ed25519 key, and every 0.6 row carries `kind` (`Contact.kt`). 503 `contacts.store_unavailable` when the directory cannot be read; 403 `contacts.delegation_denied`, and the four `auth.owner_gate.*` before them |
| remove a contact, `DELETE /v1/contacts/{key_id}` | removes every dial-hint record whose node or identity is `key_id` (a person's identity removes each of their nodes). Answers 200 `{key_id, removed: [node, …]}`; there is no `withdrawn` and no `remaining_grants`. Signs nothing and withdraws no consent: a contact on 0.6 is a local directory entry. 404 `contacts.no_contact_record` ("They aren't one of your contacts on this node"), the four `auth.owner_gate.*`, 403 `contacts.delegation_denied`, 503 `contacts.store_unavailable`. One step, no confirm (CC's ruling) |
| contact requests, `GET /v1/contacts/requests` (CSD-109's section) | answers 503 `contacts.store_unavailable` with an error that contains `contacts.awaits_persist`. Drawn as not on this node, never as an error. The client reads it so: a 503 whose reason or detail contains `awaits_persist` is `ContactRequestsRead.NotOnThisNode` (`ContactRequestsViewModel.load`) |
| sharing my code, "add me" (CSD-092's card) | the person's code, `GET /v1/self/contact-code`: 200 after a claim, format `fedcode-e2`; it can embed only this node on 0.6. This is the only route that answers a person's code (CIRISServer, 2026-12-05). The `contact_code`, `contact_qr_payload` and `contact_code_unavailable` members of the node-code answer (`GET /v1/federation/node-code`; V4, CIRISServer 844c0a74) name a NODE, for adding a device and for claiming, never for "add me": pasted into People's add they answer `kind: node`. The candidate answered 404 on `GET /v1/self/node-code` (observed 2026-12-04) and 200 on `GET /v1/federation/node-code` (the 0.5 node code) |
| declining any invitation, a community's or a pair room's | one step (CC 4.5.13). The row is a `membership:{stage}` attest at stage `decline`, `refs.answers` the proposal row, signed by the person the proposal names (CIRISServer 0.6). The pinned cell answers by stage, and at stage `decline` it is one step |
| the invitations to talk, `GET /v1/self/invites` | served (`membership_invites.rs`, merged into the chat router). Answers `{invitee_key_id, invites: [{proposal_id (the room id), group_kind: "community", group_id (the room id), group_name, is_pair_room, chat_with, superseded, private, role: null, proposer_key_id, proposed_at, expires_at}], contact_requests: []}`. A pair room is `is_pair_room: true`, matched to the contact whose `key_id` equals `chat_with` (a 0.6 row has no `chat_community_id`); a `superseded` one is not shown. Reading it needs the person's signing pen: 403 `membership.author_signer_unavailable` / `membership.delegate_may_not_answer`, 503 with the rooms' reason |
| accept an invitation to talk | `POST /v1/chat {key_id}`, as on 0.5 (CSD-091; the node accepts a held pair invitation from that person when the chat opens). `POST /v1/self/invites/{proposal_id}/accept` is also mounted; the client does not call it |
| decline it, `POST /v1/self/invites/{proposal_id}/decline` | 200 `{state: "declined", proposal_id, reply_id, group_kind, group_id, awaiting: null}`; signs a `membership:decline` row, `refs.answers` the proposal, by the person (`rooms.rs`). Refusals: 404 `membership.invite_not_found`, 403 `membership.delegate_may_not_answer`, 403 `membership.author_signer_unavailable`, 502 `chat.write_failed`, 503 `chat.store_unavailable`, and the four `auth.owner_gate.*`. English is in the bundle except, to check, `chat.write_failed` and `chat.store_unavailable` |
| the receipt on a row (`grant`) | 0.6 has no grant. On any edition other than 1 the receipt does not name a consent: "What it is" reads "A contact kept on this device only. Nothing was signed.", and "Who sent it", "Who can see it" and the rule read "This was not provided." |

## 4. Flow (how)

Sign in on a node; land on `Contacts`.

```yaml
expect:
  state: populated
  count: {of: "contacts_row_*", min: 1}
  visible: [contacts_list, input_contacts_search]
```

Open a receipt without a long-press: click `btn_receipt_<keyId>`.

```yaml
expect:
  visible: [sheet_receipt, receipt_subject, receipt_attester, receipt_scope, receipt_dimension, receipt_rule, btn_receipt_close]
  text: {receipt_dimension: "A contact kept on this device only. Nothing was signed.", receipt_attester: "was not provided", receipt_scope: "was not provided", receipt_rule: "was not provided"}
```

0.6 sends no `grant` on a contact row (§3.1), so the sheet says what was not
provided rather than filling it in.

With a contact already listed, the add entry point is still there: the header's
`btn_contacts_add_open` is visible over the populated list, and clicking it
opens the add card.

```yaml
expect:
  visible: [contacts_list, btn_contacts_add_open]
  count: {of: "contacts_row_*", min: 1}
```

Add by contact code: open `btn_contacts_add_open`, paste a person's contact
code (CSD-092) into `input_contacts_add_key`, click `btn_contacts_add_submit`.

```yaml
expect:
  visible: [btn_contacts_add_open_chat]
  absent: [contacts_add_refusal]
```

Paste a code whose key this node does not hold yet (the node answers 202
`contacts.awaiting_key_body`): nothing is added and nothing says it was.

```yaml
expect:
  visible: [contacts_add_pending]
  absent: [btn_contacts_add_open_chat, contacts_add_refusal, contacts_add_already]
  count: {of: "contacts_pending_*", min: 1}
```

The row stays until the node answers the re-POST without a `reason_id`, the key
shows up in the list on its own, or the person forgets it; it never carries a
`btn_contacts_chat_*` chip.

Submit the same code again: nothing new is written and nothing is refused.

```yaml
expect:
  visible: [contacts_add_already]
  absent: [contacts_add_refusal]
```

On 0.6, paste a V4 node code (the code Network identity shows for this device): the node
answers 200 `kind: node`, and the card says it is a device's code.

```yaml
expect:
  visible: [txt_contacts_add_device_code, btn_contacts_add_dismiss]
  absent: [btn_contacts_add_open_chat, contacts_add_refusal]
  text: {txt_contacts_add_device_code: "a device's code, not a person's"}
```

The device is a row in the list, with `txt_contacts_device.<key>` under its name and no
`btn_contacts_chat_<key>`; its receipt's Remove takes it out. A code older than V4 is refused 400 `contacts.code_without_pqc_commitment`, and a
bare federation ID 404 `contacts.unknown_fed_id`.

Scan instead of paste: `btn_scan_contact_code` fills `input_contacts_add_key`
and does not submit; `btn_contacts_add_submit` is still the act.

Every row carries the node's stance on that contact's key as a chip. It never says
"trusted": a contact is not a trust edge, and "trust" on a person's row means a row in
their trust set (CC, 2026-11-27).

```yaml
expect:
  count: {of: "contacts_row_trust_*", min: 1}
```

Search for a string no contact matches → `contacts_empty`; clear it → the list
again. On a fresh node with no contacts → `contacts_empty` with `card_contacts_add`
under it.

## 5. QA plan

**`testable`**: the flow (`testing/flows/csd-005-people.yaml`, floor `>=0.5.225`, `fixture: two_node`) passes on all five legs of five-platform run 36775704425 (node v0.5.217) — Linux, macOS and Windows desktop, the Android emulator and the iOS simulator. On desktop `a_scan_is_offered_where_there_is_a_camera` skips by design (no camera, so no `btn_scan_contact_code`). The fixture waits for the peer's binding, not only its owner key (`reachable_nodes`, CIRISServer#699). The flow's `cleanup:` closes csd-092's contact-code card, clears any refusal and closes the add card (`when:` guards the header toggle), so on a short window the list is not pushed below the fold for csd_006.

**Platforms.** All five. The Contacts entry screen is what CIRISAgent's
five-platform gate leans on; no tag it drives has changed.

**An invitation to talk is pinned below the flow** (0.5.218): showing one needs a second person who opened a chat with the leg's person first, which the two-node fixture does not stage yet, so the row flag, the matching by room id, the 0.5.217 404 and the decline are pinned in `PairRoomInvitationTest` and on the wire in `Server218ChatEvictWireTest`. Not run on any leg.

**The pending row is pinned below the flow too**: a 202 needs a v3 code whose key body the leg's node does not hold, and the two-node fixture waits for the peer's key to cross BEFORE it adds (that is the point of the fixture), so the 202 → pending → re-POST → 201 path is pinned on a real socket in `PendingContactWireTest` (the server's exact 202 body shape) and the never-"added" rule, the backoff schedule, the bound, the refusal arm, the drop-on-list-read and the session clear in `PendingContactTest`. The header action with a contact present IS driven on the matrix (`add_contact_is_still_offered_with_a_contact_listed`).

**CSD/5 (§2.1): what is read from source and what was observed.** The `where:`
clauses on `contacts` and `invites` are read from the 0.5 server source §3 cites.
The 0.6 row shape, the 0.6 add answer and the requests 503 were observed on a real
0.6 node on 2026-12-02; the rest of §3.1 is read from the 0.6 server source, not run. `check_csd5.py` walks 175,212
states of §2.1 (past the 150,000 aim, under the 300,000 bound: the held codes, the row lines and the
scanner read each multiply the contacts answer) and the thirteen laws hold in each. TLC has not run on the regenerated
`formal/csd5/CSD005.tla` yet: that is CI's `csd5 (TLC)`. The model is the card's ruling: §6 lists the places the
code does not draw it yet.

**What a harness found on a 0.6 node, and what was changed for it (2026-12-05).** A proxy in
front of a real 0.6 node forced one answer per case and the built desktop app was read by its
tags (`testing/gate/case_proxy.py`). It found: a 404 with no reason id drawn as "this node is
too old", and the first one sending the person to the node list; a refused or unanswered add
with no Close, kept after leaving the screen, the unanswered one under the refusal's tag; an
answered empty list drawn with no state; the add card opened over a failed and a refused read;
no loading state while the first read was out. Each is changed in the card and the code and
pinned in `PeopleListStatesTest`. None has been re-run on a node since the change, and the
flow `people.yaml` still asserts the old drawing (`contacts_empty` absent over a fresh node's
empty list).

**Not tested here.** The long-press gesture (no `/long-press` endpoint); the
hamburger is the drivable equivalent. The camera half of the scan: it needs the
QrScanAction test double, and until that exists the paste path is the tested
path. The removal end to end and the pasted code from another node: both need
ciris-server >= 0.5.218 on the fixture's nodes. The `input_contact_code` tag is
deliberately NOT minted: the field already exists as `input_contacts_add_key`,
and renaming it would break the tag the five-platform gate drives.

## 6. Delta — card vs code, and open questions

The card cites the model; it does not restate it. `packaging/check_csd_model.py`
holds these lines to the pinned `transitions.json` and `STATE_TABLE.tsv`.

```yaml csd:model
# 0.5's add signed this grant; 0.6's signs no row (§2.1).
- act: 'consent:replication:{version} attest'
  roles: 'owner self'
  policy: 'selfAct'
  confirm: 'true'
- act: 'consent:replication:{version} withdraw'
  confirm: 'false'
- act: 'membership:{stage} attest'
  confirm: 'true'
- var: contact.state
  states: 'none requested contacts ignored blocked'
  code: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/models/federation/Contact*.kt
  code.none: 'val contacts: List<Contact> = emptyList\(\)'
  code.requested: 'data class ContactRequest\('
  code.contacts: 'data class Contact\('
  code.ignored: 'val ignored: List<ContactRequest>'
```

Every place the code does not do what this card says. Each entry is checked
against the tree by `packaging/check_csd_code_gaps.py`, and is deleted in the
commit that closes it.

```yaml csd:code_gaps
- id: remove-confirmed
  card: 'removing a contact is the grant''s withdraw, a way out: one step with no confirm, the way back offered after it (CC 4.5.13; transitions.json confirm false). It destroys no copy the person holds, so no part of it is confirmed'
  code: 'the receipt''s Remove opens the contacts_remove ConfirmSheet first'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ContactsScreen.kt
  open_while: 'REMOVE_CONFIRM_PREFIX'
- id: decline-confirmed
  card: 'declining an invitation to talk is a way out, one step (CC 4.5.13)'
  code: 'the row''s Decline opens the contacts_chat_decline ConfirmSheet first'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ContactsScreen.kt
  open_while: 'tagPrefix = PeopleTags\.DECLINE_CONFIRM_PREFIX'
- id: list-kept-under-error
  card: 'a re-read in flight draws loading and a failed re-read draws error, never the previous list'
  code: 'loading is drawn only over a list with no rows (the first read, and any read of an empty list), and a failed or refused re-read keeps the previous rows under the error banner; held codes stay drawn under a failed read too'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ContactsScreen.kt
  open_while: 'if \(loading && listEmptyNow\)'
- id: poll-keeps-answer
  card: 'the 10 s read is an `ask`, and the model''s `ask` drops the old answer first (CSD/5 L3): as modelled the list empties on every quiet read, and a failed one would draw the list''s error state. The model also polls only a list with rows; the code polls an answered empty list too'
  code: 'ContactsViewModel.poll keeps the rows and the invitations, never sets loading, and a failed or refused quiet read changes nothing on screen. The code is right for a timed read; the model cannot say so (CSD5 §6, raised with CIRISConstitution for CSD-094''s 3 s read)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/ContactsViewModel.kt
  open_while: '\[poll\] quiet read'
- id: refresh-reason
  card: 'Refresh, disabled while the list is being read, says why (mobile.state_loading)'
  code: 'the refresh glyph is disabled and tinted, with no words'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ContactsScreen.kt
  open_while: 'testableWithHandler\(PeopleTags\.REFRESH, enabled = !loading\)'
- id: add-submit-reason
  card: 'Add, disabled while the field is blank, has its reason drawn on the card, only while it is disabled (mobile.contacts_add_submit_reason, "Paste or scan a code first."; a new key)'
  code: 'the card draws a hint that is always on screen (mobile.contacts_add_hint, or mobile.contacts_empty_body over an empty list) and no reason of its own'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ContactsScreen.kt
  open_while: 'if \(emptyState\) localizedString\("mobile\.contacts_empty_body"\)'
- id: contact-block
  card: 'contact.state has blocked: one party''s private block of further requests (CC 5.4.6)'
  code: 'no client route or state blocks a person''s requests; PeerTrustState.BLOCKED is a stance on a key, not this'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/api/ContactRequestsApi.kt
  open_until: 'block'
  model: contact.state.blocked
  blocked_on: '0.6: no block in 0.6.0 (CIRISServer, read off the 0.6 source 2026-12-05): no block verb, no stored blocked state; whether 0.6 gets one is a scope question'
  decides: 'Eric'
  asked: 2026-12-05
```

**Open questions.**

1. **What does 0.6's add write? Closed:** a local value, the dial hints in this
   node's own directory, with no row and no confirm (CIRISServer 0.6,
   `add_contact_for_owner`; CC's reading).
2. **Is declining an invitation to talk a way out? Closed:** yes, one step (CC 4.5.13),
   written as a `membership:{stage}` attest at stage `decline` (CC's ruling). The
   pinned attest cell answers by stage, and the decline is gated in §2.1.
3. **Four cards on one surface, and a fifth mode.** This card models `ContactsScreen.kt`
   alone and leaves `ContactCodeCard.kt` to CSD-092 and `ContactRequestsSection.kt` to
   CSD-109. Picker mode (Delegations choosing a peer) left this file for `PeerPicker.kt`.
   Who decides: CIRISClient (Eric), before CSD-092 or CSD-109 adopts. The picker is modelled in
   CSD-055 (Delegations, the screen that enters it).
4. **One row per node on 0.6.** `GET /v1/contacts` answers one row per node a code named,
   with the person's `identity` as `key_id` on each. Does the server mean one row per
   person (grouped), or is the client to group? Who decides: CIRISServer.
7. **Whether this device can scan is a context fact with no context key.** The scan
   control is drawn only where the device has a camera; a desktop draws one sentence
   that says to paste instead. CSD/5's registry has three context keys (`circle`,
   `window`, `mode`), so the model reads it as a local read, `scanner`, started from
   Refresh, which is a stand-in: the screen knows it when it opens. Asked: a context
   key `camera: [present, absent]` in `manifests/ui_primitives.json`. Who decides:
   CIRISConstitution.
8. **A write's answer has kinds. Closed (CIRISClient, 2026-12-05):** CSD/5 has
   `answers:` on a write (`FSD/CSD5.md`), and `add` declares `[user, node]`. The device
   line is its own instance and its own case (`add=done:node`,
   `add_result=device_code`).
9. **Should People's add take a device's code at all? Closed (CIRISServer, 2026-12-05):**
   no. From the next wheel `POST /v1/contacts` refuses a device's code on a person-add
   with 400 `contacts.code_names_a_device` and leaves no row. The add's refused outcome
   draws it by its id, like every refusal, in the same words as the device-code line.
   Dated note, 2026-12-05: the wheel held today (e06b8e71) still answers 200
   `kind: node`, so the card keeps both readings until the next wheel is the one pinned;
   the `kind: node` line and the device row go then.
6. **Is 0.6's removal a row-less local value, like the add (`row: null`)?** The model keeps
   0.5's withdraw row on the write; the source writes no row. Who decides: CIRISConstitution.
5. **Adding by a bare fed-ID on 0.6** lands with the edge roll and the server's
   re-pin (CC 5.4.6, CIRISServer 2026-12-02). A person with an announced node is
   reached by an addressed contact request. A person with none is refused with
   `contacts.not_reachable_without_code` ("This identity is not reachable without a
   code."), the same answer whether they are unannounced or do not exist, and the
   screen adds no hint: a code or its QR is then the only way. Owner: CIRISServer,
   CIRISEdge and CIRISPersist.
