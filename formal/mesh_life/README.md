# `formal/mesh_life` — the whole story, one model, and it closes

**The story** is [`LIFECYCLE.md`](LIFECYCLE.md) (and each thing's own story is [`../STORIES.md`](../STORIES.md)): ten steps from three people sitting down to the mesh having ended. **The model** is `MeshLife.tla`, with one action per sentence in bold in the story, in the story's order.

**The bound.** Three holders, two persons with one device each (a device is named by its owner), one room, two rows, one agent, one Wise Authority seat, one goal, one canonical. The household configurations have three persons and one row, since a removal by two voices needs two members besides the one removed; the public and study configurations have one row. The ruled configurations use symmetry over holders, adult persons and rows.

**The spine and the planes.** The spine (steps 1, 2, 10 and the bare forms of 3, 5, 6, 8: the ceremony, the canonical, persons and devices, the room and its members, the lock and the election, rows, the agent, the wind-down) is always on. Everything else is a plane switched on by the constant `Families`, checked on the spine one at a time, and the three the first story had (halt, consent, contact) together as `MeshLife.cfg`:

| plane | objects | configuration |
|---|---|---|
| halt | a holder lost and re-minted, the latch, the lapse, the majority's confirmation and resumption | in `MeshLife.cfg` |
| consent | a subject's consent granted and revoked | in `MeshLife.cfg` |
| contact | the request, acceptance, private ignore and un-ignore, private block and unblock, the end; a member's mute | in `MeshLife.cfg`; alone in `MeshLife_contact.cfg` |
| refusal | a node's refusal of a peer and its withdrawal (CC 3.4) | `MeshLife_refusal.cfg` (with contact, so the refusal meets the request it stops) |
| identity | the post-quantum half, key rotation and escrow, the minor and the guardian bond, the capacity finding | `MeshLife_identity.cfg` (p2 a minor) |
| content | inline or chunked blobs, the durable mark and its descent | `MeshLife_content.cfg` |
| moderation | quarantine; a private report to the duty holder (no window) as a separate act from a moderation action any member raises, the respondents, the ruling by a moderator or by the agent the moderator conferred the duty on, at any time, else the majority of respondents at the window; a hard removal as a duty-holder's record; the members' recall; the halt over the agent moderator | `MeshLife_moderation.cfg`, `MeshLife_moderation_halt.cfg` |
| wa | the Wise Authority seat, its abandonment, seizure and successor | `MeshLife_wa.cfg` |
| deferral | the agent's deferral, the answer, the identity amendment | `MeshLife_deferral.cfg` |
| goal | the goal tree staged, proposed, declared, withdrawn; approach, method, measure | `MeshLife_goal.cfg` |
| evidence | the attest duty; evidence offered, admitted, counted, superseded, blessed or not | `MeshLife_evidence.cfg` |
| event | the affiliation charter and the room's event | `MeshLife_event.cfg` (the room an affiliation) |
| ledger | the owner's ledger: head, checkpoint, fork | `MeshLife_ledger.cfg` |
| family | the room is a household: founded with no duty holder, never locked, a person removed by two voices (CC 3.1.3.2, 3.3.4; **the two voices ruled 2026-12-24, text pending**) | `MeshLife_family.cfg` (three persons) |
| seat | the agent's key seated in the room; the consent naming its key, granted and revoked; the agent's rows; a lone removal by a moderator, or in a family by any member, its withdrawal, the members' lift, and its bind on a later admission (CC 4.5.4, 4.5.13) | `MeshLife_seat.cfg` (a community), `MeshLife_seat_family.cfg` (a household, three persons) |
| public | the room's listing, its rename, a vouch and its withdrawal, the reader's trust edges, a reply from outside the room, the reader's view (CC 3.2 public rooms, 4.4.3.34) | `MeshLife_public.cfg` |
| study | a signer's record of a statement, its supersession, its taking back by its signer, its scope, the room's withhold of a record placed in it (CC 3.1.12) | `MeshLife_study.cfg` |

Planes touch each other only through the spine, so every invariant mentions the spine and at most one plane, and a fact checked on spine plus plane holds in the product. The product of every plane on one run is beyond the checker and is not claimed. Two configurations pair a plane with another on purpose: the refusal with contact, and the seat with the household (the household changes who may remove the agent, which is the point of that run).

**What closes.** Every row below was run on 2026-12-24 for this text, through the box's scheduler, with the workers stated.

| configuration | planes | result (this run) |
|---|---|---|
| `MeshLife_spine.cfg` | none (the bare spine) | closes: 38,230 distinct states, 3 s |
| `MeshLife.cfg` | halt, consent, contact | closes: 9,802,021 distinct states, 14 min 42 s on 12 workers |
| `MeshLife_contact.cfg` | contact (request, accept, ignore, block, mute) | closes: 207,810 states, 24 s |
| `MeshLife_refusal.cfg` | contact and the refusal of a peer | closes: 592,410 states, 1 min 22 s |
| `MeshLife_channel.cfg` | the bare spine with a room that names its writers (`WriteRight = "named"`) | closes: 62,422 states, 6 s |
| `MeshLife_identity.cfg` | identity (p2 a minor) | closes: 1,094,797 states, 1 min 4 s |
| `MeshLife_content.cfg` | content | closes: 277,738 states, 23 s |
| `MeshLife_moderation.cfg` (one row) | moderation: any member raises an action, members respond, a moderator or the agent it conferred the duty on rules at any time, else the majority of respondents decides at the window; the recall | closes: 915,314 states, 55 s |
| `MeshLife_moderation_halt.cfg` (one row) | moderation with the halt: the halt stops the agent moderator's ruling and leaves the members their vote | closes: 10,983,757 states, 10 min 16 s on 12 workers |
| `MeshLife_wa.cfg` | the Wise Authority seat | closes: 218,518 states, 31 s |
| `MeshLife_deferral.cfg` | the deferral | closes: 201,925 states, 21 s |
| `MeshLife_goal.cfg` | the goal tree | closes: 204,382 states, 19 s |
| `MeshLife_evidence.cfg` | evidence, with the goal chain | closes: 2,249,084 states, 2 min 34 s on 12 workers |
| `MeshLife_event.cfg` | the event and the charter (the room an affiliation) | closes: 287,458 states, 26 s |
| `MeshLife_ledger.cfg` | the ledger | closes: 529,246 states, 42 s |
| `MeshLife_family.cfg` (three persons, one row) | the household | closes: 139,313 states, 15 s |
| `MeshLife_seat.cfg` | the agent's seat in a community | closes: 231,790 states, 26 s |
| `MeshLife_seat_family.cfg` (three persons, one row) | the agent's seat in a household: removal by any member, the lift, the bind on a later admission | closes: 936,689 states, 4 min 16 s |
| `MeshLife_public.cfg` (one row) | the public room and its reader | closes: 780,038 states, 1 min 17 s |
| `MeshLife_study.cfg` (one row) | the records of a study | closes: 612,998 states, 41 s |
| `MeshLife_live.cfg` (one row, no symmetry) | halt, consent, contact; `Live_WindsDownToEnd` | not run in this session: queued behind release builds on the shared box when this was written; it last held at 11,778,817 states, 34 min 55 s, on the first story's planes, which the new planes leave unchanged when off |
| `MeshLife_live_contact.cfg` (one row, no symmetry) | contact; `Live_WindsDownToEnd` | holds: 125,847 states, 16 s |
| `MeshLife_lone_halt.cfg` | one holder may confirm a halt | fails `Inv_HaltIsMajority` |
| `MeshLife_gone_with_device.cfg` | a person may be gone while a device of theirs is claimed | fails `Inv_DeviceHasOwner` |
| `MeshLife_gone_stewarding.cfg` | a person may be gone while stewarding an agent | fails `Inv_AgentHasSteward` |
| `MeshLife_lone_family_removal.cfg` (three persons) | one member may remove a person from a family | fails `Inv_FamilyRemovalHadTwoVoices` |
| `MeshLife_agent_without_consent.cfg` | the agent's row may enter with no grant by its owner | fails `Act_AgentActsOnlyUnderOwnersGrant` |
| `MeshLife_stale_listing.cfg` | the reader's view keeps a listing after the trust edge it came through is removed | fails `Inv_ListedOnlyThroughTrust` |
| `MeshLife_other_voids.cfg` | one signer's record voids another signer's record it disagrees with | fails `Act_ARowActsInItsOwnGroup` |

Six workers unless stated. The counts of the moderation rows moved with the recall's floor and the conferral of the agent moderator; every other configuration of the first story closes at the count it had before.

Every closing configuration checks every invariant and every action property listed in `MeshLife.cfg`, the two progress facts (`Act_WindNeverRaisesRank`, `Act_WindStepLowersRank`) among them, with no deadlock. A property of a plane that is off holds trivially there.

**The spine's invariants, in plain words.** Nothing exists before the ceremony. A claimed device has a living owner. A member, and a proposed member, is an announced person (or a minor whose guardian is bound). A row lives only in a founded room and names its author, a person or the seated agent. A bonded or frozen agent has an announced steward. A confirmed halt was confirmed by a majority. A live contact is between announced people. A locked room admits nobody, takes no row, and is lifted only by the members' election of one of themselves. A recall needs two voices besides the holder it recalls. An ended mesh is empty. **The planes add theirs:** an ignored request looks to the asker exactly like a pending one; a block is one party's own act; a refusal is the node's own, takes no request from the peer, and changes nothing else; a mute is between members and changes nothing but itself; a minor is never announced; an announced key has both halves; a guardian is an announced adult; an incapacitated person holds no seat; the moderator is a member, or the bonded agent; an action lands by a moderator's ruling or by the majority of the respondents and never otherwise; the majority lands only the action that was asked or keeps the row visible; the halt stops the agent moderator's ruling and not the members' vote; a hard removal withdraws the row; a durable mark rides an admitted row; a seated Wise Authority is announced; an amendment follows an approval; a goal lives in a founded room; evidence names a declared goal and is counted only by a measure; the measure chain is whole; an event belongs to a founded room; a charter only on an affiliation; a family has no duty holder and a person removed from it had two voices; an agent's seat is on a bonded agent in a founded room; the agent's row enters only under a grant by its own owner while it holds its seat; the seat stands when that grant is revoked; a lone removal stands on its author's seat; a reader is shown a listing only through a vouch by a key in the reader's trust set, and a reply from outside the room only from a key in it; a room's listing ends only with the room; a reader loses a listing only by a change of their own set, of the vouches, or by the room's end; a study record changes only by its own signer's row, keeps the scope of its first row, and is withheld by the room's moderation only where it is placed in the room.

**Progress, as facts rather than a long run.** On the full bound the liveness property is checked through three facts that imply it under weak fairness of the wind-down steps: while winding no step raises the rank (`Act_WindNeverRaisesRank`), every wind-down step lowers it (`Act_WindStepLowersRank`), and while winding and not yet empty some wind-down step is enabled (`Inv_WindAlwaysCanStep`). The rank counts what is still alive, the new planes' refusal, grant, seat, listing, vouches, reply and live records included. On the one-row bound the property itself is checked, for the first story's planes only.

**Where it bubbled, and what was done.** The first cut closed at 176,235,777 distinct states in 9 min 27 s. The size came from state that carried no information multiplying everything else: the set of confirming holders (now one bit, whether a majority confirmed), a consent that remembered it had been revoked (now granted or not), a purged row that remembered its author (now cleared), and no symmetry. Those four changes, with the progress facts replacing the liveness run on the big bound, took it to 3.2 million. Adding every remaining object to one flat run would not close (the governance objects alone passed 25 minutes without finishing), which is what the planes are for: each object's lifecycle is checked on the spine it hangs from, and the planes are independent of each other by construction. The reader's view in the public plane is held as state (two bits) rather than computed, so that "removing an edge removes what reached through it" is a property a careless implementation can break, and the twin breaks it.

**Three readings of the text that the spine carries.** A room with no duty holder locks, and only the members' count seats one of themselves, so `Act_LockLiftsByTheCount` admits no agent into a locked room. The members' recall needs two voices besides the holder recalled, and a removal from the roster two voices besides the one removed, never while the room is locked; at the bound of two persons neither happens, as CC 3.1.3.2 says of a room of two. The agent moderator is seated by a conferral from a seated moderator, by the agent's statement and its owner's signature, and never named into a locked room (the text does not say whether an agent is a candidate in the election; see below).

**What it does not model.** Said plainly, so nobody reads more into the runs than they hold:

- *Counts.* A room's `consensus_protocol` is not modelled. An admission is modelled at its floor (one member's proposal and the joiner's acceptance), a removal and a lift at two voices besides the one removed, a recall at two voices besides the one recalled. At the bound of two or three persons those are the protocols' counts too; above it they are not checked here.
- *The election.* The ranked ballot, the instant runoff, ties, declines, the grace and the agreement of every node on one result are abstracted to "a member is elected and accepts". That count is the chapter `moderator_election`.
- *A family.* Removal under `founder_only` and the recovery of a lost key are undecided by the steward and are not modelled. The two-voice removal is a ruling of 2026-12-24 whose sentence is not yet in the text.
- *The agent's seat.* One agent, one room, one grant. Who else's revocation binds the grant ("any party's that the grant binds") is not modelled: the grant is revoked by its signer. The clean receipt that keeps a removal in force after its author's moderate seat ends is not modelled: the removal ends with the author's seat. A removal concurrent with an admission at one head, and two agents removing each other, are not modelled (the kernel's `seat` module carries them). The agent seat in a room whose roster seats voices (a private room) is not modelled.
- *The public room.* The reader is one reader; the trust set is direct edges only, with no `curation` depth and no walk; the outside voice is one reply. The perceptual-hash tripwire at publication, the room's stream and the trust root's `mesh_config` are not modelled.
- *The refusal.* Only the request, the invitation and the contact are modelled as what a refusal stops. Grants, messages outside a room, devices and nodes of the peer, the needed rows and their known signers are not.
- *The study.* One statement, one record per signer, no blob, no citation between records, no reader's belief between two disagreeing records (the model shows that both stand, not which a reader believes). A record taken back stays ended.
- *Planes not in this model at all.* More than one room, more than one device per person, more than one agent, federation between meshes, the anonymous tier (see `contact/`), the content of rows, the trust-root arithmetic (see `trust_root/`, `accord_halt/`), the self roster's thief and loss cases (see `self_roster/`), the retirement ladder's seven steps (see `retirement/`), files and receipts, installers and adapter results (see `receipt_gate/`), algorithm-suite rotation (see `suite_churn/`), transparency services (see `ts_handover/`), a pair room as its own object, a key's end and what stands after it, a private room's voices and room keys. Each of those is a chapter model or not yet a model; this one is the spine they hang on.

**Where the text leaves the model to choose.** Each choice below is the model's, and each is a question for the steward, not a ruling: whether CC 5.4.6's block and CC 3.4's refusal of a peer are one act (the model keeps both); whether an agent's key is a candidate in a locked room's election (the model says no, and seats an agent moderator only by a conferral); whether a member may withdraw their own row or raise an action while the room is locked (the model lets them); whether the owner whose grant counts for an agent is read at the grant's head or at the acting row (the model reads the acting row); whether a public room's listing outlives the moderate seat that signed it (the model keeps it until the room ends); whether a reply by a key seated in another room the reader reads reaches that reader (the model shows a reply only through the trust set); and whether a study record taken back may be begun again by its signer (the model says no).

**Run.** `java -cp tla2tools.jar tlc2.TLC -workers auto -deadlock -config MeshLife.cfg MeshLife.tla` and the same for each configuration and each twin; the liveness run wants a few cores and half an hour. CI runs every configuration but `MeshLife_live.cfg` (`.github/workflows/formal.yml`, job `mesh_life`).
