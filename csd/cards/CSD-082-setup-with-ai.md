# CSD-082 — Setup, the with-AI pass (You → Join the federation → AI → Complete)

**CSD**: CSD-082 · **Standard**: CSD/5 (`CSD5.md`; the model is §2.1) · **Origin**: the Locked Spec, B10 (the setup wizard)
**Pairs with**: CSD-083 (the run-without-AI pass through the same screen), CSD-088 (first run, which owns the privacy step and `GET /v1/setup/options`), CSD-093 (the add-this-device path through the same screen, and `POST /v1/setup/add-device`), CSD-039 (where trace sharing is granted on the node)
**Flow**: `testing/flows/drafts/csd-082-setup-with-ai.yaml` (floor `>=0.5.224`); `testing/gate/session_fixture.py` also drives it during sign-in

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

**Code gaps.** Where this card and the client code disagree today, each proven against the tree by `packaging/check_csd_code_gaps.py`. Closing one means deleting its entry in the same commit.

```yaml csd:code_gaps
- id: trace-yes-edition-2
  card: 'on edition 2 the JOIN step keeps two questions and says what each does: Yes to sending traces turns on trace capture on this node; "Be scored", shown only once Yes is chosen, is the one grant sent to the node after the claim (its stance, granted, covers sharing and analysis); with neither chosen nothing is sent (§2.2)'
  code: 'the JOIN step words the two questions the same on every node and says nothing of what each does on edition 2; the grant itself is built (applyCapacityAnalysis, sent only when Be scored is chosen)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_until: 'txt_setup_with_ai_trace_owner_choice'
- id: steward-refusal-by-text
  card: 'a refused steward request is worded from the node''s reason id, every id, from en.json'
  code: 'only auth.delegation_unavailable is read by id; every other refusal is worded from the exception text'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'Couldn.t create your stewardship request yet: '
- id: announce-decline-costs
  card: 'the JOIN step asks "Join the federation?" with the toggle ON and recommended (Eric, 2026-12-05) and says on screen what each answer does: ON says what joining lets the person do, OFF says what is lost (nobody can reach them through the mesh, no public groups, a private room needs both of them announced: CC 5.4.6), in `announce_decision_body_on` and `announce_decision_body_off`'
  code: 'the JOIN step draws the toggle with the substrate''s requirement text above it; the ON and OFF lines (announce_decision_body_on and announce_decision_body_off, which state the loss) are drawn only by AnnounceDecisionCard, not by the wizard'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_until: 'announce_decision_body_off'
- id: answers-summary
  card: 'the AI step lists what Finish will send, above Finish: the answers from YOU and JOIN, the password masked'
  code: 'nothing on the AI step lists them'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_until: 'txt_setup_with_ai_summary'
- id: join-next-sticky
  card: 'Next on the JOIN step is disabled whenever the disclosure is not on screen, including on a second visit'
  code: 'Next reads consentDisclosureShown, which is set once and never cleared, so Back then Next draws the step loading with Next enabled'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupState.kt
  open_while: 'SetupStep\.JOIN_FEDERATION -> consentDisclosureShown'
- id: test-connection-no-reason
  card: 'Test Connection disabled says why, using setup_validation_api_key_required, only while it is disabled'
  code: 'the button is disabled without a line'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_while: 'enabled = !isTesting && \(isLocalProvider'
- id: loading-key-missing
  card: 'the Loading line on the Join step, and the reason a disabled Next on it names, is a key in en.json'
  code: 'the screen asks l10nOr for mobile.status_loading, which en.json does not have; the fallback English is drawn in every language'
  where: client/shared/src/desktopMain/resources/localization/en.json
  open_until: '"status_loading":'
```

## 1. Mission (why)

**Three questions, asked once each: who are you, do you join, and what powers
it — and nothing is written on anyone's behalf that they did not answer.**
Every value this wizard collects becomes a signed record about a person, so the
screen's job is to make each answer deliberate and each cost legible BEFORE the
choice, not after.

Two constitutional rules do the shaping, and both are visible in the UI:

* **CC 3.4.11** — `age_self_declared:band:{band}:v1` is subject-signed and
  non-reserved. The band is what the person said, so declining is a real,
  selectable option and nothing is recorded when it is chosen: writing a band
  for someone who never said it would put a statement they did not make into
  their own assurance record.
* **CC 3.4.5** — `ownership:*` is owner-only: the owner's signature *is* the
  claim of ownership, and "a third party asserting your responsible party is a
  seizure by attestation". The app performs **no crypto**; it hands
  `{node_code, claim_pin}` to the local node and the node signs its own
  owner-binding. Everything `ownership:*` on this screen is therefore
  `display-only` — the client renders a claim it constitutionally cannot make.

## 2. Surface (what)

```yaml csd:surface
surface: null
screen: Setup
flow_only: true
entry: "Login `btn_local_login` on a first-run node; Startup directly under the HA addon; or ServerConnection after a node switch"
exit: "Login — completion restarts the node, which invalidates the session by design, so the wizard always ends on the sign-in screen"
```

No nav hop — `Setup` is in `FLOW_ONLY` (`screen_atlas.py:42`); CSD-080 §2
records why `flow_only:` is a checked key.

**Three steps on this pass**, because `hasAiStep(hasAgent, runWithoutAi)` is true
(`viewmodels/SetupState.kt:117`): `YOU → JOIN_FEDERATION → AI → COMPLETE`. The
step rail shows three dots, and `isFinalSetupStep` puts "Finish" on the AI step.
CSD-083 is the same screen with `runWithoutAi = true`: two dots, Finish on
`JOIN_FEDERATION`.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: "age_self_declared:band:{band}:{version}"
    bind: {band: adult, version: v1}
    use: emit
    type: "enum[adult,minor,declined]"
    example: "adult"
    renders: "'18 or over' / 'Under 18' side by side, nothing preselected; 'Prefer not to say' is a full-width row BELOW them, and it is a real answer"
    tag: age_band_adult
    assert:
      one_of: {age_band_adult: [adult, minor, declined]}
  - ceg: "consent:{kind}"
    bind: {kind: replication}
    use: display-only
    type: bool
    example: true
    renders: "the send-traces question in the substrate's own words (GET /v1/setup/consent-disclosure), Yes / No with neither preselected, and the cost of No stated underneath: no capacity score, no commons credits. On a 0.6 node (edition 2) Yes turns on trace capture on this node after setup, and nothing else (§2.2). It may be left unanswered (CC 4.5.13): Next does not wait for it, nothing is sent, and `txt_trace_consent_unanswered` says so. Next waits instead for the disclosure itself (`consentDisclosureShown`), because announce is preselected on and its cost must be on screen"
    tag: trace_consent_yes
  - ceg: "consent:{kind}"
    bind: {kind: analyze}
    use: display-only
    type: bool
    example: true
    renders: "'Be scored on what you send', shown only once traces is Yes. On a 0.6 node (edition 2) it is the one grant, sent to the node after the claim (its stance, granted, covers sharing and analysis); unticked, nothing is sent (§2.2)"
    tag: toggle_trace_analyze
  - ceg: "ownership:{relation}:{target_kind}:{version}"
    bind: {relation: responsible_party, target_kind: node, version: v1}
    use: display-only
    type: string
    example: "SYSTEM_ADMIN"
    renders: "'This node is yours.' with the role the node returned. The client shows it; the node signs it (CC 3.4.5)"
    tag: setup_ownership_claimed
  - ceg: attestation:hardware_rooted
    use: emit
    type: bool
    example: true
    renders: "'Protect my key with this device's secure hardware' — sets the mint backend to pkcs11"
    tag: toggle_secure_2fa
  - ceg: x_private:federation_label
    use: emit
    type: string
    example: "eric-laptop"
    renders: "the fed-ID name — 'your portable digital identity, how the network knows it is you'. Generic labels are rejected to avoid the ciris-client-user collision"
    tag: input_fedid_label
  - ceg: x_private:username
    use: emit
    type: string
    example: "qaadmin"
    renders: "the local account this node signs you in as; stamped on the ROOT cert by the claim so the owner can obtain a session afterwards"
    tag: input_username
  - ceg: x_private:setup_step
    use: display-only
    type: "enum[you,join_federation,ai,complete]"
    example: "join_federation"
    renders: "three dots; the active one carries the text `active`, done ones `complete`. A fourth dot for a screen this pass will skip would be a progress bar that lies"
    tag: step_indicator_join_federation
    assert:
      count: {of: "step_indicator_*", eq: 3}
  - ceg: x_private:llm_provider
    use: emit
    type: string
    example: "mobile_local"
    renders: "the provider picker; every keyless option is listed ahead of the ones that need a key"
    tag: input_llm_provider
  - ceg: x_private:llm_verdict
    use: display-only
    type: "enum[testing,not run,ok,failed]"
    example: "ok"
    renders: "the Test Connection verdict, as a machine-readable state AND the provider's own message — `txt_llm_state` carries the state unconditionally so 'not run' is readable, `txt_llm_verdict` the sentence"
    tag: txt_llm_state
```

**The AI step cannot simply be skipped.** Any path that ends without a usable
provider must write `CIRIS_SERVICES_DISABLED=true`, or the next boot makes
`llm_service` critical and initialization aborts instead of degrading
(`SetupState.kt:75-77`). That is why "no AI" is a question on screen 1 (CSD-083)
rather than an escape hatch on screen 3.

```yaml csd:states
populated: {tag: setup_step_indicators, renders: "the rail plus the current step's form; Next is disabled until the step's required answers exist"}
empty:     {tag: setup_consent_empty, renders: "the node served a consent disclosure with no `replication` grant: there is no question to ask, the step SAYS so ('This node doesn't offer to send your traces anywhere… nothing will be sent'), nothing is sent, and Next is live (`SetupFormState.traceQuestionOffered`)"}
loading:   {tag: setup_ownership_claiming, renders: "'Claiming ownership of this node…', drawn on COMPLETE while a claim is in progress. With an agent the claim runs earlier, on the AI step, where Next shows a spinner and Back is disabled; COMPLETE is drawn when the claim has settled. There is no advance control while it runs on purpose: the claim is work, not a step"}
error:     {tag: setup_ownership_error, renders: "'This node could not be claimed', the node's reason, and btn_setup_finish_unclaimed — the wizard stops on COMPLETE and lets the person choose rather than completing over a claim that did not happen (CIRISClient#68)."}
```

**The `empty` row: a disclosure without the replication grant never strands
step 2.** The trace question renders only under `d.grant("replication")?.let`.
Without that grant the step calls `noteTraceQuestionAbsent()`, renders
`setup_consent_empty`, and `canProceedFromCurrentStep` reads
`traceConsentAnswered || !traceQuestionOffered`, so Next is never disabled with
no visible cause (`SetupReviewGapsTest.aDisclosureWithNoTraceGrantDoesNotStrandScreenTwo`).

**The disclosure read failing is an error, not a loading screen.** It
renders `setup_consent_error` with the reason and `btn_setup_consent_retry`;
Next stays disabled, because the question cannot be asked without the
substrate's own words (CIRISAgent `routes/setup/providers.py:105-110` fails LOUD
for the same reason).

**Announce is per device (CIRISServer 0.5.218, CIRISServer#655; CIRISClient#96).**
The switch copy says "this device" (`mobile.announce_decision_toggle_label`,
`_body_on`, `_body_off`). The default is ON, because announce is the floor for
service, and the cost is on screen before the person chooses: Next waits for the
disclosure itself so that cost can be read. The claim reads
`SetupFormState.announcesThisDevice()`, never the raw switch. The YOU step does
not ask announce a second time (`AnnounceDecisionCard` stays on AddFederationId,
CSD-086). What announcing writes, and that it widens the owner binding from the
node's own scope to the federation's, is in §2.2.

## 2.1 Model

This card models ONE path through the shared wizard: **a new identity, with an
agent** (`identityPath = NEW`, `runWithoutAi = false`). The other parts of
`SetupScreen.kt`, `SetupState.kt` and `SetupViewModel.kt` belong to other cards
and are not drawn here: the first question (a new ID, or this device added to
one) and the add-this-device path are **CSD-093**; the run-without-AI pass is
**CSD-083**; the first-run privacy step and `GET`/`POST /v1/setup/options` are
**CSD-088**. The flow id is `setup_with_ai`, so derived tags read
`<prefix>_setup_with_ai_<instance>`.

**Edition is not an input.** Every step is sent as it was and what differs on a
0.6 node (`"edition": 2` on `GET /v1/federation/conformance`; a 0.5.x node has no
`edition` member, and the version string is never read) shows up as the node's
own answers, so the model does not branch on it. §2.2 lists them step by step.

```yaml csd:inputs
context: [mode]
# The page both wizards end on is CSD-147 (Setup completion): the claim, the age answer, the announce, the grants, the agent's
# completion and the base-link approval live there. This card asks the questions and hands over the answers.
hands_off: {card: CSD-147, context: {mode: agent}, passes: [band, steward, fedid, audience, scored, traces]}
terminal: "step = complete"
terminal_why: "Finish hands the answers to CSD-147 (the `hands_off` line above), which owns COMPLETE and every act on it; the wizard has nothing left to offer there"
local:
  # Where the wizard is. The first question (a new CIRIS ID, or this device added to one) is CSD-093's;
  # this card models the new-ID path with an AI, the one `identityPath = NEW` and `runWithoutAi = false` give.
  step:         {type: enum, values: [you, join, ai, complete]}
  # The age answer. `adult` is "18 or over". `other` stands for the answers that ask for a steward on this step (the
  # reason is not described here): a steward is asked for, and no claim is made.
  band:          {type: enum, values: [none, adult, other]}
  # Whether this device already has a fed-ID (the YOU step makes one when it does not); handed over for the make.
  fedid:        {type: bool}
  # What became of the steward step, handed over for the lines COMPLETE draws for an answer that sends no claim.
  steward:      {type: enum, values: [not_asked, requested, unavailable], lives_while: "band = other"}
  label:        {type: text}
  username:     {type: text}
  password:     {type: text}
  # Announce is asked on JOIN, ON and recommended (CC 4.5.13: "Announcing starts on, its cost on screen"); HELD and applied after the claim (CSD-147).
  audience:     {type: enum, values: [federation, self]}
  # Send traces: unanswered until picked (`traced`), never preselected (CC 4.5.13). Be scored starts unanswered.
  traces:       {type: bool}
  traced:       {type: bool}
  scored:       {type: bool, lives_while: "traces"}
  # Keyless providers are listed first; a keyed one needs the key before Next is live.
  provider:     {type: enum, values: [keyless, keyed]}
  api_key:      {type: text, lives_while: "provider = keyed"}
  # How the steward request ended, once it did. `offered` is an answered offer: only then are its URL and PIN drawn.
  steward_result:  {type: enum, values: [none, offered, refused, failed]}
reads:
  # GET /v1/setup/consent-disclosure, asked each time the step is drawn (CIRISServer `setup_consent_disclosure`
  # src/auth/bootstrap.rs:1860, loopback, `{"data": ...}`; CIRISAgent routes/setup/providers.py:85 on a with-AI install).
  # The code does not tell a non-2xx from no answer: both are `failed` (it throws into `loadError`).
  # `trace` is the `replication` grant, `scored` the `analyze` one (src/peer.rs:244 and :255: `replication`
  # is `required: true`, `analyze` is `required: false`), and `analyze` is only asked once `replication` is.
  disclosure:
    via: {verb: GET, path: /v1/setup/consent-disclosure}
    of: [step]
    carries:
      trace:  {type: bool}
      scored: {type: bool}
    where:
      - "disclosure.trace or not disclosure.scored"
  # POST /v1/setup/validate-llm (CIRISAgent routes/setup/llm_routes.py:211), asked by Test Connection over what was chosen.
  # `valid` is the agent's verdict, which is an answer either way.
  test:
    via: {verb: POST, path: /v1/setup/validate-llm}
    of: [provider, api_key]
    carries:
      valid: {type: bool}
  # Which edition the node is, asked when a steward is asked for: GET /v1/federation/conformance (`edition`). `failed` is an
  # edition that could not be read (UNKNOWN): nothing is sent then, and Try again reads it again.
  edition:
    via: {verb: GET, path: /v1/federation/conformance}
    of: []
    carries:
      kind: {type: enum, values: [one, two]}
  # The three reads of "optional features", asked when the AI step is drawn: GET /v1/setup/templates,
  # GET /v1/setup/adapters, GET /v1/setup/tool-disclosure (CIRISAgent routes/setup/providers.py:38, :49, :61).
  # The screen makes three requests and draws each one's own error; this model asks them together and carries
  # each one's outcome, because three independent reads multiply the states without adding a case (§2.1).
  features:
    via: {verb: GET, path: /v1/setup/templates}
    of: [step]
    carries:
      templates: {type: enum, values: [listed, empty, unread]}
      adapters:  {type: enum, values: [listed, empty, unread]}
      tools:     {type: enum, values: [listed, unread]}
writes:
  # POST /v1/auth/device/delegate: the steward request. Edition 1 only; 0.6: pending (CIRISServer) (CIRISPersist#1296).
  # On no answer it never self-claims. The row is the node's own and its cell is not named here.
  delegate: {via: {verb: POST, path: /v1/auth/device/delegate}, sends: [], row: null, confirm: false, in_flight: true}
defs:
  keyed_ready:  "provider = keyless or api_key != blank"
  disclosed:    "disclosure = ok"
  asked:        "disclosure = ok and disclosure.trace"
  verdict_ok:   "test = ok and test.valid"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
flow: setup_with_ai
instances:
  # ── the rail: three dots on this pass, and the current step carries its name
  - {id: rail, primitive: FieldRow, was: setup_step_indicators}

  # ── YOU
  - id: band
    primitive: Choice
    var: band
    present: "step = you"
  - {id: label, primitive: Field, var: label, present: "step = you", was: input_fedid_label}
  - {id: username, primitive: Field, var: username, present: "step = you", was: input_username}
  - {id: password, primitive: Field, var: password, present: "step = you", was: input_password}
  # The steward step on YOU (this card owns it). The card, then one of: the unavailable line (edition 2: nothing is
  # sent), the unread line (edition not read: nothing is sent), or the request. URL and PIN only after an answered offer.
  - {id: steward_card, primitive: FieldRow, present: "step = you and band = other", was: minor_stewardship_card}
  - {id: steward_unavailable, primitive: FieldRow, present: "step = you and band = other and edition = ok and edition.kind = two", was: txt_setup_minor_steward_unavailable}
  - {id: steward_edition_unread, primitive: FieldRow, present: "step = you and band = other and edition = failed", was: txt_setup_minor_edition_unread}
  - {id: steward_url, primitive: FieldRow, present: "step = you and band = other and steward_result = offered", was: minor_steward_url}
  - {id: steward_pin, primitive: FieldRow, present: "step = you and band = other and steward_result = offered", was: minor_steward_pin}
  - {id: steward_refused, primitive: FieldRow, present: "step = you and band = other and steward_result = refused"}
  - {id: steward_failed, primitive: FieldRow, present: "step = you and band = other and steward_result = failed"}

  # ── JOIN
  - id: consent
    primitive: StateBlock
    of: disclosure
    present: "step = join"
    states:
      loading:   "disclosure = pending"
      error:     "disclosure = failed"
      empty:     "disclosed and not disclosure.trace"
      populated: asked
    was: {loading: setup_consent_loading, error: setup_consent_error, empty: setup_consent_empty}
  - {id: announce_cost, primitive: FieldRow, present: "step = join and disclosed"}
  - {id: announce_off_cost, primitive: FieldRow, present: "step = join and disclosed"}
  - {id: announce_choice, primitive: Choice, var: audience, present: "step = join and disclosed"}
  - {id: traces, primitive: Choice, var: traces, present: "step = join and asked", on_change: [{set: {traced: true}}]}
  - {id: unanswered_note, primitive: FieldRow, present: "step = join and asked and not traced", was: txt_trace_consent_unanswered}
  - {id: scored_cost, primitive: FieldRow, present: "step = join and asked and traces and disclosure.scored and scored"}
  - {id: scored_choice, primitive: Choice, var: scored, present: "step = join and asked and traces and disclosure.scored"}

  # ── AI
  - {id: provider, primitive: Choice, var: provider, present: "step = ai", on_change: [{drop: [test]}], was: input_llm_provider}
  - {id: api_key, primitive: Field, var: api_key, present: "step = ai and provider = keyed", on_change: [{drop: [test]}], was: input_api_key}
  - id: verdict
    primitive: StateBlock
    of: test
    present: "step = ai"
    states:
      idle:      "test = idle"
      loading:   "test = pending"
      error:     "test = failed"
      refused:   "test = ok and not test.valid"
      populated: verdict_ok
    was: {loading: txt_llm_state, populated: txt_llm_verdict}
  - id: features
    primitive: StateBlock
    of: features
    present: "step = ai"
    states:
      loading:   "features = pending"
      error:     "features = failed"
      populated: "features = ok"
    was: {populated: setup_optional_features}
  - {id: templates_error, primitive: FieldRow, of: features, present: "step = ai and features = ok and features.templates = unread", was: setup_templates_error}
  - {id: templates_empty, primitive: FieldRow, of: features, present: "step = ai and features = ok and features.templates = empty", was: setup_templates_empty}
  - {id: adapters_error, primitive: FieldRow, of: features, present: "step = ai and features = ok and features.adapters = unread", was: setup_adapters_error}
  - {id: adapters_empty, primitive: FieldRow, of: features, present: "step = ai and features = ok and features.adapters = empty", was: setup_adapters_empty}
  - {id: tools_error, primitive: FieldRow, of: features, present: "step = ai and features = ok and features.tools = unread", was: setup_tool_disclosure_error}
  # What Finish will send, above Finish: the answers from YOU and JOIN, the password masked (L12; gap `answers-summary`).
  - {id: summary, primitive: FieldRow, present: "step = ai"}
```

```yaml csd:acts
acts:
  # Next on YOU is one control. It is modelled as a chain: each link is drawn only while every earlier one is
  # satisfied, is disabled with its own line while its answer is missing, and only the last advances (§2.1).
  - {id: next_age, present: "step = you and not band = other", enabled: "band = adult", reason: setup_validation_age_required, effect: [{set: {step: you}}]}
  - {id: next_label, present: "step = you and band = adult", enabled: "label != blank", reason: setup_validation_fedid_label_required, effect: [{set: {step: you}}]}
  - {id: next_username, present: "step = you and band = adult and label != blank", enabled: "username != blank", reason: setup_validation_username_required, effect: [{set: {step: you}}]}
  - {id: next_you, present: "step = you and band = adult and label != blank and username != blank", enabled: "password != blank", reason: setup_validation_password_required, effect: [{set: {step: join}}, {ask: disclosure}], was: btn_next}

  # With a steward asked for: no claim. Next waits for an answered offer. The model ends this path here: the rest
  # (Join, the AI step, COMPLETE's waiting line) is CSD-083's `skipped` and `complete_needs_steward` rows.
  - id: request_steward
    present: "step = you and band = other and edition = ok and edition.kind = one and delegate != pending"
    was: btn_request_steward
    effect:
      - issue: delegate
        on_ok:      [{set: {steward_result: offered}}, {set: {steward: requested}}]
        on_refused: [{set: {steward_result: refused}}]
        on_fail:    [{set: {steward_result: failed}}, {ask: edition}]
  - {id: read_edition, present: "step = you and band = other and edition = idle", effect: [{ask: edition}]}
  - {id: try_edition, present: "step = you and band = other and edition = failed", effect: [{ask: edition}]}
  - {id: next_steward, present: "step = you and band = other", enabled: "steward_result = offered", reason: setup_validation_minor_steward_required, effect: [{leave: true}]}

  # Next on JOIN waits for the disclosure itself, not for the trace answer (CC 4.5.13: an unanswered choice never blocks).
  - {id: next_wait, present: "step = join", enabled: "not disclosure = pending", reason: mobile.common_loading, effect: [{set: {step: join}}]}
  - {id: next_join, present: "step = join and not disclosure = pending", enabled: disclosed, reason: mobile.setup_consent_error, effect: [{set: {step: ai}}, {drop: [disclosure]}, {ask: features}]}
  - {id: retry_consent, present: "step = join and disclosure = failed", effect: [{ask: disclosure}], was: btn_setup_consent_retry}
  - {id: back_join, present: "step = join", effect: [{set: {step: you}}, {drop: [disclosure]}]}

  # Back on AI is drawn disabled while the final step runs; the model leaves it out then.
  - {id: back_ai, present: "step = ai", effect: [{set: {step: join}}, {drop: [features, test]}, {ask: disclosure}], was: btn_back}
  - id: run_test
    present: "step = ai"
    enabled: keyed_ready
    reason: mobile.setup_validation_api_key_required
    effect: [{ask: test}]
  # Finish hands the answers to CSD-147, which sends the claim, then the age answer, then the agent's setup completion, and applies the
  # held answers (the announce, the grants) after the claim.
  - id: finish
    present: "step = ai and not band = other"
    enabled: keyed_ready
    reason: setup_validation_api_key_required
    shows: [username, password, band, provider, api_key]
    effect:
      - set: {step: complete}
      - drop: [features, test]
```

**What each write sends, and what is drawn when it is sent (L12).** The claim
sends the account the owner signs in with, the age write the age answer, the
completion the provider and the key. The account and the age answer were given
on YOU, several screens before the press, so the AI step must say what Finish
will send: one line above Finish listing the answers from YOU and JOIN, the
password masked (`txt_setup_with_ai_summary`, gap `answers-summary`). The model
lists them under the Action's `shows:`, which L12 accepts, and the code does not
draw that line yet. Whether a wizard's summary may stand for the earlier fields
is §6 Q1, and the card does not claim `sends: []`.

**COMPLETE is CSD-147's.** This card asks the questions and hands off at Finish (`hands_off`, `context: {mode: agent}`). The writes, their confirmations, the outcome lines, the base-link approval and the wait are in CSD-147, which both wizards cite; the 0.6 shapes of those routes are there too.

**Next on YOU is one control in the code and a chain in the model.** The wizard
has one Next and, above it, the first missing answer as a line (age, then the
fed-ID name, then the username, then the password). CSD/5 gives a reason to an
Action, so each link is an Action drawn only while every earlier answer is
given, disabled with its own line while its answer is missing, and only the last
advances. A press on an enabled earlier link changes nothing. The same holds
for the two links on JOIN: the code draws no line under a disabled Next there,
and the body of the step draws the loading or the error line, so the model's
`mobile.common_loading` stands in for the key the screen draws until
`mobile.status_loading` exists (gap `loading-key-missing`).

**Where the model is coarser than the code.**

* The YOU guards are `!= blank` in the model. The code also needs a fed-ID name that is not a generic one (`REJECTED_GENERIC_LABELS`), a username that is not `admin`, a password of at least eight characters, and a password equal to its confirmation. Each of those has its own line; none changes what the screen shows beyond the line.

**Left out of the model, on purpose:**

* the other answers to the age question, which this card does not describe;
* the fed-ID associate and USB import controls (`btn_federation_associate_existing`, `btn_federation_import_usb`), the device name and the hardware-key switch (`input_device_name`, `toggle_secure_2fa`), which add no state a guard here reads; `POST /v1/self/associate` is the adopt path's write (`identity:occurrence`, attest, `self`);
* the password confirmation (`input_password_confirm`): the code's guard reads it (above), the model has no field for it;
* the Portal connect section (`btn_portal_connect_open` and the rest), the adapter configure wizard (CSD-020) and the local-LLM discovery panel;
* the template and adapter choices, which feed `POST /v1/setup/complete` but change no drawing here; their read is modelled as `features`.

**Old tag to derived tag** (`python3 packaging/check_csd5.py --tags CSD-082`).
The Kotlin is not renamed in this card; the derived tags are what a flow uses
once the code carries them. Three old tags are not in a form the tag scan reads
(`btn_test_connection` is set through `testableWithHandler`, and
`toggle_announce_ownership` and `toggle_trace_analyze` through a `testTag =`
argument), so they carry no `was:` and are named here: they become
`btn_setup_with_ai_run_test`, `opt_setup_with_ai_announce.<option>` and
`opt_setup_with_ai_scored.<option>`.

| old tag | derived tag |
|---|---|
| `btn_next` (YOU) | `btn_setup_with_ai_next_you` |
| `btn_back` (AI) | `btn_setup_with_ai_back_ai` |
| `input_username`, `input_password`, `input_fedid_label`, `input_api_key` | `input_setup_with_ai_username`, `_password`, `_label`, `_api_key` |
| `input_llm_provider` | `opt_setup_with_ai_provider.<option>` |
| `setup_consent_loading` / `_error` / `_empty` | `state_setup_with_ai_consent__loading` / `__error` / `__empty` |
| `txt_llm_state`, `txt_llm_verdict` | `state_setup_with_ai_verdict__loading`, `__populated` |
| `setup_optional_features` | `state_setup_with_ai_features__populated` |
| `setup_templates_*`, `setup_adapters_*`, `setup_tool_disclosure_error` | `txt_setup_with_ai_templates_*`, `_adapters_*`, `_tools_error` |
| `txt_trace_consent_unanswered` | `txt_setup_with_ai_unanswered_note` |
| `setup_step_indicators` | `txt_setup_with_ai_rail` |


### 2.2 On a 0.6 node (edition 2), step by step

Read from the 0.6 server tree (`/home/emoore/CIRISServer-06-6203`) and
cited by file and line. A route a 0.6 node does not mount is written
`0.6: pending (CIRISServer)`; the card states no shape for it.

| step | 0.5.x | 0.6 |
|---|---|---|
| the disclosure | `GET /v1/setup/consent-disclosure` (loopback) | served, `src/auth/bootstrap.rs:1861`, `{"data": …}`; the grants are `replication` (required) and `analyze` (optional) |
| mint the fed-ID | `POST /v1/self/identity` | served, `src/identity.rs`; every key id is a `urn:…ckt:sha-256:<b64url43>` form |
| the claim | `POST /v1/setup/claim-remote` → `POST /v1/setup/root` | served, `src/claim_remote.rs:1931` and `src/auth/bootstrap.rs:1842`. The answer may be a 409 **wait token** (`auth.claim.waits_on_key_covering_record`, `waits_on_key_proof`, `waits_on_key`, `waits_on_rows`, `auth.claim.held`); `claim-remote` hands it back as `claim.target_refused` with `target_reason_id`. A wait is a wait (gap `claim-held-as-failure`) |
| the age answer | `POST /v1/self/age` | **0.6: next wheel (CIRISServer), not yet served; the producer is CIRISPersist#1307, in the 62.0.5 candidate and not tagged.** `POST /v1/self/age {band}`, owner session, `band` one of `minor`, `under_13`, `13_15`, `16_17`, `adult`; anything else is a 400; a later POST replaces the earlier one. `GET /v1/self/age`, owner session, the own person only. Reading rules: a self-declared adult reads back `unknown`, the coarse minor reads as `under_13`, and an expired declaration reads `unknown`. So "you told us you are an adult" is drawn from our own POST's 200, never from the GET. Right after the claim the read may refuse with a named reason id; that id is not yet given, and none is invented here. The route is not mounted today. The wizard still asks the question. When the node has no route to take the answer, COMPLETE says the answer was not recorded and why (`not_on_this_node`), and nothing is signed for the person |
| announce | `POST /v1/federation/announce` | served, `src/claim_remote.rs:1957`. It re-signs the owner binding at the federation's scope, which widens it, and its confirmation is the answer held from the JOIN step, signed at the claim (§6 Q2, Eric 2026-12-05); no sheet follows the claim. A refusal is a bare `{error}` |
| the trace answer | `GET /v1/accord/canonical/servers`, then `POST /v1/federation/consent` | the canonical-servers route is served and answers `{"servers":[]}` on a fresh node (`src/accord_provision.rs:2276`), so there is no peer to name and the answer is recorded nowhere; `POST /v1/federation/consent` needs an admitted peer (`src/federation_admin.rs:937`). Trace sharing is granted by the owner on the node, through CSD-039's door (`/v1/self/consent/capacity-analysis`, `src/capacity_consent.rs:119`). COMPLETE says the answer was not recorded. On edition 2 the wizard keeps two questions (Eric, 2026-12-05, §6 Q3): Yes to sending traces turns on capture, and Be scored, only once Yes is chosen, sends that one grant (the paragraph above); with neither chosen nothing is sent; **the trace capture switch** (whether traces are captured on this node) is the node's: on edition 2, after the claim and the completion's 200, when `trace_capture_not_applied` is present and the person asked for traces, the wizard writes `PUT /v1/config/traces.capture {value: true}` on the node's URL with the owner's session (an unowned node answers 403; unset is a 404 and means off). The node writes one `config:{key}` row at self_collective, signed by the node's key on the owner's session. Reason ids (`config.node_unowned`, `config.not_owner`, `config.delegated_session` and the rest) come in the next wheel; today a refusal is `{error}` only. The full contract is CSD-039's. COMPLETE's capture line (`txt_setup_note_capture`) says one of: applied ("Trace capture is on."), refused (with the reason id), not served (an empty 404), no answer, or no owner session; it never says sharing is on. The agent's own setting route answers 409 `capture_switch_is_node_config` with `config_key`, `route`, `requested` and `switch` (`on|off|unset|unreadable`), and setup completion never fails over it: its 200 data carries `trace_capture_not_applied` with the same members (provisional, CIRISAgent, not yet run on a node). Not modelled; the capture write is in the draft fence |
| the agent's setup completion | `POST /v1/setup/complete` | the agent's 0.6 branch answers **409** until the owner binding is verifiable, and ignores `SetupCompleteRequest.trace_analyze`. The body's `error` is the fixed token `owner_not_verifiable`, or `node_unclaimed` when the node has no owner; the cause is in `reason`, with `checked`, `owner_identity_ref` and `message`. **A wait, asked again:** `reason` is `owner_standing_unreadable` (the node could not be asked yet), a node token passed through, or `node_unclaimed`. **Terminal, no retry:** `checked` is false with `reason` `owner_standing_unavailable` (the node is older than 0.6.0; COMPLETE says this node's software is too old for this agent) or `no_node`. Everything else waits. The wizard draws the reason id, never `message`. `PUT /v1/setup/config` can give the same 409. unverified (CIRISAgent, provisional); the agent's OpenAPI lists no 409 for these routes |
| join this node from a device | `POST /v1/setup/add-device` | CSD-093's. The new device sends it as the LAST step of the wizard (owner's ruling, 2026-12-04) |

Cited and **not called by this path**: `GET /v1/setup/options` and `POST
/v1/setup/options` (served, `src/setup_options.rs:618`; CSD-088's privacy step),
`POST /v1/setup/sign-owner-binding` (served, `src/claim_remote.rs:1939`; the
owner device signs a staged binding for another node, and `POST
/v1/self/upgrade-owner` applies it), and the join path's session read
(`src/auth/bootstrap.rs:1851` and the add-device session route; CSD-093 names the
route for each edition: a self-claim gets its session with the claim). `GET /v1/setup/owned-nodes` (`:1846`) is called
only to learn whether a node already has an owner.


## 3. Contracts (who)

| value | endpoint | owner | state |
|---|---|---|---|
| what joining grants, in the substrate's words | `GET /v1/setup/consent-disclosure` | **both**: CIRISServer `src/auth/bootstrap.rs:1497` (loopback-only) and CIRISAgent `routes/setup/providers.py:85` (serves `ciris_server.consent_disclosure()` unedited, 503 rather than a substitute) | live — the client asks `$baseUrl`, the agent on a with-AI install |
| mint the fed-ID | `POST /v1/self/identity` | CIRISServer (`src/identity.rs`) | live |
| adopt an existing fed-ID | `POST /v1/self/associate` | CIRISServer (`src/identity.rs`, `src/auth/occurrence.rs`) | live |
| read a keyset folder before adopting it | `POST /v1/self/identity/inspect` | CIRISServer `src/identity.rs:1951` (`:2000` on `integ/0.5.218`) | **live** — `inspectKeysetFolder` (`CIRISApiClient.kt:3182`) from `SetupViewModel.kt:1531`, the verdict the adopt path shows before `associate` |
| this node's public handle | `GET /v1/federation/node-code` | CIRISServer (`src/federation_nodecode.rs`) | live |
| the one-time claim PIN | **a file, not a route**: the node's 0600 `claim_pin`, at the path the node's setup status declares as `claim_pin_file`, else `<home>/claim_pin` | CIRISServer (0.5.227+: the banner names the file and no log carries the PIN) | **read from the file only** (CIRISClient#184) — `ClaimPinFile.await` re-reads `readLocalClaimPin()` every 500 ms for up to 30 s, because the node writes it ~3 s after health answers. Never appearing is the named `claim.pin_file_absent` (`ownershipClaim.errorId`, `mobile.setup_claim_pin_file_absent`, recoverable), not "read it off the console". No platform parses a log for it: the desktop stdout and Android logcat/log-file banner capture are gone (`ClaimPinFileTest.noClientSourceParsesALogForTheClaimPin`); the debug bundle's PIN redaction stays as defence in depth |
| self-claim ownership | `POST /v1/setup/claim-remote` → target's `POST /v1/setup/root` | CIRISServer (`src/claim_remote.rs`) | live; claim-remote is loopback-only and first-run-gated, `/v1/setup/root` is the one setup route reachable off-host |
| does the node ALREADY have an owner (no PIN file, or the mint refused) | `GET /v1/setup/owned-nodes` → `owner`, then `GET /v1/setup/status` → `setup_required` (both loopback, no session) | CIRISServer 0.5.231 `src/auth/bootstrap.rs:1619` (`owned_nodes`), `:1653` (`setup_status`; `is_first_run` = no ROOT, `:349`); the mint is owner-gated once a ROOT exists (`src/identity.rs:1815`) | **live** (CIRISClient#184 item 3) — `CIRISApiClient.probeNodeOwnershipForClaim` from `SetupViewModel.settleOnOwnedNode`. Owner-binding present → `claim.node_already_claimed`; ROOT without binding → `claim.node_owner_upgrade`; both set `ownershipClaim.ownerSignIn` and COMPLETE offers `btn_setup_owner_sign_in` → Login (`isFirstRun=false`), where the fed-ID catch-up mints (`POST /v1/self/identity`) and re-roots (`POST /v1/self/upgrade-owner`, `src/claim_remote.rs:1035`). A bare 404 on `owned-nodes` → `claim.node_too_old`. FRESH or no answer keeps `claim.pin_file_absent`. Rendered by id (`mobile.setup_claim_*`), never from the wire (`OwnedNodeClaimTest`) |
| owner session after the claim | `POST /v1/auth/login` | CIRISServer | live |
| the claim's answer, and what a refusal says | `POST /v1/setup/root` (through `claim-remote`) | CIRISServer `src/auth/bootstrap.rs:1842` | live; 0.6 adds the wait tokens. The reason ids are listed in §3.2 |
| what the wizard asks before it claims | `GET /v1/setup/options`, `POST /v1/setup/options` | CIRISServer `src/setup_options.rs:618` | served on 0.6, **not called by this path**: CSD-088's privacy step |
| sign a staged owner binding for another node | `POST /v1/setup/sign-owner-binding` | CIRISServer `src/claim_remote.rs:1939` | served, **not called by this path** (the owner device, for a node it is adding) |
| collect a session held for a device another device claimed | `POST /v1/setup/claimed-session` | CIRISServer `src/auth/bootstrap.rs:1851` | served, **not on this path**: the join path's session read is CSD-093's, which names the route for each edition. A self-claim takes its session from the claim itself |
| ask to join this node | `POST /v1/setup/add-device` | CIRISServer `src/add_device.rs:1547` | CSD-093's; cited, not duplicated. Sent as the LAST step of the wizard (owner, 2026-12-04) |
| the owner's trace grant on the node | `GET`/`POST`/`DELETE /v1/self/consent/capacity-analysis` | CIRISServer `src/capacity_consent.rs:119` | served on 0.6; the wizard POSTs it on a Yes (edition 2, above) and re-reads it once on no answer; withdraw and the switch are CSD-039's |
| record the age band | `POST /v1/self/age` (loopback, post-claim) | CIRISServer (`src/auth/gate.rs`, `src/claim_remote.rs`) | live on 0.5.x. **0.6: pending (CIRISServer)**: not mounted, the owner has ruled it returns, no shape written. CC cell: `age_self_declared:band:{band}:{version}`, attest, subject-signed, scope `self` |
| — the federation-tier route | `POST /v1/safety/age-assurance` | CIRISServer (`src/safety/age.rs`) | live, **not used pre-claim**: it needs an x-ciris signature the app cannot make |
| validate the LLM choice | `POST /v1/setup/validate-llm` | **CIRISAgent** (`routes/setup/llm_routes.py:211` on `main`) | live — generated `validateLlmV1SetupValidateLlmPost` (`CIRISApiClient.kt:6722`) |
| list models | `POST /v1/setup/list-models` | **CIRISAgent** (`routes/setup/llm_routes.py:222`) | live — `CIRISApiClient.kt:6782` |
| which LLM providers to offer | `GET /v1/setup/providers` (setup-only) | **CIRISAgent** (`routes/setup/providers.py:27`) | live, **not called** — the picker is a compiled-in list (`SetupViewModel.availableProviders`, `SetupViewModel.kt:76`). A provider the agent adds never appears, and one it drops still does |
| which agent templates to offer | `GET /v1/setup/templates` (setup-only) | **CIRISAgent** (`routes/setup/providers.py:38`) | **live, called** from the AI step (`OptionalFeaturesSection`). Ally is the strong default for a personal install: the id `default` is the agent's `default.yaml`, whose name is Ally, and there is no `ally` id. `setup_template_summary` says which template the agent starts from, and the list sits behind `btn_setup_advanced`, Ally first. A Portal record sets the template, so that path has no chooser. `stewardship_tier` (REQUIRED on the agent's `AgentTemplate`, `models.py:44`) is shown on each option. A failed read renders `setup_templates_error` in that panel, not an empty list; `opt_template_<id>` selects |
| which communication adapters to offer | `GET /v1/setup/adapters` (setup-only) | **CIRISAgent** (`routes/setup/providers.py:49`) | **live, called** from the AI step. `platform_available` and `missing_binaries` (`models.py:67-72`) are read: an adapter the agent says cannot run here is not offered, and missing binaries are named. `api` is not offered (always on — the always-on disclosure covers it). `toggle_adapter_<id>`; an adapter with `requires_config` opens its configure wizard instead of flipping. Failed read: `setup_adapters_error` + `btn_setup_features_retry` |
| adapters with eligibility (ready / missing requirements) | `GET /v1/setup/adapters/available` | **CIRISAgent** (`routes/setup/providers.py:113`) | live, **not called** and no hand-written method |
| **what each optional tool would be able to do** | `GET /v1/setup/tool-disclosure` (setup-only) | **CIRISAgent** (`routes/setup/providers.py:61`) | **live, called and drawn**: each optional feature carries `tool_disclosure_<id>` (what it lets the agent do, expandable per tool) directly under its switch, and `tool_disclosure_always_on` lists the tools no choice controls. A failed read renders `setup_tool_disclosure_error` — never "grants nothing" |
| keep the chosen location, after the config is written | `POST /v1/setup/location` | **CIRISAgent** (front door) | **live, called** from `SetupViewModel.completeSetup` once `setup/complete` succeeds (the `.env` must exist). Settings calls the same route to change it later: one act, two doors (the wizard's first answer, Settings' edit), recorded as a known duplicate. The agent's final step runs in `SetupViewModel.finishAgentSetup` (CSD-093) |
| write the config and reload | `POST /v1/setup/complete` | **CIRISAgent** (`routes/setup/complete.py:1511` on `main`) | live, and **not idempotent** — CIRISAgent#1193. On the agent's 0.6 branch it answers 409 `owner_not_verifiable` until the owner binding is verifiable: a wait or a terminal answer by `reason` (body and ids in §2.2, unverified (CIRISAgent, provisional)) — and it accepts and ignores `trace_analyze`. Carries `template_id` and `enabled_adapters` from the choices above |
| pair with an organisation's Portal record | `POST /v1/setup/connect-node` → `GET /v1/setup/connect-node/status` (poll) · `POST /v1/setup/reset-device-auth` (back out) | CIRISServer `src/auth/device_auth.rs:371-377` (the agent's copy is retired; only `download-package` remains there) | **live, called** from `PortalConnectSection` on the AI step. The node answers with BARE bodies and `{"error": …}` refusals, and the client parses them as such, including `approved_adapters`, `package_download_url` and `package_template_id` (`DeviceAuthWireTest`). Tags: `btn_portal_connect_open`, `input_portal_url`, `btn_portal_connect`, `txt_portal_user_code`, `btn_portal_open_link`, `btn_portal_cancel`, `setup_portal_complete`, `setup_portal_error` |

**Four upstream defects sit on this pass**, all open:

* **#1193** — two `setup/complete` calls 64 ms apart minted two ROOT owners with
  one name; every login after is refused as ambiguous. The client's half
  (CIRISClient#69) is `beginFinalStep()` on BOTH branches (the node
  client's final step goes through `finishNodeClientSetup`, which takes the same
  guard).
* **#1194** — `setup/complete` ran on a node whose server had already closed
  `setup/root`; two stores disagree about "already owned" and the one that said
  "not owned" got to write.
* **#1195** — `CIRIS_FORCE_FIRST_RUN` is re-read on every status call, so
  completion never clears it and the client re-opens this wizard in a loop.
* **#1196** — `/v1/setup/status` does not declare `claim_pin_file`, so a client
  that did not launch the node guesses the path, fails to read the PIN, and
  completes setup **unclaimed and without the owner's fed-ID**. That is the
  single most consequential of the four for this screen: it turns the claim —
  the whole constitutional point of first run — into a silent no-op.

### 3.2 Every refusal a cited route can answer

A refusal is drawn by its id, from `en.json`, and never from the wire's text.
"English" says whether `en.json` has the id today.

| id | route | English |
|---|---|---|
| `auth.claim.cohort_missing`, `cohort_invalid`, `node_code_missing`, `node_code_invalid`, `wrong_node`, `not_armed`, `pin_missing`, `pin_invalid`, `already_claimed`, `store_unavailable`, `body_invalid`, `owner_binding_missing`, `owner_binding_rejected` | `POST /v1/setup/root` | yes |
| `auth.claim.waits_on_key_covering_record`, `auth.claim.waits_on_key_proof`, `auth.claim.waits_on_key`, `auth.claim.waits_on_rows`, `auth.claim.held` | `POST /v1/setup/root` (0.6, 409, a wait) | **no** |
| `claim.bad_request`, `claim.node_code_invalid`, `claim.cohort_invalid`, `claim.password_not_forwarded`, `claim.no_route`, `claim.no_identity`, `claim.signer_unavailable`, `claim.binding_unsigned`, `claim.target_unreachable`, `claim.target_refused` | `POST /v1/setup/claim-remote` | yes |
| `claim.pin_file_absent` | the client's own (the claim PIN file never appeared) | yes, as `mobile.setup_claim_pin_file_absent` |
| `auth.claim.no_pending_session` | the join path's session read | CSD-093's |
| `setup_options_bad_request`, `setup_options_store_unavailable` | `POST /v1/setup/options` | **no** (CSD-088's) |
| `consent.consent_signer_not_owner`, `consent.consent_row_invalid`, `consent.consent_put_refused`, `consent.single_key_node`, `consent.node_unreadable`, `consent.<kind>` (any other seal error), `community.author_signer_unavailable` | `/v1/self/consent/capacity-analysis` | `community.author_signer_unavailable` yes; the `consent.*` ids above yes, and `consent.agent_binding_held`, `consent.agent_binding_failed` |
| `owner_not_verifiable` (the fixed `error`) with `reason` `owner_standing_unreadable` or a node token | `POST /v1/setup/complete`, `PUT /v1/setup/config` (0.6, 409, **a wait**; unverified (CIRISAgent, provisional)) | **no** |
| `owner_not_verifiable` with `checked` false and `reason` `owner_standing_unavailable` or `no_node` | the same (409, **terminal**, no retry) | **no** |
| `node_unclaimed` (as `error`, the node has no owner) | the same (409, a wait) | **no** |
| `stopped_by_owner` | any agent route off the allowlist, 423 `{"detail":{"kind":"stopped_by_owner","message","since"}}` (unverified (CIRISAgent, provisional)) | **no** |
| a bare `{error}` | `POST /v1/federation/announce` | there is no id; the line says the announce did not complete, and the node's words are not drawn |
| `not_on_this_node` | the state the client shows for a route the node does not mount (the age answer on 0.6) | **no** |

### 3.1 Every route this screen calls (generated)

Shared with CSD-083: it is one screen, and the rows are the code's. Rows the
table above does not discuss are the wizard doing other cards' acts — sign-in
(CSD-081), the adapter configure wizard (CSD-020), the first consent grant
(CSD-067 holds the toggle), delegation (CSD-055) — each one door to one act,
listed in `scratchpad/csd-route-map.md`'s duplicates.

<!-- generated: python3 packaging/check_csd_routes.py --print CSD-082 (screen Setup; heuristic) -->
| value | endpoint | owner | state |
|---|---|---|---|
| `authorFederationConsent` | `GET /v1/accord/canonical/servers` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1626` |
| `getCredits` | `GET /v1/api/billing/credits` | CIRISAgent (front door) | called — `viewmodels/BillingViewModel.kt:239` |
| `createDelegation` | `POST /v1/auth/device/delegate` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1069` |
| `login`, `loginToNode` | `POST /v1/auth/login` | CIRISAgent (front door), CIRISServer | called — `CIRISApp.kt:3158, viewmodels/SetupViewModel.kt:1436` |
| `nativeAuth` | `POST /v1/auth/native/apple` | CIRISAgent (front door) | called — `CIRISApp.kt:3105` |
| `nativeAuth` | `POST /v1/auth/native/google` | CIRISAgent (front door) | called — `CIRISApp.kt:3105` |
| `putTraceCapture` | `PUT /v1/config/traces.capture` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1880` |
| `announceOwnership` | `POST /v1/federation/announce` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1593` |
| `authorFederationConsent` | `POST /v1/federation/consent` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1626` |
| `getNodeCode` | `GET /v1/federation/node-code` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1338` |
| `isLocalNodeUp` | `GET /v1/identity` | CIRISServer | called — `viewmodels/SetupViewModel.kt:703` |
| `setAgeSelf` | `POST /v1/self/age` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1490` |
| `associateFedId` | `POST /v1/self/associate` | CIRISServer | called — `viewmodels/SetupViewModel.kt:842` |
| `mintUserIdentity` | `POST /v1/self/identity` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1254, viewmodels/SetupViewModel.kt:784` |
| `inspectKeysetFolder` | `POST /v1/self/identity/inspect` | CIRISServer | called — `viewmodels/SetupViewModel.kt:2633` |
| `getSetupAdapters` | `GET /v1/setup/adapters` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:3863` |
| `claimRemote` | `POST /v1/setup/claim-remote` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1344` |
| `completeSetup` | `POST /v1/setup/complete` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:414, ui/screens/SetupScreen.kt:428` |
| `connectToNode` | `POST /v1/setup/connect-node` | CIRISServer | called — `ui/screens/SetupScreen.kt:4123` |
| `pollNodeAuthStatus` | `GET /v1/setup/connect-node/status` | CIRISServer | called — `ui/screens/SetupScreen.kt:4081` |
| `getConsentDisclosure` | `GET /v1/setup/consent-disclosure` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:881` |
| `discoverLocalLlmServers` | `POST /v1/setup/discover-local-llm` | CIRISAgent (front door) | called — `ui/components/LocalLlmDiscovery.kt:113` |
| `updateUserLocation` | `POST /v1/setup/location` | CIRISAgent (front door) | called — `viewmodels/SetupViewModel.kt:3985` |
| `getOwnedNodes`, `probeNodeOwnershipForClaim` | `GET /v1/setup/owned-nodes` | CIRISServer | called — `viewmodels/NodeSwitcherViewModel.kt:156, viewmodels/SetupViewModel.kt:1150` |
| `resetDeviceAuthOnServer` | `POST /v1/setup/reset-device-auth` | CIRISServer | called — `ui/screens/SetupScreen.kt:4086` |
| `startLocalLlmServer` | `POST /v1/setup/start-local-server` | CIRISAgent (front door) | called — `ui/components/LocalLlmDiscovery.kt:151` |
| `probeNodeOwnershipForClaim` | `GET /v1/setup/status` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1150` |
| `getSetupTemplates` | `GET /v1/setup/templates` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:3847` |
| `getSetupToolDisclosure` | `GET /v1/setup/tool-disclosure` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:3848` |
| `listAdapters` | `GET /v1/system/adapters` | CIRISAgent (front door) | called — `viewmodels/AdaptersViewModel.kt:219` |
| `getConfigurationSessionStatus` | `GET /v1/system/adapters/configure/{}` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:323, viewmodels/SetupViewModel.kt:3176` |
| `completeAdapterConfiguration` | `POST /v1/system/adapters/configure/{}/complete` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:326, viewmodels/SetupViewModel.kt:3293` |
| `executeConfigurationStep` | `POST /v1/system/adapters/configure/{}/step` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:320, viewmodels/SetupViewModel.kt:3025` |
| `getLoadableAdapters` | `GET /v1/system/adapters/loadable` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:314` |
| `startAdapterConfiguration` | `POST /v1/system/adapters/{}/configure/start` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:317, viewmodels/SetupViewModel.kt:2974` |

The `putTraceCapture` row is the same write CSD-039 owns (the Data screen's capture switch): setup sets the choice once, after the claim and the completion's 200, and the Data screen changes it later. Two doors on purpose.

**Still not called, and why.** `GET /v1/setup/providers`: the provider picker is
a compiled-in list (`SetupViewModel.availableProviders`), so a provider the
agent adds never appears; it is a picker change, not a disclosure, and no CC
clause turns on it. `GET /v1/setup/adapters/available`:
the eligibility report duplicates `platform_available`/`missing_binaries`,
which `/v1/setup/adapters` carries into the list.

## 4. Flow (how)

Fresh node, agent build. `session_fixture.run_setup` drives exactly this.

Step **You**:

```yaml
expect:
  state: populated
  visible: [setup_step_indicators, input_username, input_password, input_password_confirm, input_device_name, input_fedid_label, age_band_adult, opt_run_with_ai]
  count: {of: "step_indicator_*", eq: 3}
```

Type username / password / confirm / device name, click `age_band_adult`, click
`btn_next`.

Step **Join the federation**:

```yaml
expect:
  visible: [trace_consent_yes, toggle_announce_ownership, btn_consent_details, btn_next, btn_back]
```

Click `trace_consent_yes`, then `btn_next`.

Step **AI**: choose a provider, `btn_test_connection`.

```yaml
expect:
  visible: [input_llm_provider, btn_test_connection, txt_llm_state, setup_optional_features, btn_portal_connect_open]
  one_of: {txt_llm_state: [testing, "not run", ok, failed]}
```

`btn_next` (labelled Finish here) → the claim runs **on the AI step**, with
Next showing a spinner and Back disabled while it does (`isSubmitting`); COMPLETE
is drawn when the claim has settled. Then the agent's setup completion runs, and
on a 0.6 node the wizard waits for the owner binding to be verifiable by sending only the completion again, 2 s doubling to 30 s for at most five minutes and then `Check again`, and stops with a reason if the answer is terminal:

```yaml
expect:
  visible: [setup_ownership_claimed]
```

The one thing COMPLETE must never do is say the setup is done while a step the
person answered was not recorded: it names each step the node refused or did not
answer, with the reason id (§2.2, §3.2), and it stays until the person presses
Continue. A claim that got no answer within the time allowed ends as a claim that
got no answer, with Retry; it never goes on to complete the setup unclaimed.

The node restarts and the app returns to **Login** with
`banner_setup_complete_relogin` (CSD-081).

## 5. QA plan

**Flow not complete.** `testing/flows/drafts/csd-082-setup-with-ai.yaml` (floor `>=0.5.224`) cannot go green on an ordinary matrix run as written: `the_claim_is_a_real_loading_state` presses Finish and asserts `setup_ownership_claiming` with `btn_next` absent, but with an agent the claim runs on the AI step and COMPLETE is drawn only after it settles. Its only precondition is `screen: Setup`, which always holds; whether Finish is live at all depends on the runner having an LLM key, and the loading state it asserts is transient, so an ordinary run can fail it either way. No tag marks the state it needs beforehand. It is complete when that step is gated on one (or split into a flow for a runner that holds a key); `FinalStepOnceTest` pins the behaviour meanwhile. Until then this card is not ready to promote.

**Platforms.** All five. Every input on the YOU and AI steps declares its sink
at `SetupScreen.kt:201`, so they are drivable — with two exceptions below.

**Not tested here.** The fed-ID USB import (`btn_federation_import_usb` — a file
picker); `input_llm_model` and
`input_federation_associate_keyid`, both tagged and **not drivable**
(`client/tools/check_ui_drivable.py --list`); the OAuth-sourced free-AI path
(`btn_use_free_ai` depends on a completed browser handoff).

**The final step runs once.** The node-client final step goes through
`SetupViewModel.finishNodeClientSetup`, which checks the step against its own
state and takes `beginFinalStep()` (CIRISClient#69), and `testableClickable`
takes `enabled` and binds its automation handler with it
(`platform/TestAutomation.kt:259-278`), so `/click btn_next` is refused while
`isSubmitting`. `FinalStepOnceTest` pins it.

**And the agent-side walker cannot complete this wizard today.**
CIRISAgent's Android and iOS setup tests (`tools/qa_runner/modules/mobile/test_cases.py:590-700`,
`ios_test_cases.py:784`) drive it by visible English copy: they fill
username/password only inside `if is_text_visible("Confirm Setup") or
is_text_visible("Your Account")`, and answer the metrics consent by clicking
`"I agree to share anonymous alignment metrics"`. None of those three strings
renders in this client — `setup.confirm_title` has no call site anywhere in
`commonMain`, "Your Account" is not a string in `en.json`, and the metrics
sentence does not exist at all (the question is `trace_consent_yes`/`_no`).
So the walker clicks "Next" fifteen times against a step whose Next is disabled
until the trace question is answered. **CIRISAgent**: drive this screen by
testTag, as `testing/gate/session_fixture.py:76-125` already does —
`input_username`, `input_password`, `input_password_confirm`,
`input_device_name`, `age_band_adult`, `trace_consent_yes`, `btn_next`.

**Known platform failures on this pass.** CIRISClient#50 — iOS SIGABRT as the
wizard enters the AI step; CIRISClient#44/#42 (closed) — the YOU step overflowed
on phone viewports and `/scroll` returned 200 without moving it.

**Read from source, not observed.** Everything in §2.2 and §3.2 about a 0.6
node was read from the server tree and not run: no five-platform run against a
0.6 node has driven this wizard, so no row here is `testable` (AGENTS.md: the
running-proof link is the weakest one). The agent's 0.6 branch is not in this
tree; its 409 is as reported.

## 6. Open questions

Each says who decides. None is answered by this card.

1. **L12 for a wizard** (CIRISConstitution). The press is on the AI step and what it sends was answered on two earlier steps. The card lists those answers under the Finish Action's `shows:` and asks the code to draw them in a summary line above Finish (gap `answers-summary`). The question: may a wizard's summary stand for the earlier fields?
2. **Setup's owner announce after the claim: does it widen, needing a confirm, or is it entered at federation?** **ANSWERED** (CIRISConstitution, 2026-12-05, as a reading of the text and not a new ruling). (1) The announce WIDENS: setup is the person's own space (`self`) and the announce places the owner binding at federation scope (CC 4.5.13 widening; CC 4.4.3.14 supersede to a wider scope); it is never "entered at the federation". (2) **Eric's ruling (2026-12-05) and CC 4.5.13 agree; there is no carve-out.** CC 4.5.13 has the announce start ON ("**Announcing starts on,** its cost on screen.") and the held-answer rule ("if answered before the node is claimed, is held and not applied ... lapses if the claim never comes"); only the timing was read differently, a confirmation after the claim against a question asked on Join and held. The wizard asks it on the JOIN step ("Join the federation?", `toggle_announce_ownership`), ON and recommended so the person can take part in the full mesh, with its cost on screen and the OFF text saying what is lost (CC 5.4.6: nobody can reach them through the mesh, no public groups, a private room needs both announced). The answer is HELD and signed at the claim, the same rule as the template's approval. There is no separate confirm sheet after the claim and none is to be built. The trace grant is the other shape: CC 4.5.13 says "A choice whose answer sends the person's content or their agent's traces beyond their own circle starts unanswered and is never preselected: sending traces, and any grant of content to a peer", and the wizard does that (two options, neither selected)." (4) A person whose band on record is minor gets no federation-scope binding (CC 4.5.5 public-room paragraph, CC 3.4.13 Q5): for them the step offers no announce at all (the code withholds it, `announcesThisDevice`). Gap `announce-decline-costs` is the code's distance from the ruling (the wizard does not draw the ON and OFF lines).
3. **The wizard's trace questions on 0.6: ANSWERED** (Eric, 2026-12-05). On edition 2 the wizard keeps TWO questions. "Send traces" Yes turns on capture on this node (the node's `traces.capture`, applied through setup completion as built). "Be scored", shown only once traces is Yes, sends the one 0.6 grant, `POST /v1/self/consent/capacity-analysis {}` with the owner session, after the claim; its stance `granted` covers sharing and analysis. Neither ticked: nothing is sent. The code does this (`applyCapacityAnalysis` runs only when Be scored is set); the step's wording does not say it yet (gap `trace-yes-edition-2`).
4. **The fed-ID mint: ANSWERED** (CIRISConstitution, 2026-12-05, as a reading of CC 4.5.13, not a new ruling). (1) The mint needs no separate sheet: the YOU step IS its confirmation if it shows the four facts for `key:record` attest from the impact lookup in `transitions.json`, never hand-written (it is federation tier, so it widens; the `undo` cell is a gap, drawn as that gap and not as an answer), on the step where Next signs with the typed label and custody choice in view, Next is the signing act and nothing signs before it, and no option that cannot be undone is preselected. (2) One confirmation covering both the mint and the claim is not acceptable: they are two queue items confirmed in turn, and the claim's confirmation may follow at once on the next step. Gap `mint-no-confirm` is the code's distance from (1).
5. **The 409 body of setup completion** (CIRISAgent): taken from the provisional branch and not run on a released 0.6 wheel; the OpenAPI lists no 409 for the route.
6. **Is Finish-without-the-claim meaningful at all with an agent on 0.6?** (CIRISAgent, Eric). The agent does not run on an unowned node, so after `finish_unclaimed` the completion answers `node_unclaimed`, which the card ends in `complete_needs_owner` (claim the node again).
7. **The agent's 0.6 consent-disclosure route** (CIRISAgent): a with-AI install asks the agent for the disclosure, and the agent's 0.6 branch is not in this tree.
8. **The shape of the age route when it returns** (CIRISServer). The read `GET /v1/self/age` is in the next wheel and answers 501 `self.age_awaits_persist` until Persist 62.0.5.
9. **First-run edition** (CIRISServer): whether `GET /v1/federation/conformance` answers `edition` before any claim on a fresh node. Not verified.
10. **A failure with no named cause on completion has no retry** (Eric). The agent's completion is not idempotent (CIRISAgent#1193) and builds a fresh admin password each call, so the wizard offers Continue and never sends it again after no answer. Is that the rule, or may a person try again?
11. **A setup that makes no claim, on a 0.6 agent** (Eric, CIRISAgent). The agent refuses an unowned node, so the completion answers `node_unclaimed` and the wizard offers Continue only. What should setup do for that person?
12. **The trace capture switch is the node's** (answered by CIRISServer; the agent's 409 and `trace_capture_not_applied` are provisional, CIRISAgent, not yet run on a node). On edition 2 the wizard's trace choice is `PUT /v1/config/traces.capture` on the node, after the claim and the completion; CSD-039 holds the contract. Capture is not sharing (§6 Q3). Not modelled.
