# Edge 47 removals: the intent each served, and what fills it now

Written 2026-11-29 night at the steward's request, against the Parts as pinned at `v1.0-rc23-pre5` (identical to pre2 for Parts 2 to 6 and 8). Method: full-text search of the Parts for each removed thing and for the need it served, sections read where found. "What fills it" is what the sessions told the coordinator tonight; where the coordinator has not been told, the cell says who to ask. Verdicts: FILLED, PART (what is lost is stated), OPEN (nothing serves it now).

## The open and partly open intents, most urgent first

| # | Intent | Verdict | Owner | Day one? |
|---|---|---|---|---|
| G1 | The halt reaches a stranger FIRST, before anything else (CC 4.2.1, CC 5.4.6 "the accord's rows and tombstones", first pacing class) | Needs Edge's yes: the accord row is offered first on a new link, and to a node that holds no edge | edge | YES |
| G2 | A person checks a pairing by a code on both screens (CC 3.2 Adding a device (d)) | OPEN unless the client shows a code derived from the join request | client, server | YES |
| G3 | Two strangers who only heard each other's announce can seal (CC 5.3.3.10 step 5) | FILLED for the dialled node by its hello; needs Edge's yes that the hello carries the signed route row | edge | YES |
| G4 | A full seat points a device elsewhere, "three at a time" (CC 5.4.3, CC 5.4.6) | OPEN until the referral returns. The mesh has ONE seat and an announcement the day after | edge | Day two at the latest |
| G5 | A sealed ask reaches a peer asleep for more than an hour (CC 5.4.6: the mailbox is hour-scale) | PART: rows wait for ever, sealed envelopes do not. Past the hour the sender sends again, and nothing tells it to | edge, client | no; state it |
| G6 | Large files, and durability to a count (CC 5.3.2 pull from a holder; CC 6.1.5 "rarest chunk first", repair) | PART: a small file rides inside its row and is as durable as the room. Large files and counted durability wait on the chunk pull and `custody:ack` | edge, persist | no |
| G7 | Healing after a device is compromised, with no roster change (CC 5.1 epoch rotation) | PART: a new key is minted only on a roster change. A stolen device key opens every grant that device held until a member is removed or added | edge, text | no; state it |
| G8 | An observer cannot tell real traffic from cover (CC 5.4.3 shaping, the per-link Poisson timer) | OPEN until link shaping returns in 47 | edge | no; the anonymous tier and the hidden-group claims rest on it |
| G9 | Group destinations resolve from a cached directory, never a query (CC 5.4.6) | FILLED by the store: a node resolves from the keys its audiences give it; no completeness guarantee; a miss is a miss and nothing is queried. The text's "complete local copy" is to be corrected | text | no |
| G10 | A person's access to their own data (CC 2.3) | FILLED BY CONSTRUCTION (the steward, direct: "data we generate we have... it is the nature of CEG"). A person's node holds every row they signed. A row about them names them in `subject_key_ids`, and a subject is within the row's audience (CC 2.3 "Whom a targeted row may name"), so their node holds that too. An export route is a convenience of the client, not a missing carrier. Erasure: `withdraws`, and Server's erasure route | none | no |
| G11 | Who can show a chunk or a file was delivered (CC 5.3.3.11 `delivery_ack`), and the accountable stream profile that reads it | OPEN: no producer. Calls run best-effort only | persist, edge | no |
| G12 | A sender learns WHY its row was refused | OPEN unless the replication frames carry the refusal name back. The text gives the names and no duty to send them | edge | no; costs debugging on day one |
| G13 | A reader can check what build a peer runs (CC 3.1.2.1 `provenance:build_manifest`; the occurrence's `build_manifest_hash`) | PART: the rows and the member exist. Nothing gates a link on them, and the text never required a gate | server, persist | no |
| G14 | The census, the wholeness witness, the source-count gate, consent decay (Part 6) | OPEN in v62. Mostly functions of rows: Persist and Kernel, not edge | persist, kernel, text | no |
| G15 | Detecting an adversary's probing (CC 3.4.7.2; `detection:*`) | REQUIRED (the steward, direct): in Server's lens crate over all the node's telemetry, not in the transport. Edge exposes its counters as typed reads. Server's 0.6 had deleted the lens crate, so its home is to be named. Text: "the transport's" observer becomes the node's | server; edge for telemetry | to be asked |
| G16 | The evidence register: rows of `constitution/claims.tsv` that cite Edge's deleted tests and harnesses | OPEN: those rows are unanchored at the next register check | constitution | no; rc23 |
| G17 | The agent reaches the mesh with no Python binding | Ask Agent and Server: through Server's API, presumably | agent, server | step 5 of the wave |

## Every item

| Item | The intent, and where the text states it | What fills it now | Verdict |
|---|---|---|---|
| 1 HTTP transport, bearer | None in the text for node to node. CC 5.3.6.1's status table is a host API | Reticulum links under the v2 handshake | FILLED |
| 2 LXMF propagation | A row reaches a member who was offline (CC 5.2) | Rows held and replicated by the audience | FILLED for rows; see G5 |
| 3 Edge's store-and-forward queue | The same; and a sealed ask waits for a sleeping peer (CC 5.4.6) | Rows; the hour-scale mailbox for sealed envelopes | PART, G5 |
| 4 The signed JSON envelope | Every statement is signed and attributable (CC 2.6.1) | `ceg-row/2` statements through Verify | FILLED |
| 4 Opaque request, response, event | A stranger asks to join as a device (CC 3.2) | Kind `0x0000_0002`, kept. No other opaque kind is in the text | FILLED |
| 4 Introductions | First contact with consent (CC 5.4.6) | The sealed envelope: contact request and acceptance | FILLED |
| 4 ContentFetch, Body, Miss; BlobChunk | Bytes pulled by digest from a holder (CC 5.3.2, 5.3.3.10 E2) | Small files inside the row; the chunk pull returns later | PART, G6 |
| 4 FederationAnnouncement, AccordCarrier | The halt reaches every node ahead of all else (CC 4.2.1, 4.2.5) | The accord row, stranger-carried, first pacing class | G1 |
| 4 Delivery and refusal attestations | Proof of delivery (CC 5.3.3.11); the reason for a refusal | `delivery_ack` rows registered, no producer; refusal names local only | OPEN, G11, G12 |
| 4 Withdraws | A signer or subject takes a row back (CC 2.4.1.1) | The `withdraws` row | FILLED |
| 4 StewardDirective | None in the text; an owner's acts are rows | Owner-binding rows; local host API. `mesh_config` is held in v62 | FILLED locally |
| 4 BuildManifestPublication, bundle gate | A reader can check a peer's build (CC 3.1.2.1) | `provenance:build_manifest` rows; `build_manifest_hash` on the occurrence | PART, G13 |
| 4 DSAR request and response | A person's request about their own data (CC 2.3, CC 3.1.5) | `withdraws` by the subject for deletion; nothing for access | PART, G10 |
| 4 AttestationGossip, PublicKeyRegistration | Rows and key records spread (CC 5.2) | Replication; the `key:record` row | FILLED |
| 4 TestimonialWitness | A single narrative kept as single (CC 3.1.9.3) | The registered row family; Persist's | FILLED as a row |
| 4 FountainHoldingClaim | A holder says it holds bytes (CC 3.1.3.3) | `custody:ack` rows, held in v62 | PART, G6 |
| 5 The older replication wire | Rows reach their audience and no further (CC 5.2) | Have, Want, Row, Miss over the store's feed, placement by the kernel's audience | FILLED |
| 6 Route fetch | Two strangers can seal (CC 5.3.3.10 step 5) | The dialled node's hello carries its route row | G3 |
| 6 Route of a third party | An owned node's route is handed only by its owner; an unowned node's is public (CC 5.4.6) | The occurrence row, replicated by its own placement | FILLED |
| 6 Shaping referral | A full node refers an asker (CC 5.4.3, 5.4.6) | Nothing yet | OPEN, G4 |
| 6 Peer bundle frame | None in the text | Rows | FILLED |
| 7 Transit key exchange v1, root seed | A post-quantum seal on every link (CC 5.3.3.10 E1) | Verify's v2 handshake; must be the stated `CTKX` 0x02 and `CTKC` bytes | FILLED if the bytes hold |
| 7 Announce attestation | An address is bound to an identity with proof (CC 3.3.6.2) | The `identity:occurrence` row | FILLED |
| 8 Python and UniFFI bindings | None in the text | Server functions | G17 |
| 9 Compatibility paths, capability bits | None in the text. A stream's hello names the stream (CC 5.3.3.5) | A fresh mesh; keep a hello | FILLED if the hello stays |
| 10 MLS on the wire | A removed member is cut off; keys heal; a group's address is hidden (CC 5.1, 5.4.4, 5.4.6) | A room key minted on every roster change, granted as rows | PART, G7 |
| 11 Multimedia tier | Realtime media (CC 5.3.3) | The call stack | FILLED |
| 12 Community Poisson emission | Cover traffic (CC 5.4.3) | Link shaping, when it returns | OPEN, G8 |
| 13 Directory cache | Addresses resolve with no query (CC 5.4.6) | To be named | G9 |
| 14 Call leaves; delivery mode; touch claim | Call recovery reads the binding's end (CC 5.3.3.5); `delivery_mode` is an envelope member a store reads (CC 2.1) | The binding's `end` and `final_seq`; Persist reads the member | FILLED; ask Persist about the touch claim |
| 15 Test instruments | Evidence for register rows | None | OPEN, G16 |
| 16 JSON wire forms | None; earlier form (CC 8.11) | CBOR members | FILLED |
| 17 Holonomic aggregation, wholeness witness, consent decay | Part 6 | Nothing in v62 | OPEN, G14 |
| 18 Probe-pattern observer | CC 3.4.7.2, CC 3.4.8 | Nothing | OPEN, G15 |
| 19 Fountain swarm | Durability to a count (CC 6.1.5); erasure coding is not in the text | Plain multi-holder pull, later | PART, G6 |
| 20 Contextual-integrity record | A row reaches a reader only along a flow that reader's trust or consent admits (CC 2.4.1.3). A rule, not a record | The kernel's audience answer at the store | FILLED |
| 20 Peer-obligation rows | None by that name | Replication | FILLED |
| 21 Short authentication string | A person checks a pairing (CC 3.2) | To be named | G2 |
| D Hidden groups from the room key | A group's destination is derivable by members only (CC 5.4.6) | A labelled derivation from the room epoch key; text and vector change owed | FILLED when the derivation and its known answer are sent |


Updates after Edge's answers (same night): G1 the halt to a stranger is NOT built in 47 yet, now Edge's day-one item (class 0 served first; accord rows in the first frames; a stranger verifies and carries). G2 the pairing code was deleted; Edge restores it over the two node key thumbprints, CDE(["CEG-pairing-code/1", min, max]). G3 filled (hello set `CMHL`, link id frame `CLNK`). The unsigned stream hello is retired for the signed binding. G4 the referral returns before the 47.0 tag. Part 6 is recorded by Kernel as candidates for the steward to schedule.

Later the same night: mint on a removal only (CC 4.4.3.10; the coordinator's "every roster change" withdrawn). The steward agreed Edge's removal list (CIRISEdge FSD/EDGE_47_CLEAN_MESH.md section 9). The coordinator's twelve rulings on Edge's obligations audit are CIRISEdge issues #1047 to #1058. Day-one relay tree is 45.3's controller; CC 6.1.6's deterministic topology stays owed.
