# CSD-083 — Setup, the run-without-AI pass (You → Join the federation → Complete)

**CSD**: CSD-083 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.1) · **Origin**: the Locked Spec, B10 (the setup wizard)
**Pairs with**: CSD-082 (the with-AI pass through the same screen), CSD-088 (the order and every choice), CSD-093 (add this device, the other first question)
**Flow**: `testing/flows/drafts/csd-083-setup-without-ai.yaml` (floor `>=0.5.224`); `session_fixture` drives only the with-AI pass, so this one has no fixture

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

**Code gaps.** Where this card and the client code disagree today, each proven against the tree by `packaging/check_csd_code_gaps.py`. Closing one means deleting its entry in the same commit.

```yaml csd:code_gaps
- id: ai-choice-preselected
  card: 'neither answer to the AI question is selected until the person gives one (this card''s own rule, not CC''s: CC 4.5.13 governs what starts unanswered only for a choice whose answer sends content or traces beyond the person''s circle, and the AI choice sends nothing; whether the rule stays is the card owner''s to decide)'
  code: 'runWithoutAi starts false, so With an AI assistant is selected when the screen opens'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_while: 'val selected = state\.runWithoutAi == without'
- id: announce-decline-costs
  card: 'the JOIN step asks "Join the federation?" with the toggle ON and recommended (Eric, 2026-12-05) and says on screen what each answer does: ON says what joining lets the person do, OFF says what is lost (nobody can reach them through the mesh, no public groups, a private room needs both of them announced: CC 5.4.6), in `announce_decision_body_on` and `announce_decision_body_off`'
  code: 'the JOIN step draws the toggle with the substrate''s requirement text above it; the ON and OFF lines (announce_decision_body_on and announce_decision_body_off, which state the loss) are drawn only by AnnounceDecisionCard, not by the wizard'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
  open_until: 'announce_decision_body_off'
- id: consent-disclosure-sticky
  card: 'Finish waits for the disclosure to be read each time the last step is drawn, as the model says (Back lets it go)'
  code: 'consentDisclosureShown is set once and never reset, so Finish stays live while the disclosure loads again'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/SetupViewModel.kt
  open_while: 'consentDisclosureShown = _state\.value\.consentDisclosureShown \|\| answered'
```

## 1. Mission (why)

**Running without an assistant is a first-class way to use CIRIS, and the wizard
says so in those words rather than framing it as a downgrade.** Federation,
consent and your own data all work; what is absent is a brain. Serves
**CC 3.2** — authority roots in an accountable human, never in a bare node, and
nothing about that requires a model. A node-only install is a full member of the
federation: it has an owner, a fed-ID, consent grants and a record.

This is a separate card from CSD-082 for one reason: **the two passes end on
different backends.** Answering "without an AI assistant" writes
`CIRIS_RUN_WITHOUT_AI=true`, and from the next boot the client talks to the node
on `:4243` instead of the agent on `:8080`
(`platform/BackendEndpoint.kt:83`). Six of this repo's closed and open bugs live
in that hand-off, and none of them can be seen on the with-AI pass.

**The question is asked first, and asked once.** The answer decides whether
the LLM screen exists at all (`viewmodels/SetupState.kt:117`,
`hasAiStep = hasAgent && !runWithoutAi`), so nobody is walked through choosing
a provider they just said they did not want.

## 2. Surface (what)

```yaml csd:surface
surface: null
screen: Setup
flow_only: true
entry: "Login `btn_local_login` on a first-run node, then `opt_run_without_ai` on step 1 — the same Screen as CSD-082, entered the same way and answered differently"
exit: "the node home (Contacts) when this process still holds a session the node accepts, otherwise Login first — the hand-off re-points the client from the agent on :8080 to the node on :4243"
```

No nav hop; CSD-080 §2 records why `flow_only:` is a checked key.
**Two steps**, not three:
`YOU → JOIN_FEDERATION → COMPLETE`, with "Finish" on `JOIN_FEDERATION`
(`isFinalSetupStep`, `SetupState.kt:156`). The step rail renders two dots —
"a third dot for a screen the wizard will skip is a progress bar that lies
about how much is left" (`SetupScreen.kt:674`).

**The node client reaches the same two steps by a different route.** A brainless
node (`hasAgent = false`, from the probed `ClientMode`) has no AI screen to skip;
the person was never asked. Both collapse to one predicate deliberately, and the
distinction survives in the copy, not in the step machine.

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:run_without_ai
    use: emit
    type: bool
    example: true
    renders: "'Without an AI assistant — The node runs on its own: federation, consent and your own data all work. You can add a provider later from Settings.' Asked on an agent build only; a node client has no assistant to ask about. The card's rule is that neither option is selected until the person answers; the code selects With an AI assistant when the screen opens (gap `ai-choice-preselected`)"
    tag: opt_run_without_ai
  - ceg: x_private:backend_endpoint
    use: display-only
    type: "enum[agent:8080,node-only:4243]"
    example: "node-only:4243"
    renders: "not drawn anywhere — and that is the defect. The answer above silently re-points every subsequent request, and the only surface that reports which backend is live is the Login status chip"
    tag: "proposed:txt_setup_backend"
  - ceg: "age_self_declared:band:{band}:{version}"
    bind: {band: adult, version: v1}
    use: emit
    type: "enum[adult,minor,declined]"
    example: "adult"
    renders: "identical to CSD-082 — the band is a property of the person, not of the install. The wizard sends it after the claim as its own step (`POST /v1/self/age`), and COMPLETE says whether it was recorded. 0.6: pending (CIRISServer): a 0.6 node does not mount that route and its 0.6 shape is not written, so on a 0.6 node COMPLETE says the age answer is not on this node"
    tag: age_band_adult
    assert:
      one_of: {age_band_adult: [adult, minor, declined]}
  - ceg: "consent:{kind}"
    bind: {kind: replication}
    use: display-only
    type: bool
    example: false
    renders: "the send-traces question. A node-only install has no reasoning traces to send, and the question is still asked in the substrate's words — the grant is about replication, not about a brain. Yes and No, neither selected; it may be left unanswered and then nothing is asked of the node. A Yes asks the node to offer traces for sharing, and COMPLETE says whether the grant was written; it does not say traces were shared (section 3.2)"
    tag: trace_consent_no
  - ceg: "ownership:{relation}:{target_kind}:{version}"
    bind: {relation: responsible_party, target_kind: node, version: v1}
    use: display-only
    type: string
    example: "SYSTEM_ADMIN"
    renders: "'This node is yours.' — the node signs it; the client cannot (CC 3.4.5)"
    tag: setup_ownership_claimed
  - ceg: x_private:setup_step
    use: display-only
    type: "enum[you,join_federation,complete]"
    example: "join_federation"
    renders: "TWO dots. `step_indicator_ai` must be ABSENT, not greyed"
    tag: step_indicator_join_federation
    assert:
      count: {of: "step_indicator_*", eq: 2}
  - ceg: x_private:federation_label
    use: emit
    type: string
    example: "eric-laptop"
    renders: "the fed-ID name — required on this pass exactly as on the other; the self-claim 503s without a responsible-user identity"
    tag: input_fedid_label
```

```yaml csd:states
populated: {tag: setup_step_indicators, renders: "the rail with TWO dots and the current step's form"}
empty:     {tag: setup_consent_empty, renders: "no `replication` grant in the disclosure: the step says there is nothing to answer and nothing will be sent, and Finish is live. This mattered most on this pass, where JOIN_FEDERATION is the FINAL step (closed in the setup review, CSD-082 §2)"}
loading:   {tag: setup_ownership_claiming, renders: "'Claiming ownership of this node…', no advance control"}
error:     {tag: setup_ownership_error, renders: "the node's reason plus btn_setup_finish_unclaimed — finish unclaimed is a choice the person makes, never one the wizard makes for them"}
```

### 2.1 The screen as a function of its inputs (CSD/5)

The three blocks below are this pass of the Setup wizard: the AI question on
screen 1, the last step (Join the federation, where Finish is), and the screen
that shows how the claim went (`FSD/CSD5.md`, how-to in `FSD/CSD5_GUIDE.md`).
`packaging/check_csd5.py` walks every state they allow and checks the thirteen
laws. They describe the screen on a 0.6 node and on a 0.5.x node alike: the
steps that only one edition answers (the age record, the trace grant) end in a
refusal or a "not on this node" on the other, and COMPLETE names each (§3.2 says which routes differ;
the client reads `edition`, never a version string; the age write is always
sent and a bare 404 means the node does not take it yet). The card has no surface of its own, so its flow id,
`setup_without_ai`, takes the place of a surface id in every derived tag. The
first question (a new CIRIS ID, or this device added to one) is CSD-093's and
is answered "a new CIRIS ID" before this card begins.

**Where the pass starts and ends.** `mode` is the probed `ClientMode`: `agent`
asks the AI question on screen 1, and the person's answer decides the rest;
`node` has no agent, so the question is not asked and the wizard is this pass
from the start. With `ai = with` the wizard goes on to CSD-082's AI step, which
this model does not draw (`step = other`). Finish is on the last step in both
cases of this pass. A node client moves to COMPLETE at once and COMPLETE shows
the claim as it runs. An agent build stays on the last step with Finish held until
the claim has settled, and then moves to COMPLETE and sends the agent's
`POST /v1/setup/complete` (the agent's route, which puts no row on the node).

**What the model leaves out, and why.**
1. The YOU form: the age answer, the fed-ID name and the account fields, the
   fed-ID's own buttons (create, associate an existing one, import a keyset), the
   hardware-key switch are the same on both
   passes and are CSD-082's to model. Next on YOU waits for them and says why in one
   line above the buttons; the model draws Next as always available there and does
   not follow that.
2. Finish sends more than the model's `sends:` lists. The claim also carries the
   account name and password typed on YOU, and the age band was answered there;
   the send-traces and be-scored answers are drawn only when the disclosure
   carries those grants. The gate holds a write only to values drawn at its press,
   so none of them is in `sends:`. The report to CC names this as a limit of the
   law for a flow that spans steps. The writes are in the order the code sends
   them (§2.1, "the writes"); the model lets each one end in its own outcome
   whatever the one before it did, which allows more than the code does (the code
   sends the later ones only after the claim is answered).
3. Try again re-runs the claim from COMPLETE with the answers given on the last
   step. The gate cannot hold that second send to L12 for the same reason, so Try
   again is not an act here; the card's rule for when it is offered is in gap
   `claim-retry-by-message`.
4. `btn_consent_details` (show or hide the substrate's longer text) and the
   secure-hardware switch change what is said or kept elsewhere, not what the claim does.
5. While the claim runs, Back, Next and Finish are drawn disabled and say
   nothing about why (the Finish button holds a spinner). The model draws them
   absent, so as not to add to the baseline of silent disabled Actions; that is a
   gap in the code's wording, not in the model.
6. Next on the last step is drawn disabled until the disclosure has been read,
   and the line beside it (`setup_consent_loading`, or `setup_consent_error` with
   Try again) is the reason. The model draws Next only once it has been read.
7. The device's name is kept on this device and is not a row. The node's own
   options are CSD-088's.
8. The owner probe is asked after a mint that was refused, when the claim's PIN
   file never appears (both before the claim is sent), and after a claim that got
   no answer or a 5xx; the model folds all three into a claim that did not go
   ahead (`failed`). COMPLETE says "not known" until the probe answers: an owner
   found is the sign-in line (no Retry), no owner is Retry, an unanswered probe
   stays "not known" with no Retry.
9. `txt_announce_not_offered` is drawn for a band that is not offered the announce
   switch; it belongs with the minor band and is left out (issue #357).

**The writes are CSD-147's.** Finish hands the answers over (`hands_off`); the make, the claim, the age answer, the announce, the grant and the agent's completion, with their rows, scopes and confirmations from the pinned cells, are written once in CSD-147. This card owns the questions and the Finish press.

| derived (this model) | the Kotlin today |
|---|---|
| `step_setup_without_ai_rail` | `setup_step_indicators`; the dots are `step_indicator_{name}`, built from the step's name |
| `opt_setup_without_ai_ai_choice.with`, `.without` | `opt_run_with_ai`, `opt_run_without_ai` (the tag is chosen in a variable, so the scan does not read it) |
| `btn_setup_without_ai_next` | `btn_next`, on screen 1 and on the last step when more follows |
| `btn_setup_without_ai_finish_node`, `btn_setup_without_ai_finish_agent` | `btn_next` again, labelled Finish; the node client's press is `SetupViewModel.finishNodeClientSetup`, the agent build's is `finishAgentSetup` |
| `btn_setup_without_ai_back` | `btn_back` |
| `state_setup_without_ai_consent` and its four states | `setup_consent_loading`, `setup_consent_error`, `setup_consent_empty`; the populated state has no tag of its own |
| `btn_setup_without_ai_consent_retry` | `btn_setup_consent_retry` |
| `opt_setup_without_ai_announce.federation`, `.self` | `toggle_announce_ownership` (the tag is passed as `testTag =`, which the scan does not read) |
| `opt_setup_without_ai_trace.grant`, `.decline` | `trace_consent_yes`, `trace_consent_no` (built as `trace_consent_$token`) |
| `txt_setup_without_ai_trace_unanswered` | `txt_trace_consent_unanswered` |
| `opt_setup_without_ai_analyze.true`, `.false` | `toggle_trace_analyze` (same `testTag =`) |
| `opt_setup_without_ai_age_choice.adult`, `.other` | `age_band_adult` and its siblings on YOU (CSD-082's form) |

```yaml csd:inputs
context: [mode]
# The page both wizards end on is CSD-147 (Setup completion): the chain from the claim to the anchor lives there. This card keeps the
# questions and hands over the answers; the answer to a held question is applied there, after the claim.
hands_off: {card: CSD-147, context: {mode: mode}, passes: [band, steward, fedid, audience, scored, traces]}
terminal: "step = complete or step = other"
terminal_why: "step = complete: Finish hands the answers to CSD-147 (the `hands_off` line above), which owns COMPLETE; step = other: the person chose the assistant on screen 1 and the steps after JOIN are CSD-082's (the `local` comment on `step` above); this card has nothing left to offer in either"
local:
  # The AI question on screen 1, agent builds only. `with` is what the code selects when the
  # screen opens (gap ai-choice-preselected); the card's rule is that neither is.
  ai:       {type: enum, values: [with, without]}
  # YOU, the last step (Join the federation), CSD-082's AI step (not drawn here), COMPLETE (CSD-147).
  step:     {type: enum, values: [you, join, other, complete]}
  # The announce switch. On is the code's start (SetupFormState.announceOwnership = true; CC 4.5.13: "Announcing starts on,
  # its cost on screen"). `federation` is the audience the owner's statement is put at when it is on, `self` when off. HELD
  # from this step and applied after the claim (CSD-147).
  audience: {type: enum, values: [federation, self]}
  # The send-traces question: unanswered until one is picked (`traced`); never preselected (CC 4.5.13).
  traces:   {type: bool, lives_while: "disclosure = ok and disclosure.replication"}
  traced:   {type: bool, lives_while: "disclosure = ok and disclosure.replication"}
  # Be scored: a separate grant, asked only when traces are being sent; starts unanswered.
  scored:   {type: bool, lives_while: "disclosure = ok and disclosure.analyze_grant and traced and traces"}
  # The age answer given on YOU (CSD-082's). `other` is an answer for which the wizard sends no claim.
  band:     {type: enum, values: [none, adult, other]}
  # What became of the steward step on YOU (CSD-082's form), for an answer that sends no claim: a request was made,
  # a steward cannot be asked for on this node yet (0.6: pending (CIRISServer): POST /v1/auth/device/delegate), or
  # none was asked.
  steward:  {type: enum, values: [not_asked, requested, unavailable], lives_while: "band = other"}
  # Whether this device already has a fed-ID (the YOU step makes one when it does not); handed over for the make.
  fedid:    {type: bool}
reads:
  # GET /v1/setup/consent-disclosure at the node URL (src/auth/bootstrap.rs `setup_consent_disclosure`,
  # `{"data": ...}`; on the agent build the agent's own route). Asked when the last step opens and again
  # by Try again. A non-2xx is no disclosure (the code throws), so it is `failed`, not a refusal.
  disclosure:
    of: []
    carries:
      replication:   {type: bool, facet: data}
      analyze_grant: {type: bool, facet: data}
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/SetupScreen.kt
flow: setup_without_ai
instances:
  - {id: rail, primitive: StepFlow, per: step, was: setup_step_indicators}
  # The age answer, drawn on YOU (CSD-082's form; only the value this card's Finish reads is modelled).
  - {id: age_choice, primitive: Choice, var: band, present: "step = you"}
  - {id: steward_choice, primitive: Choice, var: steward, present: "step = you and band = other"}
  - {id: ai_choice, primitive: Choice, var: ai, present: "mode = agent and step = you"}
  - id: consent
    primitive: StateBlock
    of: disclosure
    present: "step = join"
    states:
      loading:   "disclosure = pending"
      error:     "disclosure = failed"
      empty:     "disclosure = ok and not disclosure.replication"
      populated: "disclosure = ok and disclosure.replication"
    was: {loading: setup_consent_loading, error: setup_consent_error, empty: setup_consent_empty}
  # Announce is stated as the floor for service and drawn inside the loaded disclosure.
  - {id: announce_cost, primitive: FieldRow, present: "step = join and disclosure = ok"}
  - {id: announce_off_cost, primitive: FieldRow, present: "step = join and disclosure = ok"}
  - {id: announce_choice, primitive: Choice, var: audience, present: "step = join and disclosure = ok"}
  - {id: trace, primitive: Choice, var: traces, present: "step = join and disclosure = ok and disclosure.replication", on_change: [{set: {traced: true}}]}
  - {id: trace_unanswered, primitive: FieldRow, of: disclosure, present: "step = join and disclosure = ok and disclosure.replication and not traced", was: txt_trace_consent_unanswered}
  - {id: scored_cost, primitive: FieldRow, present: "step = join and disclosure = ok and disclosure.analyze_grant and traced and traces and scored"}
  - {id: scored_choice, primitive: Choice, var: scored, present: "step = join and disclosure = ok and disclosure.analyze_grant and traced and traces"}
```

```yaml csd:acts
acts:
  - {id: next, present: "step = you", effect: [{set: {step: join}}, {ask: disclosure}], was: btn_next}
  - {id: consent_retry, present: "step = join and disclosure = failed", effect: [{ask: disclosure}], was: btn_setup_consent_retry}
  # Back from the last step lets the disclosure go: the composable holds it, so coming back asks again.
  - {id: back, present: "step = join", effect: [{set: {step: you}}, {drop: [disclosure]}], was: btn_back}
  # With an assistant the wizard goes on to CSD-082's AI step; Finish is there, not here.
  - {id: next_other, present: "mode = agent and ai = with and step = join and disclosure = ok", effect: [{set: {step: other}}]}
  # Finish hands the answers to CSD-147: the node client at once, the agent build run without an assistant the same. An answer
  # for which the wizard sends no claim (issue #357) hands over too, and the page names the skip.
  - id: finish
    present: "step = join and disclosure = ok and (mode = node or ai = without)"
    effect: [{set: {step: complete}}]
```

**What the model says about the person's acts.** Next, Back and the answers are local: nothing is sent until Finish, which is the person's own press with the audience and the traces answer drawn beside it (no sheet, L6). Everything after it, COMPLETE included, is CSD-147's.

### 2.2 What COMPLETE says

COMPLETE and the line for each step that did not end well are CSD-147's, which both wizards cite.


## 3. Contracts (who)

| value | endpoint | owner | state |
|---|---|---|---|
| the hand-off flag | `CIRIS_RUN_WITHOUT_AI` in the home's `.env` | CIRISClient + CIRISAgent | live; the two readers accept **exactly** the same token set on purpose (`BackendEndpoint.kt:117`) |
| which backend answers | `GET :4243/health` (node) vs `GET :8080/v1/system/health` (agent) | CIRISServer / CIRISAgent | live. `:4243/health` serves a constant `"status":"ok"` — refused while coming up, 200 once serving, no intermediate state (CIRISServer#548) |
| write the config and reload | `POST /v1/setup/complete` | **CIRISAgent** (`routes/setup/complete.py:1511` on `main`) | live — and it is the LAST thing the agent does for this install |
| self-claim ownership | `POST /v1/setup/claim-remote` → `POST /v1/setup/root` | CIRISServer (`src/claim_remote.rs`) | live |
| everything after the hand-off | node routes on `:4243` | CIRISServer | live |
| the wizard's agent catalogues | `GET /v1/setup/providers` · `/templates` · `/adapters` · `/adapters/available` · `/tool-disclosure` · `/models` | CIRISAgent `routes/setup/providers.py:27, 38, 49, 113, 61`; `llm_routes.py:93` | live, **correctly not read on this branch** — there is no brain to configure, and the AI step that reads them does not exist here. The with-AI branch reads templates, adapters and tool-disclosure (CSD-082 §3), so "this branch skips them" is distinguishable from "nothing reads them"; `providers` is a compiled-in list |
| is a node there at all | `GET /v1/identity` (unauthenticated) | CIRISServer `src/compose.rs:3132` | live — the desktop runtime's readiness probe after the hand-off (`PythonRuntime.desktop.kt:673`), see CSD-084 |

**`run_without_ai` must reach `setup/complete`, or the agent never learns**
(CIRISClient#41: a flag dropped between the YOU screen and the completion
request leaves the agent seeing `false`).

**The hand-off is where this pass breaks, and it breaks per platform.** These
closed issues are the regression suite this pass owes, because four of them
were found on a different platform from the one they were fixed on:
**#43** (the client must move from `:8080` to `:4243` after the hand-off),
**#47** (a `waitForServices` timeout must not be thrown on the main thread —
Android FATAL EXCEPTION, iOS SIGABRT), **#48** (`checkFirstRunStatus` must not
park on "Backend unreachable" polling `:8080` while a healthy `:4243` answers,
`CIRISApp.kt:5066`), **#51** (a run-without-AI install has no Agent group and
so no Settings; its sign-out is My keys's `btn_logout` and My things'
`btn_my_things_sign_out`, the one sign-out, CSD-037 §3), **#66** (a node-only
backend reports no services, so macOS must not stall on "Restarting your node…"
at Starting Services 0/22), **#67** (Windows: the session is saved, the
watchdog does not revive a healthy node, and the Login press is not dropped
while the header says Connected).

### 3.1 Every route this screen calls (generated)

**Why two CSDs for one screen.** CSD-082 and this card share `Screen.Setup` and
therefore every row below. They are two passes, not two doors to one act: the
answer on screen 1 decides which backend the install ends on (§1), and the
defects of each pass are invisible on the other. The route rows are the code's
and identical in both; the flows (`csd-082-*.yaml`, `csd-083-*.yaml`) differ.

<!-- generated: python3 packaging/check_csd_routes.py --print CSD-083 (screen Setup; heuristic) -->
| value | endpoint | owner | state |
|---|---|---|---|
| `authorFederationConsent` | `GET /v1/accord/canonical/servers` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1563` |
| `getCredits` | `GET /v1/api/billing/credits` | CIRISAgent (front door) | called — `viewmodels/BillingViewModel.kt:239` |
| `createDelegation` | `POST /v1/auth/device/delegate` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1043` |
| `login`, `loginToNode` | `POST /v1/auth/login` | CIRISAgent (front door), CIRISServer | called — `CIRISApp.kt:3154, viewmodels/SetupViewModel.kt:1395` |
| `nativeAuth` | `POST /v1/auth/native/apple` | CIRISAgent (front door) | called — `CIRISApp.kt:3101` |
| `nativeAuth` | `POST /v1/auth/native/google` | CIRISAgent (front door) | called — `CIRISApp.kt:3101` |
| `announceOwnership` | `POST /v1/federation/announce` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1525` |
| `authorFederationConsent` | `POST /v1/federation/consent` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1563` |
| `getNodeCode` | `GET /v1/federation/node-code` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1297` |
| `isLocalNodeUp` | `GET /v1/identity` | CIRISServer | called — `viewmodels/SetupViewModel.kt:677` |
| `setAgeSelf` | `POST /v1/self/age` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1439` |
| `associateFedId` | `POST /v1/self/associate` | CIRISServer | called — `viewmodels/SetupViewModel.kt:816` |
| `mintUserIdentity` | `POST /v1/self/identity` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1217, viewmodels/SetupViewModel.kt:758` |
| `inspectKeysetFolder` | `POST /v1/self/identity/inspect` | CIRISServer | called — `viewmodels/SetupViewModel.kt:2302` |
| `getSetupAdapters` | `GET /v1/setup/adapters` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:3655` |
| `claimRemote` | `POST /v1/setup/claim-remote` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1303` |
| `completeSetup` | `POST /v1/setup/complete` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:414, ui/screens/SetupScreen.kt:439` |
| `connectToNode` | `POST /v1/setup/connect-node` | CIRISServer | called — `ui/screens/SetupScreen.kt:3915` |
| `pollNodeAuthStatus` | `GET /v1/setup/connect-node/status` | CIRISServer | called — `ui/screens/SetupScreen.kt:3873` |
| `getConsentDisclosure` | `GET /v1/setup/consent-disclosure` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:886` |
| `discoverLocalLlmServers` | `POST /v1/setup/discover-local-llm` | CIRISAgent (front door) | called — `ui/components/LocalLlmDiscovery.kt:113` |
| `updateUserLocation` | `POST /v1/setup/location` | CIRISAgent (front door) | called — `viewmodels/SetupViewModel.kt:3654` |
| `getOwnedNodes`, `probeNodeOwnershipForClaim` | `GET /v1/setup/owned-nodes` | CIRISServer | called — `viewmodels/NodeSwitcherViewModel.kt:156, viewmodels/SetupViewModel.kt:1124` |
| `resetDeviceAuthOnServer` | `POST /v1/setup/reset-device-auth` | CIRISServer | called — `ui/screens/SetupScreen.kt:3878` |
| `startLocalLlmServer` | `POST /v1/setup/start-local-server` | CIRISAgent (front door) | called — `ui/components/LocalLlmDiscovery.kt:151` |
| `probeNodeOwnershipForClaim` | `GET /v1/setup/status` | CIRISServer | called — `viewmodels/SetupViewModel.kt:1124` |
| `getSetupTemplates` | `GET /v1/setup/templates` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:3639` |
| `getSetupToolDisclosure` | `GET /v1/setup/tool-disclosure` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:3640` |
| `listAdapters` | `GET /v1/system/adapters` | CIRISAgent (front door) | called — `viewmodels/AdaptersViewModel.kt:219` |
| `getConfigurationSessionStatus` | `GET /v1/system/adapters/configure/{}` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:323, viewmodels/SetupViewModel.kt:2845` |
| `completeAdapterConfiguration` | `POST /v1/system/adapters/configure/{}/complete` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:326, viewmodels/SetupViewModel.kt:2962` |
| `executeConfigurationStep` | `POST /v1/system/adapters/configure/{}/step` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:320, viewmodels/SetupViewModel.kt:2694` |
| `getLoadableAdapters` | `GET /v1/system/adapters/loadable` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:314` |
| `startAdapterConfiguration` | `POST /v1/system/adapters/{}/configure/start` | CIRISAgent (front door) | called — `ui/screens/SetupScreen.kt:317, viewmodels/SetupViewModel.kt:2643` |

### 3.2 On a 0.6 node (edition 2)

A 0.6 node reports `"edition": 2` on `GET /v1/federation/conformance`; the client
picks these shapes by that member, never by a version string, and a node with no
`edition` member keeps the §3.1 shapes. Everything below is read from the
CIRISServer 0.6 source (`src/claim_remote.rs`, `src/auth/bootstrap.rs`,
`src/setup_options.rs`, `src/capacity_consent.rs`, `src/federation_admin.rs`);
a route with no 0.6 shape says so and is not invented. The setup routes answer
on the loopback listener only. Ids not listed against a route are not answered
by it; where a route answers a refusal with no `reason_id`, that is said.

**What this pass sends, in order, from Finish** (the Finish press is §2.1;
CSD-093 owns the other first question and its `POST /v1/setup/add-device`, which
the new device sends as the LAST step of its own wizard; this pass never sends it):

| step | route (verb path) | what it writes or reads | CC cell (family, verb, scope, confirm) |
|---|---|---|---|
| read | `GET /v1/setup/status` | reads `setup_required`, `claim_pin_file`, `cohort_scopes` (the closed set the claim's scope is picked from) | none (a read) |
| read | `GET /v1/setup/options` | CSD-088's; this pass does not call it | none (a read); 088 owns the writes it enables |
| read | `GET /v1/setup/consent-disclosure` | reads the substrate's consent text in a `{"data": ...}` envelope | none (a read) |
| write | `POST /v1/self/identity` | only when there is no fed-ID yet (CSD-082 owns the form); the node makes the key record | `key:record`, attest, `self`, confirm always (§2.1: the code has no sheet, §6 question 3) |
| write | `POST /v1/setup/claim-remote` | body `node_code`, `claim_pin`, `cohort_scope`, optional `owner_username`, `owner_password` (a self-claim only); the node signs the owner's statement with the fed-ID's key and sends it to its own `POST /v1/setup/root`, which stores it | `ownership:{relation}:{target_kind}:{version}`, authorize, `self` (the code always sends cohort `self`), confirm if the row widens: it does not |
| write | `POST /v1/setup/root` | the node-to-node leg of the claim; this screen never calls it directly | the same cell |
| read | `GET /v1/setup/owned-nodes` | `{owner, nodes[]}`, asked after a claim that did not go ahead | none (a read) |
| read | `POST /v1/setup/claimed-session` | `{claim_pin}`; the new device collects the session another device's claim left it. CSD-093's join path; not called here | none (a read of a held session) |
| write | `POST /v1/setup/sign-owner-binding` | the node signs a statement for another device to carry; this screen does not call it | `ownership:...`, authorize |
| write | `POST /v1/self/age` | the age band; 0.6: pending (CIRISServer), not mounted | `age_self_declared:band:{band}:{version}`, attest, `self`, confirm if it widens: it does not |
| write | `POST /v1/federation/announce` | owner session; re-signs the statement at `federation`, turns the identity announce on, and from then the node grants its canonical servers the owner's `ownership:` and `self:delegates_to:` rows | `ownership:...`, supersede, `federation` (entered at `self`), widens by a change of scope, confirm if it widens: it does (§2.1, §6 question 3) |
| write | `POST /v1/auth/login` | on the node, when the claim returned no session | none (a session, not a row) |
| write | `POST /v1/federation/consent` | owner session; body `peer_key_id`, `attestation_prefixes` (`trace:`, `capacity:`, `self:delegates_to:`), `analyze`. The node needs the peer to be an admitted key, keeps `trace:` only if the owner's capture grant (`consent:community_trust`) exists, and writes the be-scored grant in the same request when `analyze` is true | `consent:replication:{version}`, attest, `federation` (entered at `self`), confirm if it widens: it does (§6 question 3) |
| read | `GET /v1/federation/node-code` | the node's code the claim names | none (a read) |
| read | `GET /v1/accord/canonical/servers` | which peer a grant is authored toward; a fresh 0.6 node serves the route and answers an empty list (§6 question 4) | none (a read) |

**Refusals each 0.6 route can answer** (every id the card's routes can name;
`English` says whether `localization/en.json` has words for it today):

| route | id | status | English |
|---|---|---|---|
| `POST /v1/setup/claim-remote` | `claim.bad_request` | 400 | yes |
| | `claim.no_identity` | 503 | yes |
| | `claim.signer_unavailable` | 500 | yes |
| | `claim.node_code_invalid` | 400 | yes |
| | `claim.password_not_forwarded` | 400 | yes |
| | `claim.cohort_invalid` | 400 | yes |
| | `claim.binding_unsigned` | 500 | yes |
| | `claim.no_route` | 400 | yes |
| | `claim.target_unreachable` | 502 | yes |
| | `auth.claim.pin_invalid`, `auth.claim.already_claimed`, `auth.claim.wrong_node` (the target's three, under its own ids) | the target's | yes |
| | `claim.target_refused`, with `target_status` and `target_reason_id` | the target's | yes |
| | missing or non-owner session after the first run | 401, 403 | no reason id |
| the ids `POST /v1/setup/root` answers on the target, which reach this client only in `target_reason_id` under `claim.target_refused` (except the three above) | `auth.claim.store_unavailable`, `auth.claim.body_invalid`, `auth.claim.owner_binding_missing`, `auth.claim.owner_binding_rejected`, `auth.claim.not_armed`, `auth.claim.pin_missing`, `auth.claim.cohort_missing`, `auth.claim.cohort_invalid`, `auth.claim.node_code_missing`, `auth.claim.node_code_invalid` | 400, 401, 409, 503 | yes |
| | `auth.claim.waits_on_key`, `auth.claim.waits_on_key_covering_record`, `auth.claim.waits_on_key_proof`, `auth.claim.waits_on_rows`, `auth.claim.held`: a wait, asked again (gap `claim-held-as-failure`) | 409 | **no** |
| `POST /v1/setup/claimed-session` (CSD-093's join path; not called by this pass) | `auth.claim.pin_invalid`, `auth.claim.no_pending_session` | 401, 404 | yes |
| `POST /v1/federation/announce` | none: the answer is `{"error": text}` only | 401, 403, 409, 500, 503 | not applicable |
| `POST /v1/federation/consent` | none: `{"error": text}` only; `403 {"error": "conformance_level"}` when the node's conformance does not allow peering | 400, 403, 500, 503 | not applicable |
| `POST /v1/self/age` | not mounted on a 0.6 node: no reason id (a bare 404); the next 0.6 wheel answers 501 `self.age_awaits_persist` until the producer lands, drawn "not recorded yet" with setup going on | 404, 501 | `self.age_awaits_persist` yes; the 404 has no id |
| `POST` / `DELETE` / `GET /v1/self/consent/capacity-analysis` (edition 2; the wizard POSTs `{}` once on a Yes, owner session, and reads once with GET on no answer) | `consent.consent_signer_not_owner`, `consent.single_key_node`, `consent.agent_binding_held`, `consent.agent_binding_failed`, `consent.consent_row_invalid`, `consent.consent_put_refused`, and other `consent.*` 503 | 403, 409, 503 | yes |

Two groups of ids sit beside this screen and are not its refusals, so they are
named here and not listed as its own: the capacity-analysis withdraw and the
sharing switch are CSD-039's (the wizard only grants, in the row above), and
`GET /v1/setup/options` / `POST /v1/setup/options` (`setup_options_bad_request`,
`setup_anonymous_requires_unannounced`, `setup_seat_must_relay`; no English) are
CSD-088's.

**The agent build's last call, `POST /v1/setup/complete` (the agent's own port,
not forwarded by the node; unverified (CIRISAgent, provisional)).** It can answer
409 with `error` = `owner_not_verifiable`, or `node_unclaimed` when the node has
no owner, and a `reason` and `checked`. `checked: false` with `reason`
`owner_standing_unavailable` (the server is too old for this agent) or `no_node`
(the agent runs without the node) is final: the wizard says so and does not
retry. Any other 409, and `owner_standing_unreadable`, waits and asks again.
The `message` member is never shown. The wizard reads it by member (`detail` first, the bare body tolerated) and
never keeps `message`. Setup on a node-only client never calls this route.

**0.6: pending (CIRISServer), not invented here.**

* `POST /v1/self/age`. A 0.6 node does not mount it and its 0.6 shape is not
  written. The age step is its own step; on a 0.6 node the answer is not
  recorded and COMPLETE says so (§2.2).
* What a Yes to the trace question writes on a node with no agent. The node's
  `POST /v1/federation/consent` keeps the `trace:` part only when the owner's
  capture grant exists and writes the be-scored grant when `analyze` is true;
  the agent's own `trace_analyze`, in its setup completion, is ignored by the
  0.6 node. So on a fresh 0.6 node a Yes does not send traces, and the wizard
  promises only that a grant was or was not written (§2.2); it does not say
  traces were shared.

## 4. Flow (how)

Fresh node, agent build, person chooses to run without an assistant. Before
Step **You** comes the first question, a new CIRIS ID or this device added to one
(`btn_setup_new_identity`, CSD-093's); this flow starts after the first answer.

Step **You**:

```yaml
expect:
  state: populated
  visible: [setup_step_indicators, opt_run_with_ai, opt_run_without_ai, input_username, input_password, input_password_confirm, input_fedid_label, age_band_adult]
  # The card's rule is that neither answer is selected on open (gap ai-choice-preselected); the code selects
  # With an AI assistant, which is the three-dot rail.
  count: {of: "step_indicator_*", eq: 3}
```

Click `opt_run_without_ai` — the rail loses a dot **while the person is standing
on step 1**, which is the only place that transition is safe:

```yaml
expect:
  count: {of: "step_indicator_*", eq: 2}
  absent: [step_indicator_ai]
```

Fill the account fields, `age_band_adult`, `btn_next`.

Step **Join the federation**, which is now the final one:

```yaml
expect:
  visible: [trace_consent_yes, trace_consent_no, toggle_announce_ownership, btn_next, btn_back]
```

Answer the trace question, then `btn_next` (labelled Finish). On the agent
build the claim runs while the person is still on this step, with Finish held
(`btn_next` disabled with its spinner); on the node client COMPLETE is drawn at
once:

```yaml
expect:
  state: loading
  visible: [setup_ownership_claiming]
```

COMPLETE once the claim has settled, with a line for each later step that did
not end well (§2.2):

```yaml
expect:
  visible: [setup_ownership_claimed]
```

Then the hand-off: the node restarts and the client re-points to `:4243`. A
session this process still holds is checked against the node: if the node
accepts it, the app lands on the node home, `Contacts`, which is
`homeScreen(hasAgent = false)` and CIRISClient#48's settled answer. If the node
answers 401, the app returns to **Login** with
`banner_setup_complete_relogin`, and signing in lands on the same home. A node
session is opaque, so the client never judges it expired by reading it.

## 5. QA plan

**Platforms.** All five, and this pass is the one that must be run on all five
rather than argued about: every one of #43, #47, #48, #51, #66 and #67 is a
platform-specific failure of the same hand-off, and four of them were found on a
different platform from the one they were fixed on.

**Not tested here.** The `.env` round trip (the flag is written by
`setup/complete` on the agent and read back by the client on the next boot —
two processes, one file, and no test drives both); the reviver/watchdog
interaction; the node-client variant (`hasAgent = false`), which reaches the
same two steps without ever asking the question and has no fixture.

**The node-client final step runs once.** The `isFinalStep && !hasAgent`
branch calls `SetupViewModel.finishNodeClientSetup`, which checks the step and
takes `beginFinalStep()` (CIRISClient#69), and `testableClickable` binds its
automation handler with `enabled` (`platform/TestAutomation.kt:259-278`), so
`/click` on a disabled Finish is refused. `FinalStepOnceTest` pins it.

**Announce on this pass.** The same per-device switch as CSD-082 §2: it is on
when the step opens, and the person's choice is the audience their ownership
statement is put at (§2.1).

## 6. Open questions

Each stays open, with who decides it; the card describes the ruling, not a guess
at it.

1. **`POST /v1/self/age` on 0.6** (CIRISServer decides). The route is not mounted
   and its 0.6 shape is not written; the card says only that COMPLETE names the
   step as not recorded (§2.2, §3.2).
2. **The trace questions on edition 2: ANSWERED** (Eric, 2026-12-05). The wizard keeps two questions. "Send traces" Yes turns on capture on this node (`traces.capture`); "Be scored", shown only once traces is Yes, sends the one 0.6 grant, `POST /v1/self/consent/capacity-analysis {}` with the owner session, after the claim (its stance `granted` covers sharing and analysis). Neither ticked: nothing is sent. On this card's node client there is no agent completion to apply capture through; where capture is turned on for a node with no agent is not written here (CIRISServer).
3. **Setup's owner announce after the claim: does it widen, needing a confirm, or is it entered at federation?** **ANSWERED** (CIRISConstitution, 2026-12-05, as a reading of the text and not a new ruling). (1) The announce WIDENS: setup is the person's own space (`self`) and the announce places the owner binding at federation scope (CC 4.5.13 widening; CC 4.4.3.14 supersede to a wider scope); it is never "entered at the federation". (2) **Eric's ruling (2026-12-05) and CC 4.5.13 agree; there is no carve-out.** CC 4.5.13 has the announce start ON ("**Announcing starts on,** its cost on screen.") and the held-answer rule ("if answered before the node is claimed, is held and not applied ... lapses if the claim never comes"); only the timing was read differently, a confirmation after the claim against a question asked on Join and held. The wizard asks it on the JOIN step ("Join the federation?", `toggle_announce_ownership`), ON and recommended so the person can take part in the full mesh, with its cost on screen and the OFF text saying what is lost (CC 5.4.6: nobody can reach them through the mesh, no public groups, a private room needs both announced). The answer is HELD and signed at the claim, the same rule as the template's approval. There is no separate confirm sheet after the claim and none is to be built. The trace grant is the other shape: CC 4.5.13 says "A choice whose answer sends the person's content or their agent's traces beyond their own circle starts unanswered and is never preselected: sending traces, and any grant of content to a peer", and the wizard does that (two options, neither selected)." (4) A person whose band on record is minor gets no federation-scope binding (CC 4.5.5 public-room paragraph, CC 3.4.13 Q5): for them the step offers no announce at all (the code withholds it, `announcesThisDevice`). Gap `announce-decline-costs` is the code's distance from the ruling (the wizard does not draw the ON and OFF lines). The edition 1 trace grant is retired with 0.5.
   The make is answered (CIRISConstitution, 2026-12-05): the YOU step is its
   confirmation when it shows the four facts, Next is the signing act and no
   option that cannot be undone is preselected; one confirmation for the make and
   the claim is not acceptable. Gap `mint-no-confirm` is the distance from that.
4. **The canonical set on a fresh 0.6 node** (CIRISServer, O1, in CSD-039). It answers `GET /v1/accord/canonical/servers` empty; on edition 2 the wizard does not call it.
5. **An answer for which the wizard sends no claim, on a 0.6 agent build**
   (Eric and CIRISAgent decide). The agent refuses an unowned node, so setup
   ends on `needs_steward` with Continue as the only way out. What setup should
   do instead is not written (issue #357).
6. **Which refusal ids the client should word** (CIRISClient, with
   CIRISServer). §3.2 lists every id the claim path can answer; en.json has
   words for most of them and lacks the five wait ids; the client does not read
   the id (gap `claim-refusal-by-id`).
