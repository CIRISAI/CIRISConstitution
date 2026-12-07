# CSD-148 — Setup privacy (the wizard's PRIVACY step)

**CSD**: CSD-148 · **Standard**: CSD/5 (`CSD5.md`) · **Origin**: steward 2026-12-05, "I did not see the shaping/onion options in the wizard", and the first-run card's own ask (CSD-088, "make sure the first run wizard choices are clear - with benefit and downside")
**Spec**: CIRISEdge `FSD/PRIVACY_MODES.md` (locked at 0f3a33da); the node's routes `GET` and `POST /v1/setup/options` (CIRISServer `FSD/SERVER_0_6_SETUP_API.md`, e06b8e71)
**Pairs with**: CSD-088 (the order of the whole first run, every choice's benefit and cost, and the route contract in its §3.1, which this card cites and does not restate), CSD-082 and CSD-083 (the wizards the step sits in), CSD-147 (the chain after the last step, which sends what this step could not), CSD-093 (add this device), CSD-032 (changing a choice later)
**Flow**: `testing/flows/drafts/csd-148-setup-privacy.yaml` (a draft, not yet run on a node)

```yaml csd:stage
stage: building
owner: CIRISClient
```

## 1. Mission (why)

**Before the person's device joins anything, they say how much of it can be seen, and
what each answer costs.** Every position on the step is the node's own: the wait, the
speed and the data each one uses are the figures of this device's class, read from the
node and never typed here. Nothing starts unanswered under CC 4.5.13 because nothing on
this step sends the person's content or traces beyond their circle; what is
preselected is the node's default, its cost on screen, and **Next is never held up**:
a person who touches nothing keeps the node's defaults, and a read that failed goes on
with nothing written.

Serves **CC 4.5.13** (choice as data, a held answer is applied after the claim, an item
that writes nothing outward applies at once) and the CC ruling of 2026-11-30 that
helping others connect is independent of the privacy option.

## 2. Surface (what)

The step comes after JOIN (new identity) or after the join (add this device, CSD-088
§2.1) and before the AI step. Without an AI step it is the last step and its Next reads
Finish. It reads `GET /v1/setup/options` when it opens and again on Back, and writes
`POST /v1/setup/options` once, on Next. The rows (what is preselected, the benefit and
the cost of each) are in CSD-088 §2.2 under PRIVACY; the sentences are the client's own
strings keyed on the node's numbers and tokens, and the node serves no prose.

### 2.1 What is drawn

Four choices, as the node serves them:

- **Position** (`shaping.positions`): `off` ("everything on"), `offering` ("hide when I
  talk") and `shaped_only` ("always hide when I talk"), each with the cost of THIS
  device's class. All three are selectable: the node serves no availability member for a
  position and accepts all three (CIRISServer `src/setup_options.rs` at ebed33ab). Each
  position's files line is the node's `shaping.files_max_bytes` for it, never a literal:
  0 reads "Files can't be sent or received in this mode.", a number reads "Only files up
  to {limit} can be sent or received.", and null (no shaped-link bound, the 1 MiB inline
  cap applies) says nothing. `file_1mb_ms` is served and drawn nowhere on 0.6.0: no
  position sends files over the shaped link. The data figure is
  `monthly_cover_bytes_each_way` for this device's class at `link_count` links, stated as
  the node gives it, however large it is.
- **Help others connect** (`relay`): on by default at every position. Absent under
  anonymous, for a minor or an undeclared age; a serve seat shows it as a fact with no
  control. The line says what it reaches (`relay.reach`, for the announce answer) and
  what it carries.
- **Anonymous** (`anonymous`): adult only, never preselected. While the node refuses it
  (today: below the floor) the line is drawn as unavailable; tapping it draws the node's
  reason and counts, selects nothing and sends nothing.
- **Announce** is answered on JOIN and travels in the same write; this step only
  repeats it, it does not ask it again.

### 2.2 What the model leaves free, and who decides

`adult` (the age band YOU recorded) and `audience` (the announce answer from JOIN) come
from the wizards. The grammar's `hands_off` takes one card, and each wizard already
hands off to CSD-147, so this card cannot declare the second hand-off. **Until a card
may take a second hand-off, `adult` and `audience` are free in the model:** every
valuation is explored, which over-approximates and is safe, and the Kotlin fixes them from
the wizard's state. Decided by CIRISConstitution (the grammar), with the owner of
CSD-082/083.

**Four writes, one route.** L12 holds a write to what the screen drew, and some members
are not always drawn (helping is absent under anonymous, for a minor and on a serve
seat; anonymous is absent while the node refuses it). A member the person was not shown
is the node's own default, so the client sends the same four wire members in every case
and the model names the write by what was drawn: `keep_all`, `keep_anon`, `keep_relay`,
`keep_plain`. The write puts no row on the node and is not confirmed: the node keeps the
choices and applies them at its next start (`effective: next_start`), and the step says so.
A phone whose two networks default differently, with nothing picked, sends no write
(`keep_defaults`): the node's defaults stand.

The model passes the gate's thirteen laws; `packaging/check_csd5.py` walks it.

```yaml csd:inputs
context: []
# What the wizards hold (the age band and the announce answer) is read from the wizard's own state as `wizard`, a local read: every
# valuation is explored, which over-approximates and is safe. The grammar's `hands_off` takes one card, so a second hand-off
# cannot be declared yet (section 2.2).
local:
  # `default` = the node's own `default_position` stands (preselected, its cost on screen). The three positions are the node's `positions`;
  shaping:   {type: enum, values: [default, "off", offering, shaped_only]}
  # `default` = the node's `relay.default` at the chosen position stands (on, at every position today).
  relay:     {type: enum, values: [default, "off"], lives_while: "wizard.adult and options = ok and options.can_opt_out and not anon_pick"}
  # Anonymous is not chosen until picked, and only an available tier takes the pick.
  anon_pick: {type: bool, lives_while: "wizard.adult and options = ok and options.anon_tier = available"}
  # The person tapped the anonymous line while the node refuses it: the refusal is drawn, nothing is selected.
  anon_asked: {type: bool, lives_while: "wizard.adult and options = ok and options.anon_tier != available"}
  options_result: {type: enum, values: [none, kept, refused, failed], keyed_on: reason_id, reasons: [setup_anonymous_requires_unannounced, onion_tier_unavailable_floor, onion_tier_unavailable_liveness, setup_seat_must_relay, setup_options_bad_request, setup_options_store_unavailable]}
reads:
  # The wizard's own state at this step (not a request). `adult` is true only for an adult age answer: a minor and an undeclared age get neither
  # the anonymous line nor helping. The announce answer from JOIN goes into the write as `announce` and decides nothing here.
  wizard:
    via: local
    of: []
    carries:
      adult: {type: bool, facet: data}
  # GET /v1/setup/options at the node URL: open before the claim, the owner session after (CIRISServer e06b8e71, FSD/SERVER_0_6_SETUP_API.md §1).
  # Observed on a fresh 0.6 node 2026-12-05. A bare 404 and no answer are both `failed`: 0.5 is retired, there is no too-old state.
  options:
    via: {verb: GET, path: /v1/setup/options}
    of: []
    carries:
      phone:         {type: bool, facet: data}
      can_opt_out:   {type: bool, facet: data}
      is_fact:       {type: bool, facet: data}
      # `default_position` is an object whose two networks differ: nothing is preselected (not measured; the 0.6 doc shows off and off).
      default_split: {type: bool, facet: data}
      # anonymous.available and anonymous.refusal_token: `other` is a token this client has no words for.
      anon_tier:     {type: enum, values: [available, floor, liveness, other]}
      # anonymous.relays_per_layer holds three numbers (observed [0,0,0]; the server's doc says [] when no mesh runs).
      counts:        {type: bool, facet: data}
      # relay.phone_wifi_charging_only: the help line says Wi-Fi while charging (the override is not built, gap `phone-device-state-not-reported`).
      charging_only: {type: bool, facet: data}
    where:
      # a serve seat shows helping as a fact; every other node lets it be turned off (relay.is_fact is `seat`, can_opt_out is `!seat`, e06b8e71)
      - "options.can_opt_out or options.is_fact"
      - "not (options.can_opt_out and options.is_fact)"
  # The refusal's own reason id, read from the 409 or 400 body of `keep` (as `held_key` in CSD-147): no request of its own.
  refusal:
    via: local
    of: []
    carries:
      reason: {type: enum, values: [unannounced, floor, liveness, seat, bad_request, store, other]}
writes:
  # POST /v1/setup/options {announce, shaping, relay, anonymous}, all four members, at the node URL. Loopback only before the claim, the owner
  # session after. It puts no row on the node: the node keeps the choices in its home and applies them at the next start (`effective: next_start`).
  # So it is not confirmed (CC 4.5.13: an item that writes nothing outward applies at once), and the step says when it takes effect.
  # Not in_flight: the node keeps the choices and answers at once (a file written and renamed), so there is no progress to draw and no Stop.
  # One route, four writes, because L12 holds a write to what the screen drew: a member whose control is not drawn (helping hidden under
  # anonymous, absent for a minor or a serve seat; anonymous absent while the node refuses it) is the node's own default, not a thing the
  # person was shown. `keep_all` draws both controls, `keep_anon` the anonymous one, `keep_relay` the helping one, `keep_plain` neither.
  keep_all:   {via: {verb: POST, path: /v1/setup/options}, sends: [shaping, relay, anon_pick], row: null, confirm: false, observed_by: options}
  keep_anon:  {via: {verb: POST, path: /v1/setup/options}, sends: [shaping, anon_pick], row: null, confirm: false, observed_by: options}
  keep_relay: {via: {verb: POST, path: /v1/setup/options}, sends: [shaping, relay], row: null, confirm: false, observed_by: options}
  keep_plain: {via: {verb: POST, path: /v1/setup/options}, sends: [shaping], row: null, confirm: false, observed_by: options}
defs:
  relay_drawn: "wizard.adult and options = ok and options.can_opt_out and not anon_pick"
  anon_drawn:  "wizard.adult and options = ok and options.anon_tier = available"
```

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:setup_privacy_shaping
    use: emit
    type: "enum[default,off,offering,shaped_only]"
    example: default
    renders: "the position the person picked among the positions the node serves, each with what it costs for this device's class; nothing is chosen for them"
    tag: opt_setup_privacy_shaping.default
  - ceg: x_private:setup_privacy_relay
    use: emit
    type: "enum[default,off]"
    example: default
    renders: "helping carry others' traffic: on by default, shown as a fact on a serve seat, absent for a minor, and hidden while anonymous is picked"
    tag: opt_setup_privacy_relay.default
  - ceg: x_private:setup_privacy_anonymous
    use: emit
    type: "bool"
    example: false
    renders: "the anonymous tier, offered only to an adult and only where the node serves it; a refused tier is drawn with its reason and nothing is selected"
    tag: opt_setup_privacy_anonymous.true
  - ceg: x_private:setup_privacy_options
    use: read
    type: "enum[idle,pending,failed,ok]"
    example: ok
    renders: "what the node serves at GET /v1/setup/options: the positions, their cost, and whether helping can be turned off"
    tag: state_setup_privacy_options
  - ceg: x_private:setup_privacy_options_result
    use: display-only
    type: "enum[none,kept,refused,failed]"
    example: refused
    renders: "how keeping the choices ended: the node's refusal by reason id, or not known when no answer came"
    tag: txt_setup_privacy_not_known
```

```yaml csd:states
populated: {tag: state_setup_privacy_options, value: populated, renders: "the positions the node serves, each with its cost for this device, and the controls that apply to this person"}
empty:     {tag: state_setup_privacy_options, value: idle, renders: "the options have not been asked for yet"}
loading:   {tag: state_setup_privacy_options, value: loading, renders: "the options are being read from the node"}
error:     {tag: state_setup_privacy_options, value: error, renders: "the options could not be read (no answer or a bare 404): the step says so and keeps nothing"}
```

```yaml csd:view
flow: setup_privacy
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupPrivacyStep.kt
instances:
  - {id: title, primitive: FieldRow}
  - {id: intro, primitive: FieldRow}
  - {id: figures_for_device, primitive: FieldRow, present: "options = ok"}
  - id: options
    primitive: StateBlock
    of: options
    states:
      idle: "options = idle"
      loading: "options = pending"
      error: "options = failed"
      populated: "options = ok"
  # The positions the node serves, each with what it costs for THIS device's class, from the node's table.
  - {id: shaping, primitive: Choice, var: shaping, was: 'opt_setup_privacy_shaping.$position', present: "options = ok", on_change: [{drop: [refusal, options_result]}]}
  - {id: shaping_default_split, primitive: FieldRow, present: "options = ok and options.default_split and shaping = default"}
  - {id: phone_networks, primitive: FieldRow, present: "options = ok and options.phone"}
  - {id: relay, primitive: Choice, var: relay, was: opt_setup_privacy_relay, present: "wizard.adult and options = ok and options.can_opt_out and not anon_pick", on_change: [{drop: [refusal, options_result]}]}
  - {id: relay_fact, primitive: FieldRow, present: "wizard.adult and options = ok and options.is_fact and not anon_pick"}
  - {id: relay_carries, primitive: FieldRow, present: "wizard.adult and options = ok and not anon_pick"}
  - {id: relay_phone, primitive: FieldRow, present: "wizard.adult and options = ok and options.charging_only and not anon_pick"}
  - {id: relay_reach, primitive: FieldRow, present: "wizard.adult and options = ok and not anon_pick"}
  - {id: anonymous, primitive: Choice, var: anon_pick, present: "wizard.adult and options = ok and options.anon_tier = available", on_change: [{drop: [refusal, options_result]}]}
  - {id: anon_warning, primitive: FieldRow, present: "wizard.adult and options = ok"}
  - {id: anon_floor, primitive: FieldRow, present: "wizard.adult and options = ok and anon_asked and options.anon_tier = floor"}
  - {id: anon_liveness, primitive: FieldRow, present: "wizard.adult and options = ok and anon_asked and options.anon_tier = liveness"}
  - {id: anon_other, primitive: FieldRow, present: "wizard.adult and options = ok and anon_asked and options.anon_tier = other"}
  - {id: anon_counts, primitive: FieldRow, present: "wizard.adult and options = ok and anon_asked and options.counts"}
  - {id: next_time, primitive: FieldRow, present: "options = ok"}
  - {id: refused_unannounced, primitive: FieldRow, present: "options_result = refused and refusal = ok and refusal.reason = unannounced"}
  - {id: refused_floor, primitive: FieldRow, present: "options_result = refused and refusal = ok and refusal.reason = floor"}
  - {id: refused_liveness, primitive: FieldRow, present: "options_result = refused and refusal = ok and refusal.reason = liveness"}
  - {id: refused_seat, primitive: FieldRow, present: "options_result = refused and refusal = ok and refusal.reason = seat"}
  - {id: refused_other, primitive: FieldRow, present: "options_result = refused and refusal = ok and refusal.reason in [bad_request, store, other]"}
  - {id: not_known, primitive: FieldRow, present: "options_result = failed"}
```

```yaml csd:acts
acts:
  # Not a control: the read starts when the step opens (the model has no timer), and again on Back (§4).
  - {id: open_read, present: "options = idle", effect: [{ask: wizard}, {ask: options}]}
  - {id: anon_try, present: "wizard.adult and options = ok and options.anon_tier != available", effect: [{set: {anon_asked: true}}]}
  - id: keep_all
    present: "relay_drawn and anon_drawn and options_result != kept and not (shaping = default and options.default_split)"
    effect:
      - issue: keep_all
        on_ok:      [{set: {options_result: kept}}, {leave: true}]
        on_refused: [{set: {options_result: refused}}, {ask: refusal}]
        on_fail:    [{set: {options_result: failed}}, {ask: options}]
  - id: keep_anon
    present: "anon_drawn and not relay_drawn and options_result != kept and not (shaping = default and options.default_split)"
    effect:
      - issue: keep_anon
        on_ok:      [{set: {options_result: kept}}, {leave: true}]
        on_refused: [{set: {options_result: refused}}, {ask: refusal}]
        on_fail:    [{set: {options_result: failed}}, {ask: options}]
  - id: keep_relay
    present: "relay_drawn and not anon_drawn and options_result != kept and not (shaping = default and options.default_split)"
    effect:
      - issue: keep_relay
        on_ok:      [{set: {options_result: kept}}, {leave: true}]
        on_refused: [{set: {options_result: refused}}, {ask: refusal}]
        on_fail:    [{set: {options_result: failed}}, {ask: options}]
  - id: keep_plain
    present: "options = ok and not relay_drawn and not anon_drawn and options_result != kept and not (shaping = default and options.default_split)"
    effect:
      - issue: keep_plain
        on_ok:      [{set: {options_result: kept}}, {leave: true}]
        on_refused: [{set: {options_result: refused}}, {ask: refusal}]
        on_fail:    [{set: {options_result: failed}}, {ask: options}]
  # A phone whose two networks default differently, with nothing picked: Next sends no write and the node's defaults stand.
  - {id: keep_defaults, present: "options = ok and shaping = default and options.default_split and options_result != kept", effect: [{leave: true}]}
  - {id: retry_read, present: "options = failed", effect: [{ask: options}]}
  - {id: back_to_join, present: "options_result = refused and refusal = ok and refusal.reason = unannounced", effect: [{leave: true}]}
```

Continuing after no answer, and Back, are the wizard's own `btn_next` and `btn_back`, not controls of this step.

## 3. Contracts (who)

The route contract (the served members, the four refusals and their reason ids, the
phone's forms, what was observed and what was only read) is CSD-088 §3.1 and §3.1.1.
Both routes are called by `CIRISApiClient.setupOptionsRead` and `setupOptionsWrite`; the
gate's route map accepts the two `via`s.

## 4. Flow (how)

1. **Opens.** The client reads the node. States: loading, a failed read (no answer, a
   bare 404, a 5xx, a 401 or 403: "couldn't be loaded; this device stays at its default",
   **Try again**; Next still goes on and writes nothing), and populated.
2. **Populated** draws, from the node and from no literal: the positions with the figures
   of `shaping.node_class`, the files line from `files_max_bytes`, helping with its reach
   and what it carries, and the anonymous line with the counts. Preselected, all from the
   node: the position (`default_position`) and helping (`relay.default`). Not preselected:
   anonymous. Selecting previews and writes nothing.
3. **Next** works on the preselected choices without a touch and writes once. Before the
   claim it writes only on this device (`isLoopbackUrl`); after the claim it carries the
   owner session. On a remote client before the claim the step is read-only and nothing is
   sent here: the answers wait for CSD-147.
4. **Answered** (200 `{applied, effective}`): the step says the choices are kept now and
   start working the next time CIRIS starts on this device; it never says they are live.
5. **Refused**: drawn by `reason_id` and `field`, nothing was kept; the person changes the
   choice and presses Next again. For `setup_anonymous_requires_unannounced` the line
   offers Back to JOIN. Any change to a choice clears the refusal.
6. **No answer** (a timeout, a 5xx, a plain-text 403): drawn as "not known", never as
   refused. A second Next after no answer goes on and hands the answers to the chain unsent.
7. **Back** re-reads and keeps the picks the new answer still allows.
8. **What reaches the chain.** CSD-147 sends the same write once, with the owner session,
   after a claim that landed, only when it was not sent here, and the answers lapse if the
   claim never comes (CC 4.5.13).
9. **Add this device:** the device cannot know the age before it, so `adult` is false: no
   anonymous line, no helping.
10. **On a phone** the node reports `phone_wifi` whatever the network is, so the step draws
    the positions once, states the mobile-data row beside them and sends one position for
    both networks (gaps `phone-networks-not-drawn`, `phone-device-state-not-reported`).

## 5. QA plan

Unit tests (`SetupPrivacyTest`, commonTest) carry the `csd-case:` markers the gate
generates. On a real node, `testing/flows/drafts/csd-148-setup-privacy.yaml`:

1. `state_setup_privacy_options` reaches `populated`; the preselected position is the
   node's `default_position`; every figure on screen equals the node's.
2. Every option carries a non-empty benefit and cost, the default included.
3. Selecting writes nothing; Next writes once (`POST` recorded once on the node); the
   screen says the choices start working the next time CIRIS starts.
4. The anonymous line below the floor: tapping it draws the reason and the counts, sends
   nothing, selects nothing.
5. A minor sees no anonymous line and no helping. Add-device the same.
6. A plain-text 403 from a non-loopback caller is "not known", not a refusal.
7. Next is clickable with nothing touched.
8. No internal word ("shaped", "relay", "rung", "onion") appears in `en.json`.

Measured and not measured: CSD-088 §3.1.1.

## 6. Delta — card vs API vs CC

| gap | who | note |
|---|---|---|
| `options.announce` and `POST /v1/federation/announce` | CIRISServer (answered, ebed33ab) | **Two different facts; setup keeps sending BOTH, and neither may be removed.** `options.announce` is the kept choice the mesh reads at its next start (the POST answers `effective: next_start`). The federation announce is the owner's signed act now, which the no-introduction chat depends on (CSD-147 sends it after the claim) |
| anonymous with announce on, before the tier is up | CIRISServer | the node refuses only on `POST`; a GET member saying "needs an unannounced device" would let the screen say it before Next |
| a second hand-off from each wizard | CIRISConstitution | `hands_off` takes one card (section 2.2) |

```yaml csd:code_gaps
- id: phone-networks-not-drawn
  card: 'on a phone, Wi-Fi and mobile data are separate choices under "Hide when I talk", and "Always hide when I talk" is one setting for both'
  code: 'nothing draws a network control; the build sends one position for both networks and states the mobile-data row beside it'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/Setup*.kt
  open_until: 'PrivacyNetworkChoice'
  blocked_on: 'CIRISEdge#942'
- id: phone-device-state-not-reported
  card: 'a phone reports its network and charging state to the node before the table is read (`shaping_set_device_state`), so the node''s class and the Wi-Fi-while-charging help line are right, and the person may override with the cost stated'
  code: 'the client never calls shaping_set_device_state; a phone is reported phone_wifi whatever the network, and the override is not drawn'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/api/CIRISApiClient.kt
  open_until: 'shaping_set_device_state'
  blocked_on: 'CIRISEdge#942'
```
