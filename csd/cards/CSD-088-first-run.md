# CSD-088 — First run (the wizard's order, and what every choice gives and costs)

**CSD**: CSD-088 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.4) · **Origin**: steward 2026-11-04, "make sure the first run wizard choices are clear - with benefit and downside"
**Spec**: CIRISEdge `FSD/PRIVACY_MODES.md` (locked at 0f3a33da; not yet on its main)
**Pairs with**: CSD-148 (the PRIVACY step), CSD-082 and CSD-083 (the with-AI and without-AI passes, which keep their own exits), CSD-147 (the chain after the last step, which sends what PRIVACY could not), CSD-093 (add this device), CSD-032 (changing a choice later), CSD-095 (held changes)
**Flow**: the PRIVACY step's flow is CSD-148's (`testing/flows/drafts/csd-148-setup-privacy.yaml`). The server half is built on 0.6 (`GET` and `POST /v1/setup/options`, §3.1, measured 2026-12-05); this card cites the route contract and CSD-148 draws it

```yaml csd:stage
stage: sketched
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**Every choice in the first run says what it gives and what it costs, before it is
made, and no default is silent about its cost.** CC 4.5.13 "The choice as data" makes
that normative for every item the node puts before a person; CC 5.4.3 keeps shaping's
own obligations. A consent is not a separate kind: it is a choice whose writes are
consent rows, and nothing is `required` except what the node needs to run.

Items follow `manifests/choice_item.cddl`: kinds `choice`, `act`, `entry`, `notice`,
with context, facts, policy, and options whose impact is derived from what they write.
The wizard is the first run of the one queue the node keeps of what awaits this
person's hand (CIRISServer#851, one surface with #855). The queue never blocks.

This card owns the order and the list of choices. CSD-082 and CSD-083 keep what is
different about each pass: how it ends, on which backend. CSD-093 keeps the
add-this-device path.

Nothing here decides a person's posture for them. The node states facts; the
person answers. A choice a person can change later says so.

## 2. Surface (what)

```yaml csd:surface
surface: null
screen: Setup
flow_only: true
entry: "As CSD-082: Login `btn_local_login` on a first-run node, Startup under the HA addon, or ServerConnection after a node switch"
exit: "As the pass: Login for CSD-082 and CSD-083; the claimed session for CSD-093"
```

### 2.1 The order

| Path | Steps |
|---|---|
| New identity, with AI | `YOU → JOIN_FEDERATION → PRIVACY → AI → COMPLETE` |
| New identity, without AI | `YOU → JOIN_FEDERATION → PRIVACY → COMPLETE` |
| Add this device | `YOU (existing) → the join → PRIVACY after the join` |

The step rail counts only the steps this path will show.

### 2.2 Every choice

Each row states both sides on the option itself, before it is chosen. Copy goes
through `docs/five-year-old-test.md` before translation. The wording here is the
meaning, not the final string.

| Step | Choice | Preselected | Benefit | Downside | Later? |
|---|---|---|---|---|---|
| YOU | New identity or add this device | None; Next waits | A new identity starts clean; adding keeps one person across devices | A new identity is a new person to everyone who knew the old one | No |
| YOU | With or without an AI assistant | As CSD-082 / CSD-083 | Without: no model, no provider. With: an assistant that acts for you | Without: no assistant. With: a provider or local model to set up | Yes |
| YOU | Age band | None; required | The band protects the right people | Declining means the protective `minor` default | CSD-082 |
| YOU | Name, password, fed-ID label | As CSD-082 | Yours to sign in with and be known by | The label is seen by people you connect with | CSD-082 |
| YOU | Device name (an `entry`, no options) | Empty | You can tell your devices apart | The approver sees it on add-device | CSD-093 |
| YOU | An existing fed-ID (`btn_federation_associate_existing`, `btn_federation_import_usb`) | Not chosen | Keeps an identity you already have | Needs the key to hand; a new identity is the other path | No |
| YOU | Hardware key (`toggle_secure_2fa`) | Off | The key is held by hardware, not by this device's software | Needs the hardware each time it signs | No: fixed for this key in this client |
| YOU | Minor path (`btn_request_steward`) | Follows the age band | A minor has an adult steward (CC 3.2) | It stops at a steward request; setup does not finish on its own | No |
| JOIN | Announce (`toggle_announce_ownership`) | On, with its cost on screen (CC 4.5.13) | A short ciris:// name instead of a node code, public groups, and geographic communities with a rough-location opt-in | Your binding and delegations go to the roots you trust on the active roster, including ones added later, so you can be found. Never content. Traces are a separate consent. Off: reached only by a contact code or QR you hand over yourself, and you can't take part in public groups. Private rooms, contacts and traces still work | Not yet: no way to undo it until the route exists |
| JOIN | Send traces (`trace_consent_yes`, `trace_consent_no`) | Unanswered; deferred if left, nothing leaves, and it waits in the queue | As `GET /v1/setup/consent-disclosure` (CSD-082 §2) | As the disclosure | Yes, CSD-039 |
| JOIN | Be scored (`toggle_trace_analyze`), only with traces on | Unanswered | As the disclosure | As the disclosure | Yes |
| JOIN | Local communities (`opt_setup_place.yes`, `opt_setup_place.no`) | Unanswered; Next does not wait for it | Local communities tied to your geographic location are available if you share your rough location (coming soon) | Nothing: it records an interest only. Held on this device, written nowhere, and never an answer to a location grant. There is no switch for sharing location in traces: the agent does not send one |  No: this device only |
| PRIVACY | Everything on (position `off`) | The node's `shaping.default_position` where that is `off`: observed on a `home` node 2026-12-05. A phone's two networks default alike (§3.1) | Messages go out as you write them: nothing is added to how long one takes | A watcher can see when you are active | Yes |
| PRIVACY | Hide when I talk (`offering`) | The node's `default_position` where that is `offering`: the serve-seat class, read from the server's doc (FSD/SERVER_0_6_SETUP_API.md §1 at e06b8e71), not observed | A watcher can't see when or how much you send to people who also chose this | Each message waits about {latency} (`mean_latency_ms`), at about {speed} (`bytes_per_s`). Uses about {data} a month each way (`monthly_cover_bytes_each_way`) whether you send or not. Calls and files can still be seen. The figures are the row of the node's class for THIS device | Yes |
| PRIVACY | Always hide when I talk (`shaped_only`) | Selectable: the node accepts all three positions and serves no availability member (answered, CIRISServer ebed33ab) | No call or file shows a watcher what you are doing | The same wait and data as the line above. No calls or streams. Files by `files_max_bytes.shaped_only`: 0 reads "Files can't be sent or received in this mode.", N reads "Only files up to {limit} can be sent or received.", null says nothing. People who didn't choose this can't be reached | Yes |
| PRIVACY | Help others connect | On, from `relay.default` at the chosen position (CC ruling 2026-11-30: relay is independent of the privacy option; on at every position, observed). Absent with anonymous, and for a minor or an undeclared age. A serve seat (`relay.is_fact`): a fact line, no control. A phone (`relay.phone_wifi_charging_only`): the line says Wi-Fi while charging; the override is not built (CSD-148 gap `phone-device-state-not-reported`) | Others can reach people through you. With announce on it carries for everyone; with announce off for your contacts only (`relay.reach`, both served: the screen draws the one for the announce answer, never infers it) | Uses your data; routes already handed out can't be recalled. At "Always hide when I talk" it carries only messages and anonymous-tier traffic (`relay.carries.shaped_only`): no unhidden traffic, no calls, and files only up to the limit above. Off: "You can connect through others, but others can't connect through you." | Yes |
| PRIVACY | Anonymous identity | Not chosen; shown and selectable (§2.2.1). Absent for a minor, an undeclared age, add-device, an existing install, a remote client and a serve seat | Nobody can tell which device is yours | You can only choose this when you first set up a device, and it can't be undone. Needs a device that has not joined the network (`setup_anonymous_requires_unannounced`). Until the network is large enough the node refuses it by name (`onion_tier_unavailable_floor`) and the screen says so with the per-layer counts it serves (§2.2.1) | No |
| PRIVACY, phone | Wi-Fi and mobile data, under "Hide when I talk" | Not built (CSD-148 gap `phone-networks-not-drawn`). Today a phone draws the three positions once, sends the one position (the node accepts a single position for both networks, §3.1), and states the mobile-data row of the table beside it | Each network has its own figures, so a contradictory combination cannot be chosen | Hiding on mobile data costs more; Wi-Fi only shows a watcher the phone moved. Today one choice covers both, with the mobile-data cost stated | Yes |
| PRIVACY, phone | "Always hide when I talk", once offered | One setting for the device: both networks on, no network controls | Hidden on every network, so "always" stays true | The option states the mobile data figures | Yes; leaving it for rung 2 keeps both on until changed |
| AI | Agent template (`btn_setup_advanced`) | Ally | As CSD-082 | Chosen once, at setup | No |
| AI | Free AI (`btn_use_free_ai`), or provider and model | As CSD-082 | As CSD-082 | As CSD-082 | Yes, CSD-021 |
| AI | Portal (`btn_portal_connect`) | As CSD-082 | As CSD-082 | As CSD-082 | Not verified |

The PRIVACY step draws, per option, a benefit line and a cost line. The node serves
numbers and tokens, never prose (§3.1): the sentences are the client's own localized
strings keyed by position, and every figure in them is the node's, for this device's
class (`shaping.node_class`), formatted for the locale. The client computes nothing
else. A position, a reach or a refusal token it has no words for is drawn as that
option's disabled state, never as a guess. The earlier "three lists per option, from
the node" and "highlight what differs" have no source on 0.6 and are not built.

**Not shown:** helping on a client-only node, or with anonymous mode. It is shown at all three privacy positions (CC ruling 2026-11-30). With announce off it is still shown and still on by default, but it carries for contacts only (CC ruling 2026-11-30, derived from three passages, not existing text). The take reads "carries for your contacts only; not placed as a relay for strangers while you are not announced". Turning it off means it carries for nobody.
Traces and scoring appear when the node serves them; a disclosure with no `replication` grant has none to ask (`setup_consent_empty`, CSD-083).
**Absent, not greyed:** the anonymous line and helping for a minor or an undeclared
age. The anonymous line is also absent on add-device, an existing install, a remote
client and a serve seat.

#### 2.2.1 Anonymous identity: selectable, refused by name until the network can carry it

Steward ruling, 2026-11-30 (relayed first-hand by CIRISEdge and CIRISServer; CC is
setting the served string). The ruling replaces this card's earlier "held, not
selectable" line:

- The choice is **shown and selectable**. Selecting it asks the node, and until the
  anonymous tier is up the node **refuses** it with one of two reason tokens:
  `onion_tier_unavailable_floor` (a layer has fewer than three relays) or
  `onion_tier_unavailable_liveness` (fewer than three per layer answer). Both show
  CC's string, exactly and with no full stop: "The mesh is not large enough for
  anonymous mode yet". Both show the node's per-layer counts as raw numbers. No
  anonymous identity is created and nothing **falls back**: the choice stays unmade,
  the person's other first-run choices stay as they were, and they pick another option.
- Beside it is the ruled warning: a device that announces now can never become
  anonymous later. To be anonymous once the tier is up means setting up a separate
  device.
- The refusal is a new id, so its strings are new localization keys. They will be
  written from CC's served string when the server's setup API carries it, and not
  before. The string is fixed; the count line waits for the API shape.

**How it is drawn on 0.6** (§3.1, measured 2026-12-05 on a fresh node: `available: false`, token `onion_tier_unavailable_floor`, `relays_per_layer: [0,0,0]`, `min_relays_per_layer: 3`).
The step is PRIVACY, not YOU: the single write carries announce and anonymous together,
and announce is answered on JOIN, so the anonymous line can only be settled after it.
The line is drawn from the `GET`, which already carries the refusal, so tapping it
while the tier is below the floor sends nothing (a `POST` would keep the person's
other choices): the refusal line appears in place by `refusal_token`, the radio does
not take the selection, and Next is unchanged. When the tier is `available` the line
is a real option, and sending it with announce on is refused by the node as
`setup_anonymous_requires_unannounced` (the client does not pre-empt it: the node owns
that rule, §3.1); the refusal is drawn with a way back to JOIN. The counts line is
drawn only when the node serves three numbers (the server's doc says `[]` when no mesh
runs, the live node said `[0,0,0]`).

Words that never reach the screen: "shaped", "shaped only", "link", "relay", "rung", "onion", "mesh" (except in CC's fixed refusal string, which is quoted as ruled).
Options state numbers, never "fastest" or "a bit slower".

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:privacy_rung
    use: emit
    type: unconfirmed
    example: "standard"
    renders: "one radio per position the node serves, each with its benefit and its downside (never empty) and the node's figures for this device's class. A position the client has no words for is disabled and shows its reason line. Selecting previews and writes nothing; Next writes once (`POST /v1/setup/options`, §3.1)"
    tag: "proposed:opt_setup_privacy_*"
    blocked_by: "CIRISServer#853"
  - ceg: x_private:privacy_helping
    use: emit
    type: unconfirmed
    example: "true"
    renders: "'Help others connect', with what it gives and costs, only where §2.2 shows it"
    tag: "proposed:toggle_setup_helping"
    blocked_by: "CIRISServer#853"
  - ceg: x_private:privacy_phone_network
    use: emit
    type: unconfirmed
    example: "wifi"
    renders: "one control per network, each with its own figures"
    tag: "proposed:opt_setup_privacy_network_*"
    blocked_by: "CIRISEdge#942"
  - ceg: x_private:anonymous_identity_listing
    use: emit
    type: unconfirmed
    example: "The mesh is not large enough for anonymous mode yet"
    renders: "a selectable option on PRIVACY (moved from YOU, §2.2.1), with its benefit, its downside ('You can only choose this when you first set up a device, and it can't be undone') and the ruled warning beside it (§2.2.1). Selecting it asks the node; below the floor the refusal shows CC's string and the per-layer counts, the choice stays unmade and nothing falls back"
    tag: "proposed:opt_setup_anonymous_identity"
    blocked_by: "CIRISServer#854"
```

```yaml csd:states
loading: {tag: "proposed:setup_privacy_loading", renders: "'Loading…', with no preview and no invented figure"}
empty: {tag: "proposed:setup_privacy_only_option", renders: "the node served one available option: it is stated with its cost, and the disabled options keep their reason lines"}
error: {tag: "proposed:setup_privacy_error", renders: "'Your privacy settings couldn't be loaded; your device stays at its default.' No fallback copy, no figures. Next works, and the unanswered choice waits for later"}
populated: {tag: "proposed:card_setup_privacy", renders: "the options, their lists, and helping where shown"}
```

### 2.3 Before the wizard: an install the mesh upgrade reset

Server 0.6 starts a new mesh (v62). Where it starts over a home that held the 0.5.x
mesh, it sets the old data aside and reports `prior_mesh` on `GET /v1/setup/status`
until setup completes. That install is a first run with nothing carried over: no
owner, contacts or files. Steward, 2026-11-30: "existing installs need an explanation
that the CIRIS mesh has been upgraded to v2, and all contacts and files will need to
be re-added".

So, on a first run whose node reports `prior_mesh`, one screen comes before the
first-run route (Login, or Setup under the HA addon). It is
`Screen.MeshUpgraded`, tagged `screen_mesh_upgraded`:

| tag | says |
|---|---|
| `txt_mesh_upgraded_title` | the mesh has been upgraded |
| `txt_mesh_upgraded_body` | version 2 is a new start; nothing carries over, so this device is set up again from the beginning, including how you sign in |
| `txt_mesh_upgraded_readd` | contacts and files need to be added again |
| `txt_mesh_upgraded_archive` | the old data stays on this device for 30 days after setup finishes, then is deleted; the new mesh can't use it and the app can't bring it back |
| `btn_mesh_upgraded_continue` | "Set up again": goes on to the first-run route |

It asks nothing and writes nothing. When `prior_mesh` is absent (a new install, or a
0.5.x node) it does not appear, and the client keeps no record of its own: the node
did the reset, so the node's word decides. Back stays on the screen, as on Login and
Setup. Under the HA addon the client does not run the node, so its loopback read fails
and nothing is shown. That is an accepted gap with no HA installs on 0.6.

### 2.4 The screen as a function of its inputs (CSD/5)

This card has no surface of its own: its choices are drawn on the wizard that
CSD-082 and CSD-083 draw, and they adopt CSD/5 with those cards. The one screen this
card draws alone is §2.3's upgrade notice, and the blocks below are that screen
(`FSD/CSD5.md`, how-to in `FSD/CSD5_GUIDE.md`). Its flow id is `first_run`.
`packaging/check_csd5.py` walks it and checks the thirteen laws; `formal/csd5/CSD088.tla`
is the same model for TLC.

The notice is a function of nothing. CIRISApp reads `prior_mesh` from
`GET /v1/setup/status` at the node URL before it routes, and draws this screen only
when the member is there; a failed read draws nothing extra and goes on to the
first-run route. The screen asks nothing and writes nothing, so it has no read, no
local value and no write, and the model has one state.

```yaml csd:inputs
context: []
```

```yaml csd:view
flow: first_run
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/MeshUpgradedScreen.kt
instances:
  - {id: upgraded_title, primitive: FieldRow, was: txt_mesh_upgraded_title}
  - {id: upgraded_body, primitive: FieldRow, was: txt_mesh_upgraded_body}
  - {id: upgraded_readd, primitive: FieldRow, was: txt_mesh_upgraded_readd}
  - {id: upgraded_archive, primitive: FieldRow, was: txt_mesh_upgraded_archive}
```

```yaml csd:acts
acts:
  - {id: upgraded_continue, effect: [{leave: true}], was: btn_mesh_upgraded_continue}
```

The screen root keeps `screen_mesh_upgraded`, a shell tag (`screen` is the shell's
prefix, not a primitive's). The five tags under `was:` are the rename this card
would take when its flow is written; nothing is renamed now.

### 2.5 The PRIVACY step

The step is its own card, **CSD-148** (flow `setup_privacy`): its CSD/5 model, its flow, its QA
plan and its code gaps are there. This card keeps the order of the whole first run, every choice's
benefit and cost (§2.2) and the route contract the step reads and writes (§3.1), which CSD-148 cites.

## 3. Contracts (who)

| value | endpoint | owner | state |
|---|---|---|---|
| the items (`choice-item`), the same object as the queue's | `GET /v1/setup/privacy-choices` with the Join answer as a parameter, `{"data": …}` as `consent-disclosure`, evaluated for class, locale and that answer, so "Everything on" does not overclaim with announce off | CIRISServer | **not built** (CIRISServer#853, S2, with client 0.5.239) |
| the same, with AI | a thin read route on the agent over `ciris_server.privacy_choices()`, as `routes/setup/providers.py:85` | CIRISAgent | **not built**. The agent has no write route |
| the choice | `POST /v1/setup/privacy-choices` at the **node URL**: loopback only before the claim, owner session after | CIRISServer | **not built** (S2) |
| the choice surviving the no-AI replacement, a crash or a phone kill | a hold file under the home, read at compose; an owner-signed `config:*` row supersedes it after the claim | CIRISServer | **not built** (S3) |
| the settings | `net.shaping_opt_in`, `net.shaping_opt_in_cellular`, `net.shaped_only`, `net.relay_offering`. The rung is derived, never stored: 1 both opt-ins off; 2 at least one on, `shaped_only` off; 3 `shaped_only` and both on. A write of `shaped_only` with an opt-in off is refused | CIRISServer | **not built** (S1, 0.5.245) |
| a phone's facts | `shaping_set_device_state`, before the table is read, or a phone sees the wrong class | CIRISClient · CIRISEdge | **not built** (C2, E8) |
| the anonymous choice and its refusal | a selectable `choice` option. Selecting it is refused with `onion_tier_unavailable_floor` or `onion_tier_unavailable_liveness` and the per-layer counts (§2.2.1) | CIRISServer | built on 0.6 (CIRISServer `feat/0.6-v62-47` @ 2dbf39d0, §3.1); no client UI yet |
| an unanswered choice, later | the `self` queue (CIRISServer#851, not built); until then a notice on CSD-032's surface | CIRISServer | **not built** (S4) |
| an upgraded home (§2.3) | `GET /v1/setup/status` at the **node URL**: `prior_mesh: {edition, reset_at, archive_until}` until setup completes, absent otherwise. The old data is moved to `<home>/archive/mesh-v1-<date>/`, never read, and deleted 30 days after a successful setup. `archive_until` is `null` while the field is served (it is set when setup completes, and the field then disappears) | CIRISServer | built on 0.6 (`feat/0.6-v62-47` @ 2dbf39d0); the client reads it (§2.3) |

On edition 2 the rows above that name `privacy-choices` and the four `net.*` settings are
replaced by §3.1. 0.5 is retired (2026-12-05), so nothing is built against those rows and
the PRIVACY step has no "too old" state: a read that does not answer is a failed read.

### 3.1 On 0.6 (edition 2): `/v1/setup/options`

Agreed with CIRISServer on 2026-11-30 and built the same day: CIRISServer
`feat/0.6-v62-47` @ 2dbf39d0, `FSD/SERVER_0_6_SETUP_API.md`, `tests/setup_first_run.rs`
10/10. The claim-gated half (the owner session after the claim) can't be run until
persist's owner-binding fix lands. GET and the pre-claim POST work on any fresh 0.6 home.
On a v62 node it replaces the `privacy-choices` rows above. The
source of truth for the numbers is CIRISEdge `src/mesh/shape/book.rs`
`ShapingPolicy::wizard_class_table(link_count)`, and `src/mesh/onion_status.rs` for
anonymous mode. Edge 47.0.0's tag waits on the client confirming the served numbers
match that table, at the bulk-plane commit edge names.

`GET /v1/setup/options` at the node URL. It is open before the claim (numbers and
tokens, no personal data), so a remote client shows it read-only, and readable by
the owner session after. The body:

- `announce.default`
- `shaping`:
  - `node_class`: `server`, `home`, `phone_wifi` or `phone_cellular`. A phone
    build always reports `phone_wifi`, because the node can't see the network, so a
    phone shows both its wifi and cellular positions whatever this says.
    `CIRIS_DEVICE_CLASS` overrides it;
  - `positions`: `off`, `offering`, `shaped_only`;
  - `default_position`: a position, or on a phone `{wifi, cellular}`;
  - `link_count`;
  - `files_max_bytes`: per position, the largest file this position carries
    over a shaped link. `null` means no shaped-link bound (the node's 1 MiB inline
    cap still applies). `0` means no files at this position yet. In 0.6.0 it is
    `{"off": null, "offering": null, "shaped_only": 0}`: the shaped tier carries
    rows only, and the in-row file member is not decided (CC, persist). It becomes
    the steward's bound, 16 KiB for a whole file, once that member lands, with no
    client release. The wizard words the shaped-only file line from this number
    and never from a literal ("no files at this level yet" for 0, "only very small
    files, up to N" otherwise). A file over the bound is refused, on upload and on
    pull, with `mesh_shape_file_too_large` (413). While the bound is 0, a file
    within the future bound (16 KiB or under) is refused with
    `mesh_wire_shape_never_shaped` (409) instead. Both carry `{size}`, and the
    client keys its message on the token;
  - `classes[4]`: edge's row field for field (`class`, `on_by_default`,
    `mean_latency_ms` (null for off), `bytes_per_s`, `monthly_cell_bytes_each_way`,
    `monthly_cover_bytes_each_way`), plus `file_1mb_ms`, computed by the server.
- `relay`:
  - `default`, a map keyed by position. All three positions are true, because CC
    ruled relay independent of shaping;
  - `carries` (`shaped_only`: `rows_and_tier_packets`);
  - `can_opt_out`, false on a serve seat;
  - `phone_wifi_charging_only`;
  - `is_fact`, true on a serve seat, which shows relay as a fact and not a choice;
  - `reach`: `{"announced": "all", "unannounced": "contacts_only"}`, always both.
    The screen shows the take for whatever announce is set to at that moment, never
    inferring it. As with `default` by position, GET serves every answer the person
    can reach before the POST.

  GET lists what this node can choose, not what has been chosen, so `relay` is
  always served, even after anonymous mode is kept. The **client** hides the relay
  control whenever anonymous is selected, and sends `relay: true` (the default) in
  that case. The node applies it at the next start.
- `anonymous`: `available`, `refusal_token`, `text`, `relays_per_layer[]`,
  `min_relays_per_layer` (3).

`POST /v1/setup/options {announce, shaping, relay, anonymous}`, all four required.
On a phone, `shaping` is `{wifi, cellular}` (a single position is accepted and used
for both). Loopback only before the claim, owner session after.
`200 {applied, effective}`, where `effective` is always `"next_start"` at edge
000e2739: edge can't change shaping, relay or announce on a running mesh, so the node
keeps the choices and applies them when the mesh next starts. The screen says the
choices take effect on the next start and never claims they are live. Otherwise it
answers a refusal in the shape of the node's other refusals:
`409 {reason_id, field, text, relays_per_layer}`. The reason ids, in the order the
node checks them:

1. `setup_anonymous_requires_unannounced`, for announce and anonymous together.
   This is checked first, so the reason is stable;
2. `onion_tier_unavailable_floor` or `onion_tier_unavailable_liveness`, for anonymous
   mode below the floor;
3. `setup_seat_must_relay` (`field: relay`), for relay off on a serve seat. The screen
   never offers that, because `is_fact` is true there.

The same body shape also comes back as 400 `setup_options_bad_request` (`field` is
`body`, or `shaping` for a per-network object on a node that isn't a phone) and as 503
`setup_options_store_unavailable` (the choices could not be saved). All of these are
flat tokens, keyed directly in en.json.

On a refusal **nothing** is applied, the other choices included, and the person
submits again. The screen keys its words on `reason_id`; `text` is only the fallback.
Benefits and downsides are the client's own localized strings, keyed by choice and
position. The node serves numbers and tokens, never prose, except CC's one fixed string.

**The client computes nothing.** Numbers are raw values from the node, formatted
for locale. A word it does not know renders as the option's disabled state.

**Every refusal the step draws, by reason id** (the screen keys on `reason_id`; `text` is
the English fallback; a flat token is a top-level key of the bundle). `en.json` column read
2026-12-05:

| `reason_id` | status | `field` | drawn as | in `en.json` |
|---|---|---|---|---|
| `setup_anonymous_requires_unannounced` | 409 | `anonymous` | the refusal line and a way back to JOIN | no |
| `onion_tier_unavailable_floor` | 409, and `anonymous.refusal_token` on the `GET` | `anonymous` | CC's string and the counts | no |
| `onion_tier_unavailable_liveness` | 409, and `refusal_token` | `anonymous` | CC's string and the counts | no |
| `setup_seat_must_relay` | 409 | `relay` | a line; the control is never offered where it can fire | no |
| `setup_options_bad_request` | 400 | `body`, or `shaping` | "your choices couldn't be read", Try again | no |
| `setup_options_store_unavailable` | 503 | `body` | "couldn't be saved", Try again | no |
| (none) | no answer, a bare 404, a 5xx, a plain-text 403 | | "not known": re-read, never drawn as a refusal | n/a |
| `mesh_shape_file_too_large`, `mesh_wire_shape_never_shaped` | 413, 409 | | not this step: a file refused later at the chosen position | yes, both |

A reason id the client has no key for is drawn with the node's `text`, and the unknown id is
logged (it is not a transport failure). Refused or not, **nothing** was kept, the other
choices included, and the person submits again.

#### 3.1.1 What was measured, and what was not

Measured 2026-12-05 on wheel CIRISServer e06b8e71, a fresh unclaimed node started with
`--bootstrap none`, from this machine, with no sign-in:

| call | answer |
|---|---|
| `GET /v1/setup/options` | 200. `announce.default: true`. `shaping`: `node_class: home`, `positions: [off, offering, shaped_only]`, `default_position: "off"`, `link_count: 8`, `files_max_bytes: {off: null, offering: null, shaped_only: 0}`, four `classes` (`server`, `home`, `phone_wifi`, `phone_cellular`; each with `bytes_per_s`, `file_1mb_ms`, `mean_latency_ms`, `monthly_cell_bytes_each_way`, `monthly_cover_bytes_each_way`, `on_by_default`; only `server` is on by default). `relay`: `can_opt_out: true`, `is_fact: false`, `phone_wifi_charging_only: false`, `default: {off, offering, shaped_only}` all true, `carries: {shaped_only: rows_and_tier_packets}`, `reach: {announced: all, unannounced: contacts_only}`. `anonymous`: `available: false`, `refusal_token: onion_tier_unavailable_floor`, `text: "The mesh is not large enough for anonymous mode yet"`, `relays_per_layer: [0,0,0]`, `min_relays_per_layer: 3` |
| `POST /v1/setup/options` with `{}` | 400 `setup_options_bad_request`, `field: body` |
| `POST` with `announce: true` and `anonymous: true` | 409 `setup_anonymous_requires_unannounced`, `field: anonymous`. Checked before the tier, so it answers even though the tier is below the floor |
| `POST` with `shaping: "bogus"` | 400 `setup_options_bad_request`, `field: body` (not `shaping`: the body failed to parse as an untagged enum) |

**Not measured** (taken from §3.1 and the server's route table and doc only): a successful
write and its `{applied, effective}` body, a read back after a write (GET lists what can be
chosen, so nothing echoes what was kept), the phone `{wifi, cellular}` form, the
`onion_tier_unavailable_*` and `setup_seat_must_relay` refusals, the 503, a `POST` from a
non-loopback caller before the claim (the doc says 403, plain text, no reason id), the
owner-session half after the claim, and `default_position` as an object.

**Where the card and the live answer differ**, and what this card now says:

| card said | node says | now |
|---|---|---|
| anonymous is asked on YOU after the age band | one `POST` carries announce and anonymous together; announce is answered on JOIN | asked on PRIVACY (§2.2, §2.2.1) |
| "Selecting it asks the node" | the `GET` already carries `available` and `refusal_token`; a `POST` would keep the other choices | a tap below the floor draws the refusal from the `GET` and sends nothing |
| rung 1 "arrives in under a second" | no figure for `off` is served (`mean_latency_ms` is for shaped rows) | "nothing is added to how long a message takes"; no literal number |
| rung 3 "A 1 MB file takes {file_1mb_s}" | `files_max_bytes.shaped_only` is 0, so no file is carried there | the files line is keyed on `files_max_bytes`; `file_1mb_ms` is served and drawn nowhere on 0.6.0: no position sends files over the shaped link (answered, CIRISServer ebed33ab) |
| rung 3 "listed, disabled" | the node serves no availability member and accepts all three positions | selectable, with its files cost from `files_max_bytes` (CSD-148 §2.1) |
| three lists per option from the node | numbers and tokens only | client strings keyed by position, node figures in them (§2.2) |
| `relays_per_layer` raw numbers | `[0,0,0]` live, `[]` in the server's doc when no mesh runs | counts drawn only when three numbers are served |
| §4.3 "applies at once" | `effective: next_start`, always | the step says the choices start working the next time CIRIS starts (§4) |
| announce is applied after the claim by `POST /v1/federation/announce` (CSD-147) | `options.announce` is also a member of this write | both are sent and both stay: different facts (answered; CSD-148 §6) |
| the home class costs | `home` row: 2,800 bytes a second, 58,060,800,000 bytes a month each way (`monthly_cell_bytes_each_way`) and 67,018,752,000 (`monthly_cover_bytes_each_way`) | the screen states the on-the-wire figure (`monthly_cover_bytes_each_way`, "cell bytes plus seal, packet header and proof overhead" in the server's doc) and says it plainly, about 67 GB a month each way on a home node; whether that is edge's intended figure for eight links is Edge's to confirm (§6) |

### 3.2 On 0.6 (edition 2): what was observed

Gate on `"edition": 2` from `GET /v1/federation/conformance`, never on the server's
version string; a 0.5.x node has no `edition` member and keeps the rows of §3.
Observed on a real 0.6 node, 2026-12-02:

| value | 0.6 |
|---|---|
| the first run, end to end | works through the desktop app: setup, the claim and sign-in |
| the node's codes, `GET /v1/self/node-code` | keeps the V1 `code`, which is what the claim uses, and adds `contact_code`, `contact_qr_payload` and `contact_code_unavailable` (V4, CIRISServer 844c0a74). `contact_code` is for device and admin flows; the person's "add me" code is `/v1/self/contact-code` (CSD-092) |
| my contact code, `GET /v1/self/contact-code` | answers 200 after a claim, format `fedcode-e2` |
| the choices, `/v1/setup/options` (§3.1) | built on the server; no client UI calls it |

In this tree the client reads none of the V4 members (gap `self-node-code`, §6.1). It calls
`/v1/setup/options` (§3.1, §4) and draws the PRIVACY step from it.

## 4. Flow (how)

0. **An upgraded home:** on a first run, the client reads `prior_mesh` from the
   node. If it is there, §2.3's screen shows first, and its button continues to the
   first-run route. Any failure reading it shows nothing extra.
1. **PRIVACY** is CSD-148's flow (§4 there): it reads `GET /v1/setup/options` when it opens, draws the node's own
   figures, writes `POST /v1/setup/options` once on Next, and never holds Next up. What it could not send reaches
   CSD-147. On add-this-device it comes after the join (§2.1) with `adult` false.

**Existing installs never see this step.** Nothing flips on upgrade. An operator
notice states the cost and the choice. The canonical stays off until measured, on
the steward's go, and nothing may claim that it shapes.

## 5. QA plan

The upgrade notice (§2.3) is drivable once a 0.6 node exists. Its CSD/5 model (§2.4) has one state: the notice reads and writes nothing, and its lines and its button are always drawn. TLC agrees on `formal/csd5/CSD088.tla`. The 0.6 lines of §3.2 were observed on a real 0.6 node on 2026-12-02; the rest of §3 is read from server source. On a 0.5.x home
upgraded to 0.6, the first run shows `screen_mesh_upgraded`, and
`btn_mesh_upgraded_continue` reaches Login. On a new 0.6 home, the first run goes
straight to Login. `PriorMeshTest` covers the parse.

The PRIVACY step's QA plan and unit tests are CSD-148's. What was observed on a node and what was read from server source is §3.1.1.

## 6. Delta — card vs API vs CC

| gap | who | note |
|---|---|---|
| Option names are proposed | CIRISClient C6 | settled before translation, or 29 languages inherit a rename |
| Portal pairing later | CIRISClient | it runs over `/v1/setup/connect-node`; a later path is not verified |
| A room of more than eight direct members | CIRISEdge Q16 | open; "Connected at once" may need a rooms line |
| Rooms over the onion | CIRISConstitution#202 | nothing user-facing mentions them until ruled and working |
| anonymous with announce on, before the tier is up | CIRISServer | the node refuses only on `POST`; a GET member saying "needs an unannounced device" would let the screen say it before Next |

**Open and not blocking:** rooms over the onion (CIRISConstitution#202), whether
scoped links count within the eight, and stable homing. No screen mentions any of
them.

### 6.1 Cited from the model, and where the code lags

The card cites the model; it does not restate it. `packaging/check_csd_model.py`
holds these lines to the pinned `transitions.json` and `STATE_TABLE.tsv`. The claim
that ends a first run is the owner-signed `self:delegates_to` (owner binding).

```yaml csd:model
- var: node.claim
  states: 'unclaimed claimed'
  code: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/models/NodeOwnership.kt
  code.unclaimed: '^\s*FRESH,'
  code.claimed: '^\s*CLAIMED;'
- act: 'self:delegates_to authorize'
  roles: 'self'
  policy: 'cosigned'
  confirm: 'true'
```

Every place the code does not do what this card says. Each entry is checked
against the tree by `packaging/check_csd_code_gaps.py`, and is deleted in the
commit that closes it.

```yaml csd:code_gaps
- id: self-node-code
  card: 'on edition 2 the node''s codes are read from GET /v1/self/node-code: the V1 code for the claim, and contact_code (V4) for device and admin flows'
  code: 'the claim reads GET /v1/federation/node-code, and no V4 member is read; setup on 0.6 still worked through the desktop app'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/api/CIRISApiClient.kt
  open_until: 'v1/self/node-code'
```

**Open questions from the 0.6 run.**

1. **Does the claim need `/v1/self/node-code` at all on 0.6?** Setup worked through
   the desktop app while the client read `/v1/federation/node-code`. Who answers:
   CIRISServer, whether that route stays on 0.6 or the desktop path never needed it.
2. **Which code does a just-claimed person share? Closed:** their own code,
   `/v1/self/contact-code` (`fedcode-e2`). The node-code's `contact_code` is for device
   and admin flows (CIRISServer).
