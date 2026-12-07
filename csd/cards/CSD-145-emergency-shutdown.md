# CSD-145 — Stop everything (stop the assistant on this device)

**CSD**: CSD-145 · **Standard**: CSD/3 (`CSD.md`), CSD/5 (§2.3) · **Origin**: CIRISServer's v62 trust-root audit (2026-11-21); Eric, 2026-12-05: *"That is the correct stop everything for client, the client held stop is when stopping a remote agent via this nodes signer and is a server feature we do not need for day 0."* and *"Owner stop is in the UI (stop everything) and needs to work"*; the confirm sheet stays (Eric, 2026-12-05, which replaces the one-press ruling of 2026-12-02 for this control)
**Reads with**: CSD-010 (Interact: the pause, a different act), CSD-024 (Runtime), CSD-067 and CSD-003 (the accord halt, another act), CSD-146 (conditions notice)
**Placed**: the shell's top bar, in every circle and tab (`btn_stop_everything`), opening `StopSheet`. **No screen of its own** (§2).
**Flow**: none in `testing/`. CIRISAgent's five-platform gate presses it as the last step of each leg and checks from outside that the agent stopped (desktop measured on agent d2b65ab8, 2026-12-05, §3).

```yaml csd:stage
stage: sketched
day_one: true
owner: CIRISClient
```

> **Day zero is the stop as built.** "Stop everything" asks the assistant on
> this device to shut down, with the owner's session, behind one confirm. The
> signed stop that holds across a restart, with its resume, is for stopping a
> REMOTE agent through this node's signer. It is a server feature, not this
> card's and not day zero (§2.4, §3.2).

## 1. Mission (why)

**A person whose assistant runs on this device can stop it from any screen, with
one confirm, and is told the truth about whether it stopped.**

The control is always in the same place, so it is there when it is needed. The
app says "stopped" only from the assistant's own answer, never from the press
alone. Serves **Autonomy** (the person's own assistant answers to them) and
**Transparency** (stopped or still running, as the assistant says).

**Falsifiable:** with an assistant on this device and the owner signed in, the
press and its confirm leave the assistant's health read unanswered within a few
seconds on desktop, and the sheet says it stopped; a refused press leaves it
running and the sheet says it was not stopped.

## 2. Surface (what)

The control is part of the shell, not a screen, so there is no `csd:surface` the
checker can resolve; the block below is plain `yaml` for that reason (CSD-146's
and CSD-108's precedent).

```yaml
surface: null
placed: the top bar of the app shell (every circle, every tab), opening StopSheet
```

### 2.1 The stop

1. **Stop everything** in the top bar opens the sheet. On an assistant install
   (the probed `ClientMode.isAgent`) it is a confirm with two facts: what is
   asked (the assistant shuts down now) and what stays (files, circles and every
   record). Cancel closes it and sends nothing.
2. The confirm sends the assistant's system shutdown with the session
   (`POST {agent}/v1/system/shutdown`, §3 row 1). While it is in flight the sheet
   says so and offers no confirm and no cancel.
3. After the answer the sheet **stays open** and asks the assistant again through
   the health read the app already makes (`GET /v1/system/health`, §3 row 2):
   * accepted, and then the health read goes unanswered twice in a row or says
     `SHUTDOWN`, within 10 s: **stopped** ("Your assistant has stopped.");
   * accepted, and the health read still answers running: **asked**, not stopped
     ("Your assistant was asked to stop and is still answering. Press again if it
     keeps running.");
   * refused, or no answer to the press: **not stopped** (today's
     `nav.stop.not_confirmed`).
   Close is offered on all three.
4. **What a stop on a computer also stops.** On desktop the device's node runs in
   the assistant's process, so the node goes with it: the app loses this device
   as well as the assistant until it is opened again. The "what stays" fact says
   so on desktop (§2.2), and what is asked says that opening the app again
   starts it. On a phone the runtime is embedded and the process does
   not end; what the route does there is unmeasured (§6.3).
5. **It does not outlast a restart.** Opening the app again starts the assistant.
   That is this control's nature, not a defect; the stop that holds is §2.4's.

**Who sees it.** Today every session sees the control; an observer's press is
refused (403) and drawn as not stopped. The card wants it offered only to a
session that can stop (gap `owner-stop-owner-only`). On an install with no
assistant the sheet says nothing is running for you (`stop_nothing_running`),
and the button stays where it always is.

### 2.2 What the person is told

Keys under `nav.stop.*`; English only until the pipeline runs.

| key | English | state |
|---|---|---|
| `nav.stop_everything` | Stop everything | exists |
| `nav.stop.title` | Stop everything? | exists |
| `nav.stop.fact_what_ask` | Your assistant on this device shuts down now. Opening the app again starts it. | built (CC's reading, §6.2: say plainly that a restart brings it back) |
| `nav.stop.fact_keeps` | Your files, your circles and every record stay exactly as they are. | exists |
| `nav.stop.fact_keeps_desktop` | Your files, your circles and every record stay. This device goes offline with your assistant until you open the app again. | built, desktop only |
| `nav.stop.stopped` | Your assistant has stopped. Open the app again to start it. | built |
| `nav.stop.still_running` | Your assistant was asked to stop and is still answering. Press again if it keeps running. | built |
| `nav.stop.sent` | Your assistant was asked to shut down. Checking that it has… | built: the line while the health read is asked again, with no Close |
| `nav.stop.not_confirmed` | This app could not confirm that your assistant was asked to shut down. It may still be running. | exists |
| `nav.stop.nothing_body` | No assistant is thinking or acting on this device, so there is nothing to stop. … | exists |

### 2.3 CSD/5, the sheet

The sheet is `StopSheet.kt`, a `ConfirmSheet` with `tagPrefix` `stop` on an
assistant install and a plain "nothing is running" sheet otherwise. Its write
puts no row on the node, so `row: null`. The confirm is the card's (Eric,
2026-12-05). The `shut_down` and `still_running` instances are the re-read of
§2.1 step 3 (`InteractViewModel.rereadAfterStop`): the health read is asked once
a second for up to 10 s; two unanswered reads in a row, or `SHUTDOWN`, is
stopped; still answering at the end is still running. `sent` is drawn only
while that runs.

```yaml csd:inputs
context: [mode]
local:
  opened:  {type: bool}
  refused: {type: bool, lives_while: opened}
reads:
  # GET /v1/system/health on the agent: the liveness read InteractViewModel already makes (getSystemHealth). After an
  # accepted stop on desktop it stops answering (health = failed); an answer whose cognitive_state is SHUTDOWN is
  # `shut_down`. Asked again after every press (gap owner-stop-reread).
  health:
    via: {verb: GET, path: /v1/system/health}
    of: []
    carries:
      shut_down: {type: bool}
writes:
  # The agent's own system shutdown, posted from the confirm with the session. No row on the node. Confirmed by CC 4.5.13's
  # placement rule: the control is drawn on a surface the person reaches without choosing to go to it, and a restart undoes it.
  stop:
    sends: []
    via: {verb: POST, path: /v1/system/shutdown}
    row: null
    reach: landing
    confirm: true
    in_flight: true
    observed_by: health
```

```yaml csd:view
flow: stop
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/shell/StopSheet.kt
instances:
  - id: confirm
    primitive: ConfirmSheet
    while: "opened and mode = agent"
    shows: []
    was: [sheet_stop, stop_fact_1, stop_fact_2, stop_fact_3, stop_note, btn_stop_confirm, btn_stop_cancel]
    was_why: "the gate expands the sheet's tagPrefix `stop` into these seven; the sheet draws two facts and a confirm and cancel, and the other tags are the template's"
    confirm:
      - issue: stop
        on_ok:      [{set: {refused: false}}, {ask: health}]
        on_refused: [{set: {refused: true}}, {ask: health}]
        on_fail:    [{set: {refused: false}}, {ask: health}]
  - {id: sending, primitive: FieldRow, present: "opened and mode = agent and stop = pending", was: state_stop_sending}
  - {id: sent, primitive: FieldRow, present: "opened and mode = agent and stop = done and not refused", was: state_stop_sent}
  - {id: not_confirmed, primitive: FieldRow, present: "opened and mode = agent and (stop = failed or (stop = done and refused))", was: state_stop_not_confirmed}
  # What the agent's health says after an accepted press (gap owner-stop-reread): no answer or SHUTDOWN is stopped;
  # an answer that is not SHUTDOWN is still running. `sent` is today's line and retires with the re-read.
  - {id: shut_down, primitive: FieldRow, present: "opened and mode = agent and stop = done and not refused and (health = failed or (health = ok and health.shut_down))", was: state_stop_stopped}
  - {id: still_running, primitive: FieldRow, of: health, present: "opened and mode = agent and stop = done and not refused and health = ok and not health.shut_down", was: state_stop_still_running}
  - {id: nothing_running, primitive: FieldRow, present: "opened and mode = node", was: stop_nothing_running}
```

```yaml csd:acts
acts:
  - {id: show, present: "not opened", effect: [{set: {opened: true}}, {open: confirm}]}
  - {id: close, present: "opened and mode = agent and stop in [done, failed]", effect: [{drop: [stop]}, {set: {opened: false}}], was: btn_stop_close}
  - {id: nothing_close, present: "opened and mode = node", effect: [{set: {opened: false}}]}
```

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:agent_stop
    use: emit
    type: unconfirmed
    example: "POST /v1/system/shutdown {reason, confirm, force}"
    renders: "Stop everything, after its confirm: asks the assistant on this device to shut down with the session; nothing is drawn as stopped until its health read says so"
    tag: "proposed:btn_stop_confirm"
  - ceg: x_private:agent_stop_result
    use: display-only
    type: unconfirmed
    example: "health: no answer"
    renders: "what the health read says after the press: stopped, still running, or not stopped when the press was refused or got no answer"
    tag: "proposed:txt_stop_shut_down"
```

```yaml csd:states
populated: {tag: "proposed:state_stop_stopped", renders: "after an accepted press the health read says the assistant stopped"}
empty:     {tag: "proposed:state_stop_still_running", renders: "after an accepted press the assistant still answers running"}
loading:   {tag: "state_stop_sending", renders: "the press is in flight: no confirm and no cancel"}
error:     {tag: "state_stop_not_confirmed", renders: "the press was refused or got no answer: not stopped"}
```

### 2.4 Not this card: the held stop of a remote agent

The signed stop (composed by a node's signer, verified by the agent, held across
a restart until the owner clears it, with a resume on the same control) is for
stopping a **remote** agent through this node's signer. Eric, 2026-12-05: a
server feature, not needed for day zero. §3.2 keeps what was read of its routes
so the work is not lost; a card for it is written when the server builds it.
None of it is a gap of this card.

The pause (CSD-010, CSD-024) and the accord halt (CSD-067) are different acts with
different ways out; this control borrows neither (CC 4.2.1.2 keeps them apart).

## 3. Contracts (who)

### 3.1 The stop as built

| # | value | endpoint | owner | state |
|---|---|---|---|---|
| 1 | stop the assistant | `POST {agent}/v1/system/shutdown`, body `{reason: "Emergency shutdown", confirm: true, force: true}`, with the session (`CIRISApiClient.emergencyShutdown`) | CIRISAgent | **measured on desktop** (CIRISAgent session, agent d2b65ab8 on the previous 0.6 server wheel, linux, mock model, scratch home, 2026-12-05): no session 401; an observer's session 403; the owner's session 200 with `shutdown_initiated: true`. The process ended 3.1 s after the 200 and the agent's port refused connections. In that layout the node runs in the agent's process, so the node's read API went down with it. A plain restart comes back with no conditions and answers: nothing holds. **Phones: not run** (the runtime is embedded; §6.3). |
| 2 | is it still running | `GET {agent}/v1/system/health` (`getSystemHealth`), open with no session | CIRISAgent | served. After an accepted stop on desktop it stops answering within about 5 s (connection refused). A health answer whose cognitive state is `SHUTDOWN` also reads as stopping. |

### 3.2 Not day zero: the remote agent's signed stop (server feature)

Kept from the earlier draft of this card, read from source and the agent's
provisional branch, **not run**, and **not this card's** (§2.4). Rows 1 and 2
are CIRISServer 0.6 source (`src/emergency_compose.rs`, eb88049b); rows 3 to 6
are CIRISAgent's provisional account (`feat/m4-next-composite`, 2026-12-04).

| # | value | endpoint | owner | state |
|---|---|---|---|---|
| 1 | compose the owner's stop | `POST {node}/v1/self/emergency-shutdown/compose`, body `{reason, target_agent_id?, expires_at?}` (all three read from the handler); the app sends `reason` = `owner stops the agent` (until the node defaults it, §6.3) and, always, `target_agent_id` = the `agent` member of the agent's entry (row 5, or CSD-146's node read when it exists), unchanged | CIRISServer | **served on 0.6 (source), today:** the caller is loopback (checked first), the session is the owner's own (a delegated session is refused `community.author_signer_unavailable`), and the owner's key is held on this node. Answers 200 with the signed command (`command_id`, `command_type: SHUTDOWN_NOW`, `expires_at`, `issued_at`, `reason`, `signer_key_id`, `target_agent_id`, `signature`). Refusals (`{error, reason_id}`): 400 `emergency.compose.reason_required` (empty reason); 400 `emergency.compose.bad_expires_at` (the app sends none); 500 `emergency.compose.sign_failed`; 401 `auth.owner_gate.missing_bearer`, `auth.owner_gate.invalid_session`; 403 `auth.owner_gate.not_owner`, `auth.owner_gate.node_unowned`, `emergency.compose.delegated_session` (next wheel), `community.author_signer_unavailable` (a delegated session today, a node that does not hold the owner's key, or a key that cannot be opened now); 503 `auth.owner_gate.store_unavailable`, `auth.owner_gate.no_self_identity`. A caller that is not loopback is refused 403 with a plain-text body and **no reason id** (the app tells it from the JSON 403s by the missing `reason_id`). **Server owner's word, next wheel (not run):** a delegated session is refused 403 `emergency.compose.delegated_session`; neither route needs a body (the reasons default to "owner stops the agent" and "owner resumes the agent"); `target_agent_id` defaults to the agent the node carries when unsent (the app still sends it); the loopback refusal becomes JSON 403 `auth.loopback_only`. **The caller no longer needs to be loopback (owner session from anywhere): 0.6: pending (owner's decision, CIRISServer)** |
| 2 | compose the owner's resume | `POST {node}/v1/self/emergency-shutdown/resume/compose`, body `{target_agent_id}`, always (the same member as row 1); no `reason` | CIRISServer | **served on 0.6 (source), today:** the same gate, refusals and body as row 1 except that no reason is required: the node writes it ("owner resumes the agent"), so the one-step resume has no field. The agent refuses a resume with no target (row 4), so the app always sends it. Answers 200 with a command whose `command_type` is `RESUME`. The command type is inside the signed bytes: a stop is never replayed as a resume. The same next-wheel changes and the same pending decision as row 1 |
| 3 | stop the agent | `POST {agent}/v1/emergency/shutdown`, body the row 1 answer, unchanged | CIRISAgent | **unverified (CIRISAgent, provisional).** The command's `target_agent_id`, when present, must be this agent's key reference (else 403 `emergency.command_wrong_target`). A stop with no target is accepted. A command is accepted only if issued later than the last one the agent accepted (else 403 `emergency.command_replayed`). The signature is the authentication: no session header is needed, and the app does not rely on one. 200 `{data: {command_received, command_verified, shutdown_initiated, …}}`; the answer goes out first and the stop follows. The agent is not exited: its API stays up so a resume has a listener, and a restart comes back stopped. A repeat while a stop stands answers 200 with the first one's result. Refusals `{detail: {reason_id, message}}`, below |
| 4 | resume the agent | `POST {agent}/v1/emergency/resume`, body the row 2 answer, unchanged | CIRISAgent | **unverified (CIRISAgent, provisional).** 200 `{data: {command_received, command_verified, resumed_at, processor_resumed, conditions}}`. `conditions` is the full answer taken after the stop record was removed, so it no longer lists `stopped_by_owner`. `processor_resumed: false` means another hold stands (a pause, an accord halt; then listed in `conditions`) or no processor is bound, and **is not a failed resume**. Agent owner's word, provisional: after the 200 the stop is over; the app shows what `conditions` still lists and does not wait or poll for the processor. Refusals as row 3, plus 409 `emergency.not_stopped`. A resume names the one agent it restarts: with no target it is refused 403 `emergency.resume_needs_target` (CC 7.5.5 at v1.0-rc23-pre14 (4007c95d), ahead of this repo's pin; the sentences are quoted in §6.2. A stop with no target is accepted) |
| 5 | what holds the agent | `GET {agent}/v1/agent/conditions` (**the client does not call it: its notice reads the server's `GET /v1/self/conditions`, 0.6: pending (CIRISServer); this row is the agent's own provisional account, kept for the `agent` member and the 423**) → `{agent, revision, conditions: [{kind, since, by, reason}]}` | CIRISAgent | **unverified (CIRISAgent, provisional).** A valid session is required (observer level is enough); without one it answers 401. Only `/v1/system/health` is open with no session. `agent` is the agent's key reference (ckt URN), null only if its engine is not up. `kind` is `stopped_by_owner`, `paused`, `halted` (reported only) or `setup_incomplete`. Read from the agent's record on disk, so it is right from the first request after a restart. Served while stopped. `by` and `reason` of the owner's stop and pause go to the owner's session only; any other session gets the members with value null (agent owner's word, provisional; "owner's session" is the session user id equal to the node owner's wa_id as the node reports it, and not the owner when that read fails). The app reads `kind = stopped_by_owner` and `since`, and draws neither `by` nor `reason` |
| 6 | every other agent route while stopped | any agent route outside the allowlist | CIRISAgent | **unverified (CIRISAgent, provisional).** Answers **423** `{detail: {kind: "stopped_by_owner", message, since}}` **only to a request with a valid session**; no session or a bad token gets the ordinary 401 with nothing about the stop. `GET /v1/setup/status` keeps answering while stopped. The allowlist is `/v1/auth*`, `/v1/system/health`, `/v1/agent/conditions`, `/emergency*`, `/v1/emergency*` and `/v1/system/local-shutdown`. A 423 whose `detail.kind` is anything else (an accord halt's `accord_halt_in_effect:<id>`, an unclaimed node's `node_unclaimed`) is not this card's |

**How the app reads the 423.** The API layer reads a 423 whose `detail.kind` is
exactly `stopped_by_owner` as a typed outcome, not as a generic failure, and
whatever screen asked is told the agent is stopped. The stopped state therefore draws after sign-in; before it, nothing says stopped. The typed outcome is a
**prompt to ask row 5**, never the state itself: the app draws stopped only from
row 5's answer, and a 423 with another kind, or no `kind`, changes nothing here.

**Refusals, and the sentence the app draws for each** (agent ids from rows 3 and 4,
**unverified (CIRISAgent, provisional)**; compose ids from rows 1 and 2). The key
is `agent_stop.refusal.<id with its dots written as underscores>`; ids that
share a sentence share a key (marked =). None of these ids has English in
en.json today.

| id | status | sentence |
|---|---|---|
| `emergency.compose.reason_required` | 400 | The stop was sent without a reason, so your node did not make it. Nothing changed. |
| `emergency.compose.bad_expires_at` | 400 | The command's end time was not a valid time after now. Nothing changed. |
| `emergency.compose.delegated_session` | 403 | Only the owner's own sign-in can stop or resume this agent, not a delegated one. |
| `emergency.compose.sign_failed` | 500 | Your node could not sign the command with your key. Nothing changed. |
| `emergency.invalid_command_type` | 400 | Your agent did not recognise this kind of command. Nothing changed. |
| `emergency.command_stale` | 403 | The command was too old when it reached your agent. Press again to send a new one. |
| `emergency.command_from_future` | 403 | The command was dated later than your agent's clock. The clocks on your node and your agent may differ. |
| `emergency.command_expired` | 403 | The command's time ran out before your agent took it. Press again to send a new one. |
| `emergency.accord_holder_uses_halt` | 403 | An accord holder stops an agent with the accord halt, not with this control. |
| `emergency.signer_record_not_held` | 403 | Your agent doesn't hold the record of the key that signed this yet. Try again later. |
| `emergency.signer_not_valid` | 403 | The key that signed this command isn't valid for this agent now. |
| `emergency.bad_signature` | 403 | The command's signature didn't check out. Nothing changed. |
| `emergency.signer_not_owner` | 403 | Only this agent's owner can stop or resume it. This command was signed by someone else. |
| `emergency.engine_unavailable` | 503 | Your agent can't check the command right now. Try again in a moment. |
| `emergency.shutdown_service_unavailable` | 503 | Your agent can't stop right now. Try again in a moment. |
| `emergency.shutdown_failed` | 500 | Your agent tried to stop and couldn't finish. |
| `emergency.not_stopped` | 409 | Your agent isn't stopped, so there is nothing to resume. |
| `emergency.resume_failed` | 500 | Your agent tried to start again and couldn't finish. |
| `emergency.command_replayed` | 403 | Your agent has already acted on a newer command. Press again to send a new one. |
| `emergency.command_wrong_target` | 403 | This command was for a different agent. Nothing changed. |
| `emergency.resume_needs_target` | 403 | The resume didn't say which agent to start. Nothing changed. |

The other compose refusals map to the keys of §2.4: 401 to `agent_stop.session`;
`auth.owner_gate.not_owner` to `agent_stop.not_owner`;
`community.author_signer_unavailable` to `agent_stop.other_device` (resume) or
`agent_stop.stop_other_device` (stop) and the `other_device` note; the plain 403
with no id to `agent_stop.not_here` (the app normally knows before the press,
§2.1); `node_unowned`, `store_unavailable` and `no_self_identity` to
`agent_stop.node_unavailable`. A 404 on the conditions read is
`not_on_this_node`, not a refusal. The reason of a stop is a fixed English value
inside signed bytes; CSD-146 does not draw it as a sentence.

**Nothing in the node's source says what row, if any, the stop puts down.** The
compose handler logs that a command was composed and signed; the agent writes
its own audit entry on a verified command. Neither is a CEG row, which is why
the draft's writes are `row: null`.

| value | endpoint | owner | state |
|---|---|---|---|
| what holds the node and its agent, in one read | `GET /v1/self/conditions` and the `conditions` event | CIRISServer | **0.6: pending (CIRISServer).** CSD-146 §3 owns the shape; the server owner's answer (2026-12-04) is that each agent-scoped entry carries `agent`, the agent's ckt URN, the value both compose routes take as `target_agent_id`. Until the read exists this card takes the target from row 5's `agent` member; the app never derives it |
| the stop on 0.5.x | none | n/a | **0.6: pending (CIRISServer)** for a node without `edition`: the compose routes are not there. See §6.1 for what the control does today |

## 4. Flow (how)

One device running an assistant with its node (desktop), the owner signed in.
**Driven by CIRISAgent's five-platform gate as the last step of each leg; desktop
measured (§3.1), phones not yet.**

1. From any screen press Stop everything. The sheet names what is asked and what stays; press Cancel and nothing is sent.
2. Press it again and confirm. The sheet says it is sending, with no confirm or cancel.
3. Within about 5 s the health read gets no answer: the sheet says the assistant has stopped. From outside, the agent's port refuses connections.
4. As an observer session, confirm: the assistant answers 403 and the sheet says it was not stopped. The assistant keeps answering.
5. On an install with no assistant the sheet says nothing is running for you.

## 5. QA plan

`commonTest`: the confirm sends nothing until pressed; a refused shutdown (403) and
a thrown call draw `not_confirmed`, never `sent` or `stopped`; after an accepted
press the health re-read draws `stopped` on no answer or SHUTDOWN and
`still_running` on a running answer; the sheet never says stopped from the press
alone. Live: CIRISAgent's gate (§4) on all five platforms, claiming only the
platforms it has run. **CSD/5:** the gated blocks of §2.3 (flow `stop`,
`StopSheet.kt`); the two re-read instances are declared undrawn by
`owner-stop-reread`.

## 6. Delta: card vs code vs CC

### 6.1 What the code does today

* **The control.** `btn_stop_everything` in the top bar of every circle and tab (`CirclesShell.kt`, `CirclesNav.STOP_TAG`) opens `StopSheet`; on an assistant install a confirm (`btn_stop_confirm`, `btn_stop_cancel`, `stop_fact_1`, `stop_fact_2`) whose confirm calls `InteractViewModel.shutdown(emergency = true)`. Then `state_stop_sending`, `state_stop_sent` while the health is asked again, and `state_stop_stopped`, `state_stop_still_running` or `state_stop_not_confirmed`, with `btn_stop_close`. With no assistant, `sheet_stop` and `stop_nothing_running`.
* **What it sends.** `POST /v1/system/shutdown` through `CIRISApiClient.emergencyShutdown`; a non-2xx throws a `NodeRefusal` and is drawn as not confirmed.
* **After the press.** `InteractViewModel.rereadAfterStop` asks `getSystemHealth` again and draws `state_stop_stopped` or `state_stop_still_running`; `state_stop_sent` is the checking line in between. On desktop the what-stays fact is `nav.stop.fact_keeps_desktop`.
* **What it does not do.** The control is drawn for every session.

```yaml csd:code_gaps
- id: owner-stop-owner-only
  card: 'the control is offered only to a session that can stop the assistant'
  code: 'the control is drawn for every session under the tag btn_stop_everything; an observer is refused 403 and drawn not confirmed'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/nav/CirclesNav.kt
  open_while: 'const val STOP_TAG = "btn_stop_everything"'
```

### 6.2 Open at CIRISConstitution

1. **CC 7.5.5 does not bind this control** (CC owner's reading, 2026-12-05, of
   7.5.5 at v1.0-rc23-pre14 (4007c95d), ahead of this repo's pin; verify at the
   re-pin). Reading (3) separates turning an agent off, which any person may do
   at any time and is never gated, from the owner's stop, which holds until the
   owner clears it. A local shutdown that a restart undoes is the first act. The
   CC owner asks that the screen not present it as a stop that holds: the sheet
   says that opening the app again starts it (§2.2). Whether the label "Stop
   everything" itself promises more is Eric's.
2. **The confirm is a ruled exception to L6.** `ui_primitives.json` L6: "Every
   other write takes one step: an Action sends it and no sheet stands in front
   of it." This write puts no row (`row: null`), so no transitions cell says
   `confirm: true`, and L6 as written makes it one step (as did Eric's
   2026-12-02 word to CC, and CC 4.5.13 for row writes). The CC owner put the
   choice to Eric: (a) one step under L6, or (b) L6 gains a ruled confirm for a
   row-null write. **Eric, 2026-12-05: confirm** (option b). For
   CIRISConstitution to write the exception into L6, its first; until it does,
   the gate passes `confirm: true` on a row-null write without checking L6,
   which is a checker gap, not a ruling.
3. `transitions.json` has no family for the owner's stop (CIRISConstitution #251,
   item 3). This control writes no row, so it needs no cell; the signed stop
   gets its family when CIRISServer builds it.

### 6.3 Open

* **Phones (CIRISAgent's gate).** On Android and iOS the runtime is embedded and
  the process does not end; what `/v1/system/shutdown` does there, and therefore
  what the re-read will see, is unmeasured. Until a phone leg runs, only desktop
  is claimed.
