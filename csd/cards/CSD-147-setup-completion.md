# CSD-147 — Setup completion (the page both wizards end on)

**CSD**: CSD-147 · **Standard**: CSD/5 (`CSD5.md`) · **Origin**: split out of CSD-082 and CSD-083, which ended on this page and each carried the whole chain
**Cited by**: CSD-082 (the with-AI pass, `mode: agent`) and CSD-083 (the run-without-AI pass, `mode: node`); CSD-088 for the order of the choices

```yaml csd:stage
stage: building
owner: CIRISClient
```

## 1. Mission (why)

**Nothing the person said is sent until the claim has landed, and the page says
what became of each thing.** The two wizards ask the questions: who the person
is, their age band, whether to join the federation, whether to send traces and
be scored. They hold the answers. This page is where the answers become acts: the
fed-ID is made when there is none, the node is claimed, and only then are the held
answers applied (announce, the traces choice, Be-scored), the age answer is
recorded, the agent's completion is sent and the signed template's base link is
approved. Serves **CC 4.5.13** (a held answer is not applied before the node is
claimed and lapses if the claim never comes) and **CC 3.2** (the owner signs
their own binding).

The chain is one page of `SetupScreen` that both wizards share. It was written
twice, once in each wizard, and the with-AI wizard no longer fits the gate's
state budget with it: splitting it out is the sound way to keep both inside.

## 2. Surface (what)

```yaml csd:surface
surface: null
screen: Setup
flow_only: true
entry: "the wizards' Finish (CSD-082, CSD-083): the step becomes COMPLETE and the chain starts at once"
exit: "Continue, or by itself after a claim that needs nothing read (CSD-082, CSD-083)"
```

**What the wizards hand over.** The questions stay in the wizards and the answers
come here (`takes:` in the block below): the age band, what became of the steward
step, the announce answer, the traces answer, Be-scored and whether a fed-ID
already exists. A held question's asking instance and its cost are drawn by the
wizard that asks it (the announce toggle, the traces question); the write that
applies the answer is here and names the question it is confirmed by.

**Which holds what.**

| write | confirmed by | placed |
|---|---|---|
| make the fed-ID, if there is none | the YOU step: the step shows what is created and Next is the signing act (CC 4.5.13); gap `mint-no-confirm` for the four facts the step does not show | `key:record` attest, `self` |
| claim this node | none (cell: it does not widen at `self`) | `ownership` authorize, `self` |
| record the age answer | none | `age_self_declared` attest, `self` |
| announce | the announce answer HELD from the JOIN step; ON and recommended: CC 4.5.13 "Announcing starts on, its cost on screen" | `ownership` supersede, `federation` |
| Be-scored grant | CC's cell asks no confirmation (`consent:state` attest at `self`). CC 4.5.13 would have the choice start unanswered and never preselected ("A choice whose answer sends the person's content or their agent's traces beyond their own circle ..."); the wizard draws one checkbox that starts off, so gap `scored-is-a-toggle` | `consent:state` attest, `self` |
| the base link's approval | installing the app IS the approval; held, signed at the claim (Eric 2026-12-05) | `deferral:response:{outcome}` attest, outcome approved, placed at `federation` from the owner's own space (`self`): it widens by scope, so the pinned cell says confirm (§2.2) |

```yaml csd:inputs
context: [mode]
# What the wizards hand over, and who cites this card. CSD-083 runs on two builds: the node client (`finishNodeClientSetup`: no agent completion,
# no approval, no capture) and the agent build run without an assistant (`finishAgentSetup`: the completion and the approval too), so it
# cites both, each explored once.
takes: [band, steward, fedid, audience, scored, traces]
terminal: "band = none"
terminal_why: "the `takes` line above: the wizards hand the page over only once the age question is answered, so `band = none` (the wizards' unanswered value, which `passes` must repeat) is a valuation the page is never opened with; nothing is sent in it"
cited_by: {CSD-082: {mode: agent}, CSD-083: [{mode: node}, {mode: agent}]}
local:
  # What the wizards hand over. They are final when the page opens.
  band:     {type: enum, values: [none, adult, other]}
  steward:  {type: enum, values: [not_asked, requested, unavailable], lives_while: "band = other"}
  fedid:    {type: bool}
  # Announce is asked on JOIN, ON and recommended (CC 4.5.13 "Announcing starts on"); held and applied after the claim.
  audience: {type: enum, values: [federation, self]}
  # Be-scored is asked on JOIN once traces are being sent; it is a checkbox that starts off (gap `scored-is-a-toggle`).
  scored:   {type: bool, lives_while: "traces"}
  # Send traces: Yes turns on capture on this node (the node's `traces.capture`); asked on JOIN, starts unanswered, never preselected.
  traces:   {type: bool}
  # How each step ended. `refused` is an answer with a reason id; `failed` is no answer.
  # A refusal or no answer ends the attempt before the claim (SetupViewModel `mintFailed` returns). The one exception is the node's
  # NOTE: `held_key` is asked after EVERY refusal because the grammar cannot key a read on the reason id; the code reads it only for alias_held,
  # so the model is more generous: a refusal of another id could be answered `chosen` here. The card claims it only for alias_held.
  # alias_held (409 `self_identity.alias_held`): the refusal's `held` member names the key this home already holds, and the claim goes on
  # only when that is the active key and the kind the person chose (any active held key, when none was chosen), with its own line (`txt_setup_note_mint_held`). That is a refusal by
  # id plus a fact in its body, so it is `refused` here and `held_key` below carries the fact; `mint_held` (defs) is the continue.
  mint_result:     {type: enum, values: [none, made, refused, failed], keyed_on: reason_id}
  claim_result:    {type: enum, values: [none, done, refused, failed, skipped], keyed_on: reason_id}
  age_result:      {type: enum, values: [none, recorded, not_served, refused, failed], keyed_on: reason_id}
  announce_result: {type: enum, values: [none, announced, refused, failed], keyed_on: reason_id}
  # The write is non-fatal (`sendHeldPrivacyChoices`): the code draws nothing of how it ended (gap `options-outcome-not-drawn`).
  options_result:  {type: enum, values: [none, sent, refused, failed], keyed_on: reason_id}
  grant_result:    {type: enum, values: [none, granted, not_served, refused, failed], keyed_on: reason_id}
  complete_result: {type: enum, values: [none, done, refused, failed], keyed_on: error}
  capture_result:  {type: enum, values: [none, applied, refused, not_served, failed], keyed_on: reason_id}
  # The owner's approval of the signed template's base link (CC 2.7.11; the code is `ClaimAnchor`). Asked once after the agent's
  # completion answered 200, with the owner session; `anchored` only when the profile was read again as anchored; `refused` is
  # the agent's reason id; `not_known` is no answer or a profile not yet shown anchored, and is never re-sent.
  anchor_result:   {type: enum, values: [none, anchored, refused, not_known], keyed_on: reason_id, reasons: [identity_amendment_unauthorized, amendment_digest_mismatch, profile_digest_mismatch, profile_contested]}
reads:
  # The node's own word on who owns it, asked after a claim that could not go ahead (SetupViewModel.settleOnOwnedNode).
  # `too_old` is a bare 404 on owned-nodes: a node older than the route.
  owner_probe:
    via: {verb: GET, path: /v1/setup/owned-nodes}
    of: []
    carries:
      kind: {type: enum, values: [fresh, owned, legacy, too_old]}
  # The node's own record of the age answer. 0.6: next wheel (CIRISServer), not yet served (CIRISPersist#1307). No `via:` on purpose: the
  # route is GET /v1/self/age, which the client never calls (gap `age-no-reread`), and the gate refuses a `via` the route map does not make.
  age_seen:
    via: none
    gap: age-no-reread
    of: []
  # GET /v1/self/consent/capacity-analysis, read once after a grant that got no answer (`readCapacityAnalysis`); the client builds the path
  # from CAPACITY_ANALYSIS_PATH (CapacityConsent.kt) and the route scan is being taught to read it.
  grant_seen:
    via: {verb: GET, path: /v1/self/consent/capacity-analysis}
    of: []
  # The node's own record of the announce (the owner's ownership statement at federation). No `via:` on purpose: the client reads nothing back
  # after an announce that got no answer (gap `announce-no-reread`); owner_probe cannot say whether the announce was recorded.
  announce_seen:
    via: none
    gap: announce-no-reread
    of: []
  # GET /v1/setup/options on the node: what it holds of the privacy answers, read once after a write that got no answer.
  options_seen:
    via: {verb: GET, path: /v1/setup/options}
    of: []
  # GET /v1/setup/status on the agent: `setup_required` tells whether a completion that got no answer was applied.
  setup_seen:
    via: {verb: GET, path: /v1/setup/status}
    of: []
    carries:
      set_up: {type: bool, facet: data}
  # The agent's refusal of setup completion, read by member (`waiting`, `waiting_stopped`, `terminal`, `needs_owner`,
  # `needs_steward`, `stopped`, `held`, `other`). Unverified (CIRISAgent, provisional).
  completion:
    via: local
    of: []
    carries:
      kind: {type: enum, values: [waiting, waiting_stopped, terminal, needs_owner, needs_steward, stopped, held, other]}
  # GET /v1/config/traces.capture on the node (a 404 is off): the read after a capture write that got no answer.
  capture_seen:
    via: {verb: GET, path: /v1/config/traces.capture}
    of: []
  # The `held` member of a mint refused as alias_held: no request of its own, read from the refusal's body (`heldKeyOf`). `chosen` is that
  # the held key is the active one and the kind the person chose (`heldKeyVerdict` is null); any other fact ends the attempt.
  held_key:
    via: local
    of: []
    carries:
      chosen: {type: bool, facet: data}
  # The agent's list of identity deferrals: read to find the base-link approval, and once more when it got no answer.
  deferrals_seen:
    via: {verb: GET, path: /v1/wa/deferrals}
    of: []
    carries:
      pending: {type: bool, facet: data}
writes:
  # POST /v1/self/identity, only when there is no fed-ID yet. Entered and placed at self. The ruling puts the confirmation on the YOU step's
  # Next with the four facts beside it; the code mints here, at Finish, by itself, with no facts drawn: gap `mint-at-finish-unconfirmed`.
  mint:     {via: {verb: POST, path: /v1/self/identity}, sends: [], row: {family: "key:record", verb: attest, scope: self}, entered_at: self, in_flight: true, observed_by: owner_probe,
             confirm: step, confirmed_at: {instance: mint_act, cost: you_facts, ruling: "CC 4.5.13: the YOU step is the confirm; Next is the signing act"}}
  # POST /v1/setup/claim-remote, cohort `self` always.
  claim:    {via: {verb: POST, path: /v1/setup/claim-remote}, sends: [], row: {family: "ownership:{relation}:{target_kind}:{version}", verb: authorize, scope: self}, entered_at: self, confirm: false, in_flight: true, observed_by: owner_probe}
  # POST /v1/setup/options {announce, shaping, relay, anonymous}, owner session, after the claim: the answers held from the PRIVACY step (CSD-088; a remote client holds them
  # until the claim). The model sends it whenever the claim landed: whether an answer was held is not a local here (it would multiply the chain past the state budget). It puts no row of the CC families on the node (it sets the node's options).
  options:  {via: {verb: POST, path: /v1/setup/options}, sends: [], row: null, confirm: false, in_flight: true, observed_by: options_seen}
  # POST /v1/self/age, at `self`. Not mounted today (0.6: next wheel, CIRISServer).
  age:      {via: {verb: POST, path: /v1/self/age}, sends: [], row: {family: "age_self_declared:band:{band}:{version}", verb: attest, scope: self}, entered_at: self, confirm: false, in_flight: true, observed_by: age_seen}
  # POST /v1/federation/announce: the owner's ownership statement re-stated at `federation`. Widens, so the cell confirms it:
  # the held answer to "Join the federation?", signed at the claim.
  announce: {via: {verb: POST, path: /v1/federation/announce}, sends: [audience], row: {family: "ownership:{relation}:{target_kind}:{version}", verb: supersede, scope: federation}, entered_at: self, in_flight: true, observed_by: announce_seen,
             confirm: held, confirmed_at: {instance: announce_choice, card: CSD-083, local: audience, cost: announce_cost, after: {local: claim_result, value: done},
                                           ruling: "CC 4.5.13: the held-answer rule", preselected: {ruling: "CC 4.5.13: Announcing starts on, its cost on screen", off_text: announce_off_cost}}}
  # POST /v1/self/consent/capacity-analysis {}: the one 0.6 grant, with the owner session, after the claim. `consent:state` attest at the
  # owner's own circle does not widen, so CC's cell asks no confirmation; CC 4.5.13 still has the CHOICE start unanswered and never
  # preselected. The wizard does not do that for Be scored: it is one checkbox that starts off (gap `scored-is-a-toggle`); `scored` starts false.
  grant:    {via: {verb: POST, path: /v1/self/consent/capacity-analysis}, sends: [scored], row: {family: "consent:state:{stance}", verb: attest, scope: self}, entered_at: self, confirm: false, in_flight: true, observed_by: grant_seen}
  # PUT /v1/config/traces.capture on the node, owner session, after the completion's 200 when it carried trace_capture_not_applied.
  # Row config:{scope} at self (the registry name for self_collective), signed by the node (CSD-039 owns the same write on the Data screen).
  capture:  {via: {verb: PUT, path: /v1/config/traces.capture}, sends: [traces], row: {family: "config:{scope}", verb: attest, scope: self}, confirm: false, in_flight: true, observed_by: capture_seen}
  # POST /v1/setup/complete on the agent's own port (agent build only). It puts no row on the node.
  complete: {via: {verb: POST, path: /v1/setup/complete}, sends: [], row: null, confirm: false, in_flight: true, observed_by: setup_seen}
  # POST /v1/wa/deferrals/{id}/resolve at the agent: approve the one pending base-link deferral whose digest the line drew.
  # The owner's act is `deferral:response:{outcome}`, attest, outcome approved, `amendment_digest` the template's manifest digest (CC 2.7.11, 3.1.5; pinned
  # transitions.json). It widens by scope, so the cell says confirm. CC 4.5.13's held-answer rule: installing the template's app answers it before
  # the claim, it is HELD, signed at the claim, and lapses if no claim comes. The held answer covers that template's digest only.
  anchor:   {via: {verb: POST, path: '/v1/wa/deferrals/{id}/resolve'}, sends: [], row: {family: "deferral:response:{outcome}", verb: attest, scope: federation}, entered_at: self, in_flight: true, observed_by: deferrals_seen,
             confirm: step, confirmed_at: {instance: anchor_act, cost: anchor_cost, ruling: "CC 4.5.13: the held-answer rule; installing the template's app is the answer, signed at the claim (L6 has no held answer without a Choice; gap L6-held-without-choice)"}}
defs:
  # A mint refused as alias_held whose held key is the one chosen: the claim goes on with it.
  mint_held: "mint_result = refused and held_key = ok and held_key.chosen"
  # A line COMPLETE asks the person to read before leaving (`hasPendingStepNote`: any step that did not end well).
  read_needed: "claim_result in [done, skipped] and ((mint_result in [refused, failed] and not mint_held) or age_result in [not_served, refused, failed] or announce_result in [refused, failed] or grant_result in [not_served, refused, failed] or capture_result in [not_served, refused, failed] or anchor_result in [refused, not_known])"
  # Nothing is left to read and every step asked of the node has answered: COMPLETE leaves by itself (`shouldAutoFinishSetup`).
  settled: "claim_result in [done, skipped] and not read_needed and (mode = node or complete_result = done)"
  owned: "owner_probe = ok and owner_probe.kind in [owned, legacy]"
```

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:setup_claim_result
    use: display-only
    type: "enum[none,done,refused,failed,skipped]"
    example: done
    renders: "the claim's outcome on the page: claiming, claimed, the node's own refusal by reason id, not known (the owner is read again before it says so), or skipped with the steward answer that ended it"
    tag: txt_setup_completion_claimed
  - ceg: x_private:setup_complete_result
    use: display-only
    type: "enum[none,done,refused,failed]"
    example: refused
    renders: "how the agent's completion ended: waiting, stopped, held, needs the owner or the steward, set up already, or not known; the line is chosen by the completion's own kind, never by guess"
    tag: txt_setup_completion_complete_waiting
  - ceg: x_private:setup_owner_probe
    use: read
    type: "enum[fresh,owned,legacy,too_old]"
    example: owned
    renders: "the node's own word on who owns it, asked after a claim that could not go ahead; an owner found is the owned-node outcome (sign in as the owner)"
    tag: txt_setup_completion_owned_line
  - ceg: x_private:setup_anchor_result
    use: display-only
    type: "enum[none,anchored,refused,not_known]"
    example: anchored
    renders: "the owner's approval of the signed template's base link: what it covers before it is sent, then anchored, refused with the agent's reason id, or not known"
    tag: txt_setup_completion_anchor_line
  - ceg: x_private:setup_announce_result
    use: display-only
    type: "enum[none,announced,refused,failed]"
    example: announced
    renders: "whether the held announce answer landed; a refusal or no answer is said in the card"
    tag: txt_setup_completion_announce_note
  - ceg: x_private:setup_options_result
    use: display-only
    type: "enum[none,sent,refused,failed]"
    example: failed
    renders: "whether the privacy answers handed over landed; said on completion (the code draws nothing yet: gap `options-outcome-not-drawn`)"
    tag: txt_setup_completion_options_note
```

```yaml csd:states
populated: {tag: setup_ownership_claimed, renders: "the claim landed: the page says what became of each thing the person said"}
empty:     {tag: proposed:txt_setup_completion_skipped_not_asked, renders: "nothing was claimed (the claim was skipped): the page says so, with the steward answer that ended it"}
loading:   {tag: setup_ownership_claiming, renders: "the claim is in flight: no continue control until the node answers"}
error:     {tag: setup_ownership_error, renders: "the node refused the claim: its reason, and what the person can do next"}
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
flow: setup_completion
instances:
  - {id: you_facts, primitive: FieldRow, present: "not fedid and mint_result = none"}
  - {id: announce_cost, primitive: FieldRow, present: "audience = federation"}
  - {id: announce_off_cost, primitive: FieldRow, present: "audience = self"}
  - {id: scored_cost, primitive: FieldRow, present: "scored"}
  - {id: claiming, primitive: FieldRow, of: claim, present: "claim = pending", was: setup_ownership_claiming}
  - {id: claimed, primitive: FieldRow, present: "claim_result = done", was: setup_ownership_claimed}
  - {id: owned_line, primitive: FieldRow, of: owner_probe, present: owned, was: setup_ownership_owned}
  - {id: claim_refused, primitive: FieldRow, present: "claim_result = refused", was: setup_ownership_error}
  # No answer to the claim: "not known" while the owner is read again; an owner found is the owned-node outcome (sign in as the owner, no
  # Retry); no owner is "could not claim" with Retry; the read unanswered stays "not known", no Retry.
  - {id: claim_not_known, primitive: FieldRow, present: "claim_result = failed and not owner_probe = ok"}
  - {id: claim_failed, primitive: FieldRow, present: "claim_result = failed and owner_probe = ok and owner_probe.kind in [fresh, too_old]"}
  - {id: skipped_requested, primitive: FieldRow, present: "claim_result = skipped and steward = requested"}
  - {id: skipped_unavailable, primitive: FieldRow, present: "claim_result = skipped and steward = unavailable"}
  - {id: skipped_not_asked, primitive: FieldRow, present: "claim_result = skipped and steward = not_asked"}
  - {id: mint_held, primitive: FieldRow, present: mint_held, was: txt_setup_note_mint_held}
  - {id: mint_note, primitive: FieldRow, present: "mint_result in [refused, failed] and not mint_held"}
  - {id: age_note, primitive: FieldRow, present: "age_result in [not_served, refused, failed]"}
  - {id: announce_note, primitive: FieldRow, present: "announce_result in [refused, failed]"}
  - {id: capture_note, primitive: FieldRow, present: "capture_result in [refused, not_served, failed]", was: txt_setup_note_capture}
  - {id: grant_note, primitive: FieldRow, present: "grant_result in [not_served, refused, failed]", was: txt_setup_note_analysis}
  # What the approval covers, drawn before it is sent: the template's name and version and its short digest, the full digest one tap away and
  # copyable (CC 2.7.11, never the bytes): `txt_setup_anchor_digest_full` behind `txt_setup_anchor_digest_full_toggle`, Copy `..._copy`.
  - {id: anchor_cost, primitive: FieldRow, present: "mode = agent and claim_result = done and complete_result = done and anchor_result = none"}
  - {id: anchor_line, primitive: FieldRow, present: "complete_result = done and (anchor_result in [anchored, refused] or (anchor_result = not_known and not (deferrals_seen = ok and deferrals_seen.pending)))", was: txt_setup_note_anchor}
  # The approval was sent, got no answer, and the deferral is still listed: `still_pending` in the code (ClaimAnchorResult.StillPending).
  - {id: anchor_still_pending, primitive: FieldRow, present: "complete_result = done and anchor_result = not_known and deferrals_seen = ok and deferrals_seen.pending"}
  # The privacy answers that did not land: said on COMPLETE, in the card; the code draws nothing (gap `options-outcome-not-drawn`).
  - {id: options_note, primitive: FieldRow, present: "options_result in [refused, failed]"}
  - {id: completing, primitive: FieldRow, of: complete, present: "complete = pending"}
  - {id: complete_waiting, primitive: FieldRow, present: "complete_result = refused and completion = ok and completion.kind = waiting"}
  - {id: complete_waiting_stopped, primitive: FieldRow, present: "complete_result = refused and completion = ok and completion.kind = waiting_stopped"}
  - {id: complete_terminal, primitive: FieldRow, present: "complete_result = refused and completion = ok and completion.kind = terminal"}
  - {id: complete_needs_owner, primitive: FieldRow, present: "complete_result = refused and completion = ok and completion.kind = needs_owner"}
  - {id: complete_needs_steward, primitive: FieldRow, present: "complete_result = refused and completion = ok and completion.kind = needs_steward"}
  - {id: complete_stopped, primitive: FieldRow, present: "complete_result = refused and completion = ok and completion.kind = stopped"}
  - {id: complete_held, primitive: FieldRow, present: "complete_result = refused and completion = ok and completion.kind = held"}
  - {id: complete_not_known, primitive: FieldRow, present: "complete_result = failed and not setup_seen = ok"}
  - {id: complete_set_up, primitive: FieldRow, present: "complete_result = failed and setup_seen = ok and setup_seen.set_up"}
  - {id: complete_failed, primitive: FieldRow, present: "(complete_result = failed and setup_seen = ok and not setup_seen.set_up) or (complete_result = refused and completion = ok and completion.kind = other)"}
```

```yaml csd:acts
acts:
  # The chain starts by itself when the page opens. Not controls: the model has no timer, so each is present once the
  # outcome it follows stands, and each is issued once.
  - id: mint_act
    present: "band = adult and not fedid and mint_result = none and claim != pending"
    effect:
      - issue: mint
        on_ok:      [{set: {mint_result: made}}]
        on_refused: [{set: {mint_result: refused}}, {ask: held_key}, {ask: owner_probe}]
        on_fail:    [{set: {mint_result: failed}}, {ask: owner_probe}]
  - id: claim_act
    present: "band = adult and claim_result = none and claim != pending and (fedid or mint_result = made or mint_held)"
    effect:
      - issue: claim
        # A claim that landed lets go of the owner read a refused mint asked for (the code settles on an owned node only before the claim).
        on_ok:      [{set: {claim_result: done}}, {drop: [owner_probe]}]
        on_refused: [{set: {claim_result: refused}}]
        on_fail:    [{set: {claim_result: failed}}, {ask: owner_probe}]
  # An answer for which the wizard sends no claim (issue #357): nothing is sent, and the page names the skip.
  - {id: claim_skip, present: "band = other and claim_result = none", effect: [{set: {claim_result: skipped}}]}
  # The code's order after the claim: the age answer, the held privacy answers, the announce, the grant, then the agent's completion (`claimLocalNodeOwnership`).
  - id: options_act
    present: "claim_result = done and age_result != none and options_result = none and options != pending"
    effect:
      - issue: options
        on_ok:      [{set: {options_result: sent}}]
        on_refused: [{set: {options_result: refused}}]
        on_fail:    [{set: {options_result: failed}}, {ask: options_seen}]
  - id: age_act
    present: "claim_result = done and age_result = none and band = adult and age != pending"
    effect:
      - issue: age
        on_ok:      [{set: {age_result: recorded}}]
        on_refused: [{set: {age_result: refused}}]
        on_fail:    [{set: {age_result: failed}}, {ask: age_seen}]
  - id: announce_act
    present: "claim_result = done and options_result != none and audience = federation and announce_result = none and announce != pending"
    effect:
      - issue: announce
        on_ok:      [{set: {announce_result: announced}}]
        on_refused: [{set: {announce_result: refused}}]
        on_fail:    [{set: {announce_result: failed}}, {ask: announce_seen}]
  - id: grant_act
    present: "claim_result = done and options_result != none and (audience = self or announce_result != none) and scored and grant_result = none and grant != pending"
    effect:
      - issue: grant
        on_ok:      [{set: {grant_result: granted}}]
        on_refused: [{set: {grant_result: refused}}]
        on_fail:    [{set: {grant_result: failed}}, {ask: grant_seen}]
  - id: capture_act
    present: "mode = agent and traces and complete_result = done and capture_result = none and capture != pending"
    effect:
      - issue: capture
        on_ok:      [{set: {capture_result: applied}}]
        on_refused: [{set: {capture_result: refused}}]
        on_fail:    [{set: {capture_result: failed}}, {ask: capture_seen}]
  - id: complete_act
    present: "mode = agent and claim != pending and complete_result = none and complete != pending and (claim_result = skipped or (claim_result = done and options_result != none and (audience = self or announce_result != none) and (not scored or grant_result != none)))"
    effect:
      - issue: complete
        on_ok:      [{set: {complete_result: done}}]
        on_refused: [{set: {complete_result: refused}}, {ask: completion}]
        on_fail:    [{set: {complete_result: failed}}, {ask: setup_seen}]
  # The one re-send of the agent's completion: only after its wait ran out, never after a timeout or no answer.
  - id: check_again
    present: "mode = agent and complete_result = refused and completion = ok and completion.kind = waiting_stopped and complete != pending"
    effect:
      - issue: complete
        on_ok:      [{set: {complete_result: done}}]
        on_refused: [{set: {complete_result: refused}}, {ask: completion}]
        on_fail:    [{set: {complete_result: failed}}, {ask: setup_seen}]
    was: btn_setup_complete_check_again
  - id: anchor_act
    present: "mode = agent and claim_result = done and complete_result = done and anchor_result = none and anchor != pending"
    effect:
      - issue: anchor
        on_ok:      [{set: {anchor_result: anchored}}]
        on_refused: [{set: {anchor_result: refused}}]
        on_fail:    [{set: {anchor_result: not_known}}, {ask: deferrals_seen}]
  - {id: continue, present: "claim != pending and complete != pending and ((claim_result in [done, skipped] and read_needed) or complete_result in [refused, failed])", effect: [{leave: true}], was: btn_setup_continue}
  # A completed chain with nothing to read leaves by itself. Not a control.
  - {id: auto_leave, present: "claim != pending and complete != pending and settled", effect: [{leave: true}]}
  # The claim again, after a refusal, or a failure whose probe found a fresh node: the same press (claim, then the chain follows). The code
  # draws Retry only when `errorRecoverable` (decided by message text, gap `claim-retry-by-message`); the model draws it on every refusal, which is wider.
  - id: retry_claim
    present: "claim != pending and complete != pending and (claim_result = refused or (claim_result = failed and owner_probe = ok and owner_probe.kind = fresh))"
    effect:
      # The press starts the chain again (`retryClaim` through `claimLocalNodeOwnership`), so every outcome after the mint and every read it left is
      # let go. The mint outcome stays: a made mint (or the held key's continue) sets `minted`, and the retry skips the mint when it is set.
      - set: {claim_result: none}
      - set: {age_result: none}
      - set: {announce_result: none}
      - set: {grant_result: none}
      - set: {capture_result: none}
      - set: {complete_result: none}
      - set: {anchor_result: none}
      - drop: [owner_probe, age_seen, announce_seen, grant_seen, capture_seen, completion, setup_seen, deferrals_seen]
    was: btn_setup_complete_retry
  # The same Retry after the attempt stopped at the mint: nothing was made, so the mint is tried again.
  - id: retry_mint
    present: "claim != pending and complete != pending and (claim_result = none and mint_result in [refused, failed] and not (mint_result = refused and held_key = ok and held_key.chosen)) and not owned"
    effect:
      - set: {mint_result: none}
      - drop: [held_key, owner_probe]
    was: btn_setup_complete_retry
  # Finish without the claim, by choice. The node client only leaves; on the agent build the agent's completion alone is sent first
  # (`SetupScreen` `onFinishUnclaimed`), and the page holds until then (`claimThenComplete` never sends it by itself after a failed claim).
  - {id: finish_unclaimed, present: "mode = node and (claim_result in [refused, failed] or (claim_result = none and mint_result in [refused, failed] and not (mint_result = refused and held_key = ok and held_key.chosen))) and not owned", effect: [{leave: true}], was: btn_setup_finish_unclaimed}
  - id: finish_unclaimed_agent
    present: "mode = agent and (claim_result in [refused, failed] or (claim_result = none and mint_result in [refused, failed] and not (mint_result = refused and held_key = ok and held_key.chosen))) and not owned and claim != pending and complete != pending"
    effect:
      # The press lets go of what the failed attempt read (the page is on its way out).
      - drop: [held_key, owner_probe]
      - issue: complete
        on_ok:      [{set: {complete_result: done}}]
        on_refused: [{set: {complete_result: refused}}, {ask: completion}]
        on_fail:    [{set: {complete_result: failed}}, {ask: setup_seen}]
      - leave: true
    was: btn_setup_finish_unclaimed
  - {id: owner_sign_in, present: owned, effect: [{leave: true}], was: btn_setup_owner_sign_in}
```

```yaml csd:code_gaps
- id: mint-no-confirm
  card: 'the YOU step shows the four facts for key:record attest read from the impact lookup in transitions.json (what moves, where it goes, whether it widens, whether it can be undone), beside the typed label and the custody choice; Next is the signing act and nothing signs before it'
  code: 'Next on YOU mints, and the step shows no impact facts'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_until: 'txt_setup_without_ai_mint_impact'
- id: age-not-served
  card: 'POST /v1/self/age is served on a 0.6 node and a bare 404 is a defect, not a state of the model (CIRISServer, next wheel); this is the not_served member of `age_result`'
  code: 'the node answers 501 self.age_awaits_persist until persist 62.0.5 and the wizard draws it as "not recorded yet" (not served)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'AGE_AWAITS_PERSIST'
- id: capture-not-served
  card: 'PUT /v1/config/traces.capture is served by the node and a bare 404 is a defect; this is the not_served member of `capture_result`'
  code: 'a bare 404 on the capture write is drawn as not served, never as a refusal'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'CaptureWrite\.NotServed'
- id: grant-not-served
  card: 'POST /v1/self/consent/capacity-analysis is served by the node and a bare 404 is a defect; this is the not_served member of `grant_result`'
  code: 'a bare 404 on the grant is drawn as not served (CapacityAnswer.NotServed), never as a refusal'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'CapacityAnswer\.NotServed'
- id: scored-is-a-toggle
  card: 'Be scored is a choice that starts unanswered and is never preselected, as the traces question is (CC 4.5.13: "A choice whose answer sends the person''s content or their agent''s traces beyond their own circle starts unanswered and is never preselected")'
  code: 'Be scored is one checkbox that starts off (ConsentGrantRow, `toggle_trace_analyze`); No is effectively preselected'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_while: 'checked = state\.traceAnalyze'
- id: mint-at-finish-unconfirmed
  card: 'the fed-ID is made only by the YOU step''s Next, with the four impact facts beside it and nothing signed before it (CC 4.5.13); a mint at Finish is never a second, unconfirmed mint'
  code: 'Finish makes the fed-ID by itself when there is none (the claim job''s mint-if-absent), with no facts drawn'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'fedid_mint begin \(session=setup'
- id: announce-no-reread
  card: 'an announce that got no answer asks the node whether it was recorded (the owner''s ownership statement at federation), and says what it found'
  code: 'on an exception the announce sets its outcome and reads nothing; it is also not sent, and says so, when there is no owner session (NO_OWNER_SESSION)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_until: 'readBackAnnounce'
- id: claim-held-as-failure
  card: 'a claim the node answers with a wait token (auth.claim.waits_on_*, auth.claim.held) is a wait, not a failure'
  code: 'claim-remote hands those back as claim.target_refused with the target reason in target_reason_id; the wizard shows one failure and Retry'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_until: 'auth\.claim\.waits_on'
- id: claim-refusal-and-failure-folded
  card: 'a claim the node refused (a reason id, drawn from en.json by id) and a claim that got no answer are two different lines on COMPLETE'
  code: 'every thrown error becomes one sentence made from the exception text, and a PIN rejection is found by searching that text'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'val isPinRejection = msg\.contains'
- id: claim-refusal-by-id
  card: 'a refused claim is worded from the node''s reason id (section 3.2 lists every id); the node''s English is the fallback'
  code: 'the claim''s failure is worded "Couldn''t claim ownership of this device''s local node: " plus the exception message; the reason id is not read'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'Couldn.t claim ownership of this device.s local node: '
- id: claim-retry-by-message
  card: 'Try again is offered unless the node''s reason id says another try cannot change the answer (auth.claim.pin_invalid, auth.claim.already_claimed, auth.claim.wrong_node)'
  code: 'errorRecoverable is decided by searching the exception message for claim_pin, claim pin and invalid pin'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'msg\.contains\("claim_pin", ignoreCase = true\)'
- id: age-no-reread
  card: 'when the age write gets no answer the wizard asks the node what it recorded, and says what it found'
  code: 'a write with no answer is worded "not recorded, the node did not answer" and nothing is asked'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_until: 'readBackAge'
  blocked_on: 'CIRISPersist#1307'
- id: claim-words-not-localized
  card: 'the claim line, the owned line and the failure title are strings of the 29 locales'
  code: 'CompleteStep writes "Claiming ownership of this node…", "You now own this node (…)" and "This node could not be claimed" as English literals'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_while: 'Claiming ownership of this node…|You now own this node|This node could not be claimed'
- id: options-outcome-not-drawn
  card: 'a privacy answer the node refused (reason id and field) or that got no answer is said on COMPLETE, and the write is non-fatal'
  code: 'sendHeldPrivacyChoices sends once after the claim and draws nothing of how it ended'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'sendHeldPrivacyChoices'
- id: edition-1-trace-consent
  card: 'there is no edition 1 on the setup page: 0.5 is retired (2026-12-05), and the traces answer is capture on the node and, when Be scored is ticked, the one grant'
  code: 'a node whose edition reads as 1 still gets POST /v1/federation/consent for a Yes, and `txt_setup_note_trace` draws its outcome'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'client\.authorFederationConsent\('
```

### 2.1 What COMPLETE says, and where the model is coarser

The claim comes first, then one line for every step after it that was asked of the node and did not end well (the age answer, the announce, the grant, the
capture, the base link), each with the node's reason id or "the node did not answer". A step the person did not ask for has no line (announce off,
traces unanswered or No, Be scored unticked, an identity already made). "You now own this node" is said only of the claim. COMPLETE does not leave the
screen while an outcome line is drawn, while the completion waits, or after a claim that was refused, until the person presses Continue. The age step is
separable: a refusal leaves the claim and the other steps as they are.

**A write that got no answer is re-read, never taken as refused.** A claim that got no answer (or a 5xx) says "not known" while the node is asked who owns
it (`owner_probe`: `GET /v1/setup/owned-nodes`, then `GET /v1/setup/status`). A node that has an owner turns COMPLETE into "sign in as the owner"
(`setup_ownership_owned`, the sign-in card's door, CSD-081), with no second claim; a node with none says it could not be claimed, with Retry; and when that
read is unanswered too, the line stays "not known" with no Retry. The agent's completion that got no answer (or a 5xx) is "not known" while the agent is
asked whether it is set up (`setup_seen`: `GET /v1/setup/status` on the agent's port, `setup_required`): set up is done, still required is a failure, and
no answer stays "not known" with Continue. It is never sent again after no answer (CIRISAgent#1193).

**The wait.** The agent can answer the completion with a refusal that means "not yet" (`waiting`). The wizard sends it again by itself, 2 s apart and
doubling to 30 s, for at most five minutes, while `complete_waiting` is drawn. The model has no timer: it has the line, and then `check_again` once the window
has run out (`complete_waiting_stopped`), the one re-send there is. A failure with no named cause (`complete_failed`) has Continue and nothing else.

**If the wizard meets a 423.** While the owner's stop stands, the agent answers 423 `stopped_by_owner` to a request WITH a valid session on every route outside
a short allowlist (unverified, CIRISAgent, provisional; the ruling is relayed as CC 7.5.5 and is not yet in the pinned text). The setup routes are not on the
allowlist. The session the wizard holds at `POST /v1/setup/complete` is the owner's, taken with the claim, so a 423 can meet it there: COMPLETE says the agent is
stopped by its owner, by id (`complete_stopped`), offers no control and does not wait. A request with no session gets the ordinary 401 with nothing about the stop,
and `PUT /v1/setup/config`, which can give the same 409, is not called by this wizard. Clearing the stop is shown to the owner alone, in the stop notice
(CSD-146). `GET /v1/setup/status` keeps answering while stopped.

**The grant and the age answer on 0.6, as built.** All on the node URL (`LOCAL_NODE_URL`), with the owner session the claim returned. A Yes is the traces
answer (capture, the node's `traces.capture`); only when "Be scored on what you send" is ticked as well does the wizard send
`POST /v1/self/consent/capacity-analysis` with body `{}` once, after the claim. It names no recipient: the owner grants analysis of their agent's traces to
their own node, which scores them. COMPLETE says one of: scoring not asked for (box not ticked, nothing sent); granted (2xx, or the one re-read says `stance:
granted`); refused, by reason id; not known; not on this node (an empty 404). The refusals, each worded from `en.json` by id: `consent.consent_signer_not_owner`
(403), `consent.single_key_node` (409, a node with no separate agent: a key never scores itself), `consent.agent_binding_held` (409),
`consent.agent_binding_failed` (503), `consent.consent_row_invalid` and `consent.consent_put_refused` (409), any other `consent.*` 503. A 5xx with no id, a
timeout or a dropped connection is no answer: "not known", then ONE `GET /v1/self/consent/capacity-analysis`; the write is never re-sent. An edition that
cannot be read sends nothing and says "not known". Withdrawing is `DELETE` on the same route (CSD-039's switch). The empty canonical list on a fresh mesh is a
state, not a refusal, and nothing in consent depends on it. **Age, 0.6:** until the node's producer lands, `POST /v1/self/age` answers **501**
`self.age_awaits_persist` (today a bare 404, which stays "this node does not take it"). COMPLETE says the age answer is not recorded yet and setup goes on to
the claim and the completion; the wizard does not ask again, and the person can state their band from the Safety card.

**Where the model is coarser than the code.**

* The code holds the AI step (Next as a spinner, Back disabled) while the claim runs; the model has no such state.
* `retry_claim` and `retry_mint` are drawn on every refusal or failure; the code draws Retry only when `errorRecoverable` (gap `claim-retry-by-message`).
* `held_key` is asked after every refused mint, the code reads the held key only for alias_held (see the `mint_result` comment).
* The code records an alias_held continue as DONE with the reason id and draws `txt_setup_note_mint_held`; the model has `refused` plus `mint_held`. Equivalent on screen.
* `complete_failed` is one line for a refusal the wizard cannot name and for no answer; `claim_refused` and `claim_failed` are one tag in the code
  (`setup_ownership_error`; gap `claim-refusal-and-failure-folded`).
* A setup that makes no claim and waits for a steward (`NEEDS_STEWARD`): COMPLETE offers Continue only, and its line follows the steward state:
  `state_setup_minor_pending` when a request was made, `txt_setup_minor_not_asked` when none was. On edition 2 the request sends nothing.
* `claim.sends` is `[]`: the account and the age answer were given in the wizard, which draws them (CSD-082's summary line, gap `answers-summary`).
* The node client's final step runs once; the agent build's `finish_unclaimed` leaves by itself after the completion succeeds.

### 2.2 The base link, once, at the end of the claim

A 3.0 agent opens a base-link identity deferral at first boot. When its `context.proposed_base_link` has `pre_approved: true` (the template is the root-signed
manifest's, CC 2.7.11), the owner's claim carries the approval: after the completion's 200, the wizard reads `GET /v1/wa/deferrals` and, if exactly one pending
base-link deferral is pre-approved, posts `POST /v1/wa/deferrals/{id}/resolve` with `resolution: approve` and the deferral's own `manifest_digest` as
`base_link_digest` (CIRISAgent `routes/wa.py`; a mismatch is `wa.base_link_digest_mismatch`). It runs once per node and template digest in this process, never at
launch, and only with the owner session the claim returned. COMPLETE draws one line: anchored, naming the template, said only after a re-read shows the profile
anchored (polled for at most 5 seconds); not anchored with the agent's reason id; or not known (no answer, or the profile did not show anchored in time; ONE
re-read of the list after no answer, and the write is never re-sent). `pre_approved` false or absent, no deferral, or more than one pre-approved deferral:
nothing is approved and no line is drawn; the deferral stays the normal Wise Authority card. A remote claim does the same only when this client is attached to
the claimed node and its session is the claiming identity's; otherwise it holds no session there and leaves the card (CSD-085).

**What the model says (CIRISConstitution at 92ebbf45; a reading by CC on 2026-12-05 of CC 2.7.11 and CC 3.1.5).** The owner's act is
`deferral:response:{outcome}`, verb attest, outcome `approved`, `amendment_digest` the template's manifest digest. It widens by scope, and its confirm is
`if_widens` (`packaging/model/transitions.json`), so the model asks for a confirmation showing the template's name, version and digest. The link itself is
`identity_amendment`, verb attest, signed by the agent's node and never an item the owner signs. "Anchored" is a reading of the fold, not a state. Refusal ids:
`identity_amendment_unauthorized` and `amendment_digest_mismatch` on the held link; `profile_digest_mismatch` and `profile_contested` at the agent; the line is
"not known" while `profile_unanchored`.

**How the confirm is met.** CC 4.5.13's held-answer rule reconciles Eric's ruling with that confirm (CC, 2026-12-05, a reading of the ruling, not a new rule): "An
item whose writes leave the node (a grant, a binding, a consent), if answered before the node is claimed, is held and not applied, since no owner key exists to
sign it. Such an item lapses if the claim never comes." Choosing and installing the template's app answers the base-link approval item before the claim, so the
cell's confirm is met at install, not skipped. The answer is held; at the claim the owner's key signs `deferral:response` approved with `amendment_digest` the
template's manifest digest, and if no claim comes it lapses. Two conditions: (a) the line drawn after the claim shows the template's name, version and digest
(never the bytes, CC 2.7.11) before or as the row is signed (`anchor_cost`); (b) the held answer covers that template's digest only, a different digest being a
new item (the wizard approves only the deferral whose digest it drew, and never computes one). The short digest meets (a) only if the full digest is one tap or
long-press away from the line and copyable (CC, 2026-12-05); the held answer records the full digest, which the code already sends. The setup line has it as
`txt_setup_anchor_digest_full` behind `txt_setup_anchor_digest_full_toggle` (Copy: `txt_setup_anchor_digest_full_copy`); the claim-node line has
`txt_claim_anchor_digest_full`. The checker's L6 binds a held answer to a Choice of the card, and installing the app is no Choice here, so the block says `confirm: step` with the signing act as `anchor_act` and the cost line `anchor_cost`: the nearest
mode the gate has (checker gap: no held answer without a Choice).

### 2.3 Old tag to derived tag

The completion lines the code draws (`state_setup_complete_*`, `txt_setup_note_*`) are set through a tag built in a variable or a `testTag =` argument, so the
tag scan cannot read them and they carry no `was:` of their own; the derived tag is what a flow uses once the code carries it. The rest keep their `was:`
(`btn_setup_complete_retry`, `btn_setup_complete_check_again`, `btn_setup_continue`, `btn_setup_finish_unclaimed`, `btn_setup_owner_sign_in`,
`setup_ownership_*`, `txt_setup_note_mint_held`, `_analysis`, `_capture`, `_anchor`). The wizards' own tags are in CSD-082 and CSD-083.
