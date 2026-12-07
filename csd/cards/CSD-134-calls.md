# CSD-134 — Calls (a room's live streams, and whether this one is saved)

**CSD**: CSD-134 · **Standard**: CSD/3 (`CSD.md`) · **Origin**: Eric's direction, 2026-11-04, via CIRISEdge
**Reads with**: CSD-091 (the room a call starts from), CSD-103 (Chats), CSD-106 (seating a new member: the quorum item), CSD-088 (the first-run rung that says what a watcher sees of a call)
**Design**: CIRISEdge `FSD/AV_CALL_API.md`; CC 5.3.3.2 (group calls), CC 4.5.13 (the choice as data)
**Scope (Eric, 2026-11-10)**: calls with N participants, audio and video, with every option the routes expose. The routes in §3 are CIRISServer's proposal for 0.5.246 (CIRISServer#859), adopted here with the changes in §6
**Flow**: unwritten. The screen, capture and codecs are built on every platform (§2, Built); no flow file drives a call yet

> **SCOPE.** A card, not a section of CSD-091: a call belongs to a room of any
> size, and CSD-091 is the two-person chat. CSD-091 gains one row, the Call
> action in its header. This card owns the call itself and the save choice.

```yaml csd:stage
stage: sketched
day_one: true
owner: CIRISClient
```

## 1. Mission (why)

**A person in a room can talk and be seen by that room, knows who else is there, and
decides whether their own stream is saved.**

Falsifiable: nobody joins a call without being told, before they publish, whether streams
in this room may be kept; nobody's stream is saved except by them; and a person who asked
to save is never left believing it saved when it did not.

Two rules shape it:

* **CC 5.3.3.2** — a call is each member's `live_stream` in the room. There is no call
  row and no new wire. Joining is presence, not admission: any active member may join.
* **CC 4.5.13** — "save this call" is a `choice` item whose write is the kept stream,
  with benefit, downside and an impact derived from the family model. A saved call has
  `history_on_join: full` (CC 5.1).
* **CC 5.3.3.2.5** — each stream is kept only by its own publisher, because it carries only
  that person's voice and picture. "Save this call" saves YOUR stream and never anyone
  else's. The room's policy may forbid keeping and never requires it. Joining is informed,
  and consents to nothing beyond being in a room where others may keep their own streams.

## 2. Surface (what)

```yaml csd:surface
surface: null
flow_only: true
screen: Call                      # ui/screens/CallScreen.kt; entered from UserChat's btn_chat_call
scopes: [agent, family, local_community, global_communities, global_commons]
entry: "the Call action in a room's header (CSD-091, and the room view of CSD-103)"
exit: "back to the room the call was started from"
```

| Control | What it does | Note |
|---|---|---|
| Start or join | Publishes this device's stream in the room's call (`POST /v1/chat/{room}/call`) | Asks for microphone, and camera for video, at first use. The Call action reads Join while a call is live |
| Tiles | One per publisher, keyed by the publisher's key, never by arrival order: an active-speaker view and a grid | Each tile says video paused or audio only in words, so a frozen face is never the only sign |
| Participants | Everyone attending, and who is publishing audio, video or neither | From the call's attendee list and its join and leave events |
| Mute, camera off | Stops sending that source | Local and immediate; nothing is recorded about it |
| Receive quality, per member | Asks for less of one member's video (`POST …/call/layers`) | Changes only what this device receives, never what others get |
| Leave | Ends this device's stream (`DELETE /v1/chat/{room}/call`) | The call goes on for the others. Rejoining starts a new stream |
| Save my stream | A `choice` item, this person's own stream only; absent where the room forbids keeping | **Listed, not available** until CIRISPersist#1067 |
| Ask others to save | Optional: a request item to each publisher, each answering for their own stream | With saving |

```yaml csd:shows
registry_sha256: 5f8ff71fd1415c88179b73a8b7d9a047613b22cb81f609909ca9ab9ccc2a8d69
fields:
  - ceg: x_private:call_participants
    use: display-only
    type: unconfirmed
    example: "Ada, Sam"
    renders: "who is in the call now, from the reachable set (CC 5.3.3.4): node-local, never an attestation, never logged"
    tag: "proposed:call_participants"
  - ceg: x_private:call_save_state
    use: display-only
    type: unconfirmed
    example: "not saved"
    renders: "always on screen while in a call: whether MY stream is saved, and which others' are. Never absent, so silence never reads as either"
    tag: txt_call_save_state
    blocked_by: "CIRISPersist#1067"
  - ceg: x_private:call_save_choice
    use: emit
    type: unconfirmed
    example: "dont_save"
    renders: "a choice item with benefit and downside on each option. While unavailable: disabled, with 'Saving calls isn't ready yet.' A refused keep (`keep_deferred_cirispersist_1067`) is said in words, and the call goes on unsaved"
    tag: opt_call_save_mine
    blocked_by: "CIRISPersist#1067"
  - ceg: x_private:call_room_may_keep
    use: display-only
    type: unconfirmed
    example: "Others in this room may save their own streams"
    renders: "stated before this person publishes: whether streams in this room may be kept. A later joiner reads a kept stream only from the epochs whose keys they hold"
    tag: "proposed:txt_call_room_may_keep"
  - ceg: x_private:call_visible_to_watcher
    use: display-only
    type: unconfirmed
    example: "A watcher can see this call"
    renders: "at Hide when I talk, calls run on unhidden connections: stated before joining, as the first-run list states it"
    tag: "proposed:txt_call_not_hidden"
```

```yaml csd:states
loading:   {tag: state_call_connecting, renders: "'Joining…'. Not built: the room's name here, and the two facts a joiner must see before publishing (whether streams here may be kept, and whether a watcher can see this call)"}
empty:     {tag: state_call_alone, renders: "'Waiting for others to join.' Joining alone is valid; others in the room see the call on their Call action"}
error:     {tag: call_microphone_denied, renders: "the named refusal in words: no microphone permission, not a member, or this device's privacy setting has no calls"}
populated: {tag: call_screen, renders: "the tiles, participants, controls and the save state"}
```

| State | Behaviour |
|---|---|
| Always hide when I talk, or an anonymous identity | Calls do not exist there: no Call action, and no empty shape where it would go. A refusal token from a stale route is said in words |
| Hide when I talk | Calls run, unhidden; the line above says so |
| Traffic limit, or the service ladder shedding | Video drops before audio. The tile says video paused, so a frozen face is never the only sign |
| A receiver asks for less | `set_layer_policy` per member; never changes what others receive |
| Member removed mid-call | The room's Remove rolls every stream's key: that person's tiles stop, and they are told |
| Late joiner | Joins a call already live and sees every current publisher's tile; earlier frames are not replayed |
| Member added mid-call | The room seats them (CSD-106; in a room of three or more, a majority of current members must approve), the epoch rolls, and nobody sees a gap |
| A leaver rejoins | A new stream: a new tile, never the old one resumed |
| Service tier changes | The tier is shown; video drops before audio, tile by tile |
| The app goes to the background | The host app calls the node's `ciris_server.enter_background(deadline)` from its lifecycle callback (Android `onStop`; iOS `sceneDidEnterBackground` inside `beginBackgroundTask`), and the call leave runs in that path; the others see `attendee_left` with `left: backgrounded` (agreed by CIRISServer and CIRISEdge, 2026-11-10). Before joining, the screen says a call ends when the app leaves the screen; coming back offers Rejoin, which is a new stream. Nothing keeps a call running in the background in v1. **Not built: neither host app calls `enter_background` today** |
| Why someone left | `attendee_left.left` is `left` (chose to), `backgrounded`, `removed` (taken out of the room: the epoch rolls, their tiles stop) or `lost` (links died with no leave seen, about 160–240 ms on real links). Each is said in words on their tile. Their media tile goes when they do: on 0.6 `attendee_left.member` is the person's key while their media came from their node, so the tiles of that person's nodes go with it, and no "connecting" tile stands in for them while `in_call` catches up; an `attendee_joined` from them clears the departure. **Who is who, and who is named (0.6, CIRISServer 2026-12-05):** every call event's `member` is the person's room key, the same string as `in_call.people[].room_key`; node keys ride only in `node`/`nodes`. Tiles, departures and who was rung are keyed by that room key. `person` is their fed-ID, sent only when the node has opened that room key's binding (or the room is public), and is used for the name alone, matched against contacts; absent, the tile reads "someone in this room" and nothing is guessed. A node that sends no `room_key` is keyed as before, by `person`, else `member`. This device's own leave carries the same value as the socket's close reason, so "you were removed" is never shown as "you left" |
| App killed before its callback | Nobody says anything; the others see `lost` once the links close. `backgrounded` is the polite path, `lost` the floor |
| Remote client (the node is elsewhere) | Not backgrounded by its app: its node sees the socket close and reports `left` for a clean close, otherwise `lost` |
| Remote client (the node is elsewhere) | Works over the same route, on that connection's bandwidth; labelled if it is the limit |
| No camera or denied | Audio-only, stated; the call is not refused |

**Built (client 0.5.241, for CIRISServer 0.5.246 on Edge v45.0.0).** The Call action in a
room's header (`btn_chat_call`), shown only when the node declares `chat:call`
(`Capability.CHAT_CALL`). The screen offers a voice or a video call (`btn_call_voice`,
`btn_call_video`) and asks for what that call needs at that moment, never at launch
(`platform/CallMedia.kt`, `callPermissionStep`):

| Call | Asks for | If refused |
|---|---|---|
| Voice | Microphone | No call: `call_microphone_denied`, with how to turn it on and `btn_call_try_again` |
| Video | Microphone, then camera | Microphone refused: no call. Camera refused or missing: a voice call, said (`call_audio_only`) |

| Platform | Microphone | Camera |
|---|---|---|
| Android | `RECORD_AUDIO`, in the library manifest, `android.hardware.microphone` not required | `CAMERA`, already declared for QR |
| iOS | `NSMicrophoneUsageDescription` | `NSCameraUsageDescription`, now naming video calls |
| Desktop | No permission to ask for: the step checks that a microphone line exists (none: `call_unavailable`, `no_device`). macOS shows its own prompt when the device is first opened | Opened only when its picture is sent; none or refused: `txt_call_video_unavailable` |
| Web | `getUserMedia` is the prompt: the microphone is opened once before the call and let go. Refused: no call, and Try again asks again | Asked by the browser when it is first opened to send; refused: `txt_call_video_unavailable` |

A second refusal in one attempt counts as a refusal, because Android reports a
once-refused permission as still askable. Until 0.5.241 desktop and web answered "no
capture on this platform" at this step, so the capture behind it was unreachable from the
screen. An agent build's own iOS host (`apps/ios`) needs the same two Info.plist keys.

**The call itself.** Joining shows `state_call_connecting`, then the call: one line per
attendee (`row_call_tile_<member>`, inside `card_call_tiles`) saying video, audio or
quiet; one picture per stream (`media_call_video_<stream>`), a member's camera and their
screen being two; `state_call_alone` while nobody else is there; `btn_call_mute`,
`btn_call_camera` (video calls), `btn_call_leave`. A refused join is the server's reason
in words (`state_call_refused`). After leaving, `state_call_left` says why, with
`btn_call_rejoin` unless this person was removed; each other member who left has a line
(`row_call_departed_<member>`). No microphone or speaker once in the call:
`txt_call_audio_unavailable`. Today, leaving the screen leaves the call; §2.3 replaces
that with a call bar that stays on screen. The app going to the background leaves the
call in both.

**Capture and codecs.** Audio is Opus on every platform. Video:

| Platform | Capture | Sends | Decodes |
|---|---|---|---|
| Android | Camera2, MediaProjection for the screen | AV1: a hardware encoder that runs this size and rate, else libaom in software. H.264 (MediaCodec) only where libaom does not load | AV1: hardware, else libaom, else the platform's software decoder (Android 10+); H.264 |
| iOS | AVFoundation; ReplayKit for the screen, this app only | H.264 (VideoToolbox). **Being built:** AV1 by libaom, as on Android | H.264; AV1 where the device has a hardware decoder. **Being built:** AV1 by libaom |
| Desktop | The bundled FFmpeg: camera, a screen or one window. No screen share on Wayland | AV1 (SVT-AV1); H.264 only with Cisco's library, below | AV1; H.264 only with Cisco's library |
| Web | `getUserMedia`, `getDisplayMedia` | AV1 where WebCodecs encodes it here, otherwise H.264 | Both, where WebCodecs has them |

**AV1 both ways (Eric, 2026-11-26).** A desktop sends AV1 and shows H.264 only with
Cisco's opt-in library, so a phone that sent H.264 was shown as no picture on a desktop,
and a phone without hardware AV1 showed no picture from one (the call check against
0.5.254, run 45832940789: Android and the Linux desktop, frames both ways, no picture
either way). Phones therefore send and show AV1 whatever their hardware: libaom 3.15.3,
real-time and 8-bit only, built from the signed release by `packaging/aom/build_libaom.sh`
and linked into `libciris_aom.so` (Android: about 2.3 to 3.2 MB per ABI). Every client
must decode AV1 (CC 5.3.3.2.1), and now every one does. H.264 is still decoded where a
device can, for clients before 0.5.243.

**The camera is open while the person has it on in a video call (Eric, 2026-11-26).** It
opens at the join, and the person sees their own picture (`media_call_self`, "You") while
the call connects; frames go out only once the node says `ready`, and the first one sent
is a keyframe. Until `ready` the screen says it is connecting (`txt_call_connecting`); after 20 s with no `ready` and no `media_path_failed`, it says the call has reached no one and the other device may be offline (`txt_call_not_reached`), since a call that never connected must not look like one that did (Eric, 2026-11-26).
Camera off, a call over the video limit, no encoder, leaving, and closing the screen each
release the device, so its light is on only when someone, the person included, can see the
picture. Found on Eric's first real call (2026-11-26): no route to the other node, so no
`ready`, and a screen that read "Your microphone and camera are ready" over a call that
sent nothing. Tiles are named from the join answer's `attendee_people` (each node's owner,
through contacts), not "Someone". Turning the camera back on opens it again
(a browser may ask again), and the first frame sent is a keyframe.

**Video is for two people (Eric, 2026-11-10; CIRISServer `fe0a93ec`; lifted at Edge 45.1).**
The node carries video and screen share only while the call has at most two people,
counted per person. The join answer and the `video_allowed` event carry `video_allowed`
and `video_max_people`; a `publish_refused` with `call.video_two_people_only` says the
same if the event was lost. Over the limit this device sends audio only, releases its
camera, says so (`txt_call_video_limited`, in this device's language, with the number),
and offers no share button. When the call is back to two and the camera is still on, it
sends again without being asked. Eric did not rule on resuming; the server's commit
describes it and the client follows that.

**H.264 on desktop comes from Cisco, and is the person's choice.** The desktop app does
not use the H.264 code inside the bundled FFmpeg. A switch on the call screen
(`card_call_h264`: `txt_call_h264_state`, `btn_call_h264_on`, `btn_call_h264_off`) is off
until the person turns it on. Turning it on downloads Cisco's OpenH264 2.7.0 library for
this machine from `ciscobinary.openh264.org`, checks it against the SHA-256 Cisco
publishes, and loads it; turning it off deletes it. The request carries nothing about the
person. Cisco's binary licence sets three conditions this screen meets: the person can
turn the codec on and off here; Cisco's sentence is shown beside the switch, in English
in every language (`txt_call_h264_attribution`); and the licence can be read in full
(`btn_call_h264_licence`, `txt_call_h264_licence`). With the switch off a desktop still
sends and shows AV1. It shows no picture from a member who sends H.264, and says so
(`txt_call_h264_needed`). Not run: loading the library on macOS or Windows.

**Sharing.** `btn_call_share` lists what can be shared (`btn_call_share_pick_<id>`; phones
and the browser use the system's own picker), `txt_call_sharing` and `btn_call_share_stop`
while sharing. CIRISServer 0.5.246 refuses a share by name (`call.share_unavailable`,
shown at `txt_call_share_refused`) until Edge 45.1. Where this device cannot share:
`txt_call_share_unavailable_here`.
A stop with nothing live is stopped, not an error: 0.6.0 answers 200 `{stopped: null,
already_stopped: true}` (CIRISServer), and the earlier 0.6 wheel's 409 `call.no_share` is
read the same way. A 0.6 node ends the share when its frames socket closes, and this device
closes that socket before the DELETE, so the DELETE often finds nothing live.
A picture (`media_call_video_<stream>`) is drawn only while its stream lives: it goes when
the node says the stream ended (`stream_ended`, `share_stopped`, a leave or a replace naming
it), and when no frame has reached it for 3 s, so a stopped share or a camera turned off is
never left on screen as a frozen last frame. A share's frames never stand in for the
member's own stream on their tile.

**0.6.0, as CIRISServer states it (2026-12-06).** A call carries audio for up to the node's
`max_people` (four on 0.6.0) and video and screen share for up to its `video_max_people`
(two on 0.6.0); the client reads both from the node and never from this card. A
`POST …/call` made without a ring having been heard joins the room's newest recent call
rather than opening a second one. `GET /v1/chat/{room}/call` lists no streams on 0.6.0:
streams are learned only from `stream_added` on the frames socket, which the node also
sends to a member who joins while a share is live, so a late joiner learns of the share
without a list. Tiles and pictures are named the way the chat names a sender: the
contact's name, else the short key of the person's fed-ID (the scheme stripped); "Someone
in this room" only when the call names no key at all.

**Ringing (CIRISServer 0.5.255; Eric, 2026-11-27).** Someone who joins a call in a room
with nobody else in it rings every other person in the room. While signed in to a node
that declares the feature `chat:call:ring`, the client holds `GET /v1/calls/events`.
A node without it (0.5.254) rings nobody, so the client offers no alert choice there
and holds no ring stream. A ring shows as a banner
over whatever screen is open, never a dialog (`card_call_incoming`,
`row_call_incoming_<room>`, with `video` or `voice`): "{who} is calling", Answer
(`btn_call_answer_<room>`, which opens this room's call and joins it at once, voice or
video as the caller asked) and Decline (`btn_call_decline_<room>`). Already in another
call, the banner says answering leaves it (`txt_call_incoming_leaves_current`), there is
no sound, and Decline tells the caller "busy". Otherwise the banner plays a two-tone ring
(440 and 480 Hz, 2 s on, 4 s off) through the call speaker. A ring that is answered on
another of the person's devices, cancelled or timed out leaves the banner by the node's
`call_ring_ended`. The caller sees each person rung (`row_call_rung_<person>`, with the
node's state): "Ringing {who}…", in another call, declined, can't be reached right now,
or their device couldn't take the call. While someone is still ringing, the 20-second
"hasn't reached anyone" line waits. Nobody answering is `txt_call_no_answer`
(`declined` or `timeout`), and it stays on the screen after the node ends the call at
45 s, which the node reports as `call_ended {ended: no_answer}` ("Nobody answered.").

**Whether it rings is the opener's choice (Eric, 2026-11-27; CIRISServer 0.5.255 `alert`).**
Before a call starts, `opt_call_alert` offers Ring them (`btn_call_alert_ring`), Let them
know (`btn_call_alert_notify`) and Just start (`btn_call_alert_open`), with one line saying
what the choice does (`txt_call_alert_says`). The node's default is picked to begin with:
a room of at most four people rings, a bigger one is told. Answering a ring or joining a
call already going alerts nobody, whatever is picked. Told rather than rung, the others
see a quieter notice, "{who} started a call", with Join and Not now
(`row_call_notice_<room>`, `btn_call_notice_join_<room>`, `btn_call_notice_dismiss_<room>`).
It has no sound, sends nothing back, and is put away after two minutes. The caller sees
"{who} was told". For a call the room was told of, or not told of, the 20-second "hasn't
reached anyone" line does not show: nobody is expected yet.

**Not built:** a receiver lowering an alert for themselves (ring to notify to nothing, per
room or per caller). That is local policy and needs nothing from the node.

**Limit:** it rings only while the app is running. Waking a backgrounded phone is
CIRISServer#24, where the wake carries nothing but "wake".

**Not built.** The participants list as its own element, receive quality per member
(`…/call/layers`), the two facts before joining, an active-speaker view, and saving
(`opt_call_save_mine` disabled, `txt_call_save_unavailable`, until CIRISPersist#1067).
Desktop brings its own echo cancellation, since Java Sound has none: a partitioned frequency-domain adaptive filter with Valin's double-talk step (the filter SpeexDSP and Mumble use), a per-bin residual-echo suppressor that never sends a bin louder than the microphone heard it, and a delay estimator that finds the speaker-to-microphone lag from the two energy envelopes (`EchoCanceller.kt`). The speaker is one line the app mixes, so the canceller knows exactly what was played. Measured on a simulated room (`EchoCancellerTest`): 41.5 dB of echo removed after 6 s, 26.4 dB by the third second, the near end kept at 0.85 of its amplitude while both talk. On the Linux runner's virtual device (`DesktopAudioLoopbackTest`) it must take 25 dB off. Not measured: real rooms, real laptop speakers, Bluetooth latency. Headphones still beat any canceller.

### 2.1 A call that can't connect says why

**Ruling (Eric, 2026-11-22, for the LTS calls cut, relayed by CIRISServer):** when the media
path to someone cannot be set up, the person is told the actual reason, not a silent
failure and not a generic leave. The facts are edge's: the token set frozen for 45.x in
edge 45.2.0 (`docs/calls_relay_tokens.md`; later 45.x only adds tokens, and an unknown one
is shown as the generic case). CIRISServer 0.5.254 forwards them on the frames socket (§3).
The event fires only when there is neither a direct leg nor a member relaying, and only
about people actually in the call.

| What happens | What the screen shows |
|---|---|
| No path to a member | A panel for that member (`row_call_path.<member>`, value = the cause): a headline naming them, then the relay clause, both networks, a port held on this router if there is one, and what the person can do. The member is **not** removed from the call; a leg can still come up |
| The same member again, with changed facts | The panel is replaced: the latest report per member stands |
| The path comes up | The panel goes; a short line says how (`row_call_path_restored.<member>`, value = `via`): "Connected to Ada through Ben." when another member relays it (`via: peer_relay`, `through` named from the node's `through_person` or the attendee map, else "another member"); every other path kind reads "directly", `direct_lan` as "over your local network". Re-sent when the relaying member changes |
| Edge says trying again could help (`retryable`) | **Try again** (`row_call_path__act.<member>`) leaves and rejoins, as a new stream. Never offered where edge says it cannot help |
| Rate-limited (`budget_refused`) | "Try again in {seconds} s." from `retry_after_s`, or "Try again shortly." when edge gives none |
| Details | The node's tokens, verbatim and untranslated (cause, `detail`, relay, both NAT reports axis by axis, each attempt with its counts), behind a Details toggle and in the call log |

**The sentences are built from translated parts, never from the node's English**
(`calls/MediaPathText.kt`, each key written out literally): one headline per cause, one
clause per relay value, one word per network class, one line of advice. A cause or class
this client does not know reads as the generic one ("Couldn't connect to {person}." /
"unknown"), with the raw token still under Details, so nothing is dropped silently.

**What the words may and may not claim:**

- **The other person's network is their own claim.** `peer_nat.source` is
  `self_reported`, on the peer's clock, so it reads "as they report it". With no claim
  it reads "The network type of {person} isn't known", never a guess.
- **A refusal is never worded as the person's choice.** Edge cannot tell a person's
  choice from their node's policy, so `refused_by_peer_policy` reads "Direct connections
  aren't accepted by the node of {person}" and `peer_unsupported` "their app doesn't
  support it". No sentence says "{person} isn't accepting direct calls".
- **`refused_by_policy` is the canonical's rule, and only the canonical's** (Eric,
  2026-11-22: "we are only denying relaying on canonicals"): "Calls aren't relayed through
  the CIRIS public servers", not "this node". "The CIRIS public servers" is the
  person-facing name for any canonical seat (glossary row, all 28 languages), never a
  family's canonical node. A member who can't reach another directly gets media through a
  third member; only when none could is there a panel, and `no_member_could_relay` says so
  ("…and no one else in the call could pass the connection along"), with `relay:
  none_available` as its second line. `peer_relay_in_use` is reserved and never on a
  failure, so it, and any standing this client does not know, adds no line.
- **Anonymous mode is the reason, not the network** (`anonymous_no_direct`): anonymous mode
  never connects directly, because a direct path reveals the address, so the panel gives
  no network advice.
- **Advice is about the side that blocks.** This network is symmetric or port-restricted:
  "Try a different network, for example Wi-Fi instead of mobile data." Only theirs: "The
  network of {person} blocks direct calls", with nothing to press. The open-a-port
  wizard is 0.6 work (`/v1/self/network/port-mapping` is refactor-cut), so the LTS
  never offers it. A held router mapping is said only when `router_mapping` is
  `held_*`, which is always `not_tried` on the LTS.
- `nat_undetermined` says plainly that this network's type couldn't be fully
  determined; `both_nats_random` says at once that a direct call isn't possible
  between these two networks.

**A setting that refuses calls** (edge 45.2.0). Anonymous mode (`call.anonymous_mode`) and
"Always hide when I talk" (`call.shaped_only`, the CSD-088 rung-3 option, named as the
person chose it; "shaped" never reaches the screen) refuse a join before anything starts.
Turning either on mid-call ends the call: `call_ended {ended, reason_id}`, then the socket
closes with the bare token, and the screen says what the join refusal says, with no
Rejoin. `ended: hung_up | revoked | expired` read as "you left", "you were removed" and
`call.end.expired`. The close that follows never blurs a stated reason to "lost".

**Relaying for others (Eric, 2026-11-22; per node, 2026-11-25).** Relay is meant on by
default on a desktop, a home node and a phone on Wi-Fi; a phone on metered or mobile data
does not relay unless the person turns it on. A device is a node, so the choice belongs to
**the node that carries the call** (`calls/RelayChoice.kt`, `RelayNode`): normally this
device's own, and another where the person switched the app to a different node or uses a
browser. Every loopback address is this device's one node; any other is kept by its address.

| The call runs on | What the client says |
|---|---|
| a phone's own node | always `relay`: the person's choice, else `true` where the network is **known** not to be metered or mobile, else `false`. A network not known yet, a choice not read yet, and a choice that could not be read are all `false` |
| any other node (a desktop's own, a home node, the node behind a browser) | `relay` only where the person chose for that node; else nothing, and the node decides (CIRISServer 0.5.254: never on a CIRIS public server; on elsewhere, except a phone's node). This device's network is not that node's and is not read |

The join waits up to 3 s for the stored choice; one that comes later is sent then. A phone
watches its network for the whole call, and a change is sent with
`POST /v1/chat/{room}/call/relay {relay}`, one request at a time, newest first. A request
that fails is repeated (2 s, doubling to 30 s) until the node answers, refuses, or the call
ends: a lost "off" must not leave a phone relaying over mobile data. A refusal is not
repeated. The switch (`row_call_relay__act.self`) reads "Help others in this call connect
through this device", or "…through the node that runs the call" where that is another; the
node's answer, not the ask, sets it, from the join answer's `relay` object on, and a
`serve_seat: true` answer removes it. While relaying for anyone, `relay_status.relaying_for`
(people, mapped by the node; `relaying_for_nodes` is diag) shows as "People connected
through this device: N" (`row_call_relay.self`), or through the node that runs the call.
Metered is per platform: Android's default network (cellular, or without
`NET_CAPABILITY_NOT_METERED`), iOS `NWPathMonitor` (`isExpensive`, `isConstrained`, or over
cellular); a desktop and a browser are never asked.

**The sent picture follows the source's size.** The camera's encoder opens at
640x480 and the share's at the size asked for; a frame of another size closes it and
opens one at that size, and that frame is a keyframe (`ResizingVideoEncoder`). A frame
that still will not encode is dropped, logged once, and never ends the stream. Found by
the call check's first run against 0.5.254 (run 45810495792): the runner's 320x180 test
pattern was refused by an encoder opened at 640x480, the exception ended the sending
loop, and no picture crossed on any desktop leg.

**A full call (CIRISServer 0.5.254).** A call carries at most `max_people` people
(four at 0.5.254; a room still seats more). A join into a full call is refused 409 `call.full` with `max_people` and
`people`; a join that made the call too big, learned in its first seconds, ends with
`call_ended {ended: call_full, reason_id: call.full, max_people, people}` and then a close
`call_full`, and the people already there stay. Both read the server's own sentence for `call.full`, "This call already has 4 people, the
most a call can have.": a server id's English equals what the server sends, so the cap
is in the text and a new cap is a new sentence. `state_call_refused` / `state_call_left`
carry `call.full` / `call_full`. Rejoin stays offered after the second: two who joined in
the same seconds can both be turned away. Not observed on a node yet; 0.5.254 was tagged 2026-11-26.

**Built (client 0.5.243), not observed on a node:** CIRISServer 0.5.254 and edge 45.2.0
are not released. The parser, the state and the sentence choice are read from the frozen
token set and the server's wire shapes (`MediaPathFailedTest`: 45.1.11's top-level form
and 0.5.254's `diag` form, a sparse event, latest per member, restore direct and through a
member, one sentence per cause, retry only where edge says, advice by side and none for
anonymous mode, the peer's claim, relay standings, Details, `relay_status`, `call_ended`
and the close after it, the end tokens, the switch's answer; `RelayChoiceTest`: whose node,
what is said to it, the mid-call network, the late, unread and tapped choice, the retry). The
Android and iOS network watches are compiled in CI and not observed on a device. A
node that never sends these events changes nothing: an unknown event type is skipped.

**CSD/5:** adopted below (§2.2), for the screen as it behaves on a CIRISServer 0.6
(edition 2) node. The ring banner is not in the model (§2.2, "What the model leaves out").

### 2.2 The screen as a function of its inputs (CSD/5)

The three blocks below are the call screen: what it holds, what it draws from that,
and what the person can do (`FSD/CSD5.md`, `FSD/CSD5_GUIDE.md`). `packaging/check_csd5.py`
derives every tag from them, walks every state they allow, and checks the thirteen laws
in each; `formal/csd5/CSD134.tla` is the same model. The card has no surface, so its
tags take the flow id `call`. Every `where:` below is **read from source**
(CIRISServer-06 `feat/0.6-calls` @ `070ac99e`); none was observed on a node, and no
flow drives a call yet.

**One write puts a row down.** On 0.6 every join that does not answer a ring opens
a new call (`opened` is true unless this node is answering, `src/call_routes.rs:621-637`)
and writes the opener's `chat:call:v1` row, sealed to the room
(`src/call_routes.rs:664-680`). That row is `chat:*` attest at the room's scope, and
CC's cell for it is `confirm: if_widens` with `widens: by_scope`. At the pinned commit
(`packaging/model/PIN.tsv`) `by_scope` is read from where the row is entered: a row
placed at the scope of the surface it is entered on does not widen (the table's
`widens_when`, CC 4.5.13; L6). The call screen is opened from the room and names it,
and the row goes to that room, so the write says `scope: community` and
`entered_at: community`, it does not widen, and it takes one step. So Voice, Video and
both Rejoins send the join themselves, with no sheet, as the Kotlin does. What each
keeps is L12: the kind of call and how the room is alerted are drawn at the press.
A Rejoin sends both again and the Kotlin draws neither on the button (`csd:code_gaps`,
`rejoin-alert-undrawn`). The scope is written `community`: which circle a private room
is has no ruling, and the gate compares circles, so that the row lands in the room the
screen names is this card's claim. Leave, share and stop sharing put no row down ("End
and leave are not rows", `FSD/SERVER_0_6_REV7_CALLS.md` §2) and take one step.

**The join is an ordinary one-step write, not a write in flight** (CIRISConstitution,
2026-12-02; §2.3). It names no `observed_by`: the read asked after it, `call`, says
what the session is doing, and the opener's row itself shows in the room's transcript,
which is CSD-091's read.

**The join is sent at the microphone grant, not at the press.** Voice or Video is the
press that causes it, and what is sent (the kind, the alert) is drawn at that press
(L12: what is sent is drawn at the press that causes it). The system's permission
prompt is the system's step in between, and the join goes out when it is granted.

```yaml csd:inputs
context: [window]
local:
  # Where the flow is: the room it starts from (CSD-091) or this screen.
  screen:   {type: enum, values: [room, call]}
  kind:     {type: enum, values: [voice, video], lives_while: "screen = call"}
  # The opener's choice (CIRISServer `alert`, src/call_ring.rs:100-131). The node's
  # default is ring for a room of at most four, else notify; the model starts at ring.
  alert:    {type: enum, values: [ring, notify, open], lives_while: "screen = call"}
  licence:  {type: bool, lives_while: "screen = call"}
  shared:   {type: enum, values: [none, live, refused, not_known, stop_unconfirmed], lives_while: video_ok}
  # A leave the node did not answer: this device is out (its socket is closed); only the node's record is unknown.
  choosing: {type: bool, lives_while: "video_ok and shared != live"}
  # The room's chat shown with the call (§2.3). The model starts it closed; a wide window starts it open.
  chat_open: {type: bool, lives_while: in_call}
  # A leave the node did not answer or refused: this device is out (its socket is closed); only the node's record is unknown. Leave is local first (CallSession.leave closes the socket and sets Left before the node answers): `left_here` is that Left, and the call's own answers are dropped with it. `left_unconfirmed` is the node's missing answer to the DELETE, drawn under the Left line; a join clears both (a Rejoin).
  left_here: {type: bool, lives_while: ready_dev}
  left_unconfirmed: {type: bool, lives_while: left_here}
reads:
  # GET /v1/chat/{room}/call, its `reach`: one row per other voice on the room's
  # roster, `reach_state` live|unknown, `last_heard_ms_ago` null (src/call_routes.rs:1025-1048).
  reach:
    of: []
    carries:
      members: {type: bool}
  # The same GET asked again inside a call, after a leave or a share write got no answer
  # (CallViewModel `reread`, CallSession.kt CallShare). The call screen draws nothing from it
  # (ReachLines is the pre-call branch only), so it carries no values: the lines the failed
  # write left stay until the person acts again, whatever it answers.
  reach_recheck:
    of: []
    via: {verb: GET, path: "/v1/chat/{community_id}/call"}
  # Not the node: this device's answer to the permission prompt and what its
  # hardware can do (`callPermissionStep`, platform/CallMedia.kt). One limit at a time.
  access:
    of: [kind]
    carries:
      step:   {type: enum, values: [mic_denied, no_device, ready]}
      device: {type: enum, values: [full, audio_only, no_share, lacks_audio, lacks_video]}
    where:
      - "access.step = ready or access.device = full"
  # POST /v1/chat/{room}/call, then WS …/call/frames: the join's answer and what the
  # socket has said since. Events that only add a line are one enum, `line`.
  call:
    of: [kind, alert]
    carries:
      phase:     {type: enum, values: [refused, in_call, left]}
      # 409 `call_room_has_no_key` for a public room (src/call_routes.rs:507-514, 313-318);
      # every other refusal is a `call.*` id with its sentence (src/call_routes.rs:276-340).
      refusal:   {type: enum, values: [none, no_key, other]}
      # `call_ended {ended, reason_id}` then the close (src/call_routes.rs:1669-1690);
      # `no_answer` is the node's own end at 45 s (src/call_routes.rs:114-117, src/call_ring.rs:753-758).
      left:      {type: enum, values: [none, rejoinable, final, no_answer]}
      # `ringing` / `notified` members are ringing|unreachable, then declined|busy after a
      # decline (src/call_ring.rs:640-681, 700-712, 576-597); `refused` and `in_call` are
      # not member states on 0.6.
      rung:      {type: enum, values: [none, ringing, notified, declined, unreachable]}
      # `no_answer {why: declined|timeout}` (src/call_ring.rs:740-758).
      no_answer: {type: enum, values: [none, declined, timeout]}
      # Another person in the call: `in_call` (src/call_routes.rs:1657-1666), `attendee_joined` (563).
      tiles:     {type: bool}
      # stranded (src/call_routes.rs:908-910); video_limited = `video_allowed {allowed: false}`
      # (1646-1655); picture = a decoded frame; departed = `attendee_left` (868, 902);
      # h264_needed = a member's frames are H.264 and this device has no decoder.
      # path_failed, path_restored, relaying_for and paused are sent only by a 0.5.x node
      # (no `edition` member): 0.6 has no emitter for media_path_failed, media_path_restored,
      # relay_status or video_paused (FSD/SERVER_0_6_REV7_CALLS.md §3), and its join answer
      # says `relaying_for: 0` (src/call_routes.rs:916-940). They stay in the model because
      # the client still serves 0.5.x nodes.
      line:      {type: enum, values: [none, stranded, video_limited, picture, departed, h264_needed,
                                       path_failed, path_restored, relaying_for, paused]}
    where:
      - "call.phase = refused or call.refusal = none"
      - "call.phase != refused or call.refusal != none"
      - "call.phase = left or call.left = none"
      - "call.phase != left or call.left != none"
      - "call.phase = in_call or (call.rung = none and not call.tiles and call.line = none)"
      - "call.phase != refused or call.no_answer = none"
      # `no_answer {why: declined}` only once every target declined or was busy (src/call_ring.rs:742-750).
      - "call.phase != in_call or call.no_answer != declined or call.rung = declined"
      - "call.line != paused or call.tiles"
  # Cisco's OpenH264 download on a desktop (calls/media H264Download): not the node.
  h264:
    of: []
    carries:
      got: {type: enum, values: [loaded, check_failed, load_failed]}
writes:
  # The opener's join: a new call and its `chat:call:v1` row, sealed to the room
  # (src/call_routes.rs:578-680). Rejoin sends the same kind and alert.
  # Entered on the room's own surface, at the room's scope: it does not widen, so one step (L6).
  open_call:   {sends: [kind, alert], row: {family: "chat:*", verb: attest, scope: community}, entered_at: community, confirm: false}
  # DELETE …/call: no row; `{left: not_in_call}` when there is no call (src/call_routes.rs:1394-1415).
  # Not a stop: withdrawing one's own membership of the call, one step by its cell.
  leave:       {via: {verb: DELETE, path: "/v1/chat/{community_id}/call"}, sends: [], row: null, confirm: false, observed_by: reach_recheck}
  # POST / DELETE …/call/share: a track, no row; refused while the call carries no video (src/call_routes.rs:1750-1828).
  share_start: {via: {verb: POST, path: "/v1/chat/{community_id}/call/share"}, sends: [], row: null, confirm: false, observed_by: reach_recheck}
  # A late stop keeps the person's screen, and what it shows, exposed: one step wherever it is drawn (CC 4.5.13).
  share_stop:  {via: {verb: DELETE, path: "/v1/chat/{community_id}/call/share"}, sends: [], row: null, confirm: false, observed_by: reach_recheck, delay_harms: true}
defs:
  on_screen: "screen = call"
  ready_dev: "screen = call and access = ok and access.step = ready"
  in_call:   "ready_dev and call = ok and call.phase = in_call and not left_here"
  video_ok:  "in_call and call.line != video_limited"
```

`access` and `h264` are reads of the device and of Cisco's server, not of the node:
CSD/5 has no other input that an answer can fill. `access` answering `failed` is in
the model because every read can fail; the platform's prompt has no such branch, and
the Kotlin stays at `call_asking`.

```yaml csd:view
flow: call
source:
  - client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CallScreen.kt
instances:
  - {id: screen, primitive: CardShell, present: on_screen, was: call_screen}
  # The room's own chat screen (CSD-091) for the call's room: beside the call on a wide window,
  # over it on a compact one (the tag's value says which). Its contents are CSD-091's.
  - {id: chat, primitive: CardShell, present: "in_call and chat_open"}
  - id: access
    primitive: StateBlock
    of: access
    present: on_screen
    states:
      idle:             "access = idle"
      loading:          "access = pending"
      error:            "access = failed"
      refused:          "access = ok and access.step = mic_denied"
      not_on_this_node: "access = ok and access.step = no_device"
      populated:        "access = ok and access.step = ready"
    was: {loading: call_asking, refused: call_microphone_denied, not_on_this_node: call_unavailable, populated: call_ready}
  - {id: audio_only, primitive: FieldRow, of: access, present: "ready_dev and access.device = audio_only", was: call_audio_only}
  - {id: audio_unavailable, primitive: FieldRow, of: access, present: "in_call and access.device = lacks_audio"}
  - {id: video_unavailable, primitive: FieldRow, of: access, present: "in_call and access.device = lacks_video"}
  - {id: reach, primitive: ItemRow, of: reach, per: person, present: "screen = call and access = idle and reach = ok and reach.members", was: "row_call_reach_${m.person}"}
  - id: alert
    primitive: Choice
    var: alert
    present: "screen = call and access = idle and call = idle"
    was: [opt_call_alert, "btn_call_alert_${a.wire}"]
  - {id: alert_says, primitive: FieldRow, present: "screen = call and access = idle and call = idle"}

  - id: join
    primitive: StateBlock
    of: call
    present: ready_dev
    states:
      loading:   "call = pending"
      error:     "call = failed"
      refused:   "call = ok and call.phase = refused"
      ended:     "left_here or (call = ok and call.phase = left)"
      empty:     "call = ok and call.phase = in_call and not left_here and not call.tiles"
      populated: "call = ok and call.phase = in_call and not left_here and call.tiles"
    was: {loading: state_call_connecting, error: call_not_connecting, refused: state_call_refused, ended: state_call_left, empty: state_call_alone}
  - {id: no_answer, primitive: FieldRow, of: call, present: "ready_dev and call = ok and call.no_answer != none and (call.phase = in_call or call.left != no_answer)"}
  - {id: connecting, primitive: FieldRow, of: call, present: in_call, was: [txt_call_connecting, txt_call_not_reached], was_why: "one line in the call, before the node says ready: the code draws it as \"Connecting\u2026\" and, after 20 s with no ready and no path failure, as \"has not reached anyone\", under two tags; the model keeps the one fact both say, that a call not yet connected says so, and holds neither the ready event nor the timer"}
  - {id: stranded, primitive: FieldRow, of: call, present: "in_call and call.line = stranded"}
  - {id: video_limited, primitive: FieldRow, of: call, present: "in_call and call.line = video_limited"}
  - {id: h264_needed, primitive: FieldRow, of: call, present: "in_call and call.line = h264_needed"}
  - {id: tiles, primitive: CardShell, of: call, present: in_call}
  - {id: tile, primitive: ItemRow, of: call, per: member, present: "in_call and call.tiles", was: row_call_tile_}
  - {id: tile_paused, primitive: FieldRow, of: call, per: member, present: "in_call and call.line = paused", was: txt_call_tile_paused_}
  - {id: rung, primitive: ItemRow, of: call, per: person, present: "in_call and call.rung != none", was: row_call_rung_$person}
  - {id: departed, primitive: ItemRow, of: call, per: member, present: "in_call and call.line = departed", was: row_call_departed_$member}
  - {id: path, primitive: ItemRow, of: call, per: member, slots: [act], present: "in_call and call.line = path_failed", was: {root: row_call_path.$m, act: row_call_path__act.$m}}
  - {id: path_restored, primitive: ItemRow, of: call, per: member, present: "in_call and call.line = path_restored", was: row_call_path_restored.$member}
  - {id: relay, primitive: ItemRow, of: call, per: node, slots: [act], present: in_call, was: {root: row_call_relay.self, act: row_call_relay__act.self}}
  - id: self
    primitive: Media
    per: stream
    was: media_call_self
    present: "in_call and kind = video and access.device in [full, no_share, lacks_audio]"
    alt: mobile.call_you
    ai_disclosure: "this device's own camera, never generated (CC 3.4.14); the Kotlin draws none (code gap media-no-disclosure)"
  - id: picture
    primitive: Media
    of: call
    per: stream
    present: "in_call and call.line = picture"
    alt: "the publisher's name from contacts, or mobile.call_someones_screen for a share"
    ai_disclosure: "a member's camera or screen, never generated (CC 3.4.14); the Kotlin draws none (code gap media-no-disclosure)"
    was: media_call_video_$stream
  - {id: sharing, primitive: FieldRow, present: "video_ok and shared = live"}
  - {id: share_not_known, primitive: FieldRow, present: "video_ok and shared = not_known", was: txt_call_share_not_known}
  - {id: share_stop_unconfirmed, primitive: FieldRow, present: "video_ok and shared = stop_unconfirmed", was: txt_call_share_stop_unconfirmed}
  - {id: left_unconfirmed, primitive: FieldRow, present: "left_here and left_unconfirmed", was: txt_call_left_unconfirmed}
  - {id: share_refused, primitive: FieldRow, present: "video_ok and shared = refused"}
  - {id: share_unavailable_here, primitive: FieldRow, present: "video_ok and shared != live and access.device = no_share"}
  - {id: controls, primitive: CardShell, present: in_call}

  - {id: save_state, primitive: FieldRow, present: on_screen}
  # Saving waits on CIRISPersist#1067. The Kotlin draws a Save button that is never
  # enabled (opt_call_save_mine); a control that can never act is L9's dead control,
  # so the card draws only the line (code gap save-dead-control).
  - {id: save_unavailable, primitive: FieldRow, present: on_screen, was: [txt_call_save_unavailable, opt_call_save_mine], was_why: "saving a call is not built: the code draws the save choice disabled beside the line saying it is unavailable, and the model keeps the one fact both say, that saving is not offered"}

  - id: h264
    primitive: StateBlock
    of: h264
    present: on_screen
    states:
      idle:      "h264 = idle"
      loading:   "h264 = pending"
      error:     "h264 = failed"
      populated: "h264 = ok and h264.got = loaded"
      refused:   "h264 = ok and h264.got in [check_failed, load_failed]"
    was: card_call_h264
  - {id: h264_state, primitive: FieldRow, present: on_screen}
  - {id: h264_attribution, primitive: FieldRow, present: on_screen}
  - {id: h264_licence, primitive: FieldRow, present: "screen = call and licence"}
```

```yaml csd:acts
acts:
  # The room's Call action, drawn by CSD-091 as `btn_chat_call` (ChatScreen.kt).
  - {id: open, present: "screen = room", effect: [{set: {screen: call}}, {ask: reach}]}
  - id: back
    present: "screen = call and window = wide and not in_call and not left_here"
    effect: [{drop: [access, call, reach, reach_recheck]}, {set: {screen: room}}]
  # In a call, back is Leave: onBack goes to the room, the call screen leaves composition and
  # `callVm.close()` runs `leave()` (code gap call-ends-on-leaving-screen), local first, then the node is told.
  - id: back_in_call
    present: "in_call and window = wide"
    effect:
      - set: {left_here: true}
      - issue: leave
        on_ok:      [{drop: [access, call, reach, reach_recheck]}, {set: {screen: room}}]
        on_refused: [{set: {left_unconfirmed: true}}, {ask: reach_recheck}]
        on_fail:    [{set: {left_unconfirmed: true}}, {ask: reach_recheck}]
  # Voice and Video say their kind themselves; the alert is the Choice beside them (L12).
  - id: voice
    present: "screen = call and access = idle and call = idle"
    shows: [kind]
    effect:
      - set: {kind: voice}
      - drop: [reach]
      - ask: access
      - issue: open_call
        on_ok:      [{ask: call}]
        on_refused: [{ask: call}]
        on_fail:    [{ask: call}]
  - id: video
    present: "screen = call and access = idle and call = idle"
    shows: [kind]
    effect:
      - set: {kind: video}
      - drop: [reach]
      - ask: access
      - issue: open_call
        on_ok:      [{ask: call}]
        on_refused: [{ask: call}]
        on_fail:    [{ask: call}]
  - {id: try_again, present: "screen = call and access = ok and access.step = mic_denied", effect: [{drop: [access, call]}, {ask: reach}]}
  # A Rejoin sends the same kind and alert again, and states both at the press (L12).
  - id: rejoin
    present: "ready_dev and ((call = ok and call.phase = left and call.left != final) or left_here)"
    shows: [kind, alert]
    effect:
      - set: {left_here: false}
      - issue: open_call
        on_ok:      [{ask: call}]
        on_refused: [{ask: call}]
        on_fail:    [{ask: call}]
  - id: rejoin_stranded
    present: "in_call and call.line = stranded"
    shows: [kind, alert]
    effect:
      - set: {left_here: false}
      - issue: open_call
        on_ok:      [{ask: call}]
        on_refused: [{ask: call}]
        on_fail:    [{ask: call}]
  # Local and immediate: nothing goes to the node (§2, the controls table).
  - {id: camera, present: "in_call and access.device != lacks_video", effect: []}
  - {id: mute, present: in_call, effect: []}
  # Chat, or Close while the pane is open (mobile.call_chat / mobile.common_close). Local: nothing goes to the node.
  - {id: chat, present: in_call, effect: [{toggle: chat_open}]}
  - id: leave
    present: in_call
    effect:
      - set: {left_here: true}
      - issue: leave
        on_ok:      [{drop: [access, call, reach, reach_recheck]}, {set: {screen: room}}]
        on_refused: [{set: {left_unconfirmed: true}}, {ask: reach_recheck}]
        on_fail:    [{set: {left_unconfirmed: true}}, {ask: reach_recheck}]
  - {id: share, present: "video_ok and shared != live and access.device != no_share", effect: [{set: {choosing: true}}]}
  - id: share_pick
    per: source
    present: "video_ok and shared != live and choosing"
    effect:
      - set: {choosing: false}
      - issue: share_start
        on_ok:      [{set: {shared: live}}]
        on_refused: [{set: {shared: refused}}]
        on_fail:    [{set: {shared: not_known}}, {ask: reach_recheck}]
    was: "btn_call_share_pick_${c.id}"
  - id: share_stop
    present: "video_ok and shared = live"
    effect:
      - issue: share_stop
        on_ok:      [{set: {shared: none}}]
        on_refused: [{set: {shared: stop_unconfirmed}}, {ask: reach_recheck}]
        on_fail:    [{set: {shared: stop_unconfirmed}}, {ask: reach_recheck}]
  - {id: h264_on, present: "screen = call and h264 != pending and not (h264 = ok and h264.got = loaded)", effect: [{ask: h264}]}
  - {id: h264_off, present: "screen = call and h264 = ok and h264.got in [loaded, load_failed]", effect: [{drop: [h264]}]}
  - {id: h264_licence, present: on_screen, effect: [{toggle: licence}]}
```

**What the model leaves out, and why.**

* **The ring banner** (`IncomingCallBanner.kt`: `card_call_incoming`, Answer, Decline,
  the notice). It is drawn from `GET /v1/calls/events`, which the app holds from
  sign-in, and every CSD/5 read starts `idle` until a press asks it, so a stream that
  is already open cannot be written. Its 0.6 facts are in §3. Answering, which joins
  the caller's call and writes no row (`opened` is false, `src/call_routes.rs:621-628`),
  is therefore not modelled either.
* **Order at the press.** In the model Voice or Video asks for the microphone and
  sends the join together. The screen sends the join once the microphone is granted
  (stated above; the grant is the system's step in between). Try again
  drops the call, so a join the model sent under a refused microphone is not drawn.
  Rejoin from a stranded call is one join in the model; the Kotlin leaves, then joins.
* **Time and the platform.** "Connecting…" and "hasn't reached anyone" (`txt_call_connecting`,
  `txt_call_not_reached`) turn on a 20 s timer and are chosen at run time from two
  tags and share the one `connecting` instance; the model holds neither the `ready` event nor the timer, so it draws the line without its two wordings. The model is the desktop
  screen: on a phone `card_call_h264` is absent and Share opens the system's picker
  (no `share_pick`), and on a compact window the system's back does what `back` does.
  The H.264 library is modelled as absent when the screen opens.
* **Back in a call is Leave.** `onBack` only goes to the room (`CIRISApp.kt`, `currentScreen = call.room`); the call screen then leaves composition and `DisposableEffect(callVm) { onDispose { callVm?.close() } }` (`CIRISApp.kt:4667`) runs `close()`, which runs `leave()`, local first. `back_in_call` models that; plain `back` is the pre-call exit. The "left, not confirmed" line is drawn on the call screen, which back has already left, so after back the code shows it nowhere.
* **The relay switch's press** (`row_call_relay__act.self`, `POST …/call/relay`, no row).
  Its tag is the row's `act` slot, and an ItemRow slot is not an Action the model can
  press. On 0.6 the answer is `relaying` as asked and `relaying_for: 0`
  (`src/call_routes.rs:1429-1457`), so the count line never shows. The 0.5.x path
  panel's Try again (`row_call_path__act`) is the same case.
* **Mute and camera** change only what this device sends, so they hold no state here
  and their label is not a tag.
* **Inside the chat pane.** `card_call_chat` is modelled as one card that Chat opens and
  closes. What is in it is CSD-091's screen and CSD-091's model, not this one. The model
  starts the pane closed; a wide window starts it open, which only reaches the same states
  one press sooner. Whether it is beside or over the call is the tag's value, a matter of
  layout (`CSD5.md` §6).


### 2.3 The call and the rest of the app: chat beside it, and moving between rooms

**Status:** design, decided in outline by Eric (2026-12-02: "the text/file chat accessible
in the call screen"; "all your rooms you can jump around to"). The chat with the call is
built (2026-12-02): `csd:view` has `chat`, `csd:acts` has `chat`, and the model (§2.2)
walks them. The call bar and the room list are not built. Each of those is a
`csd:code_gaps` entry below, and `csd:view`, `csd:acts` and the model gain their instances
in the commit that builds them.

**The one rule everything here follows.** A call is never out of sight. While this device
is in a call, something on screen says so, on every screen: which room, who is in it,
whether the microphone and camera are on, and Leave. This keeps the promise "a call never
runs on unseen" and drops the stricter reading of it, that the call needs the whole screen.

**What a person can count on.**

| | |
|---|---|
| One call at a time | A device is in at most one call. A call belongs to one room |
| Looking is not joining | Opening a room never joins its call. A room with a live call says how many are in it and offers Join. Nothing connects a microphone until the person presses Join, Voice or Video |
| The room's chat is with the call | In a call, that room's messages and files are one press away and the call keeps running: beside the call on a wide window, over it on a phone |
| You can go anywhere | Any other room, People, Files: the call goes with you as the call bar. Pressing the bar's room name comes back to the call |
| The bar is the call | The call bar shows the room, the number of people, and three controls with words on them: Mute, Camera, Leave. It is on every screen while in a call and cannot be dismissed without leaving |
| A second call asks first | Join in another room while in a call says "Leave the call in <room> and join this one?" Nothing is left until the person answers |
| The background still ends it | The app going to the background leaves the call, as in §2. The bar is for moving inside the app, not for a call that runs with the app closed |

**Layout.**

* **Wide window, three parts:** rooms on the left, the open room's chat in the middle, the
  call on the right. Choosing a room on the left changes the middle only. When the open
  room is the call's room, the middle is that room's chat. What is built today is two of
  the three parts: the call, and its room's chat beside it, 420 dp wide. The list of rooms
  on the left is not built.
* **Phone, one part at a time:** the call bar sits above the bottom navigation on every
  screen. The call screen has Chat in its controls; the chat opens over the call and Close
  returns to it.

**The room list while in a call.** One list, not a tree. The room this device is in a call
with is first and marked. Then rooms with a live call, each with its count and Join. Then
the rest by newest message, each with its unread count. There are no separate "voice"
rooms: every private room has one chat and may have one call.

**Why not copy the usual group-chat layout.** In the common layout a person is "in voice"
in a channel that is a different thing from the text channel beside it, the indicator that
they are connected is small and in a corner, and looking at a channel and being heard in
it are easy to mix up. Here a room is one thing; being in a call is a bar across the
screen with the room's name on it; and joining is always a button the person pressed.

**What is built.** `CallScreen.kt` takes the room's chat as a slot, and `CIRISApp.kt`
fills it with `ChatScreen` (CSD-091) for the call's room.

* **`btn_call_chat`** is in the call's controls, between Mute and Leave, while this device
  is in the call. It reads Chat (`mobile.call_chat`), and Close (`mobile.common_close`)
  while the pane is shown. Each press opens or closes the pane.
* **`card_call_chat`** is the pane. On a wide window it is beside the call and open from
  the start; the tag's value is `beside`. On a compact window it is closed until Chat is
  pressed and then covers the call; the tag's value is `over`. The chat's own back closes
  the pane and does not leave the call.
* **The call keeps running.** The call's tiles stay composed under or beside the pane, so
  opening the chat never rejoins.
* **Inside the pane** the chat is the whole of CSD-091's screen, messages and files, with
  two things taken out: it has no Call button (`btn_chat_call`), and no jump to
  Moderation. Both would leave the call screen, which today ends the call
  (`call-ends-on-leaving-screen`). They come back with the call bar.
* **Before the call is joined** (asking for the microphone, connecting, refused, left)
  there is no pane and no Chat button.

The routes the pane calls are CSD-091's, CSD-007's and CSD-005's; §3 lists them. Read
from source; no flow drives the pane yet, and it was not observed on a node.

**Rows.** None of this writes a row. Moving between rooms, opening the chat and showing the
bar are local. Leaving one call to join another is an exit followed by a join: the join is
confirmed or not exactly as §2.2 says for any join.

**Open, with who decides.**

| Question | Who |
|---|---|
| Camera while the person is on another screen: keep sending with the bar saying "Camera on" (recommended: the others do not lose the picture, and the bar is the notice), or stop it until they come back | Eric |
| A small moving picture of the call on other screens (wide windows), or the bar only (recommended for v1: bar only) | Eric |
| Whether the bar follows the person out of the room's circle (into Just me, Files, Settings) or only across rooms (recommended: everywhere, or the rule above has an exception) | Eric |

**Agreed with CIRISServer (2026-12-02), from its 0.6 code.**

* **Live calls per room: 0.6: pending (CIRISServer).** Today the only signal is the opener's
  `chat:call:v1` row, counted live for 60 s by a node not in the call, with no count; the
  list is not built on polling it. The shape the server will add, and this card is written
  against: each `GET /v1/communities` entry gains
  `"call": null | {live, video, opened_by, since_ms, people, joined_here}`, and
  `GET /v1/calls/events` gains `call_live {room, video, people}` and `call_over {room}` for
  every room the owner is in. `people` is null until the nodes in a call keep a presence
  row; while it is null the room says a call is live and gives no number (L4).
* **A second call** is leave then join; a moment in no call is fine. Join in B while still
  joined in A answers 409 `call.already_in_a_call`, so the client leaves A first and shows
  that refusal in words if it ever arrives. Join in A while in A answers 200 with
  `already_joined: true`.
* **Chat in a call** takes the same road as outside one, with the same interim 1 MiB file
  limit. Chat and media share the device's sending budget, so a file sent in a call can
  make the video drop for a moment; the screen does not hide that.
* **Call stats** are posted every 5 s while joined, whatever screen is showing.

**Agreed with CIRISConstitution (2026-12-02).** The bar and the room list are navigation
and write no rows. Leaving a call is an exit, one step. Joining a room's call from a
surface that names that room is not a widening (CC 4.5.13: a row widens relative to
where the person enters it), so it is one step. The pinned table reads it so
(`packaging/model/PIN.tsv`), and §2.2 sends the join from Voice, Video and Rejoin with
no sheet. What every join keeps is L12: the room, and what will be published
(microphone, camera), are drawn at the press.

**A call join is not a write in flight, and draft 4 does not mean it to be**
(CIRISConstitution, 2026-12-02). A write is in flight only until its answer. A session
that goes on after the answer is not a write. So:

* The join is an ordinary one-step write (§2.2), followed by the read `call` for what
  the session says.
* Leaving is an exit of the card, not a Stop (L13). Back and Leave work at any time,
  connecting or connected.
* **What leaving leaves:** the opener's `chat:call:v1` row stays. End and leave are
  not rows (`FSD/SERVER_0_6_REV7_CALLS.md` §2), so nothing withdraws it.
* The join is sent at the microphone grant, not at the press (§2.2).

**Open, for after the cut; owner CIRISConstitution:** a write whose life outlasts its
answer, and a write's answer carrying members that the screen branches on (which
refusal a join got is drawn from the read `call` today).

## 3. Contracts (who)

| value | endpoint | owner | state |
|---|---|---|---|
| join, publish, frames, layer policy, leave | `Edge::join_call` and its PyO3 twins | CIRISEdge | **live** at the v44 candidate; live and unkept only. 2-person calls verified (300/300 frames each way, p50 8–13 ms, direct legs) |
| is a call live, before joining | `GET /v1/chat/{room}/call` → `{live, attendees[], my_state, frame_budget_bytes, service_tier, save_state, room_may_keep: {allowed, says}, visible_to_watcher: {visible, says}}` | CIRISServer | **agreed for 0.5.246** (CIRISServer#859). `live` = a `chat:call:v1` row seen within 60 s, re-issued while attending. Both facts are present before join; each `says` is a `call.*` id with English, localized like the refusals. 0.6.0 carries no stream list here (CIRISServer): streams come from `stream_added` |
| join | `POST /v1/chat/{room}/call {video, relay?, default_layer?}` → `{call_id, stream_id, epoch, frame_budget_bytes, service_tier, attendees[], legs[]}`; refusals `call.not_a_member`, `call.anonymous_mode`, `call.privacy_rung`, `call.room_locked`, `call.keep_refused` (the call goes on unkept), `call.plumbing` | CIRISServer | **agreed for 0.5.246**; the person's signer goes to `join_call_as` |
| leave | `DELETE /v1/chat/{room}/call` | CIRISServer | **agreed for 0.5.246** |
| an encoded frame in and out | `WS /v1/chat/{room}/call/frames` v1. One binary message is one frame, integers big-endian. Out: `ver u8 (=1) \| codec_id u8 \| spatial u8 \| temporal u8 \| quality u8 \| payload`. In: `ver u8 (=1) \| codec_id u8 \| spatial u8 \| temporal u8 \| quality u8 \| pub_len u16 \| publisher (UTF-8 key_id) \| stream_id [32] \| epoch u64 \| chunk_seq u64 \| payload`. A payload over `frame_budget_bytes` is refused by event, never cut. Text events, one JSON object each, members as key ids only (never display names): `attendee_joined {member, stream_id}`, `attendee_left {member, stream_id}`, `epoch_rolled {epoch}`, `tier_changed {tier}`, `video_paused {member, reason}`, `keep_refused {reason_id}`, `publish_refused {reason, budget?}` | CIRISServer | **agreed for 0.5.246**. Golden vectors at CIRISServer `tests/vectors/call_frames_v1.json`, pinned on both sides; a `ver` other than 1 is refused by name |
| what this device receives from one member | `POST /v1/chat/{room}/call/layers {member: key_id, policy: {max_spatial, max_temporal, max_quality} \| "audio_only"}` → Edge's `ReceiverLayerPolicy` | CIRISServer | **agreed for 0.5.246**. Applied on this node's leg only; nothing goes to the member or anyone else |
| this device shares a screen or a window | `POST /v1/chat/{room}/call/share` → `{stream_id, frames_ticket, frame_budget_bytes}`; the sharer's frames go on `WS …/call/share/frames` (above) | CIRISServer · CIRISEdge 45.1 | **agreed for 0.5.246**. A node without it answers 404 or 405: not available, by name |
| this device stops sharing | `DELETE /v1/chat/{room}/call/share` | CIRISServer · CIRISEdge 45.1 | **agreed for 0.5.246**. This device stops sending first; no answer is said as "not confirmed", never as the node having recorded it. With nothing live, 0.6.0 answers 200 `{stopped: null, already_stopped: true}` (an earlier 0.6 wheel: 409 `call.no_share`); both are stopped |
| call stats, every 5 s while joined | `POST /v1/chat/{room}/call/stats` | CIRISServer | the node's log only; a 404 or 405 stops the posts for that call; any other failure costs a log line |
| the Call action exists at all | capability `chat:call` on the node's served capabilities, once the routes exist | CIRISServer | **agreed for 0.5.246**; the client already gates on it |
| who is here | the attendee list and its events, above | CIRISServer | **agreed for 0.5.246** |
| seating a third member | `GET /v1/self/decisions?circle=`, `POST /v1/self/decisions/{id}/answer`, kind `quorum_cosign` first | CIRISServer | **proposed for 0.5.246**. Without it a third invitee accepts and is never seated; the item belongs to CSD-106 and the served queue (CC 4.5.13) · **0.6: not in 0.6.0** (CIRISServer, 2026-12-05): 501 `self.decisions_not_in_0_6` on the next wheel; a room's queue is `GET /v1/chat/{room}/pending` with `POST /v1/chat/{room}/pending/{attestation_id}/voice` (CSD-106 R7, R8) |
| a call is live in this room, N in it | `join_call` writes this attendee's `chat:call:v1` row at room scope, and the server folds those rows | CIRISEdge **live**; CIRISServer **missing** | the Call action becomes Join. A leaver's row stands and no row marks the end, so "live" needs a server rule (§6) |
| waking a closed app | push-to-wake on that row, content-free | CIRISServer#859 | **missing**: until then a person with the app closed sees nothing |
| keeping a stream | `CallOptions::keep = Kept` | CIRISEdge · CIRISPersist#1067 | **refused by name** today; #1068, #1069 also wait |
| the save choice item, and whether this room forbids keeping | the room's policy row | CIRISServer | **missing** |
| capture, encode, decode, render | platform code in the client (§2, Built) | CIRISClient | **built** on Android, iOS, desktop and web; no call between two real devices has been run |
| video only for two people | `video_allowed`, `video_max_people` on the join answer and the `video_allowed` event; `publish_refused {reason: call.video_two_people_only}` | CIRISServer | **live** on release/0.5.246 (`fe0a93ec`); lifted at Edge 45.1 |
| why a member can't be reached directly | frames socket text events: `media_path_failed {member, person, cause, reason_id: call.media_path_failed.<cause>, retryable, retry_after_s, relay, relay_reason_id: call.relay_standing.<relay>, diag: {detail, tried: [{kind, outcome, attempts, elapsed_ms, knocks_sent, sockets}], local_nat: NatReport, peer_nat: {report: NatReport, source: self_reported} \| null}}` (45.1.11's top-level diagnostics are still read); `media_path_restored {member, person, via: <path_kind>, direct, through: <node key id> \| null, through_person}`. `cause` ∈ both_nats_random, punch_no_answer, punch_one_way, nat_undetermined, no_facilitator, refused_by_peer_policy, peer_unsupported, budget_refused, not_trusted, no_member_could_relay, anonymous_no_direct, other. `relay` ∈ none_available, refused_by_policy, peer_relay_in_use (reserved). NatReport: RFC 4787 axes plus `legacy_class` ∈ open, full_cone, restricted, port_restricted, symmetric, unknown | CIRISEdge 45.2.0 · CIRISServer 0.5.254 | **frozen for 45.x by edge** (`docs/calls_relay_tokens.md`, release/45.2.0 @60218cf), **not released**; the wire shapes are the server session's (2026-11-23), its vectors in `tests/vectors/call_frames_v1.json` not yet landed |
| relaying for others | `POST …/call {video?, relay?}` (omitted: the node decides) → the join answer's `relay {relaying, relaying_for, relaying_for_nodes, serve_seat}`; `POST /v1/chat/{room}/call/relay {relay}` → 200 `{room, relaying, relaying_for, relaying_for_nodes, serve_seat}`, 409 `call.not_joined`; event `relay_status {relaying, relaying_for, relaying_for_nodes}` on change, at most every ~250 ms | CIRISEdge 45.2.0 (`Call::set_relay`) · CIRISServer 0.5.254 | **not released**; built to the server's shapes (§2.1) |
| why the call ended | event `call_ended {ended: hung_up \| revoked \| expired \| shaped_only_no_media \| onion_anonymous_no_media, reason_id: call.end.<token> \| call.shaped_only \| call.anonymous_mode}`, then the socket closes with the bare token; join refusal 403 `call.shaped_only` / `call.anonymous_mode` with edge's `token` | CIRISEdge 45.2.0 · CIRISServer 0.5.254 | **not released**; built to the server's shapes |

**Routes the embedded chat pane calls.** `card_call_chat` (§2.3) is the room's own chat
screen, `ChatScreen`, for the call's room. So `Screen.Call` reaches every route that
screen reaches. Each is one action with two doors: the same press, on the same screen,
reached from the room or from the call. The contract for each is the owning card's §3 and
is not repeated here. `packaging/csd_routes_baseline.json` records each mutating one as a
pair or a triple that includes `Call`.

| value | endpoint | owner | state |
|---|---|---|---|
| open the pair room | `POST /v1/chat` | CIRISServer; the card is CSD-091 | called by the embedded chat screen, as CSD-091 §3 states it |
| the transcript, and a send | `GET /v1/chat/{room}/messages`, `POST /v1/chat/{room}/messages` | CIRISServer; CSD-091 | called by the embedded chat screen, as CSD-091 §3 |
| a message's history | `GET /v1/chat/{room}/messages/{attestation_id}/history` | CIRISServer; CSD-091 | called by the embedded chat screen, as CSD-091 §3 |
| replace, withdraw, recant one's own message | `POST /v1/chat/{room}/messages/{attestation_id}/{op}` | CIRISServer; CSD-091 | called by the embedded chat screen, as CSD-091 §3 |
| flag, clear, appeal, rule on, and reveal a message or a file | `POST /v1/chat/{room}/items/{attestation_id}/flag`, `POST /v1/chat/{room}/items/{attestation_id}/clear`, `POST /v1/chat/{room}/items/{attestation_id}/reconsider`, `POST /v1/chat/{room}/items/{attestation_id}/rule`, `POST /v1/chat/{room}/items/{attestation_id}/reveal` | CIRISServer; CSD-091 (the rules are CSD-065's) | called by the embedded chat screen, as CSD-091 §3. The pane has no jump to the Moderation screen (§2.3); the presses on a message stay |
| the room's files panel: list, add, open, render policy | `GET /v1/drive`, `POST /v1/files`, `GET /v1/files/{id}`, `GET /v1/media/policy`; on 0.6 the room's own routes `GET /v1/chat/{room}/files`, `POST /v1/chat/{room}/files` | CIRISServer; the card is CSD-007, reached through CSD-091's panel | called by the embedded chat screen, as CSD-007 §3. On edition 2 the list and the add go to the room's own routes (CSD-007 §3.1) |
| withdraw a file one sent | `DELETE /v1/files/{id}` | CIRISServer; CSD-007 | called by the embedded chat screen, as CSD-007 §3.2. Rename and move are not called: every node answers 501 `files.revision_awaits_persist` |
| a file's details, when its receipt opens | `GET /v1/files/{id}/meta` | CIRISServer: ciris-server 0.6.0 wheel (server commit ebed33ab), `routes.tsv` line 119; CSD-007 | called by the embedded chat screen, as CSD-007 §3.2 |
| the room's row, for who is in it | `GET /v1/communities/{id}` | CIRISServer; CSD-091 | called by the embedded chat screen (`UserChatViewModel.loadRoster`), as CSD-091 §3.1 states it; the call screen reads no roster of its own |
| where a file is | `GET /v1/files/{id}/custody` | CIRISServer; CSD-007 (the sheet is CSD-107's) | called by the embedded chat screen, as CSD-091 §3 |
| contacts, for names | `GET /v1/contacts` | CIRISServer; the card is CSD-005 | called by the embedded chat screen, as CSD-005 §3 |
| (closure only) households and owned nodes | `GET /v1/families`, `GET /v1/setup/owned-nodes` | CIRISServer | **not called in a room**: the Files card reads them only for a family tab; the route checker's closure follows the shared composable (CSD-091 §3 says the same) |

**0.6 (CIRISServer 0.6, edition 2; read from source, CIRISServer-06 `feat/0.6-calls` @
`070ac99e`, `FSD/SERVER_0_6_REV7_CALLS.md`; not observed on a node).**

* **Routes are 0.5.255's** (`src/call_routes.rs:1978-1986`): `POST`/`GET`/`DELETE
  /v1/chat/{room}/call`, `WS …/call/frames`, `POST …/call/decline {reason: declined|busy}`
  answering `{room, declined: true, call_id, reason, caller_told}`, or `{room, declined:
  "not_ringing"}` when nothing rings (`src/call_ring.rs:803`, `src/call_routes.rs:1910-1933`),
  `GET /v1/calls/ringing`, and the SSE `GET /v1/calls/events` (`src/call_routes.rs:1946-1975`).
* **The ring stream** carries `ringing_now`, `call_ringing`, `call_notice`,
  `call_ring_ended {why: answered|answered_elsewhere|declined|cancelled|timeout}` and
  `resync`. A ring times out at 45 s (`src/call_ring.rs:62-85`).
* **On the caller's socket**, `ringing` and `notified` list members as `ringing` or
  `unreachable`, and a decline turns one `declined` or `busy` (`src/call_ring.rs:576-597,
  640-712`); `declined {member, node, person, reason}`, `no_answer {why}` and `call_ended`
  follow. `in_call` is its own event (`src/call_routes.rs:1657-1666`), not a member state,
  and `refused` is not sent.
* **Not sent on 0.6**: `media_path_failed`, `media_path_restored`, `relay_status`,
  `tier_changed`, `keep_refused`, `video_unavailable`, `stream_replaced`. The join answer's
  `epoch` and `service_tier` are null and its `relay` is `{relaying: null, relaying_for: 0,
  relaying_for_nodes: 0, serve_seat: false}` (`src/call_routes.rs:916-940`). So the
  "can't connect" panel (§2.1) and the relay count never show on a 0.6 node; the switch
  does. New events the client skips as unknown: `call_waiting`, `call_started`,
  `target_bitrate`, `not_alerted`.
* **A public room has no call**: the join is refused 409 `call_room_has_no_key`, pending
  moderation (CIRISConstitution#245; `src/call_routes.rs:507-514`). The Call action is to
  be hidden in a public room; the Kotlin still shows it (`csd:code_gaps`,
  `public-room-call-shown`). The refusal has its sentence: `en.json` has
  `call_room_has_no_key`, "Calls in public rooms wait on moderation.", which
  `state_call_refused` draws for that id.
* **Every join that does not answer a ring opens a new call** and writes the opener's
  `chat:call:v1` row with the opener's `alert`, `ring`, `notify` or `open`; with none
  given, a room of at most four rings and a bigger one is told (`src/call_routes.rs:578-680`,
  `src/call_ring.rs:100-131`). Answering a ring joins the caller's call and writes no row.
  This is why opening is confirmed (§2.2).
* **An audio-only join's `ready` has `frame_budget_bytes: null`** (`src/call_routes.rs:1253-1259,
  1693-1700`). The client reads it as ready with no cap on a frame: `CallEvent.parse`
  takes any `ready` that has a `frame_budget_bytes` member, and `frameBudget` reads a JSON null as
  `NO_FRAME_BUDGET` (`calls/CallSession.kt`). A `ready` with no `frame_budget_bytes`
  member at all is still dropped. Read from source; not run on a 0.6 node.

**Where frames run (recommended).** Capture and encode in the client, then encoded frames
over a local server socket to the node, which hands them to Edge.

* Edge's `Frame` is already encoded bytes with a `codec_id`, so Edge never sees a camera.
* It is one path for every platform and for a remote client. A native surface would be
  UniFFI for Swift and Kotlin plus JNI for desktop, and would not serve a remote node.
* Phones already run a node on loopback, so the phone case is a local socket.
* Keys stay at the node, as for chat. Its cost: frames cross one more boundary, and a remote
  client sends them to its node over that link. **Loopback latency is unmeasured; measure it
  before committing, with audio as the test.** If it fails, native surfaces are the fallback.

**Client work.** Built; see §2. Desktop capture and AV1 come from the FFmpeg the wheel
already carries. Desktop H.264 is not in the wheel: it is Cisco's library, downloaded by
the person's choice (§2). JNA, which loads it, adds about 2 MiB to a wheel with a 100 MiB limit.

## 4. Flow (how)

Three members of a room, all online, each with a test source in place of a camera:

```yaml
expect:
  state: populated
  visible: ["proposed:call_screen", "proposed:call_participants", "proposed:txt_call_save_state"]
```

The first two start; the third joins late and sees both tiles; a fourth is seated mid-call and
the others see no gap; the first leaves and the call goes on; the first rejoins as a new tile. A
receiver lowers one member's quality and the others' tiles are unchanged. A person who tries to
save while it is unavailable sees why, and the state stays `Not saved`.

## 5. QA plan

**The call check** (`testing/gate/call_video.py`, `run_platform --call-video`, on every five-platform leg): a call needs two people and a flow drives one client, so it is its own step after the flows. On a node leg, a second node beside the leg's (the two-node fixture's peer) is claimed by a SECOND desktop client in test mode, the two nodes are seeded as `fixture: two_node` seeds them, and both clients join the pair room's call with video. Test mode sends a moving test pattern and a 440 Hz tone, so each side's verdict is a measurement: the other's tile counts frames at about 440 Hz, and a decoded picture of the other (`media_call_video_<stream>`, value = their node key) is on screen. The waits are CIRISServer's av_member harness's (both joined, `ready`, then `joined.legs` on both nodes). **Video is refused below ciris-server 0.5.254**: before it a member join binds no codec map, so edge frames nothing and a video frame cannot fit one chunk (CIRISServer, 2026-11-23); the audio half is still gated. On the with-AI legs the check opens the call-frames WebSocket upgrade through the agent: a 403 from a ciris-agent below 2.23.2 (no WebSocket route; CIRISAgent#1373 adds the forwarding) is an expected failure, shown green as XFAIL; any other failure there, or a 403 from 2.23.2 on, is red. A two-client call through an agent is not run yet. The unit tests cover the session, the codecs, the playout buffer, the camera's holding rule and the frames vectors. For those: three real nodes, mirroring CIRISServer's `av_room` harness
scenario (late join, add mid-call, leave and rejoin), with a test source in place of a camera,
since a CI runner has none. Assert frames arrive decoded, not just connected, and that each tile
is the publisher it claims. Assert video drops before audio when the tier sheds. Assert the save state is
in the tree on every call, and that a refused keep leaves `Not saved` with the words on screen.

**Not tested here.** Call quality on a real network, and battery. Hiding is Edge's to prove.

## 6. Delta — card vs API vs CC

**Audio, agreed with CIRISEdge 2026-11-10.** `0xFF` (Edge's `CODEC_OPAQUE`, `src/transport/realtime_av.rs:181-198` at v44.1.1) carries **Opus, 20 ms frames, 48 kHz mono, VOIP application, VBR, about 24–32 kbit/s**: exactly one Opus packet (RFC 6716) per frame at layer `{0,0,0}`, with no inner header and, in v1, no DTX and no FEC (late frames are dropped by Edge and the app conceals the loss), about 60–80 B, inside the 244 B budget at 50 frames a second. Edge treats `0xFF` as audio (base layer only, audio TTL, kept under shedding) and drops audio older than 300 ms, so packets stay short. The server's frames-v1 vectors pin it in their header as `audio_payload: opus/48000/1/20ms`. Phones encode and decode it with the platform (Android MediaCodec, API 29+; iOS AudioToolbox).

**What a receiver gets (CIRISEdge, `av_call.rs:69-151` at v44.1.1).** Frames come out in `chunk_seq` order: Edge holds a per-stream reorder window that adapts between 40 ms and 400 ms to the measured path skew. A chunk still missing at its deadline is skipped and counted (`frames_skipped`), and nothing re-fills it: live media is never retransmitted (leviculum#94). So the client sees in-order frames with holes. Its jitter buffer stays light, and every gap is concealed locally (Opus PLC). Opus FEC and DTX would soften gaps but stay off in frames v1, as agreed; turning them on is a v2 change both ends make together.

**AV1 SVC layers (`0x01`, CC 5.3.3.2.4).** `ChunkLayer {spatial, temporal, quality}` is a monotonic prefix on each axis: the AV1 operating point's `spatial_id` is `spatial`, its `temporal_id` is `temporal`, and `quality` is 0 unless the encoder makes SNR layers. `{0,0,0}` is the base. One chunk carries one layer's OBUs for one frame, and a receiver rebuilds from every chunk in `0..=s × 0..=t × 0..=q`.

**Video, by device (Eric, with CC, 2026-11-10).** A device that can encode AV1 in real time publishes `0x01`; one that cannot publishes `0x04` (H.264 or kin, temporal layers at spatial 0, the stream's binding naming the codec). Every client MUST decode `0xFF` and `0x01` and SHOULD decode `0x04`. Two resolutions are two streams. Open with CC: whether MUST-decode `0x01` stands, since most phones have no AV1 hardware decoder; and the presence floor, proposed as a separate ~96×96, 1 fps `0x04` stream at about 0.5 kB/s.

**What a video payload is (client, 2026-11-10).** `0x04` H.264: one access unit in Annex B form, SPS and PPS before every keyframe. `0x01` AV1: one temporal unit's low-overhead OBUs for that layer (`obu_has_size_field = 1`), the sequence header OBU before every keyframe. So a late joiner starts at any keyframe. From Edge 45.0.0 a whole frame goes to the node and Edge fragments it (`ready.fragmenting`): at most 4,096 fragments and 1 MiB a frame.

**Sharing (agreed, Edge 45.1).** A share is a second own stream with no `replaces` (`Call::add_stream`, signed `StreamAdded {kind: share}`): `POST /v1/chat/{room}/call/share` → `{stream_id, frames_ticket, frame_budget_bytes}`, `DELETE` to stop, the sharer's frames on `WS …/call/share/frames`. Receivers keep one socket, see `share_started` / `share_stopped` and the share's frames told apart by `stream_id`: a tile for "Ada's screen" beside Ada's camera. Desktop shares a screen or one window; phones share their screen.

**Who a tile is.** A frame's `publisher` and an event's `member` are the sender's NODE key; every event also carries `person`, the node's owner, or null until bound (then "someone in this room"). Tiles are keyed by stream, grouped and named by person from contacts.

**Testing without cameras (five-platform runner).** CI runners have no camera and mostly no microphone, so every platform can take a test source in test mode: a 440 Hz tone and a moving test pattern, pure Kotlin and identical everywhere. OS virtual devices are used where a runner has them (PulseAudio virtual sources on Linux, the Android emulator's camera). One leg calls the server's echo node (`POST /v1/qa/call/echo`, frames returned byte-identical); two legs in one room call each other across platforms.

**Video, the earlier reading.** Edge registers `0x01` AV1 SVC, `0x02` JPEG XS and `0x03` MDC (both reserved) and `0xFF`; it has **no `0x04` and no H.264 or VP8 id**, while the paragraph below, from CC 5.3.3.2.1, names `0x04`. AV1 hardware encode is on few phones. An H.264 or VP8 id with its layer rule is Eric's and CC's to decide; CIRISEdge is raising it. Until then video is not buildable to a wire both ends agree on.

**Codec (CC 5.3.3.2.1, as the card read it).** Audio is `0xFF`, so a call never falls silent. Video is `0x01` where
the device can encode it in real time, otherwise `0x04`, the temporal-layered class
(`ChunkLayer {0, t, 0}`) for H.264, VP8, VP9 and their kind; the stream's binding names the
codec. Every client decodes `0xFF` and `0x01` and SHOULD decode `0x04`. A receiver that can't
decode a stream's video keeps its audio and says so. Shedding reads the layer, never the id,
so Edge's `is_base_or_audio` must agree. Device coverage is unmeasured.

| # | Open question | Whose |
|---|---|---|
| 1 | **When is a call over?** Proposed: `live` = a `chat:call:v1` row seen within 60 s, re-issued while attending | CIRISServer proposed 2026-11-10; adopted |
| 6 | **The frames socket's byte layout.** Agreed 2026-11-10 (§3), with a leading version byte and golden vectors at CIRISServer `tests/vectors/call_frames_v1.json` | Closed; pin the vectors when they ship |
| 7 | **The two facts before publishing.** Agreed 2026-11-10: on the GET, each as a flag and words | Closed |
| 8 | **Frame budget per call.** 244 B on Edge v44.1.1; about 1,140 B on a punched direct link at v45, only if every member runs v45. Read `frame_budget_bytes` per call, never assume | CIRISEdge |
| 11 | **A codec change mid-call.** CC is writing "one codec per stream" (Edge 45.1's v2 binding names a codec per class: `opus` under `0xFF`; `av1`; `h264`, `vp8`, `vp9`). One stream per publisher carries audio and video. Agreed by CC 2026-11-10: a codec change is an in-call stream replacement, the publisher signing which stream it replaces; a second stream that replaces nothing (screen share) stays separate. A codec change is an in-call stream replacement (make-before-break, `Call::replace_stream`), with `stream_replaced {member, old_stream_id, new_stream_id}` on the frames socket, so the tile swaps in place and nobody sees "left" | CC, CIRISEdge 45.1, CIRISServer |
| 10 | **The video codec.** Edge has no `0x04`, H.264 or VP8 id; the CC names `0x04`. Which ids, and their layer rule | Eric, CC, CIRISEdge |
| 9 | **Capture on desktop.** Closed: Java Sound for audio, the bundled FFmpeg for the camera and the screen. Echo cancellation: built in the client (above). Open: screen share on Wayland (needs the PipeWire portal), which waits with share for 45.1 | CIRISClient |
| 2 | Does a saved call count against the room's files and quota, and where does it show? | CIRISServer |
| 3 | Screen sharing is the same wire (CC 5.3.3.2) | Built in the client; refused by CIRISServer 0.5.246 until Edge 45.1 |
| 4 | No ad-hoc call outside a room: `Edge::ring` is documented but not in the code. Ringing inside a room is built (§2, CIRISServer 0.5.255) | Later |
| 5 | Measured on CIRISServer's native harness with a warm link: ring 0.1 s, a busy decline 0.16 s, an answer clears the ring in 0.13 s. A cold first ring adds a path seek, not yet measured | Measure cold |

**Code gaps.** Where the card (§2.2 and the 0.6 note in §3) says one thing and the
Kotlin does another.

```yaml csd:code_gaps
- id: call-ends-on-leaving-screen
  card: '2.3: the call goes with the person as a call bar on every screen; only Leave, a second call, or the background ends it'
  code: 'the call view model is closed when Screen.Call leaves composition, so any navigation ends the call'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/CIRISApp.kt
  open_while: 'DisposableEffect\(callVm\) \{ onDispose \{ callVm\?\.close\(\) \}'
- id: call-rooms-not-listed
  card: '2.3: while in a call the room list is reachable, with the call''s room first and each live call''s count and Join'
  code: 'no room list knows about calls; a room shows a live call only as a ring banner'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CallScreen.kt
  open_until: 'call_rooms'
  owner: 'Eric: the open questions in 2.3'
- id: rejoin-alert-undrawn
  card: 'L12: a Rejoin sends the kind and the alert of the first join again, and states both at the press'
  code: 'both Rejoin buttons say only Rejoin; the kind is on screen as call_ready, and the alert chosen before the first join is sent again (wantsAlert) and drawn nowhere'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/viewmodels/CallViewModel.kt
  open_while: 'session\.join\(wantsVideo, wantsAlert\)'
- id: media-no-disclosure
  card: 'L10: each picture (media_call_self, media_call_video_<stream>) is drawn with alt text and an AI-generation disclosure (CC 3.4.14): a camera or a screen, never generated'
  code: 'the pictures carry a contentDescription and no disclosure'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CallScreen.kt
  open_until: 'ai_?[dD]isclosure'
- id: save-dead-control
  card: 'L9: until CIRISPersist#1067 there is no save control, only the line saying saving is not ready'
  code: 'opt_call_save_mine is a Save button drawn with enabled = false that nothing can enable'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/CallScreen.kt
  open_while: 'enabled = false, modifier = Modifier\.testable\("opt_call_save_mine"\)'
  blocked_on: 'CIRISPersist#1067'
- id: leave-no-answer-no-reread
  card: 'L3: a leave with no answer, or refused, says the node did not confirm it and reads the call again (reach)'
  code: 'CallSession.leave sets leaveUnconfirmed and draws txt_call_left_unconfirmed under the Left line, but does not re-read reach'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/calls/CallSession.kt
  open_until: 'leaveReread|rereadAfterLeave'
- id: back-leave-unconfirmed-unseen
  card: 'a back-leave the node did not answer leaves "left, not confirmed" (txt_call_left_unconfirmed) where the person can see it: act back_in_call, on_fail'
  code: 'back goes to the room and the call screen leaves composition, so onDispose closes the view model (CIRISApp.kt:4667, CallViewModel.close()); the room shows nothing of an unanswered leave'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/CIRISApp.kt
  open_while: 'DisposableEffect\(callVm\) \{ onDispose \{ callVm\?\.close\(\) \}'
  model: 'back_in_call.on_fail'
- id: call-error-drawn-as-refusal
  card: 'L3: a join with no readable answer is the join block''s error state'
  code: 'a frames socket that does not open is drawn as state_call_refused with call.plumbing, the words of a node refusal; the only cannot-connect line, call_not_connecting, is drawn when there is no call view model, which the Call action never allows'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/calls/CallSession.kt
  open_while: 'CallState\.Refused\(PLUMBING\)'
- id: public-room-call-shown
  card: '0.6: a public room has no call (409 call_room_has_no_key, pending CIRISConstitution#245), so the room offers no Call action'
  code: 'ChatScreen shows btn_chat_call for every room on a node that declares chat:call'
  where: client/shared/src/commonMain/kotlin/ai/ciris/mobile/shared/ui/screens/ChatScreen.kt
  open_while: 'if \(onCall != null && community != null\)'
```

**Measured (CIRISServer native harness, 2026-11-10, edge v44.1.1, three standalone nodes, no retries).** Per publisher, delay p50 7–14 ms, p95 18–24 ms; every phase-2 frame received bar about three, 0 forged, 0 unbound; a late joiner's first frame in 2.1 s. The frames socket adds a loopback hop, which the route's own test measures with audio.

**Proposed order.** (1) Measure the frames route with audio. (2) Audio calls on desktop and
phones, unsaved, with the state shown; these can ship even if video lags. (3) Video. (4) Saving, after CIRISPersist#1067.
