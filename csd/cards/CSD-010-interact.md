# CSD-010 — Interact (the agent conversation, in Just me › Chats)

**CSD**: CSD-010 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (`CSD5.md`, §2.2) · **Origin**: the Locked Spec, wave 1
**Reads with**: CSD-145 (the owner's stop and what Interact draws while it stands), CSD-146 (the notice), CSD-024 (Runtime: the other door onto pause and resume), CSD-067 and CSD-003 (the accord halt)
**Flow**: unwritten — the tags below are the contract the flow will drive

```yaml csd:stage
stage: building
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**A person talks to the agent they run, sees what it did and why, and can stop
it — and when there is no agent the circle says so instead of saying nothing
happened.** This is the one card in Just me › Chats, and Just me is the right
circle for an unarguable reason: the exchange is between the person and a key
they own, so nobody else is a party to it. Serves **Fidelity** (CC 3.1.5.2 —
"Be Honest"): the transcript, the reasoning timeline and the hallucination
banner are the same commitment at three grains, and the screen is where CC
3.1.5's `trace:*` is either delivered to the person or quietly not.

The falsifiable claim: **every agent turn on this screen is addressable by tag,
and every one of them can be traced back to the reasoning that produced it or
says it cannot be.** `msg_agent_0` exists so that the product's core feature
is something automation can assert.

## 2. Surface (what)

```yaml csd:surface
surface: interact
screen: Interact
```

`nav_map` derives `circle_agent -> tab_chats`: Interact is the only card the
Chats tab holds in Just me, so the shell shows it directly and the chain ends on
the tab (`CirclesNav.kt:87`, `Placement(NavSurface.Interact, Tab.CHATS,
setOf(AGENT), agentOnly = true)`).

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:agent_reply_text
    use: display-only
    type: string
    example: "I can help with that — here is what I found."
    renders: "an agent bubble in the transcript, oldest first"
    tag: msg_agent_0
  - ceg: x_private:user_message_text
    use: emit
    type: string
    example: "what did you decide about the ticket?"
    renders: "the person's own bubble, echoed back from the same list the agent's reply lands in"
    tag: msg_user_0
  - ceg: trace:{form}:{version}
    bind: {form: complete, version: v1}
    use: display-only
    type: unconfirmed
    example: "unconfirmed"
    renders: "the reasoning timeline: one row per pipeline step (thought_start ❓, snapshot_and_context ▶, dma_results ≈, conscience_result ◎, action_result ⚠)"
    tag: "proposed:interact_timeline_row"
    blocked_by: [CIRISAgent#1210, CIRISConstitution#106]
  - ceg: dma:pdma:*
    use: display-only
    type: unconfirmed
    example: "unconfirmed"
    renders: "the ≈ row in the timeline — the four DMA verdicts on this turn"
    tag: "proposed:interact_timeline_dma"
    blocked_by: CIRISAgent#1210
  - ceg: conscience:coherence
    use: display-only
    type: unconfirmed
    example: "unconfirmed"
    renders: "the ◎ row — a conscience faculty's verdict on the drafted action"
    tag: "proposed:interact_timeline_conscience"
    blocked_by: CIRISAgent#1210
  - ceg: session:{kind}
    bind: {kind: claim}
    use: display-only
    type: unconfirmed
    example: "unconfirmed"
    renders: "WHICH OF MY DEVICES IS HANDLING THIS — not shown today. The node switcher names a node; it does not say this occurrence holds the exchange."
    tag: "proposed:interact_session_holder"
    blocked_by: CIRISAgent#1210
  - ceg: x_private:cognitive_state
    use: display-only
    type: "enum[WORK,DREAM,PLAY,SOLITUDE,WAKEUP,SHUTDOWN]"
    example: "WORK"
    renders: "the cognitive-state word in the status bar — tap opens Cognitive Sessions (CSD-011). It has no tag today. `btn_agent_state` is a different control: the processing-state icon beside the composer, which opens the emoji legend"
    tag: "proposed:interact_cognitive_state"
  - ceg: x_private:pending_deferrals
    use: display-only
    type: int
    example: 2
    renders: "a banner: human review requests waiting; tapping goes to Someone I trust"
    tag: "proposed:interact_pending_deferrals"
  - ceg: capacity:composite
    use: display-only
    type: float
    example: 0.68
    renders: "the cell visualization's health reading, drawn behind the transcript"
    tag: "proposed:interact_cellviz"
```

**The transcript tags are real and exhaustive by construction.**
`transcriptRole` (`ChatTranscriptTags.kt:14`) is a `when` with no `else`, so a
sixth `MessageType` is a compile error rather than an untagged row. The scheme
is `msg_<role>_<n>` counted per role from the oldest (`ChatTranscriptTags.kt:71`),
which is why `msg_agent_0` stays addressable however many ACTION rows the agent
interleaved ahead of it.

**Everything under `trace:*`, `dma:*` and `conscience:*` is `unconfirmed`, and
that is the honest reading of the wire.** The timeline is drawn from the SSE
symbol stream at `/v1/system/runtime/reasoning-stream`
(`ReasoningStreamClient.kt:77`), which emits an event *name* and a symbol — it
is not a `trace:complete:v1` envelope and carries no `trace_id`,
`agent_id_hash`, or producer signature. So the screen shows that reasoning
happened, in order; it does not show the attested artifact CC 3.1.5 names. A
person cannot verify from this screen that the timeline they are reading is the
trace that was signed.

**`capacity:composite` is display-only and must stay that way.** CC 3.4.5's
composition-context rule forbids placing a `scores` row whose `subject_key_ids`
include a party into any automated loop that selects that party's next action.
Drawing the composite behind the transcript is a read by the *person*; feeding
it back into the agent's context would be the violation. The client reads it at
`InteractViewModel.kt:616` and renders it into `cellVizState` only.

```yaml csd:states
populated: {tag: interact_transcript, renders: "the list of bubbles; the AI-hallucination banner sits above it permanently"}
empty:     {tag: "proposed:state_interact_history", renders: "the first-run panel: EmptyStateView carries NO tag today, so an empty transcript is invisible to /tree"}
loading:   {tag: "proposed:state_interact_history", renders: "the first read in flight: a spinner above the list, and the first-run panel is NOT drawn"}
error:     {tag: "proposed:state_interact_history", renders: "a first read that failed: not drawn today, the first-run panel stands in for it (gap history-failure-drawn-as-empty). A send with no known outcome is a system row, msg_system_<n>, beside the person's own bubble"}
```

`error` and `empty` must not look alike, and today they do: **the empty panel has
no tag at all**, and a failed first read draws it, so "the agent has never spoken
to me" and "the history could not be read" are the same observation to the gate
and to the person (gaps `history-failure-drawn-as-empty`, `history-state-untagged`).
A message the agent's history marks as an error is a transcript row (`ErrorMessage`,
`msg_error_<n>`); a send with no known outcome is not that: it is a system row
(`msg_system_<n>`).

### 2.1 The agent is busy (SHED)

While a resource is at CRITICAL pressure the agent closes admission:
`POST /v1/agent/interact` (and `/message`) answer `503`, `Retry-After: 30`, and
`{"detail": {"error": "resource_shed", "reason": "RESOURCE_SHED", "resources":
[...], "retry_after_seconds": 30}}` (`routes/agent.py` `_raise_if_shed`,
v2.16.2-stable). It is runtime self-protection, not an agent decision, so it is
never rendered with DEFER or REJECT wording. (On 0.6 whether the agent keeps this
answer's shape is not stated: §3.)

**Resending cannot duplicate.** The refusal happens in
`base_observer.handle_incoming_message` *before credit is charged and before
any task exists* (`base_observer.py:957-966`), so a shed message was not
admitted. The client therefore waits out `Retry-After` (delta-seconds or an
HTTP-date) and sends the SAME request again — `AgentShed.sendWithShedRetry`,
bounded at 3 sends and 120 s of waiting, every wait at least 1 s. A
`Retry-After` past the budget gives up at once rather than waiting. Any other
503 (handler missing, credit provider down) stays an error.

```yaml
busy:     {tag: chat_shed_notice, renders: "'The agent is busy — retrying in Ns' (mobile.interact_shed_retrying), counting down from Retry-After; the user's bubble stays, no error row"}
gave_up:  {tag: chat_shed_notice, renders: "'The agent is still busy, so your message was not sent…' (mobile.interact_shed_gave_up) with chat_shed_retry and chat_shed_dismiss; the unsent bubble is withdrawn and the text and attachments are back in input_message"}
```

`InteractShedTest` drives both against a real socket; `AgentShedWireTest`
proves the wait honours `Retry-After` in both forms and that a non-SHED 503 is
not resent.

### 2.2 The screen as a function of its inputs (CSD/5)

The three blocks below describe the screen as the Kotlin draws it today, on a 0.5
node and on a 0.6 node alike: the screen reads no edition (§2.3 says why it
need not). `packaging/check_csd5.py` walks every state they allow and checks the
thirteen laws in each (`FSD/CSD5.md`). Sending to the agent puts no row on a
node: `POST /v1/agent/interact` is the agent's own channel, so the write is
`row: null` and takes one step. The pause and the resume are `row: null` as well.
The pause is a stop on the screen the app opens on, so it is confirmed by CC 4.5.13's
placement rule (§2.3); the resume is one step. The status bar's instruments
(credits, wallet, trust shield, node switcher, the cell visualisation) are other
cards' reads (§3, second table) and are not followed, except the billing sign-in
banner, whose tag carries this screen's surface id.

**What the model says about the transcript.** The history is asked when the
screen opens (`load`) and again only if that first read failed (`reload`, the
next poll). Every later poll adds rows and takes nothing away: a poll that is
slow, fails or answers with fewer rows leaves the rows already drawn
(`fetchHistory` merges, it never replaces), which is why `poll` sets `added` and
never asks `history` again. `added` is also set by a send: the person's own
bubble is drawn the moment they send, before any answer.

**What the model leaves out** (CSD5.md §6, and these, each said here so that
nothing is merged quietly):

* *Time.* The history poll (every 6 s, every 3 s while a reply is awaited), the
  60 s audit and health polls, and the SHED countdown. `shed` has one drawn value, `gave_up`; the
  countdown notice (`busy`, §2.1) lasts inside one send and has no press of its
  own.
* *Why Send is off.* Send and the composer are also off while an earlier send
  waits for its answer and while the app is not connected; the model has the one
  cause that has a sentence (nothing to send). The gap `send-off-without-reason`
  covers all of them.
* *The brake after a press.* After a pause or resume the button follows the
  press's own answer at once, and a re-read that fails for any reason but a 403
  leaves the last state standing (a brake must not vanish because one request
  timed out). The model asks `runtime` again, which drops the answer, so for one
  round trip, and after a failed re-read, it offers the pause where the screen
  still offers the resume. The first answer is not yet known in either, so the
  pause is offered, as the screen does. Whether CSD/5 gets a way to say "the
  last answer stands" is open (CIRISConstitution for the registry; Eric for the
  card).
* *The diagnostics panel.* The `?` button opens a panel (`DebugLogsBlock`, the
  text bundle and the logs download, §3) that carries no tag and holds nothing
  this card models; the model keeps no state for it (`debug_toggle` changes
  nothing). The button is drawn only while the live background is on, a Settings
  value this card does not read, so the model draws it always. The emoji legend
  dialog is modelled (`legend_open`), since its close control exists only while
  it is open.
* *Credits and the session.* A send is also refused in the client, with a system
  row and no request, when the session is expired, the billing credential is
  stale or the hosted proxy has no credits (`sendMessage`). `billing_stale` is the
  banner's input: the token layer pushes it, it is not the answer of a read (the
  credits route's own expired credential is its 401), so the model has no credits
  read. The session-expired banner (`btn_sign_in_again`) is the shell's and is
  not modelled.
* *Other refusals and the unreachable case.* A 4xx refusal (a 423 included) and a connection that never opened are drawn as the SHED give-up is (bubble
  withdrawn, text and files back), with a system row in place of the notice; the
  model has one refusal, the SHED.
* *A later send and an earlier system row.* A system row is a transcript
  message: a later good send does not remove it, so `on_ok` leaves `send_failed`
  as it was.
* *Moderation and the status bar.* `btn_moderate_<id>` (CSD-065), the node
  switcher, the trust shield, the wallet, credits and the cell visualisation are
  other cards' (§3).
* *Which person.* Interact is the one card in Just me; the model reads no circle
  or window.

The old tags, and what CSD/5 derives for them (`check_csd5.py --tags CSD-010`
prints the same). A tag the scan cannot read is listed here and not under `was:`:

| derived (this model) | the Kotlin today |
|---|---|
| `state_interact_history` (value: the state) | `interact_transcript` (the list, drawn while it has rows or the first read is pending); the spinner and the first-run panel carry no tag (gap `history-state-untagged`) |
| `msg_interact_row.<message>`, `msg_interact_added_row.<message>`, `msg_interact_system_row.<message>` | `msg_<role>_<n>`: `ChatTranscriptTags.kt` builds it as a string template over a role word and a count, which the scan cannot read, plus `msg_user_latest`, `msg_reply_latest` and `msg_user_latest_attachment_<i>`; a file chip is `msg_user_<n>_attachment_<i>` and its note `..._note`; the not-confirmed mark of a send of unknown outcome is `msg_user_<n>_unconfirmed` (built as `${rowTag}_unconfirmed`; `msg_user_latest_unconfirmed` is not drawn) |
| `input_interact_input` | `input_message` (`was:`) |
| `btn_interact_send` | `btn_send` (`was:`) |
| `btn_interact_attach` | `btn_attach` (`was:`); a chosen file is `attachment_strip` and `attachment_chip_<i>` |
| `txt_interact_attachment_policy`, `txt_interact_attachment_too_large`, `..._unsupported_type`, `..._too_many` | `interact_attachment_policy` (a probe: where the paperclip's limits came from), `interact_attachment_too_large`, `..._unsupported_type`, `..._too_many` (`was:`); each refusal has `<tag>_dismiss` |
| `txt_interact_shed` and its two buttons | `chat_shed_notice`, `chat_shed_retry`, `chat_shed_dismiss` (`was:`) |
| `btn_interact_toggle_timeline`, `btn_interact_clear_timeline` | `btn_toggle_timeline`, `btn_clear_timeline` (`was:`) |
| `btn_interact_legend_toggle`, `btn_interact_legend_close` | `btn_agent_state`, `btn_close_legend` (`was:`). **`btn_agent_state` is the processing-state icon beside the composer and opens the emoji legend**; it does not open Cognitive Sessions: the cognitive-state word in the status bar does (`open_sessions`, no tag today) |
| `btn_interact_debug_toggle` | `btn_interact_debug_toggle` (the same) |
| `btn_interact_refresh_billing_signin` | the same |
| `state_interact_runtime` (value: the state) | `state_interact_runtime`, today a text row that carries the sentence and exists only while there is one (gap `runtime-state-untagged-while-quiet`) |
| `txt_interact_runtime_refusal` | none today: the refusal is drawn as the text of `state_interact_runtime`, in place of the paused or unreadable note (gap `runtime-state-untagged-while-quiet`) |
| `btn_interact_pause`'s old name, `btn_interact_resume` | `btn_emergency_stop` (`was:`, the pause), `btn_interact_resume` (the same) |

`load`, `reload`, `poll`, `stream_step` and `runtime_read` are not presses: they
are the screen asking, and the model's own moves. The `btn_interact_*` tags
derived for them exist in no Kotlin and are never drawn. `billing_signin`
derives `txt_interact_billing_signin`, which the banner does not carry;
the banner's button is `btn_interact_refresh_billing_signin`, the same name.

```yaml csd:inputs
local:
  input:           {type: text}
  attached:        {type: bool}
  # The transcript holds a row beyond the first answer: the person's own bubble, or a row a later poll brought.
  added:           {type: bool}
  # The reasoning stream has given the timeline at least one step (BubbleNet draws nothing before that).
  events:          {type: bool}
  timeline_open:   {type: bool}
  legend_open:     {type: bool}
  # The SHED notice after the bounded retries (AgentShed.sendWithShedRetry): the text and files are back in the composer.
  shed:            {type: enum, values: [none, gave_up]}
  # A send whose outcome is not known (no answer in time, a dropped connection, a 5xx that is not the SHED): the person's bubble stays marked as not yet confirmed and a system row says so (MessageType.SYSTEM, msg_system_<n>). The composer is not refilled.
  send_failed:     {type: bool}
  # The paperclip's refusal, shown until dismissed (AttachmentRefusal).
  pick_refusal:    {type: enum, values: [none, too_large, unsupported_type, too_many]}
  # A pause or resume the agent declined, drawn with the agent's own reason (RuntimeRefusal); `unconfirmed` is one that got no answer in time: the client cannot tell whether the agent took it.
  runtime_refused: {type: enum, values: [none, pause, resume, unconfirmed]}
  # The billing credential needs a fresh sign-in and the hosted proxy is the model (CreditStatus.billingCredentialStale, pushed by the token layer, not by a read this screen draws).
  billing_stale:   {type: bool}
reads:
  history:
    of: []
    carries:
      # GET /v1/agent/history names at least one message.
      any: {type: bool}
  runtime:
    of: []
    carries:
      # POST /v1/system/runtime/state says `processor_state: paused`. Anything else reads as running (RuntimeHold.of).
      paused:    {type: bool}
      # The read answered 403: this sign-in may not read or change the runtime (RuntimeHold.UNREADABLE).
      forbidden: {type: bool}
    where:
      - "not runtime.forbidden or not runtime.paused"
writes:
  # The agent's own channel, not a CEG row: no row, one step.
  send:   {sends: [input, attached], row: null, confirm: false}
  # POST /v1/system/runtime/pause and /resume (§2.3). Neither writes a row. The pause is a stop drawn on the screen the app
  # opens on, so CC 4.5.13's placement rule confirms it (CIRISConstitution, 2026-12-06); 0.6.0 draws no confirm (gap
  # pause-confirm-missing). The resume is not a stop and stays one step.
  pause:  {sends: [], row: null, confirm: true, reach: landing}
  resume: {sends: [], row: null, confirm: false}
defs:
  runtime_paused: "runtime = ok and runtime.paused"
  runtime_closed: "runtime = ok and runtime.forbidden"
```

```yaml csd:view
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InteractScreen.kt
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/components/AgentShedNotice.kt
instances:
  - id: history
    primitive: StateBlock
    of: history
    states:
      idle:      "history = idle"
      loading:   "history = pending"
      error:     "history = failed"
      empty:     "history = ok and not history.any and not added"
      populated: "history = ok and (history.any or added)"
    was: {populated: interact_transcript}
  - {id: row, primitive: Transcript, of: history, per: message, present: "history = ok and history.any"}
  - {id: added_row, primitive: Transcript, per: message, present: added}
  - {id: system_row, primitive: Transcript, per: message, present: send_failed}
  - {id: input, primitive: Field, var: input, was: input_message}
  - {id: attached, primitive: FieldRow, present: attached}
  - {id: attachment_policy, primitive: FieldRow, was: interact_attachment_policy}
  - {id: attachment_too_large, primitive: FieldRow, present: "pick_refusal = too_large", was: interact_attachment_too_large}
  - {id: attachment_unsupported_type, primitive: FieldRow, present: "pick_refusal = unsupported_type", was: interact_attachment_unsupported_type}
  - {id: attachment_too_many, primitive: FieldRow, present: "pick_refusal = too_many", was: interact_attachment_too_many}
  - {id: shed, primitive: FieldRow, present: "shed = gave_up", was: chat_shed_notice}
  - {id: timeline, primitive: CardShell, present: "events and timeline_open"}
  - {id: legend, primitive: CardShell, present: legend_open}
  - {id: billing_signin, primitive: FieldRow, present: billing_stale}
  # The agent's runtime (§2.3). `refused` is the cannot-read state: a 403.
  - id: runtime
    primitive: StateBlock
    of: runtime
    states:
      idle:      "runtime = idle"
      loading:   "runtime = pending"
      error:     "runtime = failed"
      refused:   runtime_closed
      populated: "runtime = ok and not runtime.forbidden"
  # The agent's reason for a pause or resume it declined.
  - {id: runtime_refusal, primitive: FieldRow, present: "runtime_refused != none"}
```

```yaml csd:acts
acts:
  # The view model starts reading history when the screen opens (startPolling), and the credits with it.
  - {id: load, present: "history = idle", effect: [{ask: history}]}
  # The next poll of a first read that failed.
  - {id: reload, present: "history = failed", effect: [{ask: history}]}
  # Every later poll: rows arrive, and nothing already drawn is taken away. Not a press: it draws no control.
  - {id: poll, effect: [{set: {added: true}}]}
  # A step of the reasoning stream arrives. Not a press.
  - {id: stream_step, effect: [{set: {events: true}}]}
  - id: send
    enabled: "input != blank or attached"
    reason: mobile.interact_send_needs_content
    shows: [attached]
    effect:
      - issue: send
        on_ok: [{set: {input: blank, attached: false, shed: none, added: true}}]
        on_refused: [{set: {shed: gave_up}}]
        on_fail: [{set: {send_failed: true, added: true}}, {ask: history}]
    was: btn_send
  - id: shed_retry
    present: "shed = gave_up"
    shows: [attached]
    effect:
      - issue: send
        on_ok: [{set: {input: blank, attached: false, shed: none, added: true}}]
        on_refused: [{set: {shed: gave_up}}]
        on_fail: [{set: {send_failed: true, added: true}}, {ask: history}]
    was: chat_shed_retry
  - {id: shed_dismiss, present: "shed = gave_up", effect: [{set: {shed: none}}], was: chat_shed_dismiss}
  - {id: attach, effect: [{set: {attached: true}}], was: btn_attach}
  - {id: attach_refused_large, effect: [{set: {pick_refusal: too_large}}]}
  - {id: attach_refused_type, effect: [{set: {pick_refusal: unsupported_type}}]}
  - {id: attach_refused_count, effect: [{set: {pick_refusal: too_many}}]}
  - {id: dismiss_attachment_refusal, present: "pick_refusal != none", effect: [{set: {pick_refusal: none}}]}
  - {id: remove_attachment, present: attached, effect: [{set: {attached: false}}]}
  - {id: toggle_timeline, present: events, effect: [{toggle: timeline_open}], was: btn_toggle_timeline}
  # Clears the steps; the panel stays marked open, and draws again when a step arrives.
  - {id: clear_timeline, present: "events and timeline_open", effect: [{set: {events: false}}], was: btn_clear_timeline}
  - {id: legend_toggle, effect: [{toggle: legend_open}], was: btn_agent_state}
  - {id: legend_close, present: legend_open, effect: [{set: {legend_open: false}}], was: btn_close_legend}
  # Opens the diagnostics panel (DebugLogsBlock) over the screen: nothing else on the screen changes, and the model keeps no state for it ("what the model leaves out").
  - {id: debug_toggle, effect: []}
  # The cognitive-state word in the status bar opens Cognitive Sessions (CSD-011).
  - {id: open_sessions, effect: [{leave: true}]}
  # The token layer reports the billing credential lapsed. Not a press.
  - {id: billing_lapses, effect: [{set: {billing_stale: true}}]}
  # A fresh provider sign-in; one that fails is followed by another lapse, so the states are the same.
  - id: refresh_billing_signin
    present: billing_stale
    effect: [{set: {billing_stale: false}}]
    was: [btn_interact_refresh_billing_signin, btn_interact_refresh_billing_signin_text, btn_interact_refresh_billing_signin_waiting]
    was_why: "the banner's button, its sentence and its waiting note are one shared component (BillingCredentialBanner) whose tags are all built from the button's tag; the sentence and the note are not controls"
  # The runtime read is asked when the screen connects and after each press. Not a press: it draws no control.
  - {id: runtime_read, effect: [{ask: runtime}]}
  # The stop. It pauses; the tag keeps its old name so existing flows still find the brake.
  - id: pause
    present: "not runtime_paused and not runtime_closed"
    effect:
      - {set: {runtime_refused: none}}
      - issue: pause
        on_ok: [{ask: runtime}]
        on_refused: [{set: {runtime_refused: pause}}, {ask: runtime}]
        on_fail: [{set: {runtime_refused: unconfirmed}}, {ask: runtime}]
    was: btn_emergency_stop
  - id: resume
    present: runtime_paused
    effect:
      - {set: {runtime_refused: none}}
      - issue: resume
        on_ok: [{ask: runtime}]
        on_refused: [{set: {runtime_refused: resume}}, {ask: runtime}]
        on_fail: [{set: {runtime_refused: unconfirmed}}, {ask: runtime}]
```

**Reading the blocks.** `send` is disabled while the composer holds nothing and
nothing is attached, and says why (`mobile.interact_send_needs_content`, a key
that is not in the bundle yet: the gap `send-off-without-reason`). It lists
`attached` under `shows:` because the paperclip's chips are drawn above the
composer, not by the Field. A send has four outcomes. *Refused*: the agent answered no (a SHED 503 that outlasted the bounded retries, §2.1; a 401, 402, 403 or 422); the bubble is withdrawn, the text and files go back to the composer and the refusal is drawn (the SHED notice, or one system row with the refusal's sentence). *Held*: a 423 is a refusal too, and the sentence says what holds the agent: "stopped by its owner" (`mobile.interact_send_held_owner`) when the 423's `kind` is `stopped_by_owner`, otherwise a general "held" line (`mobile.interact_send_held`), also when the body cannot be read. *Could not reach*: the connection never opened (refused, unresolved, no route), so nothing was sent; no mark, the text comes back and `mobile.interact_send_unreachable` says so. *Sent*. *Unknown*: no answer in time, a connection dropped after the request left, or a 5xx that is not the SHED; the agent may have it. The bubble stays, marked "Not confirmed" (tag `msg_user_<n>_unconfirmed`, text `mobile.interact_send_unconfirmed_mark`), one system row says so (`mobile.interact_send_unconfirmed`), the composer is not refilled so nothing is sent twice, and history is read at 3 s until the agent's copy replaces the bubble (`send_failed` is this case). In the model, a send with no known outcome asks the history read again (CSD/5 §5.1, three outcomes), as the code does: the confirming read at 3 s, which replaces the bubble when the agent has the message. The model keeps one refusal, the SHED; the other refusals and the unreachable case share its act (§2.2). A pause or a resume the agent declines is `runtime_refused`, drawn with the agent's own reason. One that gets no answer is `unconfirmed`: the sentence says the client could not tell whether the agent took it, and the read that follows shows what the agent now says. Neither stands past the next press. A 423 on a send belongs to the refused class and also prompts CSD-145's conditions read. L6: neither the send, the pause nor the resume widens or has no way back,
and none puts a row, so none is confirmed (§2.3).

### 2.3 On a 0.6 node (edition 2), and Notes

A 0.6 node says `"edition": 2` on `GET /v1/federation/conformance`
(`NodeEdition`). **This screen reads no edition and needs none.** Every route it
calls keeps its path and verb on the agent for 0.6, and the one thing that
differs, a refusal while the owner's stop stands (§2.3.1), arrives as the
agent's own answer, not as a node edition. Where a row of §3 says the 0.6 shape
is unverified, the client does not branch on it; it reads what the agent sends.
If a 0.6 shape ever needs a branch, the client picks by `edition`, never by a
version string.

* **Which agent.** Measured 2026-12-02: agent 2.24 does not boot on a 0.6 node
  (an import fails, then its database does not initialise). The agent for 0.6 is
  the 3.0 line. Everything in this card taken from it is **provisional
  (CIRISAgent)**: its OpenAPI (`openapi-agent-0.6-branch.json`, regenerated 2026-12-04 from the
  wheel at server 25e82372) and its shapes file were read from branch
  `feat/m4-next-composite`, unreleased and not run end to end. The OpenAPI
  names every route, its request and its refusals, but types none of the 200 bodies this card
  reads (`/v1/agent/interact`, `/v1/agent/history`, `/v1/agent/status`,
  `/v1/agent/attachments/policy`), so those answers are written as the 0.5 ones
  with "0.6 body unverified". The earlier open question, whether to shim agent
  2.24 onto 0.6 or wait for 3.0, is overtaken by the 3.0 branch; **Eric
  confirms** that nothing is shimmed. Until an agent is folded, a 0.6 node shows
  this circle's Chats as a node install does: `nav.empty.chats`.
* **Two bases.** The client has `baseUrl` (the agent's own port) and `nodeUrl`
  (the node). Every route of the first table of §3 and the instrument reads of
  the second are called on `baseUrl`. The node forwards these agent prefixes:
  `/v1/agent`, `/v1/interact`, `/v1/audit`, `/v1/telemetry`, `/v1/tools`,
  `/v1/wa`, `/v1/tickets`, `/v1/transparency`, `/v1/scheduler`, `/v1/emergency`,
  `/v1/dsar`, `/v1/partnership`, `/v1/billing`, `/v1/connectors`, and the writes
  of `/v1/memory` (agent owner, confirmed with the server owner, 2026-12-04;
  `src/proxy.rs`, `src/memory_api.rs`). It does not forward the agent's
  `/v1/system/*`, `/v1/setup/*` or `/v1/my-data/*`: the node answers
  `/v1/system/health` itself with the agent's folded in (`src/health.rs`), and
  has its own `GET /v1/my-data/lens-identifier`. The client calls those on
  `baseUrl`, so nothing breaks, and **a 404 for them on the node's base is not
  "no agent"**.
* **Notes ("Just me") on 0.6.** Notes is CSD-008's surface; it is listed here
  because it shares Just me › Chats with this card. `GET /v1/notes` answers
  `{self_rooms, notes}`, each note in the chat message shape, and the first
  `POST /v1/notes` founds the self room. The client reads 0.5's
  `{room, notes: [{attestation_id, asserted_at, author_key_id, body?, state}]}`
  (`NoteListing`, `Drive.kt`) and, as of 2026-12-02, 0.6's shape too: an answer
  that has `self_rooms` is decoded as `V62Notes` and mapped onto the same
  listing, the first self room as the room (`CIRISApiClient.readNotes`,
  `DriveV62.kt`). Read from source; drawing it is CSD-008's.

#### 2.3.1 What Interact shows when the agent is held

Four things can hold the agent. Each is a different act with a different way
out, and the screen never merges them (CSD-145 §2, CC 4.2.1).

| Held | Who clears it | What Interact shows | Whose card |
|---|---|---|---|
| **stopped by its owner** | the owner, from the top bar, from Interact's note or from CSD-146's notice | While the stop stands, every route this screen calls except the allowlist answers `423 {"detail": {"kind": "stopped_by_owner", "message", "since"}}` to a signed-in caller (provisional (CIRISAgent); a caller with no session or a bad token gets the ordinary 401 and nothing about the stop). The composer and the pause control give way to one note that says who stopped it and since when; Resume is on that note for the owner only. Not drawn today | **CSD-145** (§2.2, §2.3, and its gaps `owner-stop-423` and `owner-stop-drawn`); the notice is CSD-146's |
| **paused by its owner** | the owner, with Resume on this screen | the pause note (§2.3.2) and Resume, in place of the pause | this card |
| **held by an accord halt** | the accord's own act | no Resume; the halt, where read (gap `accord-halt-unread`) | CSD-067 and CSD-003 |
| **setup not complete** | finishing setup | the agent reports `setup_incomplete` in its conditions; Interact draws nothing for it | CSD-082, CSD-083 |

Reading what holds the agent on 0.6 is `GET /v1/agent/conditions`
(provisional (CIRISAgent); §3). It needs a signed-in session and is served
while the agent is stopped; its entries carry `kind`, `since`, `by` and
`reason`, and the owner's stop and the owner's pause give `by` and `reason` to
the owner's session only. **Open (Eric, with CIRISAgent):** whether Interact's
pause note on 0.6 is read from `conditions` (kind `paused`) in place of today's
`POST /v1/system/runtime/state`. This card keeps the runtime read, which is what
the code calls.

#### 2.3.2 The pause and the resume

In this section "the stop" is the button's old name for the pause. The owner's
stop, which holds the agent until the owner clears it, is CSD-145's and is
another act (§2.3.1).

* **The stop is confirmed, by where it is drawn.** CC 4.5.13 places a stop:
  > A stop that can be undone is also confirmed where its control is drawn on a surface the person reaches without choosing to go to it, since a slip is expected there. That confirmation takes one more step and asks for nothing else, and the same stop reached by navigating is one step. A stop whose delay can harm a person is one step wherever it is drawn, since a late stop costs more there than a mistaken one.

  Interact is the screen the app opens on, so the pause is `reach: landing`, and a
  late pause harms no one, so it has no `delay_harms`: it is confirmed, with one more
  step that asks for nothing else (CIRISConstitution, 2026-12-06). This supersedes the
  earlier reading that a stop is always one step because it can be undone (2026-12-02).
  What is stopped is drawn at the press (L12), and the way back is Resume on the same
  control. It does not reach the accord's halt, which is another row and keeps its
  cell. Client 0.6.0 draws no confirm: declared below as `pause-confirm-missing`.
* **The stop is a pause, not a shutdown** (Eric, 2026-12-02, first relayed by
  CIRISConstitution: "ask agent to make it reversible, should be a halt not
  shutdown, so pause the runtime, that is a feature"; Eric confirmed it
  directly the same day, and the code moved then). The routes exist in
  CIRISAgent v2.24.3-stable (the Agent's account, relayed by CC; not run here),
  owner or ADMIN only:

  | Press | Route | Answers |
  |---|---|---|
  | pause | `POST /v1/system/runtime/pause` `{reason?}` | `processor_state: paused`, `queue_depth`, and what was stopped: `current_step`, `current_step_schema`, `pipeline_state`. Paused already: `success: false`, "Already paused" |
  | resume | `POST /v1/system/runtime/resume` `{reason?}` | `processor_state: active`. Not paused: `success: false`, "Not paused". **Refused with `success: false` while an accord halt stands** |
  | read | `POST /v1/system/runtime/state` | `processor_state: paused \| active \| unknown`, `cognitive_state`. The screen draws from this read: the `cognitive_state` in the pause and resume answers is often "UNKNOWN" |

  Neither press writes a row (an in-memory event and a log line), so both are
  `row: null` and take one step, each drawing what it acts on (L12): pause shows
  the step the agent is held at (not drawn yet: the gap `pause-step-not-drawn`),
  and resume is present only while paused.
  What a pause does: the processor stops at the next pipeline step boundary and
  holds each thought there; a model call already sent completes and its result
  is held; nothing new is dispatched. A message sent while paused is accepted
  and queued (`POST /v1/agent/interact` answers outcome "paused"), and is
  processed after resume. The API stays up.

  **What the screen must not claim (the Agent's two gaps, as they are today):**
  a pause is in memory, so a restart or a crash of the agent comes back
  UNPAUSED and working. The screen says the agent is paused and that restarting
  it resumes it; it never says the agent stays paused until the person resumes
  it. And there is no durable record of who paused and when, so the screen shows
  none. Making the pause survive a restart is with Eric and CIRISAgent.

  **The accord halt is a second read** (CIRISAgent, 2026-12-02):
  `GET /v1/agent/status` (OBSERVER) carries `accord_halt {halted, reading,
  invocation_id, lapses_at, ...}`. The screen keys on `halted`. The four states:

  | State | Reads | Drawn |
  |---|---|---|
  | running | `halted: false`, `processor_state: active` | pause |
  | paused by the owner | `halted: false`, `processor_state: paused` | resume, and the step it is held at |
  | held by an accord halt | `halted: true`, whatever `processor_state` says | no resume; the `invocation_id` and `lapses_at` where present |
  | cannot be read | `halted: false`, and `/runtime/state` answers 403 | neither press; a sentence that this sign-in cannot see or change whether the agent is paused. Only a 403 gives this state. A read that fails any other way leaves the last state standing, because a brake must not vanish because one request timed out |

  The owner a default install's setup creates is SYSTEM_ADMIN, which passes
  ADMIN; any other sign-in may be OBSERVER, and for it the three runtime routes
  answer 403 (CIRISAgent, 2026-12-02; an owner arriving by Google or Apple on a
  fresh phone was not traced). The halt read is OBSERVER, so the held state
  stays readable for everyone.

  `reading: in_effect` is a halt the node reports. `not_halted` and `lapsed` are
  not halted. Any other `reading` means the agent could not read the latch; it
  then reads as halted (fail closed), and the screen says the agent cannot read
  the halt state, not that a halt was invoked. A halt can arrive over a pause:
  it is drawn as held, and the owner's pause still stands when the halt ends.
  Under a halt `POST /v1/agent/interact` answers 423
  `accord_halt_in_effect:<id>`. A single combined read does not exist; the Agent
  offered one, and whether to ask for it is Eric's.

  **What the code does (2026-12-02; Eric confirmed both rulings directly).**
  The stop on this screen pauses. `InteractViewModel` reads
  `POST /v1/system/runtime/state` when the screen connects and after each
  press (`refreshRuntimeHold`), and holds one of three values
  (`RuntimeHold`): `RUNNING`, `PAUSED` (`processor_state` is `paused`; any
  other word reads as running) and `UNREADABLE` (the read or a press answered
  403).

  | Held | Drawn |
  |---|---|
  | no answer yet, or `RUNNING` | `btn_emergency_stop`, text `mobile.interact_stop`: the pause (`pauseAgent`). The tag keeps its old name so existing flows still find the brake |
  | `PAUSED` | `btn_interact_resume`, text `mobile.runtime_resume` (`resumeAgent`), in place of the stop; and the note `state_interact_runtime` with `mobile.interact_paused_note`: the agent is paused, messages wait until it is resumed, and restarting the agent also resumes it |
  | `UNREADABLE` | neither button; the note with `mobile.interact_runtime_unreadable` |

  A pause or resume the agent declines is drawn in the same note, with the
  agent's own reason: `mobile.interact_pause_refused` or
  `mobile.interact_resume_refused`. It stands until the next press. A read
  that fails without a 403 changes nothing on screen, as the fourth-state row
  above says. The button follows the press's own answer, and the read that
  follows confirms it. No Interact control calls the shutdown; the shell's Stop everything does, through `InteractViewModel.shutdown(emergency = true)`, and its sheet shows sending, sent or not confirmed (CSD-145 §6.1). The client opens no WebSocket to the agent, so the 1008 close of `/v1/agent/stream` while stopped does not reach it. A 423 on a send says "stopped by its owner" for that kind and a general "held" line for any other (§2.2); a 423's `kind` may be any condition type (`stopped_by_owner`, `paused`, `halted`, `setup_incomplete`), not only the owner's stop.

  **What the code does not do yet,** each a gap below: it does not read the
  accord halt, so the "held by an accord halt" state is not drawn and a
  resume refused under a halt shows only the agent's refusal text
  (`accord-halt-unread`); and a pause does not draw the step the agent is held
  at (`pause-step-not-drawn`).

  **Not run against an agent.** This was not run against an agent on a 0.5
  node, and the agent for 0.6 has not run on a released 0.6 wheel. Only a unit
  test covers it: `RuntimeHoldTest` (only `paused` reads as paused; only a 403
  hides the brake). The routes and their answers above are the Agent's
  account, read from source.

```yaml csd:code_gaps
- id: pause-confirm-missing
  card: 'the pause is a stop on the opening screen (reach: landing), so it is confirmed: one more step that asks for nothing else (CC 4.5.13)'
  code: 'pauseAgent() calls runtimeAct(pause = true), which posts at once; no confirm is drawn (client 0.6.0)'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/InteractViewModel.kt
  open_while: 'fun pauseAgent\(\) = runtimeAct\(pause = true\)'
- id: accord-halt-unread
  card: 'the screen reads the accord halt and keys on it: a halt is drawn as held by an accord halt, with no resume, and with the invocation_id and lapses_at where present. On 0.5 the read is accord_halt on GET /v1/agent/status; on 0.6 it is unverified (CIRISAgent, provisional: the agent lists a halt in its conditions, reported only) and the node serves GET /v1/accord/halt-status in the open'
  code: 'InteractViewModel reads only POST /v1/system/runtime/state, so a halt is not drawn; a resume the agent refuses under a halt shows the agent''s refusal text and the Resume button stays'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/InteractViewModel.kt
  open_until: 'accord_halt'
- id: pause-step-not-drawn
  card: 'a pause draws what it acts on: the step the agent is held at (current_step in the pause answer)'
  code: 'runtimeAct keeps only processor_state from the answer; the paused note says nothing of the step'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/InteractViewModel.kt
  open_until: 'currentStep|current_step'
- id: history-failure-drawn-as-empty
  card: 'a first read of the history that failed is error, never the first-run panel (CSD/5 L3)'
  code: 'fetchHistory swallows a non-auth failure, and the screen draws EmptyStateView whenever messages is empty and not loading'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InteractScreen.kt
  open_while: 'if \(messages\.isEmpty\(\) && !isLoading\)'
- id: history-state-untagged
  card: 'the transcript block says its state: state_interact_history, whose value is idle, loading, error, empty or populated'
  code: 'only interact_transcript is tagged, and it is drawn whenever the list is, including while the first read is in flight with no rows; the spinner and the first-run panel (EmptyStateView) register no tag, so an empty transcript, a pending one and a failed one are the same observation to /tree'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InteractScreen.kt
  open_until: 'state_interact_history'
- id: runtime-state-untagged-while-quiet
  card: 'the runtime block is always drawn: state_interact_runtime has the state as its value (idle, loading, error, refused, populated), and the agent''s refusal of a pause or resume is its own row'
  code: 'the tag is drawn only while there is a sentence to say (paused, cannot be read, or a refusal), and its value is that sentence; a running agent, a pending read and a failed read draw no tag at all'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InteractScreen.kt
  open_while: 'runtimeNote\?\.let \{ note ->'
- id: send-off-without-reason
  card: 'Send says why it is off: with nothing typed and nothing attached the reason is mobile.interact_send_needs_content, drawn only then (CSD/5 L5); the other causes of the composer being off (an earlier send waiting for its answer, no connection) are not part of this gap: it closes on the content reason only'
  code: 'btn_send is disabled with no sentence, and so is the paperclip when a message already carries as many files as the agent takes'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/InteractScreen.kt
  open_until: 'interact_send_needs_content'
```

## 3. Contracts (who)

Every row names what 0.5 serves and what 0.6 serves. **"provisional (CIRISAgent)"
means read from the agent's 0.6 OpenAPI (`openapi-agent-0.6-branch.json`)
or its shapes file (`shapes.txt`): unreleased, not run end to end. The OpenAPI is
`openapi-agent-0.6-branch.json`, regenerated 2026-12-04.** Where it says "0.6 body unverified", that OpenAPI names the route and its
request but types no 200 body. The agent's routes are called on `baseUrl`, the
agent's own port (§2.3). The client picks nothing by edition here.

| value | endpoint | owner | 0.5 | 0.6 |
|---|---|---|---|---|
| the diagnostics panel's full logs | `GET /v1/telemetry/logs/download?tail_kib=N` → `application/zip` | CIRISAgent (the AGENT base URL only) | **2.17.0**. Asked by the panel's Download here, where the owner session exists (`InteractViewModel.downloadLogsZip`); saved beside the text bundle. 403 / 404 / a failure fall back to the bundle's 32 KiB tails and the panel says which it gave. The route's own row is CSD-029's | path and verb in the provisional OpenAPI; query and body unverified. The node forwards `/v1/telemetry` |
| send a message | `POST /v1/agent/interact` | CIRISAgent (`routes/agent.py:1186` on v2.16.2-stable) | live (`AgentApi.kt:215`, called at `CIRISApiClient.kt:771`). Request `{message, images?, documents?}`; a SHED 503 is a named, retryable state (§2.1) | **provisional (CIRISAgent).** Request `InteractRequest {message (required), context?: {channel_id?, metadata?, reply_to_id?, thread_id?}, images?: [ImagePayload], documents?: [DocumentPayload]}`; the client sends the first, third and fourth. Statuses the OpenAPI lists: 200 (body unverified), 402 insufficient credits, 403 insufficient permissions (SEND_MESSAGES: ADMIN and above, or OBSERVER with a grant), 422, 503. While the owner's stop stands: 423 `HeldRefusalBody {detail: {kind, message, since}}`, `kind` is the held condition (`stopped_by_owner` for the owner's stop; any condition type may arrive), listed in the OpenAPI for this route, for a caller with a valid session only (CSD-145 §3 row 6). Whether the SHED 503 (`Retry-After`, `resource_shed`) and 0.5's `423 accord_halt_in_effect:<id>` keep their shape on 0.6: **not stated**; open (CIRISAgent) |
| the paperclip's limits | `GET /v1/agent/attachments/policy` | CIRISAgent (`routes/agent.py:1350`, `api_attachments.py:123`, CIRISAgent#1302) | live. `CIRISApiClient.getAttachmentPolicy`, read when chat opens (`InteractViewModel.loadAttachmentPolicy`); an older agent answers a bare 404 and the client's own constants (`AttachmentPolicy.CLIENT_FALLBACK`) apply. The per-file verdicts come back on `POST /v1/agent/interact` as `attachments[]` and are drawn by refusal id under each chip (`msg_user_<n>_attachment_<i>`, `..._note`) | path and verb in the provisional OpenAPI; 0.6 body unverified. A bare 404 still means the client's constants |
| the transcript | `GET /v1/agent/history?limit=50` | CIRISAgent (`routes/agent.py:981`) | live (`AgentApi.kt:113`); `nodeSkip`-guarded at `CIRISApiClient.kt:1039`, so a bare node returns an empty list rather than 404ing | **provisional (CIRISAgent).** Query `limit` (1 to 200, default 50) and `before` (date-time, the client never sends it); statuses 200 (0.6 body unverified: the client reads `data.messages[]` of `{id, content, message_type, timestamp, is_agent}`), 422, 500. Held: 423 `HeldRefusalBody` (`stopped_by_owner`), listed in the OpenAPI |
| the reasoning timeline | `GET /v1/system/runtime/reasoning-stream` (SSE) | CIRISAgent (`routes/system_extensions.py:922`) | live, but **not** a `trace:complete:v1` envelope; see §2 | **provisional (CIRISAgent).** 200 untyped; 422; 423; 500; 503. On a 423 or a 503 the timeline simply stops; nothing is drawn for it |
| the cognitive state, and "is the agent up" | `GET /v1/system/health` | CIRISAgent, merged by the node (`CIRISServer src/health.rs:589`) | live: the one route both hosts answer | served by both. The node answers it itself with the agent's health folded in (`src/health.rs:611`, `folded_health`); the agent's own is in the provisional OpenAPI and is **open with no session**, and is on the held allowlist (the OpenAPI lists no 423 for it). **While the owner's stop holds the agent its `cognitive_state` is null** (provisional (CIRISAgent), agent owner 2026-12-04; the stop is read from `GET /v1/agent/conditions`). A null state is drawn as no state: not as a state word, not as "starting", and never as the working state |
| the stop: pause the agent's runtime | `POST /v1/system/runtime/pause` | CIRISAgent (CSD-024 §3 has the route's row) | called: `InteractViewModel.pauseAgent`, from `btn_emergency_stop`. One step (§2.3.2). Not run against an agent | **provisional (CIRISAgent).** The route is `POST /v1/system/runtime/{action}` with body `RuntimeAction {reason?}`, ADMIN. 200 `{data: RuntimeControlResponse {success, message, processor_state, queue_depth, cognitive_state?, current_step?, current_step_schema?, pipeline_state?}, metadata}`; 400 invalid action, 422, 500, 503 runtime control not available. The client sends no body. Held: 423 `HeldRefusalBody` (`stopped_by_owner`), listed in the OpenAPI |
| resume it | `POST /v1/system/runtime/resume` | CIRISAgent (CSD-024 §3) | called: `InteractViewModel.resumeAgent`, from `btn_interact_resume`, drawn only while paused. Not run against an agent | as the pause row, `{action}` = `resume` |
| is it paused | `POST /v1/system/runtime/state` | CIRISAgent (CSD-024 §3: contracted as a read) | called: `InteractViewModel.refreshRuntimeHold`, when the screen connects and after each press | as the pause row, `{action}` = `state`. A 403 is read as "this sign-in may not see or change it" (0.5's account; the provisional OpenAPI lists no 403 for it) |
| is an accord halt in effect | `GET /v1/agent/status`, member `accord_halt` | CIRISAgent | not called for this: the gap `accord-halt-unread` | path and verb in the provisional OpenAPI, which lists a 423 held refusal for it; 0.6 body unverified, so whether `accord_halt` stays is open (CIRISAgent). The node serves `GET /v1/accord/halt-status` in the open (`src/accord_halt_status.rs`, CSD-003 §3) |
| what holds the agent | `GET /v1/agent/conditions` | CIRISAgent | does not exist | **provisional (CIRISAgent), CSD-145's and CSD-146's row.** `{agent, revision, conditions: [{kind, since, by, reason}]}`, `kind` one of `stopped_by_owner`, `paused`, `halted` (reported only), `setup_incomplete`. Needs a signed-in session (observer level is enough), else 401; served while stopped. `by` and `reason` of the owner's stop and pause go to the owner's session only, null for any other. Interact does not call it today (§2.3.1) |
| shut the agent down | `POST /v1/system/shutdown` | CIRISAgent (`routes/system/shutdown.py:41`) | live. No Interact control calls it; the shell's Stop everything does through `InteractViewModel.shutdown(emergency = true)` (CSD-145 §6.1). It is the GRACEFUL route, not `POST /emergency/shutdown` (`routes/emergency.py:174`) | **provisional (CIRISAgent).** 200 `ShutdownResponse {status, message, shutdown_initiated, timestamp}`; 403 shutdown already in progress; 422; 423 `HeldRefusalBody`; 500. `POST /v1/emergency/shutdown` and `/resume` are CSD-145's; the node forwards `/v1/emergency` |
| which occurrence holds this exchange | **no route**: `session:claim:v1` is CC 3.1.3.1, owned by CIRISPersist | CIRISPersist | **missing**; blocks `building` for `proposed:interact_session_holder` | not on 0.6 either: the node serves `GET /v1/self/sessions` (`src/session_claims.rs`), which has no screen, and whether it answers this is not stated (open, CIRISServer) |
| a signed trace for a turn | **no route**: `/v1/system/runtime/reasoning-stream` carries symbols, not envelopes | CIRISAgent | **missing**; blocks `building` for the three `trace`/`dma`/`conscience` rows | `0.6: pending (CIRISAgent)`; nothing in the provisional OpenAPI carries one. The screen keeps the timeline and says what it is (§5, stated limit) |

**Refusal ids this screen can meet, and their English.** `resource_shed` (503, the
SHED notice, `mobile.interact_shed_retrying` and `mobile.interact_shed_gave_up`);
402 (draws `mobile.credits_no_credits`, matched on the status text, not on an id);
423 `stopped_by_owner` (provisional (CIRISAgent)): **no English yet**, the
sentence is CSD-145 §2.4's `agent_stop.*` and is not in the bundle;
423 `accord_halt_in_effect:<id>` (0.5): **no English**, drawn as the generic
failure; the 403 of the runtime routes (`mobile.interact_runtime_unreadable`).
Every other non-2xx on a send is drawn as the generic failure
(`getUserFriendlyErrorMessage`), which reads the status text and not a reason id.

**Pause and resume are one action with two doors.** The Runtime screen
(CSD-024, `RuntimeViewModel`) calls the same `POST /v1/system/runtime/{action}`
for its own pause and resume. This screen's stop is a second door onto that
action, not a second card for it: the route's contract is CSD-024 §3's, and
this card states only what Interact draws around it (§2.3).
`packaging/csd_routes_baseline.json` records the pair as
`POST /v1/system/runtime/{} :: Interact, Runtime`.

**Reads this screen makes for the instruments it hosts.** Interact is the
shell's landing screen, so its `when` arm reaches the status bar, the cell
visualisation and the post-login bootstrap. Each row below is a READ whose card
is elsewhere; it is cited here because this screen calls it (agent handlers
under `ciris_engine/logic/adapters/api/routes/`, node handlers in CIRISServer
`src/`). All are called on `baseUrl` unless the row says the node's.

| value | endpoint | owner | 0.5 | 0.6 |
|---|---|---|---|---|
| credits in the status bar (`btn_credits`, CIRIS-proxy installs only); the card is CSD-056 | `GET /v1/api/billing/credits` | CIRISAgent `billing.py:643` | called: `InteractViewModel.kt:1196`. A failed read leaves the badge stale or hidden; it never shows 0. The model does not read it (§2.2: the stale-credential banner comes from the token layer) | **provisional (CIRISAgent).** Typed `CreditStatusResponse`; 401 "Billing credential expired, sign in again (reason: AUTH_EXPIRED)"; 422; 423; 503. (The node forwards `/v1/billing`, not `/v1/api/billing`; the client calls the agent's port.) |
| "recent task completions" when a gratitude mote is tapped; the card is CSD-071 | `GET /v1/audit/entries` | CIRISAgent `audit.py:781` | called: `InteractViewModel.kt:2516`. **Defect:** a failure renders "No recent task completions" (`:2520`), error as empty | path and verb in the provisional OpenAPI; body unverified. The node forwards `/v1/audit` |
| memory motes / legacy cylinder nodes; the card is CSD-028 | `GET /v1/memory/timeline?hours&include_edges&include_metrics` | CIRISAgent `memory.py:488` | called: `graph/CellVisualization.kt:425`, `graph/LiveGraphBackground.kt:303`. No `nodeSkip` guard: a bare node 404s and the motes stay empty | in the provisional OpenAPI, and the node serves the read itself (`src/memory_api.rs`: `{data: {memories, edges, start_time, end_time, total, buckets}}`, operator-gated: the node's own host or its owner). Writes go to the agent |
| a tapped memory mote's type, scope, attributes; the card is CSD-027 | `GET /v1/memory/{id}` | CIRISAgent `memory.py:817` | called: `InteractViewModel.kt:2489`. `createdAt` is filled from `updatedAt` (`CIRISApiClient.kt:11059`) | in the provisional OpenAPI, and served by the node (`{data: GraphNode}`, first scope that holds it) |
| provider + "on the CIRIS proxy?" (decides the credits badge and send-blocking); the card is CSD-021 | `GET /v1/setup/config` | CIRISAgent `setup/config.py:308` | called: `InteractViewModel.kt:1182` via `getLlmConfig` (`CIRISApiClient.kt:7627`). The real fallback is the local `.env` (`InteractViewModel.kt:1215`) | path in the provisional OpenAPI (`GET`, `PUT`); body unverified. The setup 409 (`owner_not_verifiable`, `node_unclaimed`) is the setup cards' (CSD-082) |
| CIRIS services enabled?; the card is CSD-021 | `GET /v1/system/llm/ciris-services/status` | CIRISAgent `system/llm_routes.py:1121` | called: `CIRISApiClient.kt:7643`. **Defect:** any failure reads as "enabled" (`:10675-10682`) and the proxy test also matches any base URL containing `proxy` (`:7656`): a BYOK person can be shown a credits badge and blocked | path and verb in the provisional OpenAPI; body unverified |
| the node list in the node-switcher pill (`btn_node_switcher`); the card is CSD-035 | `GET /v1/setup/owned-nodes` | CIRISServer `auth/bootstrap.rs:1732` (route `:1846`) | called: `NodeSwitcherViewModel.kt:141`, on the NODE URL. `owner`, `nodes[].key_id`, `nodes[].is_self` match | **the node's, loopback only, same route.** `{owner, nodes: [{key_id, is_self, announced, label, roster_member, agents}]}` (`src/auth/bootstrap.rs`, read at eb88049b); not in the agent's OpenAPI. The client reads three of the members |
| "is this brain still unconfigured?" before promoting a switched node to AGENT; the card is CSD-080 | `GET /v1/setup/status` | CIRISAgent `setup/status.py:45`; node `auth/bootstrap.rs:1845` | called: `NodeSwitcherViewModel.kt:355`. The node answers loopback only, so after switching to a remote node it defaults to "configured" | both serve it: the agent's is in the provisional OpenAPI (and stays answerable while stopped), the node's is loopback only (`src/auth/bootstrap.rs:1845`). Body unverified for the agent |
| none: dead branch | `GET /v1/setup/verify-status` | CIRISAgent `setup/attestation.py:292` | **never reached**: the branch at `CIRISApiClient.kt:9553` runs only with a Play Integrity token and no caller passes one. Delete the branch; this row goes with it | in the provisional OpenAPI; still never reached |
| a tapped adapter port's status and counts; the card is CSD-020 | `GET /v1/system/adapters/{id}` | CIRISAgent `system/adapters.py:807` | called: `InteractViewModel.kt:2394`; a failure is `SelectionDetail.Error` (distinct) | path and verb in the provisional OpenAPI; body unverified |
| the adapter ports the cell visualisation draws, loaded by the post-login bootstrap; the card is CSD-020 | `GET /v1/system/adapters` | CIRISAgent `system/adapters.py` | called: `InteractViewModel.kt:693` (`listAdapters`) | as the row above |
| the LLM bus arc's "n/m providers · req"; the card is CSD-021 | `GET /v1/system/llm/status` | CIRISAgent `system/llm_routes.py:327` | called: `InteractViewModel.kt:2415`; fields match `llm_schemas.py:124-139`; a failure falls back to the bare label | path and verb in the provisional OpenAPI; body unverified |
| provider rows when the LLM arc is tapped; the card is CSD-021 | `GET /v1/system/llm/providers` | CIRISAgent `system/llm_routes.py:399` | called: `InteractViewModel.kt:2416`; fields match `llm_schemas.py:109-114`. **Defect:** a failure shows an empty list | path in the provisional OpenAPI (`GET`, `POST`); body unverified |
| the trust shield (`btn_trust_shield`) and the fast poll while attestation is pending; the card is CSD-052 | `GET /v1/system/verify-status` | CIRISServer `health.rs:612` (route `:706`); the agent relays (`auth_proxy.py:157`) | called: `InteractViewModel.kt:1151, 1234`, on `baseUrl` (`CIRISApiClient.kt:9566`). The node ignores `?refresh=true` | **the node serves it** (`src/health.rs:706`, open, `{data: {loaded, binary_ok, key_id, hardware_type, attestation_status, max_level, level_pending, ...}}`). **The provisional OpenAPI does not list it**, and the node does not forward `/v1/system/*`; whether the agent still relays it is not stated. **Open (CIRISAgent): if it does not, the trust shield's read answers a bare 404 on 0.6 and the shield must say so, not "unverified".** |
| a tapped non-LLM bus arc's health and counts; the card is CSD-030 | `GET /v1/telemetry/unified` | CIRISAgent `telemetry.py:1854` | called: `InteractViewModel.kt:2443`. **Defect:** any failure is swallowed into zero counts (`CIRISApiClient.kt:9994`) | path and verb in the provisional OpenAPI; body unverified |
| the pending-deferrals banner count (tap opens Wise Authority); the card is CSD-041 | `GET /v1/wa/status` | CIRISAgent `wa.py:440` | called: `InteractViewModel.kt:1249`; `pending_deferrals` matches; a failure keeps the previous count | path and verb in the provisional OpenAPI; body unverified. The node forwards `/v1/wa` |
| the wallet badge (`btn_wallet_badge`); the card is CSD-057 | `GET /v1/wallet/status` | CIRISAgent `wallet.py:570` | called: `InteractViewModel.kt:705`. A failed read is `WalletBadgeState.NOT_READ` ("wallet not read", amber), never "set up wallet" | path and verb in the provisional OpenAPI; body unverified |
| the fleet-coherence cell signal (composite, fragility, category); the card is CSD-004 | `GET /v1/my-data/capacity` | CIRISAgent `my_data.py` (`_compute_local_capacity`) | called: `InteractViewModel.kt:630` (`refreshCapacity`, agent-only, skipped in node mode) | path and verb in the provisional OpenAPI; body unverified. The node does not forward `/v1/my-data`; the client calls the agent's port |
| report a message (`btn_moderation_*` → `sheet_moderation_proposal`); the card is CSD-065 | `POST /v1/safety/reports` | **no handler on either host** | called: `ModerationViewModel.kt:96` → `CIRISApiClient.kt:1778`, and it fails every time: the agent forwards the unknown path to the node, which 404s. `blocked_by: CIRISServer#665`. Two more defects for CSD-065: the body puts a chat MESSAGE id into `target_key_id` (`InteractScreen.kt:1924` → `CIRISApiClient.kt:1784`), and the adult-only gate is not enforced (`ModerationViewModel.kt:55`) | `0.6: pending (CIRISServer)`. `/v1/safety/*` is not mounted on 0.6 and whether it returns is not stated (server owner, 2026-12-04); an unmounted route answers a bare 404, observed on the 0.6 candidate. The screen shows CSD-065's `not_on_this_node`, not a report that failed |

**Wrong-host risk, stated once.** Every route above is the AGENT's unless a row
says the node's. The client addresses the brain on `:8080` and the node on
`:4243` and never conflates them (`CIRISApp.kt:338-347`). On a run-without-AI
install `syncBackendFromEnv` re-points the agent client at the node, and
`/v1/agent/*` does not exist there: which is exactly why `getMessages` is
`nodeSkip`-guarded and `sendMessage` is not reachable, because the card is
`agentOnly`.

## 4. Flow (how)

Sign in on an agent; land on `Interact`.

```yaml
expect:
  state: populated
  visible: [interact_transcript, input_message, btn_send, btn_agent_state]
```

Type into `input_message`, click `btn_send`, wait for the reply.

```yaml
expect:
  count: {of: "msg_user_*", min: 1}
  count: {of: "msg_agent_*", min: 1}
```

Open the reasoning timeline: click `btn_toggle_timeline`.

```yaml
expect:
  visible: [btn_clear_timeline]
```

On a node install the card is not listed at all: Just me › Chats renders
`nav.empty.chats`.

```yaml
expect:
  state: empty
  absent: [nav_epistemic_interact]
```

## 5. QA plan

**The CSD/5 model (§2.2).** `check_csd5.py` reaches 150,528 states and finds no
law broken in any of them. It is kept small by what the model leaves out (§2.2: the diagnostics panel has no state, the billing banner is a local input rather than a read, and a later good send leaves the earlier system row alone); the legend, the paperclip's refusal and the two notices stay independent because the code lets each stand with the others. The model is read from the Kotlin
(`InteractScreen.kt`, `InteractViewModel.kt`, `ChatInputBarWithBubbles`,
`AgentShedNotice.kt`), not observed on a node: **nothing of §2.2 has been run
against an agent**, on 0.5 or on 0.6. `InteractShedTest`, `AgentShedWireTest`,
`RuntimeHoldTest` and `ChatTranscriptTagsTest` pin parts of it at unit level.
Every `where:` is the card's reading of the agent's source; the 0.6 rows of §3
are read from the agent's provisional OpenAPI and shapes (unreleased) and the
node's source at eb88049b.

**Platforms.** All five. Interact is what CIRISAgent's five-platform gate leans
on, and `msg_agent_0` is the assertion it was missing.

**Not tested here.** The reasoning stream's ordering under reconnect (SSE resume
is not specified); the cell visualization's rendering (a canvas, not a tag
tree); the pause, its resume and the runtime note, which no flow drives and
which were not run against an agent (§2.3.2). `RuntimeHoldTest` is the only
test of them. What this screen draws while the owner's stop stands is CSD-145's
flow.

**On a phone the composer owns the bottom edge.** Below
the 900 dp rail the shell hides its circle bar (`shell_bottom_bar`) on this
screen — `screenHostsComposer` in `CIRISApp.kt` names Interact and a user/pair
chat — and keeps the top bar and the one back. The screen's own content pads by
the soft keyboard (`composerImePadding`, `ui/shell/ComposerInsets.kt`), not the
whole app, and the transcript scrolls to its newest message when the keyboard
opens. At rail width nothing changes. Pinned headless at 360 x 640 dp with a
300 dp keyboard: `ChatComposerOnPhoneTest`. **Not verified on a device:** iOS
is not built on Linux, and Compose iOS's default
`OnFocusBehavior.FocusableAboveKeyboard` pans the view only when the focused
field would still be covered; with the inset applied it should not be.

**Stated limit.** This screen does not show a verifiable trace. It shows that
reasoning occurred and in what order. Until a route carries `trace:complete:v1`
the honest sentence is that one, and the CSD says so rather than letting the
timeline imply attestation.
