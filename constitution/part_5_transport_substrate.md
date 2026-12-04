# Part 5 — Transport & Substrate

**Decimal range** `5.x` · **43 sections** · **page budget 11pp** · [← master index](../README.md)

> Byte-level content transport, structural invisibility, epoch keying, and delivery.

---

A wire-format attestation makes a *claim*; it does not carry the *bytes* the claim is about. Part 5 is the layer beneath the grammar: how content actually moves, who is allowed to see that it exists, how live media is sealed and rekeyed as audiences change, and how delivery is acknowledged. Two disciplines run through every mechanism here. The first is **non-maleficence / fail-secure**: a missing key, an unreachable peer, an evicted chunk all resolve to *less* access and an honest miss — never a silent downgrade to plaintext or a fabricated success. The second is **integrity through structure**: privacy and authenticity are properties the wire format *cannot violate*, not promises an operator makes. Where the rest of the Constitution says what a claim means, Part 5 says how the claim — and the bytes it points at — survive the network without losing either guarantee.

## 5.1 `epoch` — Epoch keying + cascade (normative)

This entry says how the keys that seal content are derived, wrapped, granted and rotated. The stream-epoch DEK seals content **O(1)**. The per-subscriber `key_grant` cascade distributes the 32-byte epoch key **O(N)/epoch**. It is the Policy-L cascade applied to a community roster against a *rotating* key ([CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16)).

**PQC at rest — `wrap_algorithm: v2` MANDATORY (normative).** The stream cascade (`key_grant:stream:v1`) wraps a DEK only for a kept stream (below). The community epoch DEK (`key_grant:epoch:v1`) is wrapped to every current member. The current members are a derived answer that a later version can shrink, so a wrap is never recalled, and rotation after a removal protects later epochs only. A DEK that is wrapped MUST be wrapped with **`wrap_algorithm: v2`**, the hybrid X25519 + ML-KEM-768 construction (FIPS 203), never `v1` (X25519-only). A Consumer MUST reject a streaming epoch grant carrying `wrap_algorithm: v1`. The DEK protects content that may persist indefinitely. A classical-only KEM is a harvest-now-decrypt-later exposure. That holds even though the content AEAD (AES-256-GCM, CC 5.3.3.1) and the wrap *signature* (Ed25519 + ML-DSA-65) are already PQC-safe.

**Full PQC envelope for streaming**

| Layer | Construction |
|---|---|
| content | AES-256-GCM (symmetric, PQC-safe) |
| DEK wrap | X25519+ML-KEM-768 |
| authenticity | Ed25519+ML-DSA-65 on rows, key grants and stream bindings; Ed25519 inside MLS messages, which a node applies only inside a composite-signed row (below), and on a live chunk's trailer ([CC 5.3.3.5](#5.3.3.5)) |
| hashes | SHA-256 (PQC-safe) |
| in-transit | CC 5.3.3.10 E1 two-layer hybrid (below) |

**One construction, one wire identifier (normative).** The hybrid X25519 + ML-KEM-768 + AES-256-GCM + HKDF-SHA256 construction has **exactly one** wire identifier across the federation: **`x25519_mlkem768_aes256_gcm_hkdf_sha256`**. It is the vocab variant `X25519MlKem768Aes256GcmHkdfSha256` of [CC 3.3.2](part_3_the_namespace.md#3.3.2). Producer, substrate, and every consumer MUST serialize this exact byte string, and MUST accept only this byte string, wherever the construction is named. Three wraps are the **same** construction under the **same** identifier, **not** per-field vocabularies: the streaming epoch-DEK wrap here, the media-DEK wrap, and the self/family at-rest wrap of [CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16). A consumer MUST NOT treat them as distinct algorithms and MUST NOT define a field-local spelling.

The hyphen-separated form `x25519-mlkem768-aes256-gcm-hkdf-sha256` is a **non-conformant alias**, and so is every other case-, separator- or ordering-variant. Each such alias MUST be rejected as an unknown `wrap_algorithm` under the closed-set fail-secure decode rule of [CC 3.3.2](part_3_the_namespace.md#3.3.2). A consumer MUST NOT normalize case, separators or ordering before comparison. Normalization silently re-opens the ambiguity this clause closes, and would make two distinct future vocab rows collide. The snake_case form is canonical because it is the form the vocabulary pins, as for its `v1` sibling `hpke_rfc9180_base_x25519_aes_gcm` ([CC 3.3.2](part_3_the_namespace.md#3.3.2)).

**Unlinkable presentation — required as a property, staged as a path (normative).** Credential-presentation unlinkability is a **required property commitment**. It is the presentation-layer form of the differential-uptake rule of CC 1.13.3.4. Under that rule protection has to be structural: the vulnerable cannot be asked to manage key hygiene. An assurance rung presented across communities MUST NOT become a cross-service correlation handle. Adoption is **staged**. Portability (OR-of-N) applies at this stage. The unlinkable presentation format is a **reserved upgrade slot** with **ZK-wrapped unmodified ML-DSA as the designated candidate**. The candidate leaves FIPS 204 untouched and needs no re-issuance: proofs are over signatures already made and hardware-rooted. Its cost lands per-relationship at the consent moment. One MUST binds the interim so the slot stays reachable: **no presentation surface may bake a mandatory stable identifier across verifiers into the wire contract**. The upgrade MUST remain a format addition, never a re-issuance event.

**Identifier form is a class rule (normative).** Every CC wire-vocabulary identifier is lowercase-ASCII `snake_case` and is matched by **exact byte comparison**. The class is `wrap_algorithm` and the other closed-set strings of [CC 3.3.2](part_3_the_namespace.md#3.3.2). **Domain-separation constants are a different class and are NOT subject to that rule**. The following are literal KDF/AEAD inputs whose every byte, hyphens and slashes included, is load-bearing:

- `KEY_GRANT_V1_INFO` (`cewp-key-grant/v1`);
- the STREAM-nonce label `ciris-stream-nonce/v1` of [CC 5.3.3.1](#5.3.3.1);
- the symbol label `ciris-edge/scope-privacy/symbol/v1` of [CC 5.4.2](part_5_transport_substrate.md#5.4.2);
- the HPKE `suite_id` of [CC 5.4.4](part_5_transport_substrate.md#5.4.4), RFC 9180's own bytes.

They MUST be used exactly as written and MUST NOT be snake_cased. They MUST NOT be compared against vocabulary identifiers.

**Epoch index is monotonic and per-`stream_id`.** The epoch index is a **separate addressing axis** from `key_grant.rotation_chain`.

| Axis | Addressing | Where it lives | Supersession |
|---|---|---|---|
| Content-addressed grant rotation | `(at_rest_sha256, attested_key_id)` (the recipient) | the substrate's grant store, indexed on the pair | `rotation_chain`, an informative trail of the prior `key_grant_id`s; no row supersedes or removes a wrap ([CC 3.3.2](part_3_the_namespace.md#3.3.2)) |
| Stream/epoch-addressed grant rotation | `(stream_id, epoch[, recipient])` | `federation_stream_chunks(stream_id, seq)` | The same `rotation_chain` trail **on the new axis**; a rotation is a new row under a new axis identity |

**Epoch triggers** carry the forward-secrecy guarantee. Once a member leaves, subsequent content is sealed under a key that member cannot derive.

| Trigger | Behavior | Forward-secrecy implication |
|---|---|---|
| Member removal | **MANDATORY rotation** (coalesced per below; exempt for ungated public broadcasts per below) — the forward-only-unsubscribe enforcement | Subsequent epochs sealed under a DEK the removed member doesn't have |
| Member addition | Epoch advances — an MLS Add is a commit, so the exporter secret and every per-stream DEK derived from it change; what a joiner receives is the tier's rule ([CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16)), and catch-up exists only for a **kept** stream | A new member derives the current epoch's DEKs from the group and no earlier epoch's; for a stream kept with `history_on_join: full` the earlier epochs reach the joiner as its producer's `key_grant:stream:v1` wraps, bounded by the catch-up bound below; an unkept stream has no catch-up by design |
| Time / bytes | Optional hygiene rotation | Operator policy; default off |

**Removal coalescing.** The substrate MUST **coalesce removals**: all removals concluded within one coalescing window **T** are batched into a **single** epoch rotation covering the whole batch, realised by one Commit. **T** defaults to 2 s. It is the grain of epoch rotation, and a stream's head falls on an epoch boundary ([CC 5.3.3.8](#5.3.3.8)). Coalescing caps the rotation rate at 1/T **regardless of churn**: ≤ 1,800 epochs/hr at T = 2 s. It bounds removed-viewer exposure to ≤ T at a producer that holds the removal. On a live stream a removed member's exposure window is therefore `≤ T` from the instant each producer holds the removal, never "until the next scheduled rotation". From the instant a producer first holds a removal it uses the previous epoch's key for at most T, and after that it uses no key until a standing Commit realises the removal. A producer the removal has not reached seals under the earlier key until it arrives, and this section sets no bound on that delay. A sealed write at rest is outside the window: each minter rotates before its next sealed write ([CC 4.4.3.22](part_4_composition_governance.md#4.4.3.22)). The reason is cost: at broadcast scale, naive per-removal rotation is unaffordable. With a large audience and ordinary churn, one rotation per departure makes the flat-unicast cascade cost more than the content fan-out itself.

**Public-broadcast exemption (normative; a `public` community's live stream, [CC 3.2](part_3_the_namespace.md#3.2)).** The exemption covers a `live_stream` of a `public` community ([CC 3.2](part_3_the_namespace.md#3.2)), and its viewers are not gated. A viewer needs no seat: grants are issued to any requester, with no admission ceremony. The publisher of a stream there MUST be a member seated on the room's roster. A binding by a key that is not is refused, `av_binding_publisher_not_member` ([CC 5.3.3.5](#5.3.3.5)), so a removed member publishes nothing further there. Such a stream carries **no confidentiality claim against departed viewers**. Anyone, including the departed viewer, can re-subscribe and receive the current DEK on request. For such streams, member removal MUST NOT force rotation. Rotation there buys nothing and costs the full cascade. The time/bytes hygiene rotation still applies, and so do the nonce-space bounds of [CC 5.3.3.1](#5.3.3.1). Rotation-on-removal remains **MANDATORY for every gated roster**. A roster is gated where viewing its stream needs a seat on it, which is every stream outside a `public` community. There the DEK *is* the access-control boundary and the forward-only-unsubscribe guarantee is real.

**Rekey conforms to MLS TreeKEM ([RFC 9420](https://www.rfc-editor.org/rfc/rfc9420), normative).** The epoch-DEK rekey on member change is the MLS TreeKEM construction. It is an O(log N) path rekey, with the commit signed once. It carries RFC 9420 blank-node / unmerged-leaf handling and parent-hash tree integrity. The hybrid KEM (X25519+ML-KEM-768) is the MLS ciphersuite's HPKE KEM. Inside the tree a node key is derived by the key derivation that the pinned X-Wing revision gives for HPKE use, the construction [CC 5.4.4](#5.4.4) pins.

**One DEK per `(stream_id, epoch)`, two distributors (normative).** For the live participants of a call the epoch DEK is **derived from the group's MLS exporter secret for that epoch** (below). MLS is the rekey and live distributor, and there is no second key. The same DEK is wrapped as `key_grant:stream:v1` rows, one per recipient, with `wrap_algorithm: v2` ([CC 3.3.2](part_3_the_namespace.md#3.3.2)). The wraps are for late joiners, recordings and anyone the audience admits. They are made **only for a stream that is kept**: one its producer keeps, by `history_on_join: full` or by issuing these wraps. An unrecorded live call wraps nothing: its DEK exists only inside the live group. So an ordinary call keeps the forward secrecy MLS gives it and leaves no durable wrap that could later open it.

**Per-stream DEK under the group exporter (normative).** "One DEK per `(stream_id, epoch)`" is read literally. The epoch DEK of a `live_stream` is **derived** from the group's MLS exporter secret for that epoch. The derivation uses an **empty exporter context** so every implementation derives the same bytes, and the stream is bound by a KDF after it:

```
DEK(stream_id, epoch) = HKDF-SHA256( ikm  = MLS-Exporter(label = "ciris-stream-dek/v1", context = "", length = 32),
                                    salt = "",
                                    info = b"ciris-stream-dek/v1" ‖ stream_id_utf8 ‖ epoch_be8,
                                    len  = 32 )
```

One label serves both the exporter call and the `info` tag. `epoch_be8` is the `u64` epoch big-endian, the encoding of [CC 5.3.3.1](#5.3.3.1), and `stream_id_utf8` is the stream id spelled there, 67 or 69 bytes. No length prefix is needed, for the reason that section gives: the tag has a fixed length, the id's own first bytes say which of its two forms it has, and the suffix is 8 bytes. A `key_grant:stream:v1` wraps **this** per-stream DEK and therefore opens exactly one stream. The exporter secret itself is never wrapped. So one participant's kept stream never opens another participant's unkept stream in the same epoch. Above, "No second key" means no second *distributor*; a derivation under the one MLS secret is not a second key. Conformance is checked against a known-answer test set published with the release. The 5.3.3.1 nonce prefix is unchanged and already keys on the epoch DEK.

**Kept, changed mid-stream (normative):** `history_on_join` is set per stream by its producer ([CC 2.1](part_2_the_grammar.md#2.1)). A call is N such streams, and no room policy makes another producer's stream kept. Turning kept on mid-stream wraps the current and later epochs. Earlier epochs' DEKs were never wrapped and are gone. Turning it off is forward-only. Wraps already issued are not unmade: `withdraws` on a `key_grant` concludes nothing ([CC 3.3.2](part_3_the_namespace.md#3.3.2)). Wrapping stops from the next epoch.

**"Recorded" is not a field:** a stream is kept when its genesis envelope carries `history_on_join: full` or when `key_grant:stream:v1` wraps exist for it. The recording is the after-the-fact `video` blob with `derived_from: stream_id` ([CC 3.3.13](part_3_the_namespace.md#3.3.13)). Any retention promise rides the producer's `consent:deletion_sla:*`.

**Mechanism by content class, never by deployment (normative).** Membership-group key agreement is RFC 9420 MLS (TreeKEM, ciphersuite 0x004D X-Wing). The suite is X-Wing KEM, ChaCha20-Poly1305, SHA-256 and Ed25519. Its codepoint `0x004D` is a provisional value private to this network, not an IANA assignment, and no interoperation with another MLS stack is claimed. Under this suite confidentiality is hybrid post-quantum. The signatures inside MLS messages are classical, by Ed25519. A node applies an MLS message only as the `message` of a row signed under the composite of [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7) (*The handshake as rows*, below). So the Ed25519 signatures inside these messages are evidence inside such rows, and confer nothing outside one. No family carries an MLS application message: chat content is rows, and the group's exporter keys scope only addressing and live call media (below). A break of Ed25519 forges no row and injects no MLS message, and recorded traffic is not opened later. **People, not infrastructure, join a room (normative).** A member's leaf is one per device. The leaf's signature key is a separate Ed25519 key, which the device's MLS library generates and holds. The member's device key signs one vouching row for that key and signs no MLS message. The device key is a person's roster key on that device ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)), an agent's key, or in a private room the room key ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)). A KeyPackage is signed by its leaf's key, and it is accepted only with a live vouch for that key. A node key is never a leaf and never vouches for one. No room kind is excepted, a `self` room included. The leaf stands for the device: a roster key lives on one node, and a node holds at most one roster key of a self ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)). So a leaf is delivered to the node that holds its device key, replaced when that key is superseded, and removed when that key's occurrence is revoked or its seat ends. A leaf has two more ends: it is lapsed when its vouch is past its term, and withdrawn when the signer withdraws the vouch.

**The leaf vouch (normative).** The vouching row is `mls:leaf_vouch` ([CC 3.1.4](part_3_the_namespace.md#3.1.4)), authored by the member and signed under the member's device key. It states `suite`, the constant 0x004D. It states `valid_from` and a required `valid_until`, at most `leaf_vouch_max_secs` after `valid_from`, which is 30 days. A shorter end is allowed, and the signer's withdrawal ends a vouch early. A device SHOULD renew at half the term. The row carries `leaves`, an array of blinded elements ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)), one for each room vouched for. The array's length is exactly 1, 8 or 32, padded with random digests, and a row of any other length is refused, `leaf_vouch_presentation_invalid`. Each entry discloses as `[leaf_key, room, suite]`: the leaf's Ed25519 public key of 32 bytes, the room's derived id, and the suite. A member of more than 32 rooms signs more than one row. In a private room the room key signs a row of one entry. The entries are blinded so that a room sees its own entry and no other. No fold or admission of the row reads an entry, and the leaf's door reads the one presented to it ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)).

**The door of a leaf (normative).** The LeafNode's credential is an RFC 9420 `basic` credential whose identity is the presented vouch statement, carrying exactly one disclosure, that room's. The row is presented only inside the MLS group of the room it discloses. It is placed at that room's scope and reaches that room's audience. A row that vouches for several rooms is placed at `self`, and each room sees only its presentation. A joiner's row of one entry is placed as the joiner's acceptance and KeyPackage are. A presentation discloses exactly one entry, and a row presented with none or with more than one is refused at that room's door, `leaf_vouch_presentation_invalid`. Every Add, Update and Commit path checks every LeafNode a Commit carries against its vouch: the committer's, and each one the Commit adds or updates. The vouch is checked under the member's device key. A path refuses a leaf whose vouch is absent, ended, for another room, for another leaf key, or under a key that is not the member's. The five refusals are named in that order: `leaf_vouch_absent`, `leaf_vouch_ended`, `leaf_vouch_other_room`, `leaf_vouch_other_leaf` and `leaf_vouch_not_by_member`. `leaf_vouch_presentation_invalid` is named before the five. A vouch's term is half-open: it is in force at an instant `t` where `valid_from ≤ t < valid_until`. A vouch presented before its `valid_from` is refused `leaf_vouch_absent`, since no vouch is in force for that leaf at that instant. The vouch names the room and not the epoch. It covers that room's MLS groups, the chat group and its call groups, with the same vouched leaf key. A door recomputes from a group's id that the group is of the room the vouch names ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A renewal's vouch names a fresh leaf key, installed by the same Update: the old leaf key signs the Update, and the new LeafNode carries the new key. A lapsed leaf's signature is accepted on exactly an Update that replaces it. Its application messages are refused, not held. Members MAY remove a leaf that stays lapsed. The group's exporter keys scope two things and only two.

| What the exporter keys scope | The keys |
|---|---|
| **addressing** | the record secret and the destination secret of [CC 5.4.1](#5.4.1) and [CC 5.4.6](#5.4.6) |
| **live call media** | the stream DEK seed exported under `ciris-stream-dek/v1`, then the HKDF over the label ‖ `stream_id` ‖ `u64_be(epoch)` above |

**The handshake as rows (normative).** A KeyPackage, a Commit and a Welcome each ride an authored `scores` row, of the families `mls:key_package`, `mls:commit` and `mls:welcome` ([CC 3.1.4](part_3_the_namespace.md#3.1.4)). Each row carries the serialized MLS message as one byte string, `message`. It is a sealed member, not a blind one, so a subject request does not reach it ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)). A node applies an MLS Commit, KeyPackage or Welcome only as the `message` of a row of its family, and never one received any other way. A proposal or other handshake message that arrives outside such a row is refused.

A member's door makes three checks of the bytes in `message` before any group state changes. The row's `group` equals the group id inside `message`. The member tree it checks is derived from that row's `message`, never supplied beside the row. The MLS sender inside `message` is a leaf whose vouch is by the party the row's signer speaks for. The party is read as [CC 4.4.3.30](part_4_composition_governance.md#4.4.3.30) *Who a party is* reads it, at that row and never at a later head. A person's roster key speaks for that person, and an agent key for itself. A room key speaks for its voice, the voice whose key roster seats it ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)), so in a private room the row and the vouch are both signed under the room key. A row whose signer speaks for no party is refused. So a second device of one person may carry that person's Commit. Only a member can read a Commit's sender, so only a member makes these checks. A node that is not a member concludes nothing from an `mls:*` row beyond its signer, its place and the members outside `message` that this section reads.

A KeyPackage row is authored by a member's device key, and the KeyPackage it carries is signed by the leaf key that device's vouch names. The node that reads the MLS message makes two checks of a KeyPackage, at the row's admission or at the Add. The KeyPackage's own signature verifies under its leaf signature key ([RFC 9420](https://www.rfc-editor.org/rfc/rfc9420), section 10). That key is one that a live vouch by the same member names for the room at suite 0x004D. A KeyPackage that fails either check is never committed and never spent, and it is passed over in deciding whether the last-resort one is served. A seated member's KeyPackage row is placed at the room's scope. A person not yet seated publishes no KeyPackage ahead of an invitation. A joiner's KeyPackage row is placed as the joiner's own `membership:acceptance` is placed, and that acceptance names it under `refs.also.cites` ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)). The Commit that adds the joiner spends that KeyPackage and no other. An acceptance in a room whose group is keyed by MLS that names no KeyPackage seats the member with no leaf. The leaf follows when a KeyPackage of theirs at the room's scope is committed. A KeyPackage is spent when a standing Commit that names it is held, and a node serves no spent KeyPackage. A last-resort KeyPackage, marked so by the `last_resort` extension RFC 9420 defines inside the KeyPackage, is served while no other KeyPackage of that device is unspent, and use does not spend it.

A Commit row is authored by one member's device and is never counted. It decides nobody's membership, which the roster's count decides ([CC 3.3.4](part_3_the_namespace.md#3.3.4)). It is placed at the room's scope. It names its MLS group in `group`, and a Commit that names none is the chat group's. It names in `refs.head` the roster head it realises, in `refs.prev` the Commit it extends, and under `refs.also.cites` each KeyPackage it spends. A group's first Commit names no `refs.prev`. A Commit stands only where it realises every removal concluded in the past of the roster head it names. A member checks a Commit against the tree it derived from the `message` of rows it holds. A node that holds no tree has none to check, and there the Commit does not stand and its KeyPackages are not spent.

A call group's Adds spend seated members' KeyPackages placed at the room's scope. Any leaf of the call group MAY commit an Add to it, and that Commit's `refs.head` is the room's roster head.

Two Commits that extend one predecessor are two claims on one slot ([CC 2.7.7](part_2_the_grammar.md#2.7.7)). Both stand as two branches, and no instant, arrival or digest ranks them ([CC 2.7.6](part_2_the_grammar.md#2.7.6)). A later Commit that names both, in `refs.prev` and `refs.further_prev`, decides. A member of the branch it does not extend rejoins in one of two ways. Where it holds the fork point's state and its leaf is in the deciding line's tree, it applies that line. Otherwise another member re-adds it from one of its unspent KeyPackages or its last-resort one, and it rejoins by that Add's Welcome. No family carries a GroupInfo, so no member rejoins by an external commit. A call's media key is derived only from a standing branch. A producer SHOULD let the proposer of the roster head commit first. That is a convention and never a test of validity.

A Welcome row is authored by the committer, and its `sub` is the one joiner. It is placed at `self` with the joiner named, and is held by the committer's own nodes and the joiner alone. It names the Commit it follows under `refs.also.cites`. Its `message` is the Welcome wrapped as [CC 5.4.4](#5.4.4) states, and the row's own signature is the Welcome's sender authentication. The row is signed by the committer of the standing Commit it cites. A joiner refuses a GroupInfo whose signer is not that committer's vouched leaf.

**Content at rest** is chat bodies, files, and kept or recorded streams. It is sealed under content DEKs carried by a flat per-recipient `key_grant` cascade on three axes ([CC 3.3.2](part_3_the_namespace.md#3.3.2)).

| Axis | What it carries |
|---|---|
| `key_grant:epoch:v1` | the community epoch DEK, rotated by an epoch bump on removal |
| `key_grant:stream:v1` | one DEK per stream and epoch, for chunk DAGs and kept audio and video |
| `key_grant:content:v1` | self and family whole blobs |

The MLS group never keys a chat body. Which mechanism applies is fixed by the content's class and is not a deployment setting. The tree's advantage is one-to-many commit aggregation among live members. The flat cascade is one grant per recipient over whatever delivery the transport offers. Neither displaces the other. The split is **wire-invisible**: tree position rides the opaque `key_grant` payload, and there is no schema migration.

**Forward secrecy** is forward-only by default, by rotation on departure ([CC 4.5.12.1](part_4_composition_governance.md#4.5.12.1)). **Post-Compromise Security (PCS)** is **not provided by default**. A deployment MAY enable it by requiring periodic TreeKEM key-updates (member self-updates). A compromised current member then heals on the next commit. A deployment that does not enable it stays forward-only.

**Catch-up bound**: `min(operator depth cap, chunk-eviction horizon)`. The depth cap is an operator setting, not a substrate constant. Operators MUST ship the depth cap **with** the cascade. Without it the per-rekey Contribution count is unbounded: 10⁶ for a million-recipient roster. Three distinct windows are NOT conflated: the chunk-eviction horizon, grant durability, and the holding claim's 72 h liveness ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)). A catch-up request against an evicted epoch returns **`ContentMiss` — fail-honest, no silent gap** (the fail-honest invariant).

## 5.2 `family` — Structural invisibility — no holding claim leaves a bounded cohort

Every row has an **audience**: the nodes it may reach ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A row is served to a node in its audience and to no other, and a node holds a row only when it is in that audience. This is one rule at every tier, and only the roster changes size: `self` and `family` are not a special case but the audience rule applied to the smallest rosters.

| `cohort_scope` of the row | Its audience | What a node outside the audience learns |
|---|---|---|
| `self` | the owner's own nodes | nothing, not even that the content exists |
| `family` | the nodes of the family's current members | nothing, not even that the content exists |
| `community`, `affiliations` | the claimed nodes of the roster's members | nothing of the content, of the roster or of who holds it |
| `community`, in a public room ([CC 3.2](part_3_the_namespace.md#3.2)) | the claimed nodes of the roster's members | the listing, the holding claims and, by asking a member's node, the content and the roster |
| `species`, `biosphere`, `federation` (the Commons) | every node | everything: the holding claims here are the holder directory ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)) |

**What a row carries (normative).** A row carries its audience to the rows it names, when it is concluded, sits in the same room as the row it names, and its signer is already in that row's audience. So a joiner holds the rows its own admission names, and a reply carries the row it answers to a later joiner. A row leaves its room only by its own signer's act: a row that names it from elsewhere carries it only when the same key signed both. No member carries another member's signed row out of a room ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Since a row waits for what it names ([CC 2.7.3](part_2_the_grammar.md#2.7.3)), what a reply carries to a reader follows from the reply and the rows that reader is already served.

A row placed in a room is in the audience of the room's roster as it stands when a node replicates it. A member admitted later receives what the tier gives a joiner, and no more ([CC 4.4.3.10](part_4_composition_governance.md#4.4.3.10)). The keys a roster row seats or removes are always within its audience.

Within every cohort, holding claims, custody reports, target replication and anti-entropy run exactly as at every other tier ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). Carrying a sealed frame for someone else is not being in its audience; who may carry is the rule of [CC 5.4.6](#5.4.6).

**Which of a member's nodes.** A node is in a cohort's audience only through its owner's membership, and the owner chooses per node which of their cohorts it serves ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). A node with no owner is in no cohort's audience.

**A row about a party reaches that party.** A row that names a node, or a grant issued for it, is always served to that node ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). A row placed at `family`, `community` or `affiliations` may name only keys within its audience, and one that names a key outside it concludes nothing, with the reason `subject_outside_audience` ([CC 2.1](part_2_the_grammar.md#2.1)). So at those scopes the person a row is about is always in its audience. What a duty-holder's record shows the person it names is the rule of [CC 4.5.5](part_4_composition_governance.md#4.5.5). The one row about a person that does not reach them is the author's own `self` note, the last boundary case below.

**No holding claim leaves a bounded cohort (normative).** When a Contribution carries `cohort_scope: self` or `cohort_scope: family`, the substrate MUST NOT emit any holding claim observable outside the cohort ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). The `custody:ack:v1` report is placed at the content's scope and replicated to members only ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)). The bytes are delivered to admitted members of the self-collective ([CC 3.3.6](part_3_the_namespace.md#3.3.6) `identity_occurrence`) or the family ([CC 3.3.4](part_3_the_namespace.md#3.3.4)) through the at-rest encryption flow, never through the public holder-discovery directory. The holding claims of `community` and `affiliations` content reach the roster's members only, in the same way. The Commons' holding claims are at federation scope and are the holder directory.

**What an outsider cannot do.** The privacy property is structural, not policy:

- A non-member peer cannot issue `ContentFetch` for the bytes because no holding claim it can observe names a holder ([CC 2.7.5](part_2_the_grammar.md#2.7.5)).
- A non-member peer cannot discover that the bytes exist through the substrate: the only attestations that refer to them are scoped to the cohort and never federate beyond it ([CC 2.7.5](part_2_the_grammar.md#2.7.5)).
- This is **structural invisibility**: the privacy comes from what the wire format can carry, so no operator of a node outside the audience can switch it off. It is no operator's policy and no legal undertaking. A node inside the audience holds the rows it is served, a hosted member's node included ([CC 1.13.3.3](part_1_foundation.md#1.13.3.3)).

> **Scope (normative):** structural invisibility buys **content-holding confidentiality only** — it is NOT relationship-existence, metadata, traffic-analysis, or unobservability privacy. The bounding non-goals are stated canonically at [CC 1.13.3.1](part_1_foundation.md#1.13.3.1); do not represent CEG as providing the stronger properties.

**What moves to a peer (normative).** Being in a row's audience means the row may be served to a node, not that it is sent. A row moves to a peer when it is requested or required, and appropriate ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). It never moves because it is federation-tier: that tier means a row can be shared and may be public, not that it is copied to everyone.

| A row is | when |
|---|---|
| requested | the peer itself pulls for a subject or a dimension ([CC 5.3.2.9](#5.3.2.9)); an automatic diff is not a request |
| required | the peer must hold it to seal, address and take part: the consent-free set of [CC 5.4.6](#5.4.6) and the rows of the cohorts it belongs to |
| appropriate | its audience names the peer: it is addressed to the peer, is about it, or is placed in a cohort it is in, the family's replication tier and audience deciding ([CC 3.1](part_3_the_namespace.md#3.1), the family model) |

A `consent:replication` grant ([CC 3.3.7](part_3_the_namespace.md#3.3.7)) names the class it moves and moves that class and nothing else; it does not make a peer a mirror of the grantor's corpus. Anti-entropy over the commons is what serve seats do among themselves. A seat offers a person's node only what is required or appropriate for it, and the rest waits on a pull ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A node with no owner is offered no more than that. It holds what it must to seal to and address the peers it dials, and what it was asked to hold, which is what a peer referred to it asks of it ([CC 5.4.6](#5.4.6)). It is never a copy of the mesh. What is required moves before any walk, so a fresh grant or a contact's own row never waits behind history. What is offered unasked is the live state, and a superseded row moves on request.

**What a node holds from a stranger (normative).** A stranger is a key outside the node's trust set ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34), [CC 3.2](part_3_the_namespace.md#3.2) *The outside voice*). A node is bound to hold a stranger's federation-scope row only while a row by a key in its trust set names it: a vote, a reply, a citation or a vouch. A node MAY hold any other row a stranger offers, the public record of a key or of a binding among them. It holds such a row for its own convenience and MAY evict it at any time, within the limit of [CC 2.7.3](part_2_the_grammar.md#2.7.3). An evicted row is lost to nobody: it is its signer's to offer again, and a row that a trusted key later names is fetched then. Eviction is never a refusal and never a finding about the signer, as a match is none ([CC 2.7.3](part_2_the_grammar.md#2.7.3), [CC 4.5.7](part_4_composition_governance.md#4.5.7)). A row whose audience names the node, and a row that is required for it, is no stranger's Commons row (the tables above).

**Substrate enforcement**:

```
On admission of a Contribution C with cohort_scope ∈ {self, family}:
    # (1) STRUCTURAL INVISIBILITY — UNCONDITIONAL:
    substrate MUST NOT emit a holding claim for C's evidence_refs bytes outside the cohort
    substrate MUST NOT propagate C beyond the self-collective / family scope
        via any other directory or discovery surface
    # (2) AT-REST ENCRYPTION — the CC 4.4.3.16 cascade, always on (CC 4.4.3.15):
    recipients := if cohort_scope == self:   all current identity_occurrences of C.attesting_key_id whose node's allow list names the cohort (CC 6.1.5.3)
                  if cohort_scope == family: all current occurrences of the members of family per C.family_id whose node's allow list names the cohort (CC 6.1.5.3)
    FOR each recipient r:
        kem := resolve_encryption_keys(r.key_id)    # current occurrence's encryption_pubkeys (CC 3.3.6.1)
        IF kem is None OR kem.ml_kem_768 invalid:
            # FAIL-SECURE: no valid v2 wrap target ⇒ EXCLUDE r from the grant.
            # MUST NOT fall back to plaintext or to wrap_algorithm v1.
            # NOT SILENT: emit hard_case:recipient_excluded:{scope_key_id}
            #   (CC 3.4.4, which defines the closed reason-set) INTO the self/family
            #   scope — recipient r, reason, + the skipped Contribution's envelope
            #   ref. Scoped to the cohort; never federates beyond it (CC 5.2
            #   invisibility preserved).
            skip r   # content stays encrypted + unreachable to r until r registers encryption_pubkeys
        ELSE:
            substrate MUST wrap C's DEK via key_grant (CC 4.4.3.16, wrap_algorithm v2)
                to kem.{x25519, ml_kem_768}
```

**Two layers, not one.** (1) **Structural invisibility** — holding claims that never leave the cohort + non-propagation beyond scope — is the **unconditional** guarantee: no discovery attestation federates. (2) **At-rest encryption** — the CC 4.4.3.16 DEK cascade — is **defense-in-depth** (against local-disk forensics, the host operator, or the cloud-substrate operator). It is always on: a body written at a self, family, community or affiliations tier is sealed by the substrate, and no operator switch turns that off. It uses `wrap_algorithm: v2` (hybrid PQC, CC 4.4.3.16), never v1. At those tiers the only plaintext bodies are those of authorized infrastructure communities and public rooms, which [CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4) places at federation scope, holding claims included.

**Composition with the at-rest encryption flow**: the store wraps the DEK (`wrap_algorithm: v2`) to every current recipient occurrence ([CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16), [CC 2.7.8](part_2_the_grammar.md#2.7.8)): the owner's occurrences at `self`, and every occurrence of each member at `family`. An occurrence whose own key a live allow list names, and whose list does not name the cohort, receives no wrap ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). New occurrence / new family-member admission triggers retroactive `key_grant` emission for all extant `cohort_scope: self|family` content (the "I bought a new phone and want my history" / "I added Carol to the household" flows from CC 3.3.4 worked example).

**Recipient encryption-key resolution + fail-secure exclusion.** The wrap target is **not** a recipient's signing key. `wrap_algorithm: v2` needs the recipient's `{x25519, ml_kem_768}` **content-KEM** keys, which the recipient self-certifies via its `identity_occurrence.encryption_pubkeys` ([CC 3.3.6.1](part_3_the_namespace.md#3.3.6.1)); the substrate resolves them by `resolve_encryption_keys(key_id)` = the recipient's current (non-superseded, within-`valid_until`) occurrence → its `encryption_pubkeys`. Because this layer **mandates v2**, a recipient whose current occurrence carries **no valid ML-KEM-768 key MUST be fail-secure *excluded*** from the grant, and the content remains encrypted and unreachable to it. The substrate MUST NOT fall back to plaintext or to `wrap_algorithm: v1`. To be an at-rest-encryption recipient, an identity MUST have an occurrence carrying `encryption_pubkeys` that the sealer holds. This is the non-maleficence / fail-secure default: a missing key denies access, never downgrades the protection.

**Exclusion MUST NOT be silent.** A bare `skip` makes a fail-secure exclusion indistinguishable from "the family went quiet" — a soft-censorship vector for a buggy or malicious substrate, and a contradiction of the spec's own `hard_case:*` attestability grain. On every fail-secure skip the substrate MUST emit **`hard_case:recipient_excluded:{scope_key_id}`** ([CC 3.4.4](part_3_the_namespace.md#3.4.4), which defines the closed `reason` set) **into the affected self/family scope itself**, carrying the excluded recipient's `key_id`, a `reason`, and the skipped Contribution's envelope ref. This is so that the excluded member (who still sees cohort-scoped attestations) has something to audit and remediate. The event is cohort-scoped: it MUST NOT federate beyond the self/family (the CC 5.2 invisibility promise is preserved; the *fact* of the family's content is not leaked by its exclusion events).

**A write its own author cannot open is refused (normative).** A sealer MUST NOT seal a write where its author has no wrap target among the write's recipients: no current occurrence of the author, and no node the author owns, is wrapped to ([CC 3.2](part_3_the_namespace.md#3.2)). The rule covers every write sealed at rest under a cohort's content key, a chunk and a stream's segments among them. It does not cover a message sealed to one named recipient, such as a contact request, an invitation or a key grant. The sealer refuses the write and stores nothing, `write_author_has_no_wrap_target`. The check is the sealer's own, made over the roster and occurrences it holds when it seals. It is no verdict about the row, and no other node repeats it. Where the author has a wrap target and another recipient has none, the write is sealed and that recipient is excluded as stated here.

**Locality dividend**: `cohort_scope: self|family` content is the bulk of daily activity (family photos, personal notes, in-household device chatter), and that bulk never federates. Operators do not configure this; the wire format enforces it.

**Boundary cases**:

- A `cohort_scope: self` Contribution that is later promoted via `supersedes` to `cohort_scope: community` emits its holding claims at the new scope, on the NEW Contribution, at promotion time. The original `cohort_scope: self` Contribution's bytes remain structurally-invisible at federation; only the promoted scope's bytes propagate.
- `cohort_scope: self` content with `subject_key_ids` containing a non-self party (e.g., a private note Alice writes ABOUT Bob) is admitted and stays in Alice's self-collective. Bob does NOT receive a key_grant unless Bob is also in Alice's self (not the case for two distinct identities). Bob's [CC 2.3](part_2_the_grammar.md#2.3) subject-side revocation authority over the note still composes, but the bytes never reach Bob without Alice's explicit re-emit at a higher cohort_scope including Bob.

## 5.3 `endpoint` — Endpoint shapes

This section specifies the endpoint shapes below for the discovery and transparency surfaces. Wire-format consumers read these.

### 5.3.1 `witness` — Transparency Services and Receipts

Transparency keeps a producer from showing one history to one party and a different one to another. It follows SCITT ([RFC-9943], [RFC-9942]). A Transparency Service keeps its own append-only log, registers Signed Statements in it and issues a Receipt for each. No service signs over another party's root, and no directory of witnesses exists.

**What a service does (normative).** A service is offered a Signed Statement, a `COSE_Sign1` of this form ([CC 2.6.1](part_2_the_grammar.md#2.6.1)). It registers the statement's deterministic encoding, with an empty unprotected header, as one leaf of its own log ([CC 2.7.11](part_2_the_grammar.md#2.7.11)). It answers with a Receipt: a `COSE_Sign1` under the service's own key that carries an inclusion proof of that leaf ([RFC-9942]). The Receipt states the service's identity, the subject of the registered statement and the service's own instant of issue. It rides in the statement's unprotected header, label 394, and no signature of the statement covers it ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A service keeps one log under one identity.

**What a Receipt says.** A Receipt says that the named service registered the statement, and when. It confers no standing and adds no authority. A Receipt that does not verify is ignored, and it is never a fault of the statement. Anyone MAY run a service under their own key ([CC 2.7.11](part_2_the_grammar.md#2.7.11)). The audit log a node keeps of its own rows is no Transparency Service: it issues no Receipt and takes none.

**The services of a lineage (normative).** A lineage's charter MAY name `transparency_services` ([CC 3.2](part_3_the_namespace.md#3.2) T6). The services a charter names in `transparency_services` register the lineage's heads. The member is a set of at least two identity references, each to a composite key. `receipt_quorum` is exactly ⌊n/2⌋ + 1 of the n services named. `receipt_cadence_secs` is how often a named service issues a Receipt again for an unchanged head. The three members are present together or not at all ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A charter that carries none of them names no services. Its head is then current when the holders have counted it and it descends from a head the reader holds out of band, the pinned bundle ([CC 5.3.4](#5.3.4)).

**Naming a service binds nobody.** A charter that names a service confers no standing on it and places no duty on anyone ([CC 3.2](part_3_the_namespace.md#3.2)). The service's part is its own signed act, the Receipt, and no ceremony of acceptance exists ([CC 3.2](part_3_the_namespace.md#3.2)). A named service that issues no Receipt does not count, and nothing else follows.

**Independent.** A service is **independent** of a lineage when it is none of that lineage's holders or seats and none of them owns it. Only an independent service counts for a lineage, so a lineage's own services never count for itself.

**A head and its registration (normative).** A lineage's head is the bundle in force ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). `lineage_key_id` is the bundle's `family_key_id`, and a head's position is the bundle's `version`. A holder's statement over the bundle is the Signed Statement a service registers. A service's first registration for a lineage is the lineage's first bundle, or a head that descends from it. Each later one is a head that descends by `prev` from the head the service last registered. On the way each bundle counts on its predecessor's live holders. A service registers one head for each lineage and position. It MUST refuse a second head at a position it has registered, and it keeps both heads as evidence. So a fork gets no Receipt from a service that registered the other head.

**Receipted and fresh (normative).** A head is **receipted** when Receipts for it from `receipt_quorum` distinct independent services are held. The services are those the charter of the head's predecessor names, and for a first bundle its own charter. They are never those of the head's own charter, which a fork head chooses. A head is **fresh** at an attaching edge when its newest counted Receipt was issued within `attach_window_secs` before that edge's own signed instant ([CC 3.2](part_3_the_namespace.md#3.2) T4a). No node's clock enters that reading. Each named service MUST issue a Receipt again for an unchanged head at least once per `receipt_cadence_secs`. So a stable lineage stays attachable with no act of its holders.

*Fork attempt.* A head that the lineage's holders counted and that does not descend from the lineage's receipted head is a **fork attempt**. A node that holds one MUST record it once per `(lineage_key_id, fork point)` and raises `hard_case:lineage_fork_attempt` ([CC 3.4.2](part_3_the_namespace.md#3.4.2)). The fork point is the nearest ancestor on the receipted chain. The node counts and does not store further attempts off the same point. So a holder of those keys can file one fork off a point and show a different fork off it to a reader at its first view. A node that recorded the first holds a count of the second and not its head, and only the reader that was shown it holds it. A fork attempt is a tip, and it folds as any tip does.

*Equivocation.* Two heads of one lineage at one position that each hold a receipt quorum are **equivocation**, `hard_case:lineage_equivocation`, and the two heads are tips that fold under T6. Because the quorum is a strict majority of the services named, at least one service registered both, and its two Receipts name it.

*Silence.* A lineage whose newest counted Receipt is older than its charter's `receipt_cadence_secs` is *silent*. It is reported on the trust surface as a liveness signal under [CC 3.2](part_3_the_namespace.md#3.2) T4, never a validity leg. Its effect is on *attaching* (T4a), where a silent lineage becomes unattachable once `attach_window_secs` lapses and attachable again on the next Receipt. `attach_window_secs` is the charter's attach window ([CC 3.2](part_3_the_namespace.md#3.2) T4a), distinct from `receipt_cadence_secs`, which is the services' cadence and the liveness signal.

**Where a head is served.** `GET /v1/trust-root/lineage-head` serves a lineage's heads with the Receipts held for each ([CC 5.3.4](#5.3.4)). No route of this section takes a cosignature. The tree-head cosignature of the earlier form, over `ciris.sth_cosign.v1`, and the route `POST /v1/transparency/sth/cosign` that carried it are [CC 8.11.26](part_8_appendices.md#8.11.26).

#### 5.3.1.1 `consistency-proof` — Receipts and their proofs (normative)

A Receipt means something only where the log behind it is append-only. A service's log is the SHA-256 tree of [RFC-9162], whose hashing is that of [RFC-6962]. Every root a service issues a Receipt under MUST be consistent with every root it issued one under before. The consistency check is the service's own, over its own log. A service checks no other party's tree, and no party signs over a service's root.

A lineage's head needs no consistency proof: it descends by `prev`, and a service checks that descent before it registers ([CC 5.3.1](#5.3.1)). A stream's log is its producer's. A stream's head after the first is offered to a service with a consistency proof from the head that service last registered for the stream. The proof is submission material beside the statement ([RFC-9942], label 396), never a payload member ([CC 5.3.3.8](#5.3.3.8)).

### 5.3.2 `transport` — Transport substrate for byte-level content

Wire-format Attestations carry claims; they don't carry bytes. When a claim's `evidence_refs[]` cites a SHA-256-addressed blob (e.g., an installer binary, a config file, an adapter package per `agent_files:*` per [CC 3.1.7 / CC 3.1.10](part_3_the_namespace.md)), the bytes travel via Edge transport substrate: `MessageType::ContentFetch` + `ContentBody` + `ContentMiss`. Holder-discovery via the `custody:ack:v1` `here` rows at the content's scope ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)); node-mode peers serve the bytes. A blob is offered and received only under the receipt gates of [CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3), and no blob moves without a receipt. Attestation envelope shape unchanged; SHA-256 in `evidence_refs[]` becomes resolvable to bytes through the substrate by a reader within the content's scope.

**The durable trace (normative).** The substrate's duties for an agent's reasoning trace follow the anchor rule of [CC 1.13.6](part_1_foundation.md#1.13.6): a trace is durable only when it is anchored on the record of an act. Every execution path that produces an external effect — every utterance, every tool call, every adapter-mediated emission — MUST close with a terminal result row (the closing action record of the agent's pinned trace schema, [CC 3.1.5](part_3_the_namespace.md#3.1.5)). The trace that row anchors is carried as `trace:complete:v1` ([CC 3.1.5](part_3_the_namespace.md#3.1.5)) or its post-scrub `trace_summary:{kind}`. An in-flight trace that reaches no terminal row is working state, not a record. The substrate MUST purge such a trace after a declared, bounded age (the orphan sweep) and MUST export a count of the traces it purges. The count is exported so an auditor can see how much is discarded while the contents stay, by design, unavailable. A substrate MUST NOT be read as having lost evidence when an unacted deliberation ages out. The orphan sweep can never erase evidence of a consequential act, and if it ever did the defect lies in the action-emission path, never in the purge. Until the totality of the terminal row over effect-producing paths is tested, the invariant MUST be represented as a named wager wherever the control is claimed, and the register carries its status. An operator needing interrupted-path forensics MUST enable a bounded, privacy-scoped incomplete-receipt plane as an explicit opt-in; it is not the default, and this document does not claim one exists on every surface.

#### 5.3.2.1 `holder` — Holder directory TTL + ContentMiss feedback

A `custody:ack:v1` `here` report is live for **72 hours** from its instant ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)); after that the holder reads *unknown*. This window is what a consumer reads to choose a holder, never a gate on offering or receiving a blob ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)). Consumer policy MUST attempt at most 2 holders in parallel and accept the first successful full-SHA verification. On `ContentMiss` (holder does not hold the blob) the consumer MUST NOT withdraw the holder's report: only its signer retracts a holding claim ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3) rule 4). The consumer records the miss and downweights the holder in its own holder resolution. The holder's own next acknowledgement reports `none`.

**The cap binds the whole-object fetch (normative).** "At most 2 holders in parallel" bounds the fetch in which each holder returns the whole object and parallel attempts duplicate the download. A chunked object ([CC 5.3.3.1](#5.3.3.1)) is fetched chunk by chunk, each chunk verified by its own seal and committed root, and the same rule applies at chunk granularity: no chunk is requested from more than 2 holders in parallel. How many distinct chunks a consumer keeps in flight with one holder is the implementer's, and the `ContentMiss` downweight above applies per holder on either path.

#### 5.3.2.2 `consent-revocations` — Consent revocations are NOT local-tier-eligible

A user's withdrawal of consent is the one signal federation peers rely on to stop propagating that user's data, so it MUST NOT rest unsigned and invisible to them. It MAY be in transit, unsigned, for at most the window below. The rule is **local-tier signature deferral** — self-attestations skip the composite signature path ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) locally and only sign at federation-tier promotion. This is sound for **producer-only-authority self-attestations**. **The discriminator is *whose act the row is*, NOT whether `subject_key_ids` is empty**: a row is local-tier-eligible iff it is the producer's own act under its own authority. Such a row MAY name a subject in `subject_key_ids` per [CC 2.3.1](part_2_the_grammar.md#2.3.1) and remains local-tier-eligible, because the row is the producer's own act. Examples are `observed:user:{hash}:*`, `epistemic:about:{key}:*`, an agent's own `consent:partnership_accept`, or the [CC 2.3.4](part_2_the_grammar.md#2.3.4) self-`identity:current` with `subject_key_ids=[self]`. Every listed subject keeps its withdrawal authority over the row under [CC 2.4.1.1 rule 2 or 3](part_2_the_grammar.md#2.4.1.1). A listed subject's later `withdraws` or `consent:state:revoked` is that subject's **own signed Contribution**, never a durable local row. The single carve-out is below: a **subject's own revocation** over a Contribution that names it.

**Consent revocations from subjects MUST NOT use the local-tier deferral path.** The rule covers a Contribution that carries non-empty `subject_key_ids`. Any subsequent `consent:state:revoked` emission OR `withdraws` admitted under [CC 2.4.1.1 rule 2 or 3](part_2_the_grammar.md) from a subject in that set MUST promote to federation-tier within **the window (24 hours by default, operator-tunable)**.

**Rationale**: subject-side revocation is the wire-format observability primitive that federation peers depend on to honor consent. If a user revokes consent in the local-tier scope of one agent's substrate, and that revocation is unsigned + unpromoted for an extended window, other federation peers continue propagating the user's data — exactly the failure mode this closes.

**Substrate emission**: substrate MUST emit `hard_case:consent_revocation_promotion_overdue` when a subject-side revocation has been local-tier for longer than the window without federation-tier promotion. LensCore composes `detection:consent:promotion_delay_pattern` on top (operator monitoring; not a slashing trigger on its own).

**Composition with the self-attestation pattern**: the CEG-native agent's `consent:partnership_accept` self-attestation (the producer-side half) MAY ride local-tier; the user's `consent:state:revoked` against the agent's stance Contribution (subject-side) MUST NOT. This preserves the cardinality win of deferral while closing the leak window.

**The consent tail: transit, not rest.** The "no local subject-revocations" rule and the consent-SLA promotion gate above are the **same invariant viewed from the two gates**, not a contradiction. A subject-side consent revocation — a subject-emitted `consent:state:revoked`, or a `withdraws` admitted under [CC 2.4.1.1 rule 2/3](part_2_the_grammar.md) from a subject named in the target's `subject_key_ids` — is **federation-tier by classification**. It MAY *transit* the local-tier write path while in flight (the producing occurrence's substrate accepts the unsigned envelope before promotion), but it MUST NOT *rest* there: a subject revocation is **never a durable local row**. Its only conformant terminal state is *promoted* (federation-tier, hybrid-signed per CC 5.3.2.7); *overdue-flagged* is a recorded breach of the window, not a resting state, and *settled local* is never reached. The substrate MUST drive it to federation-tier promotion within the window; the local tier is a momentary staging buffer for it, not a resting place.

**The overdue emission records the breach.** When the window lapses without federation promotion, the substrate MUST emit `hard_case:consent_revocation_promotion_overdue` (as required above). This emission is not merely observability — it is the signal the consent-promotion path keys off: the consent-promotion gate and the CC 5.3.2.7 `local ⟹ caller is the producing occurrence` read-gate read the **same** overdue state. Because both gates key off one shared signal, a subject revocation can never be simultaneously (a) invisible to federation peers under the local read-gate and (b) un-flagged by the consent-promotion gate. Keeping the two gates reading one state is exactly what closes the de-synced-gates case (CC 5.3.2.7).

**What the record shows when the substrate is at fault.** The overdue event is emitted by the substrate that holds the revocation. A substrate that drops a revocation it accepted unsigned emits nothing. The subject then holds no signed row, and the record shows no breach.

#### 5.3.2.3 `merge` — Cross-region merge intents — CEG-declared per subject_kind (normative)

With operational data joining the CEG-native replication stream ([CC 3.3.9](part_3_the_namespace.md#3.3.9)), the substrate runs **more than one merge policy**. The policy is a **normative property of the subject_kind, declared here** — the substrate reads and dispatches on the declaration; it MUST NOT infer policy per record type (the substrate enforces declared merges; it does not invent policy).

| subject_kind(s) | Merge intent | Semantics |
|---|---|---|
| `organization`, `org_membership` | **`lww_skew_bounded` + `withdrawal_forward_only`** | Stable-id grouping ([CC 3.3.9](part_3_the_namespace.md#3.3.9)); an admitted `withdraws` (deactivation) is forward-only — a later non-withdrawn write does NOT resurrect; else, among one attester's own writes, latest `asserted_at` wins; tie-break smallest `attestation_id` ([CC 3.5.1](part_3_the_namespace.md#3.5.1)). The forward-only here is the **lightweight authz flag**, NOT the [CC 4.4.3.15](part_4_composition_governance.md#4.4.3.15) DEK-cascade crypto path — Commons tier, no DEK exists. |
| the licence (`licensure:{authority_id}`, [CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)), written under the affiliation record's M-of-N quorum ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12), [CC 3.3.9](part_3_the_namespace.md#3.3.9)) | **`monotonic_quorum`** (the revocation merge below, on `license_id`) | A write with a lower `revision` than one held never wins the merge. Then the `MergeBallot` comparator: the greater `quorum_weight` stands, a weight being a count. At equal weight the more restrictive state stands: `revoked` > `suspended` > `active`. Two writes equal on both give one state, so no further step is needed. No signed timestamp and no content hash ranks two writers. |
| `revocation` + the three membership-revocations | **`monotonic_quorum`** (the original instance) | No revocation is refused for another, and none is withdrawn. A revocation has one state, so no comparator picks among the revocations of one subject: every admitted one stands. For `key:revocation:v1` the effective bound is the minimum `revoked_after` over all of them ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). `key:revocation:v1` merges on its subject `sub`, the revoked composite key's thumbprint ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)): the per-subject anti-rollback keys on the digest. The three membership revocations merge on the member `key_id`, since roster rows are addressed by `key_id`. |
| keys / attestations / occurrences / families / communities / location_proofs | Content-addressed idempotent admission | Same content → same `envelope_hash` → dedup; two rotations of one key are both kept, and a reader reads them as [CC 2.7.7](part_2_the_grammar.md#2.7.7) rule 2 states. |

**Skew-bounded admission (normative).** For every subject_kind merging by `lww_skew_bounded`, the substrate MUST reject at admission any envelope with `asserted_at > now + tolerance`, where `tolerance` is the [CC 2.6.7](part_2_the_grammar.md#2.6.7) clock-skew bound (±5 minutes; the existing `CLOCK_SKEW_VIOLATION` error class). Without this, a signer with a forward-skewed clock future-dates `asserted_at` and wins LWW indefinitely; with it, a forward-dated write can win for at most the skew window. This matters precisely because `org_membership` carries `role: OrgAdmin` — unbounded LWW on authz data is a role-escalation surface.

**The two quorums (restated from [CC 3.3.9](part_3_the_namespace.md#3.3.9) — different layers, different stewards):** the **steward-signature admission quorum** is NOT the **region merge quorum**. The first is an M-of-N set of statements over one payload ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)): the [CC 3.2](part_3_the_namespace.md#3.2) founder-quorum machinery at admit, Verify's layer. The second is `quorum_weight`, the `MergeBallot` tier-1 ordering above: the substrate's layer. The substrate's merge logic never counts steward signatures; Verify's admission check never orders merges.

#### 5.3.2.4 `attestation-tier` — The attestation tier model — local-tier write, query, promotion (normative)

Pins the **shared attestation surface** every implementation of the row store and the relay writes, queries and promotes through, so it is analyzable + modelable as one contract. The substrate exposes the *methods*; CEG pins the *wire/conformance semantics* every implementation MUST agree on. **No change to the 1+4 surface** ([CC 1.7](part_1_foundation.md#1.7)) — a "tier" is recorded state on an attestation, not a new primitive. The tier split serves the same fail-secure cost discipline as streaming: cheap, unsigned writes stay private and local until the costly hybrid signature is paid exactly once, at the moment authority actually crosses to the federation.

#### 5.3.2.5 `authority-local` — Local-tier eligibility — the discriminator is *whose act the row is*, not subject-set emptiness

A write is local-tier-eligible iff **it is the producer's own act under its own authority** ([CC 5.3.2.2](#5.3.2.2)). The discriminator (*whose act the row is*, NOT empty `subject_key_ids`), the producer's-own-act-with-named-subject examples, and the single carve-out are defined canonically at [CC 5.3.2.2](#5.3.2.2). The carve-out is a listed subject's own `withdraws` under [CC 2.4.1.1 rule 2/3](part_2_the_grammar.md) or subject-emitted `consent:state:revoked`. That row is the subject's own signed Contribution and MUST go signed / promote within the CC 5.3.2.2 window, never a durable local row. Tier-specific addition: `witness_relation` MUST be `self` for any local-tier write.

#### 5.3.2.6 `local` — Promotion — `local → federation` (the deferred-signature moment)

Promotion computes the hybrid signature and flips the row federation-visible. It is **idempotent** (promoting a `federation` row returns it unchanged). At the promotion instant the tiered-scope promotion ([CC 4.4.3.14](part_4_composition_governance.md#4.4.3.14)) and the holding claim at the new scope ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)) fire exactly as for any federation write — **promotion *is* the federation-emit moment** ([CC 2.7.5](part_2_the_grammar.md#2.7.5)).

**Signed bytes — the deterministic payload of [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2):**
- The signature MUST cover the payload the producer committed, in the deterministic encoding — the **identical** bytes any natively-federation row signs. A promoted row is therefore **byte-indistinguishable on the wire from one born federation-tier**; there is no "was-promoted" marker in the signed bytes.
- **Substrate columns are NOT in the signed bytes.** `tier`, `promoted_at`, and any other storage bookkeeping are substrate state, never part of the payload. Only the [CC 2.1](part_2_the_grammar.md#2.1) envelope member set is encoded.
- **The CC 2.6.1.2 omit rule is load-bearing here.** Promotion MUST encode the **exact member set the producer committed at local-write time**. A field *omitted* at local write MUST NOT be materialized at promote, and vice-versa, or the encoded bytes diverge from what the producer committed and the signature fails. The substrate serializes the stored row → the committed payload → the deterministic encoding → sign; it MUST NOT re-default.
- Registry owns the exact envelope member set ([CC 2.1](part_2_the_grammar.md#2.1) + the logical names of [CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4)); the verifier verifies the bytes it received. Do NOT use the verifier's internal length-prefixed `signing_bytes` framing — that is for verify-to-verify primitives that never cross between implementations as a row; a promoted attestation is the opposite.

#### 5.3.2.7 `two` — The two tiers

| Tier | Signature | Federation-visible | Read-visibility | Written by |
|---|---|---|---|---|
| `local` | MAY be absent (deferred per CC 5.3.2.2) | **No** | **only the producing occurrence** (self-read); every other caller — even an authorized family/community peer — sees nothing | local-tier write |
| `federation` | composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) **present** | Yes | per [CC 2.1](part_2_the_grammar.md#2.1) `cohort_scope` + the CC 5.2 invisibility rule | direct signed write OR `local → federation` promotion |

**Invariant (substrate MUST enforce):** `tier = federation ⟹ composite signature present`. Nothing crosses to federation-visible unsigned. A `local` row is **labelled** local and MUST NOT be served as federation-authoritative (fail-honest). The read-gate is **orthogonal** to `cohort_scope`: it is an additional filter (`local ⟹ caller is the producing occurrence`), composing with the audience rule of [CC 5.2](#5.2) and [CC 2.7.5](part_2_the_grammar.md#2.7.5). The three failures this closes: a local row leaked to a non-self caller, an unsigned local row served as authoritative, the two gates de-synced.

#### 5.3.2.8 `admission-pqc` — The PQC half is MANDATORY at admission — no classical-only, no hybrid-pending accommodation (normative)

The CC 5.3.2.7 invariant `tier = federation ⟹ composite signature present` is **enforced at the admission gate**, and "present" means **verified**. Every federation-tier admission gate MUST check **both** halves. The two halves are those of the composite signature of [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7), which never verifies on one half. An earlier-form row's halves are those of the bound hybrid of [CC 8.11.12](part_8_appendices.md#8.11.12). Every federation-tier admission gate MUST **reject** a federation-tier Contribution that carries only the classical half. This invariant binds **all operational-authority admission gates**. Those gates explicitly include `operational_admit` (key_grant / partner / org-membership / license writes), the [CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2) `transport_destination` binding, and the [CC 3.2](part_3_the_namespace.md#3.2) founder-quorum gates, under which the affiliation record's licences are written ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)).

**This is an immediate requirement.** There is no opportunistic-acceptance window and no fleet-floor or calendar trigger. The rationale is exactly the threat hybrid exists to defend: an adversary holding a future Ed25519 break could forge a grant / binding / licence and have it admitted if the classical half alone sufficed. There is **no `require_hybrid: false` posture** — a verifier's hybrid-required check is always-on, never an operator toggle. The only conformant state for a federation-tier key is "carries a valid ML-DSA-65 half". A key that has not completed PQC wiring is **not conformant for federation-tier emission** and is confined to local-tier (self-read, [CC 5.3.2.5](#5.3.2.5)) until it does. The mandate is at the **federation admission boundary only** — the single place authority crosses; local-tier rows MAY still defer the signature per [CC 5.3.2.2](#5.3.2.2).

**The mandate binds the durable store + replication path, not only the authority gates.** "Federation-tier" means **every** federation-tier attestation, including the bulk **per-trace / store-and-replicate** path — not merely the operational-authority gates enumerated above. A federation-tier trace written to the durable, content-addressed, replicated corpus MUST carry (and a verifier MUST check on ingest) the ML-DSA-65 half exactly as a `key_grant` does. There is **no "operational authority vs testimony leaf" exemption** (federation root and the trace leaf are bound by the same rule). **Content-addressing is NOT a defense against forge-later:** a CRQC-era adversary who breaks Ed25519 mints a backdated trace under a historical key and hashes **their own** forgery. The content hash matches by construction, so the address proves nothing about authenticity. Because the trace store is *kept for posterity* (it outlives the classical primitive), the per-trace signature is the single most forge-exposed surface in the federation — the crux of a store kept at scale. The PQC half is therefore mandatory there for the same forge-now / harvest-now-exploit-later reason as the at-rest DEK cascade ([CC 5.1](#5.1) / [CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16)). A substrate persisting/replicating a federation-tier row whose envelope signature lacks a valid ML-DSA-65 half MUST reject it at the ingest gate ([CC 2.7.3](part_2_the_grammar.md#2.7.3)) — store-then-quarantine is non-conformant.

#### 5.3.2.9 `persist-query` — Query — open-prefix dimensions, bounded operators (normative)

The uniform read filters on `(dimensions[], valid_at, confidence_floor, subject_key_id?, scope)`.
- **`dimensions[]` is an OPEN-vocabulary set of prefix strings, matched by hierarchical prefix — NOT a closed enum.** Per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) axis-vocabulary discipline, dimension prefixes are open vocab (new families — `consent:*`, `detection:community:*`, `settlement:*` — ship continuously). A closed enum would force a substrate redeploy per CEG namespace addition and break forward-compat. A query for `detection:*` matches `detection:correlated_action:bribery` etc.; an exact string matches exactly.
- **The bounded surface is the *operator set*, not the *vocabulary*.** The apophatic discipline (a fixed, named surface — not an OLAP/graph engine) is preserved by the **closed set of five predicates** above + no caller-composed SQL/projections — NOT by closing the dimension vocabulary. *Open data, closed operators.*
- `valid_at` filters `asserted_at ≤ valid_at < COALESCE(expires_at, ∞)`; `confidence_floor` filters `confidence ≥ floor`; `scope` applies BOTH the audience rule of [CC 5.2](#5.2) AND the CC 5.3.2.7 tier gate ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Write-side reserved-prefix emitter gates ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)) are unaffected — read is gated by scope, not by dimension authority.

#### 5.3.2.10 `holistic` — For holistic analysis + modeling (informative)

The tier model is the *same KEM-then-symmetric placement* the streaming model uses ([CC 5.3.3](#5.3.3)), applied to attestations. The **expensive op (hybrid sign) is on the cold path** (promotion, at federation-emit), while the **hot path (local self-attestation write) is O(1) and unsigned**. Cost shape for a node:
- **local write**: O(1), no asymmetric crypto — the agent's steady-state memory/config/consent/identity churn.
- **promotion**: one composite sign ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7); the CC 5.3.3-model per-op cost) + the deterministic encoding — only at the federation-emit moment, never per local write.
- **query**: the [CC 2.1](part_2_the_grammar.md#2.1) scope-filtered read; cost is the predicate + index, independent of tier.
- **observability for modeling**: `local` row count, promotion rate, and `hard_case:consent_revocation_promotion_overdue` count are the three measurable signals; the CC 5.3.2.2 window is the one tunable. A model of a federation's attestation load is therefore *(local-write rate, promotion rate, query rate)* with promotion carrying the only asymmetric-crypto cost — the dual of the streaming model's epoch-rekey tail.

#### 5.3.2.11 `full-sha` — Full-SHA verification before consumption (normative)

A CEG-Conforming Consumer (CCC) MUST verify the full SHA-256 of received bytes against the value in `evidence_refs[]` BEFORE handing the bytes to any consumer (Agent loader, Portal renderer, etc.). A holding claim names the blob by its address digest ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)); the consumer MUST verify the full SHA of the received bytes regardless of how it found the holder. Bytes that fail the full-SHA check MUST be discarded and the holder MUST be reported per consumer policy (a negative score on the holder; never a `withdraws` of another device's holding claim).

**Every blob cited through a descriptor carries its size, and size is checked first (normative).** A descriptor that cites a blob from `evidence_refs[]` — installer, config, adapter package, media, any bytes — carries the blob's byte length alongside its digest. A producer always knows it at creation time. **Where the size lives:** an `evidence_refs[]` entry is a content hash ([CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4)) and carries no size. The size rides the **descriptor** whose canonical shape this document already defines. The descriptors are the multimedia Source struct's `{digest, size}` ([CC 3.3.13](part_3_the_namespace.md#3.3.13)), the live-stream chunk-descriptor list (same section), and the per-artifact entries of `SkillImportManifest` and the build manifest. The `build` descriptor of a build-manifest Contribution is one too, and carries `manifest_size` beside `manifest_hash` ([CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1)). This rule binds every blob cited **through** such a descriptor. A blob cited only by a bare `evidence_refs[]` string has no declared size, and a consumer fetching it enforces the cap of [CC 2.6.1.6](part_2_the_grammar.md#2.6.1.6) instead. The consumer MUST NOT invent a size field on the envelope, which would be a wire change. A producer that needs the size check on such bytes cites them through a descriptor. The consumer MUST compare the received length to the declared size **before** computing the digest: a mismatch is a refusal without reading the rest, and the descriptor alone lets a receiver enforce caps and refuse a `ContentFetch` that would overrun. Size is not a substitute for the digest, only the cheaper check that runs first. The one descriptor with no total size is a **live stream in progress** ([CC 3.3.13](part_3_the_namespace.md#3.3.13) `live_stream`): each chunk and the init segment carry their own, and the recording, once the stream ends, is an ordinary blob with one.

#### 5.3.2.12 `render-tier` — The render tier is receiver policy, computed from verified, sniffed bytes (normative)

A CCC MUST decide whether and how to render a blob from the **verified bytes and its own policy, never from a claim in the descriptor**. After [CC 5.3.2.11](#5.3.2.11) verification the consumer MUST sniff the leading bytes and require the sniffed essence to **equal** the declared `format` ([CC 3.3.13](part_3_the_namespace.md#3.3.13)); a mismatch is a **refusal, not a correction**. Where the description is sealed (`sealed_descriptor`, [CC 3.3.13](part_3_the_namespace.md#3.3.13)), the sniff runs where the bytes decrypt, by the party that opened them, against the `format` inside the seal. A holder that cannot open the bytes does not sniff and does not claim to. The declared `format` / `codec` are inputs to that comparison and to capability checks, never authorisations. This is what makes the set below a property of the *receiver* that a malicious sender cannot widen.

**Recommended renderable set (recommended CCC policy — not normative).** The intersection of what the widely deployed messengers *emit*, what the common mobile and browser platforms all decode, and what has a memory-safe decoder. A CCC MAY adopt a narrower set; a wider one is its own risk to own, and this Part does not endorse it.

| `format` (sniffed) | Tier | Conditions |
|---|---|---|
| `image/jpeg`, `image/png` (APNG as PNG), `image/gif` | **A — render** | ≤ 16 MB, ≤ 33 Mpx; GIF ≤ 921,600 px + frame cap; reject bytes after `IEND` / `FFD9` |
| `image/webp` | **A — conditional** | ≤ 10 MB; node runs a WebP sanitizer; re-encoded on ingest |
| `text/plain` | **A** | valid UTF-8, ≤ 1 MB, bidi controls rendered visibly |
| `video/mp4` | **A — conditional** | `codec` present and `avc1.*` (≤ L4.1) + `mp4a.40.2` only; ≤ 100 MB, ≤ 8,294,400 px; node runs a hardened MP4 sanitiser (for example `mp4san`); receiver rejects unlisted tracks |
| `audio/mp4` (`mp4a.40.2`), `audio/mpeg` | **A** | ID3v2 ignored — never decode `APIC` |
| AVIF, HEIC / HEIF, JXL, WebM, MOV, MKV, Ogg / Opus, FLAC, WAV, ADTS, Markdown | **B — sender converts to a Tier-A form before hashing; raw arrival = C** | not decoded natively by the common mobile and browser platforms; no memory-safe decoder is assumed |
| `image/svg+xml` | **C for the bytes — never a client renderer or WebView.** A node MAY emit a PNG rendition (`derived_from`) from a hardened rasteriser (for example `resvg`: no file-href resolver, no system fonts, caps) in an isolated process; that PNG is Tier A | scriptable, with external references and font resolution; no client renderer is admitted. The [CC 3.3.13](part_3_the_namespace.md#3.3.13) rendition rule dissolves the B-or-C question: the SVG is C, the node's PNG is A |
| `application/pdf` | **C — download**; node MAY rasterise pages to attested PNG in an isolated process | JS / Launch actions / embedded fonts; viewer escapes recur |
| `model_3d` (glTF, USDZ, FBX, splats) | **C — download**; node MAY rasterise a PNG poster in an isolated process | scene-format parsers fail on memory safety recurrently, and a glTF text field can carry script into a 3D viewer |
| HTML, Office, fonts, archives, TIFF, PSD, BMP, ICO, everything else | **C — refuse** | generic card, external handoff, dangerous-extension block on save |

**Where enforcement lives.** The ingest pipeline that makes Tier A enforceable belongs on the **node**, so every client renders only bytes the node's safe encoder produced. The pipeline is size ([CC 5.3.2.11](#5.3.2.11): checked first) → full-SHA → sniff (only on verified bytes, [CC 5.3.2.12](#5.3.2.12)) → memory-safe demux / decode → canonical re-encode → strip metadata → emit rendition + descriptor. Decoders for every Tier-A format MUST be memory-safe. Images, SVG and audio decode entirely in memory-safe code; video is "memory-safe code validates container and elementary stream, hardware decodes".

### 5.3.3 `transport-streaming` — Streaming transport, per-stream logs & delivery receipts

This is the **delivery axis** — the third orthogonal envelope concern alongside visibility (`cohort_scope`) and revocability. [CC 2.4](part_2_the_grammar.md#2.4)'s 1+4 primitive set is untouched; this is an endpoint + envelope + composition extension, NOT a grammar change.

**Bifurcation**:

| Half | Cardinality |
|---|---|
| **Observer-share / directed delivery** (single Contribution → subscriber-set; no `stream_id`; rides [CC 3.3.2](part_3_the_namespace.md#3.3.2) `key_grant` + [CC 4.4.3.3](part_4_composition_governance.md#4.4.3.3) Policy M membership) | N=1 typical; per-subscriber `key_grant` |
| **Media / streaming multicast** (`live_stream` chunk-DAG; per-`(stream_id, epoch)` keys; specified by CC 5.3.3.1 / CC 5.1 / CC 5.3.3.11) | N>1; live media keyed from the group exporter, kept epochs carried by flat per-recipient `key_grant:stream:v1` wraps ([CC 5.1](#5.1)) |

#### 5.3.3.1 `stream` — Chunk seal + STREAM nonce (normative)

Per-chunk content sealing **uses SFrame's per-frame AEAD construction** ([RFC 9605](https://www.rfc-editor.org/rfc/rfc9605), normative) with the binding and nonce pinned here. The construction is the per-frame AEAD model with a `(KID, CTR)` header, here bound as `KID = stream_id` and `CTR = counter`, AEAD = AES-256-GCM, keys derived per MLS epoch (the canonical SFrame+MLS composition, CC 5.1). The STREAM nonce below is CEG's binding profile of SFrame's per-sender nonce derivation. Per-chunk content sealing uses AES-256-GCM (NIST FIPS 197 + SP 800-38D). The 12-byte (96-bit) nonce follows the **STREAM** layout (Hoang, Reyhanitabar, Rogaway, Vizár — *Online Authenticated-Encryption and its Nonce-Reuse Misuse-Resistance*, CRYPTO 2015):

```
nonce[12] = prefix[7] ‖ counter_be[4] ‖ last_flag[1]
```

- **`prefix[7]`** — derived, NOT transmitted: `prefix = HKDF-SHA256(epoch_dek; info)[0..7]` where the HKDF `info` is the **byte-exact** concatenation: `info = b"ciris-stream-nonce/v1" ‖ stream_id_utf8 ‖ epoch_be8`, with `stream_id_utf8` = the UTF-8 bytes of the stream's id in its own form, `av-` or `file-` followed by the lowercase hex of the 32 bytes the chunk header carries, 67 or 69 bytes, and **`epoch_be8` = the `u64` epoch as 8-byte big-endian** (`epoch.to_be_bytes()`, consistent with `counter_be`). **This encoding is normative and MUST be byte-identical across producer, substrate, and every consumer**. Every consumer recomputes this exact nonce to *open* chunks, so any BE/LE/ASCII disagreement on `epoch` yields a different `prefix` → different nonce → GCM auth-tag failure (silent whole-stream decryption failure), the same hazard class `counter_be` already guards. No length-prefix on `stream_id` is required. The tag prefix has a fixed length, the id's own first bytes say which of its two forms it has, each form has one length, and the `epoch` suffix is 8 bytes. So the parse is unambiguous, and distinct `(stream_id, epoch)` pairs always yield distinct `info`. A realtime data stream ([CC 5.3.3.4](#5.3.3.4)) takes the `av-` form, which names a stream id and claims nothing about media. The bare 64-hex form names only an inline blob's one-leaf log and seals no chunk ([CC 5.3.3.8](#5.3.3.8)). Matches the **`KEY_GRANT_V1_INFO`** versioned-context HKDF pattern (`b"cewp-key-grant/v1"`). Per-`(stream_id, epoch)` unique; verifiable by any holder of the epoch DEK
- **`counter_be[4]`** — 32-bit big-endian; hard ceiling 2³²−1 chunks per epoch. Substrate MUST force an epoch roll before wrap. Recommended operational cap: **`MAX_CHUNKS_PER_EPOCH = 2²⁴`** (~16.7M chunks/epoch) to keep per-epoch state + proof sizes bounded (operator-tunable)
- **`last_flag[1]`** — `0x01` on the final chunk of an epoch; `0x00` otherwise. It is set by the epoch terminator and is not a header field: like `prefix`, every holder derives it, from the epoch's seal, and never reads it off the chunk. The distinct nonce on the final chunk gives **truncation + append resistance**: an adversary cannot drop the final chunk and pass off a short stream, nor append past a sealed segment

**Cross-epoch counter reset is nonce-safe (normative reasoning)**: GCM's catastrophic case is reuse of a `(key, nonce)` pair. On epoch roll the DEK changes, so a reset counter lives in a different keyspace — `(DEK_e, nonce=0)` and `(DEK_{e+1}, nonce=0)` are distinct pairs. The enforced invariant is therefore only within a single epoch: counter strictly monotonic, never wraps (guaranteed by the forced roll). Across epochs, reset is free.

**Single-sender-per-`(stream_id, epoch)` invariant (normative — nonce-collision safety; as in SFrame/MLS)**: the `counter_be[4]` space of a `(stream_id, epoch)` is owned by **exactly one** sender — the `stream_id`'s producer. Two distinct senders MUST NOT seal chunks under the same `(stream_id, epoch)` DEK, or their independently-incremented counters could collide into a reused `(DEK, nonce)` pair (GCM-catastrophic). In **group video** ([CC 5.3.3.2](#5.3.3.2)) each participant emits their **own** `live_stream` with their **own** `stream_id`, so the nonce prefix `HKDF(epoch_dek; "ciris-stream-nonce/v1" ‖ stream_id ‖ epoch)` is per-sender-unique by construction. This avoids the same hazard SFrame avoids with per-sender keys, here by per-sender `stream_id`. Substrate MUST reject a chunk-append whose `(stream_id, epoch, chunk_seq)` collides with an existing sealed chunk (the replay and forking guard).

#### 5.3.3.2 `composition` — Realtime group communication — composition

The delivery axis was framed for 1:1 observer-share and 1:N broadcast multicast ([CC 5.3.3](#5.3.3)). Realtime **group communication** — group video, voice, desktop/screen sharing, text chat, and topic-scoped channels with sub-channels — is the **same primitive set at N↔N cardinality**. It composes entirely from `community` ([CC 3.2](part_3_the_namespace.md#3.2)) + `live_stream` (the CC 5.3.3 streaming surface) + `chat_message` + member/transport resolution ([CC 4.4.3.8](part_4_composition_governance.md#4.4.3.8)). **Zero new structural primitives** ([CC 1.7](part_1_foundation.md#1.7)): the whole realtime-collaboration surface is composition.

**The composition map (all generic — no new wire):**

| Surface | Composes from |
|---|---|
| **1:1 / group video call** | each participant emits a `live_stream` (their A/V) scoped to the channel `community`; each subscribes to peers. N↔N = N simultaneous bidirectional streams over a small roster |
| **Voice channel** | identical to group video with an audio-only codec; same `live_stream` wire |
| **Desktop / screen sharing** | a `live_stream` whose source is a screen capture (1→N within the channel); same chunk-seal + epoch-DEK wire |
| **Text chat** | `chat_message` at `cohort_scope: community`, `community_id: <channel>`; threads via `refs.answers` ([CC 3.3.11](part_3_the_namespace.md#3.3.11)) |
| **Channel** | a `community` (persistent) — its roster gates who can join the call / read the chat |
| **Sub-channels** | nested `community` membership ([CC 4.4.3.9](part_4_composition_governance.md#4.4.3.9) multi-level pattern): a parent "space" community whose members admit child channel-communities; sub-channel members are a subset of the space roster |
| **Presence ("who's here")** | the reachable set ([CC 5.3.3.9](#5.3.3.9)) — node-local, never an attestation, never logged |
| **Invite / join / leave** | community admission ceremony ([CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6)) — invite = membership proposal (`membership:proposal:v1`); join = admitted member, by a membership widening **on the invitee's own `membership:acceptance:v1`** ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)); decline = `membership:decline:v1`; leave = the member's own `membership:resignation:v1` |

**Transport profiles (normative — extends CC 5.3.3.10):**

| Profile | Topology | Transport |
|---|---|---|
| Broadcast (1:N, large N) | asymmetric | pull-only `ContentFetch` (CC 5.3.3.10 E2); no relay tree |
| **Realtime small/medium group** (calls, huddles, ≤ ~50) | symmetric mesh | **direct Reticulum Links between participants** (low-latency push; no relay tree needed at small N) |
| Realtime large group (≫50 in one A/V room) | fan-out | push through the member relay tree ([CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6)), only the layers asked for ([CC 5.3.3.9](#5.3.3.9)); `ContentFetch` (CC 5.3.3.10 E2) for a missed chunk |

The low-latency realtime profile (direct Reticulum Links) needs no relay tree for small/medium rosters — RNS Links give encrypted low-latency point-to-point natively. The wire is identical to broadcast (chunk-seal CC 5.3.3.1, per-`(stream_id, epoch)` epoch DEK CC 5.1, per-stream head CC 5.3.3.8); only the transport profile + roster size differ. A live chunk and a stored chunk are the **same sealed object**. So "record a call" is retention policy over chunks that already exist as a DAG, "VOD" is the puller at offset zero, and a licence is a `key_grant` the owner chooses to issue over the same bytes. **PQC is unchanged and mandatory** — epoch DEK wrapped `wrap_algorithm: v2` (X25519+ML-KEM-768) at rest, hybrid KEX in transit ([CC 5.1](#5.1)).

**A member relays for a member (normative).** Where two participants of a call cannot link directly, another member of the same room MAY forward the sealed chunks of one to the other. That is a member relay ([CC 5.3.3.10](#5.3.3.10) E1), whatever the size of the room. It forwards sealed chunks only, and it holds no key it does not hold as a member. A member device relays, and is relayed for, whether or not its owner has announced it. Neither the serving rule of [CC 5.4.6](#5.4.6) nor the relay duty of the onion tier reaches a member relay.

**Control is not held behind media (normative).** A node's control plane and its relaying are not blockable by its host's consumption of media. A node whose host stops reading media frames still answers control and still forwards to the members beneath it. A control frame the transport delivered is never shed with media.

**Pacing under a queued uplink (normative).** A node serves its sends in this order: control first, then audio, then video, then bulk. A stale media chunk is never forwarded. Presence and bulk are served at no less than a tenth of the rate, and only a send taken through that floor is charged to it.

A chunk's age is read from its trailer's `source_ms` ([CC 5.3.3.5](#5.3.3.5)), and a media chunk is judged stale against its stream's age floor. The age floor of a stream is set per stream and epoch. Every floor, an epoch's first included, needs a confirming second chunk, and the floor is the lower of the pair.

Three limits hold. A node never holds control behind media in its own queue, and control MAY wait behind media already queued at the uplink. Staleness alone does not bound how late media arrives: the rate budget and the transport's dropping of the queue's head bound it together. A call of two is under the same queue rules, by its one leg's own reading.

**Ephemeral vs persistent rosters**: a persistent channel is a long-lived `community`; an ad-hoc call is an **ephemeral `community`** (short `valid_until`, torn down on last-leave). Same primitive, different lifetime — no special-case "session" primitive.

The breadth confirmation: a full realtime group-communication platform — group video, voice, screen sharing, chat, and channels-with-sub-channels — requires **no addition to the 1+4 structural set** beyond the CC 5.3.3 delivery axis and the `community` membership machinery of [CC 4.4.3](part_4_composition_governance.md#4.4.3).

#### 5.3.3.3 `namespace-realtime` — `codec_id` namespace — realtime A/V chunk codec discriminator (normative)

[CC 5.3.3.4](#5.3.3.4) makes the realtime chunk payload codec **application-defined and opaque to the substrate**. For realtime **A/V at scale**, a fetching node asks a serving peer for one layer, and the peer sends that layer, **without** either side decrypting the chunks — so the codec's layer-numbering semantics must be a **clear (non-AEAD) discriminator**; no relay reads it. CEG defines a 1-byte `codec_id` namespace so every implementation reads the same meaning. **This is a namespace on the transport-layer chunk header, not a change to the [CC 2.1](part_2_the_grammar.md) attestation envelope** — the frozen 1+4 surface and its canonicalization are untouched.

**Wire position (normative).** `codec_id` (1 byte) + `ChunkLayer { spatial: u8, temporal: u8, quality: u8 }` (3 bytes) = a **4-byte additive block** at `SealedAvChunk` header offset **48..52**, after the 48-byte fixed header. **Clear metadata, NOT inside the AEAD** — a fetching node asks for, and a serving peer sends, one layer by `codec_id`/`ChunkLayer` without touching the inner epoch-DEK seal; no relay reads it ([CC 5.3.3.1](#5.3.3.1)); tampering causes mis-decode or drop, never a crypto break. No length-prefix is needed — the block is fixed 4 bytes at a fixed offset.

| Hex | Codec | Semantics |
|---|---|---|
| `0x01` | **AV1 SVC** | Scalable Video Coding — 3 spatial × 4 temporal × N SNR layers; base layer required to decode anything. Production default (WebRTC-native, royalty-free). |
| `0x02` | JPEG XS (layered) | Low-latency intra-only; broadcast use case. **Reserved.** |
| `0x03` | **Symmetric MDC** | Multiple Description Coding — any subset of chunks decodes at proportional fidelity, no base-layer floor. **The substrate design target** (below). **Reserved**; no production encoder is assumed; substrate is MDC-ready. |
| `0x04` | **Temporal-layered, one spatial layer** | For a codec with temporal scalability and no spatial layers (H.264, VP8, VP9 and their kind): `ChunkLayer { 0, t, 0 }`, base = `t = 0`, enhancements at higher `t`; the codec itself is named by the stream's binding, never by this id, which carries layer semantics only. For a device that cannot encode the production default in real time. |
| `0xFF` | Opaque | No scalable-coding semantics. `ChunkLayer` MUST be `{ 0, 0, 0 }`. Default for non-layered streams and for audio. |
| `0x05` | **Presence blob** | One self-contained frame of 16 × 16 pixels in 16 colours, exactly 176 bytes with no header (below). `ChunkLayer` MUST be `{ 0, 0, 0 }`. |
| `0x06`–`0x7F` | — | **Reserved** for future standardized codecs (CEG-assigned). |
| `0x80`–`0xFE` | — | **Experimental / per-deployment** — no cross-federation meaning guaranteed. |

**What every client decodes (normative).** Every client decodes `0xFF`, which carries audio, so a call never falls silent for want of a video codec; every client decodes `0x01`, the production default; a client SHOULD decode `0x04`, and a publisher MAY emit it only where it cannot encode `0x01` in real time; a receiver that cannot decode a stream's video keeps its audio, and the client says so. Every client decodes `0x05`, the presence blob, so a sender's presence can always be drawn below the smallest audio and video bitrate. Shedding reads the layer and never the id: the base of any layered stream is its `ChunkLayer` base, and an opaque stream is base. `codec_id` lets a receiver know whether `ChunkLayer { spatial: 2, temporal: 2, quality: 0 }` means "SVC base + 2 spatial enhancements" or "MDC quadrant" — without it, layer numbers are ambiguous across codecs. The substrate (Edge) never picks the codec — choice is upstream (agent/server tier); Edge needs only the namespace stable. The variable-depth `SubStreamPath` (MDC tree-path encoding) is reserved for amendment.

**The presence blob (normative).** A chunk under `0x05` carries one frame of exactly 176 bytes, with no header. The first 48 bytes are the palette: 16 entries of R, G and B, 8 bits each, entry 0 first. The next 128 bytes are the pixels: 16 rows of 16 from the top-left, row-major, 4 bits a pixel as a palette index. The high nibble of each byte is the left pixel of its pair. Every frame is self-contained, and each frame is one chunk signed by its publisher ([CC 5.3.3.5](#5.3.3.5)). A chunk under `0x05` whose payload is not 176 bytes is refused. The stream's rates are those of the presence floor ([CC 5.3.3.9](#5.3.3.9)).

**MDC-primacy design intent (informative).** The user-facing contract the realtime A/V plane targets is *"any node can request a lower-bandwidth stream from peers — as simple as taking every other chunk, down to a blinking dot."* MDC (`0x03`) matches that **symmetrically**: drop any subset → decode the rest at proportionally lower quality, no coordination, no base-layer floor. SVC (`0x01`) is the production default but has a floor (base-layer bytes must arrive) and needs coordination for an "every other chunk" drop. The substrate is **MDC-shaped** (the `ChunkLayer` / `SubStreamPath` model is symmetric-drop-ready) while the production default is SVC; the MDC compression overhead against SVC at equal quality is the accepted cost of symmetric drop semantics.

#### 5.3.3.4 `realtime` — Realtime non-A/V data streams (normative scope boundary)

The realtime profile is **not media-only.** Any high-frequency mutable shared state rides the **same** CC 5.3.3.2 realtime transport (direct Reticulum Links; at scale, pull-only ContentFetch per [CC 5.3.3.10](#5.3.3.10) E2), with an application-defined payload codec in place of an A/V codec. At scale only a call's A/V chunks push through the member relay tree ([CC 5.3.3.2](#5.3.3.2)); a data stream's chunks are pulled. Such state includes multiplayer game ticks, collaborative-editing operations (CRDT/OT), live cursors/whiteboard strokes, remote-control input and high-rate telemetry. The wire is identical: per-`(stream_id, epoch)` epoch DEK (CC 5.1, `wrap_algorithm: v2` PQC), STREAM-nonce chunk seal (CC 5.3.3.1), per-stream head (CC 5.3.3.8). A data-stream chunk is just a chunk.

**Scope boundary (the explicit call):**
- **IN scope (transport):** ordered, sealed, authenticated, PQC-encrypted realtime delivery of arbitrary data-stream payloads — covered by CC 5.3.3.2, no addition.
- **OUT of scope (merge semantic):** the conflict-free / convergent-merge logic for shared mutable state (CRDT, Operational Transform, last-writer-wins, etc.) is **application-layer**, not a CEG primitive. This is consistent with the [CC 1.13.4](part_1_foundation.md#1.13.4) discipline ("the substrate stores; the wire transports; CEG describes the shape of the claim; consumer policy composes verdicts"). CEG carries the ops; the application converges them. A codified merge primitive, if one is ever added, routes through the [CC 4.5.1](part_4_composition_governance.md#4.5.1) amendment process; none is required, because a realtime collaborative application is buildable on the transport as it stands.

#### 5.3.3.5 `registry-wire` — `SealedAvChunk` wire layout (normative)

The realtime A/V chunk that lands on each RNS Link payload (and the broadcast pull path). **Byte layout (normative):**

```
offset  field                       encoding
0..32   stream_id                   32 bytes of the stream's id (a call stream: the binding's derivation;
                                    a chunked file: the file derivation of CC 5.3.3.8)
32..40  epoch                       u64 big-endian
40..48  chunk_seq                   u64 big-endian
48..49  codec_id                    u8  (CC 5.3.3.3 namespace)
49..50  layer.spatial               u8
50..51  layer.temporal              u8
51..52  layer.quality               u8
52..    double_sealed_ciphertext    remaining bytes
```

- `CHUNK_HEADER_LEN = 48` (the `stream_id`+`epoch`+`chunk_seq` fixed header); `CHUNK_CODEC_LAYER_LEN = 4` (the `codec_id`+`ChunkLayer` block).
- **The block is always present; no length-disambiguated compatibility (normative).** The 4-byte `codec_id` + `ChunkLayer` block is part of every chunk: the header is 52 bytes, and a wire shorter than 52 bytes, or whose ciphertext does not carry its AEAD tag, is refused as malformed. Length does not select a layout: a 48-byte wire carries no ciphertext and no tag and could never open.
- `codec_id` + `layer` are **clear metadata, NOT inputs to the AEAD** ([CC 5.3.3.3](#5.3.3.3)) — a fetching node asks for, and a serving peer sends, one layer by `(codec_id, layer)` without compromising the inner DEK; no relay reads it; tampering causes mis-decode or drop, never a crypto break.
- **One chunk, one link payload (normative).** A sealed A/V chunk rides the RNS Link whole, under the [CC 5.3.3.7](#5.3.3.7) outer seal (AES-256-GCM), itself inside the link's [CC 5.3.3.10](#5.3.3.10) E1 transit seal; it is never fragmented into symbols. The sender checks the chunk against the link's channel payload MDU before sending and refuses an oversize chunk as `ChunkTooLarge`, never splitting it. No symbol envelope, no XChaCha20-Poly1305 and no `K_symbol` ([CC 5.4.2](#5.4.2)) is on this path.

**Source authentication: the binding and the trailer (normative; part of the chunk format).** Every member of a room can derive every stream's epoch DEK ([CC 5.3.3.7](#5.3.3.7)), so the DEK proves membership, not authorship: without more, one member could mint chunks that open under another member's stream. The format therefore carries two more objects, and a chunk that lacks either is refused. **(1) The `StreamKeyBinding`** states that one ephemeral Ed25519 key signs one stream's chunks in one epoch, and what the publisher says of that stream. Its encoding is a fixed big-endian concatenation, no CBOR and no JSON, of these members in this order:

```
version     u8: 0x02
room        u16 len ‖ UTF-8, 1 to 1024 bytes: the community key id
publisher   u16 len ‖ UTF-8, 1 to 1024 bytes: the publisher's federation key id
join_nonce  32 bytes
stream_id   32 bytes: SHA-256("ciris-edge:call-stream:v3" ‖ u16 len ‖ room ‖ u16 len ‖ publisher ‖ join_nonce), each u16 the big-endian byte length of the field after it, join_nonce the fixed 32 bytes
epoch       u64: the call group's MLS epoch
chunk_key   32 bytes: the Ed25519 public key
codec_map   u8 count (0..=8) ‖ count × ( class u8 ‖ u16 len ‖ token, ASCII, 1..=32 bytes )
            sorted by class, no class twice; a registered token sits under its own class
replaces    u8 0 | 1 ‖ (if 1) stream_id[32]
end         u8: 0 none, 1 Left, 2 Backgrounded, 3 Ended
final_seq   u64, present iff end ≠ 0 (u64::MAX: no chunk sealed)
kind        u8: 0 media, 1 share (an unknown value reads as media)
framing     u8: 0 none, 1 fragments (any other value is refused)
profile     u8: 0 best-effort, 1 accountable (any other value is refused)
signature   u16 len, which MUST be 3373 ‖ the composite signature of CC 2.6.1.7
```

`stream_id` MUST equal the derivation shown, and a registered codec token MUST sit under its own class. Each fixed length, the signature's included, is enforced at parse. The whole encoding is at most 8192 bytes and trailing bytes are refused. Every member before `signature` is the unsigned body, and the signing bytes are `"ciris-edge:av-stream-key:v2" ‖ body`. The composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) is over those bytes, signed by the publisher's federation key. That is the publishing member's own key on the producing device, a person's roster key there or an agent's key, and never a node key, so two members on one node publish apart. A verifier checks it by verification, never by byte equality. **Who reads each member.** `codec_map` gives a receiver its decoder for each layer class, and an unregistered token makes its class locally undecodable. `replaces` swaps a stream in place, as for a codec or device change. `end` and `final_seq` are the only signed leave: a receiver acts on a leave only from them, never from an unsigned control frame, and drops chunks past `final_seq`. Call recovery reads `end` to tell a background from a leave. `kind` sets the tile layout for a share. `framing` says whether the 8-byte fragment marker is in use. `profile` says whether the stream is accountable, and the receipt guard of [CC 5.3.3.11](#5.3.3.11) reads it. **A receiver accepts a binding in this order:** parse; a binding already seen is known and not re-verified; the room equals the call's room; the stream id re-derives from the publisher and nonce; the publisher is a leaf of the call group; the composite signature verifies against the directory; then it is installed, a stream keeping its two newest epochs and a publisher its four newest streams; a binding whose epoch is older than both epochs a stream already holds is refused, and with one held an older one is accepted. Refusals are not cached. **The binding travels in parts** on the A/V link: each part is `"CSKB" ‖ 0x01 ‖ id ‖ index ‖ count ‖ payload`, the id being the first 8 bytes of the SHA-256 of the binding's encoding, at most 64 parts, each payload the link's message limit less the 15-byte part header, reassembled per link (at most four in flight, the count equal in every part, a duplicate index ignored, the whole hashing to its id); a publisher never mints a stream id beginning `"CSKB" 0x01`. A part takes no outer seal and no hop sequence; the link's E1 seal covers it like every frame. **When it is sent:** on every new leg, after the transit KEX and the stream hello and before the leg joins the fan-out roster, so no chunk precedes its binding, and on that same new leg a member relay also sends every binding it holds except the dialled member's own, whoever it heard each from, once; at every epoch roll, in a fixed order under one lock (derive the new DEK, mint the new key and binding, roll, swap the key, remove departed members' legs, send the binding on every remaining leg), so the new binding precedes the new epoch's first chunk on every leg; and every ten seconds, to replace a binding lost to an overflow. **Bindings travel only on member-to-member legs:** a node dials only the room's MLS members at their derived call addresses, a departed member's leg is removed at the roll before the new binding is sent, and an inbound link from a non-member is closed before any frame is read. A member relay forwards a binding it has verified to every other leg, and only when the binding's publisher is the peer it heard it from, so a re-send passes along and cannot loop. A non-member forwarder ([CC 5.4.6](#5.4.6)) never receives, verifies or forwards a binding, which names the room and the publisher; it carries the sealed frames opaque. **(2) The trailer** is 72 bytes, `u64 source_ms ‖ signature`, appended to the inner unit after the inner ciphertext and inside the outer seal. `source_ms` is the publisher's clock in UNIX milliseconds at sealing, signed so that a relay's latency meter reads a time no relay can forge. The signature is a 64-byte Ed25519 signature, not a half of a composite, since its key is ephemeral to one stream and one epoch and a composite signature binds it to the publisher. It is made by the bound chunk key over `"ciris-edge:av-chunk-sig:v2" ‖ stream_id ‖ u64 epoch ‖ u64 chunk_seq ‖ codec_id ‖ spatial ‖ temporal ‖ quality ‖ u64 source_ms ‖ inner_aead`. `inner_aead` is the inner ciphertext including its 16-byte tag; the chunk header is unchanged. **A member relay verifies without the DEK:** parse the chunk, open the outer seal at the hop counter, look up the bound key for the stream and epoch (else `av_chunk_unbound`), take the last 72 bytes as the trailer (else `av_chunk_trailer_missing`), split it into `source_ms` and the signature, verify strictly (else `av_chunk_trailer_invalid`), and forward the unit byte for byte, re-sealing only the outer layer, only when the link's hello named the stream and the stream's binding names the verified publisher. A relay checks that publisher at every hop, never that the link's peer is the publisher. **A receiver** does the same and then opens the inner seal with the DEK; the frame's publisher is the binding's, never the hello's. No step reads the store and no step runs a hybrid verification. **The budget:** the frame's plaintext is the link's channel limit less 156 bytes (84 of chunk overhead and the 72-byte trailer): 244 bytes at the base link MTU of 500 and 1140 bytes on a punched direct link at MTU 1400; a frame over the budget is refused before sealing. **The refusal tokens**, one closed vocabulary identical at a relay and a receiver, each counted under its own name and one aggregate: `av_binding_part_malformed`, `av_binding_malformed`, `av_binding_other_room`, `av_binding_publisher_not_member`, `av_binding_stream_not_derived`, `av_binding_signature_unverified`, `av_binding_stale_epoch` (the aggregate `av_call_binding_refused`); `av_chunk_unbound` (`av_call_frame_unbound`); `av_chunk_trailer_missing`, `av_chunk_trailer_invalid` (`av_call_frame_forged`). **Known answers (normative; the vectors the release carries):** publisher `node-kat-a` with Ed25519 seed `01`×32 and ML-DSA-65 seed `54`×32, room `room-kat`, join nonce `07`×32, epoch 5, chunk key seed `0c`×32, DEK `42`×32, chunk 0 of codec `ff` at layer (0,0,0) with plaintext `kat-chunk-0`, source timestamp `1790000000000` ms, forger seed `0f`×32: `stream_id` `c7adfc999afbc7643b24eab3b57ca66540315d345e52bbb33cfa1d5dfb9c18d8`, chunk public key `0b513ad9b4924015ca0902ed079044d3ac5dbec2306f06948c10da8eb6e39f2d`, the publisher's composite public key with SHA-256 `b2cf9b1e41fec62e7807a9d7314b805c510f7502d6a17a1103ed382b1b2f3f30`, two bindings, their full bytes carried by the verification library: one with codec map `av1` under class `01` and `opus` under `ff`, replacing the stream of join nonce `08`×32, `end` 2 with `final_seq` 41, `kind` 0, `framing` 1 and `profile` 1, its 3561-byte encoding with SHA-256 `b18d2ec2fbbf2f46a0196e88e52d6149e39a1a59cf6483a151401e0abfa0ac70` and so part id `b18d2ec2fbbf2f46`; and one with codec map `opus` under `ff` alone and every later member 0, its 3515-byte encoding with SHA-256 `c7a6aaf092ef815490edae74db49543ba7bd1f52e8d1fceb80c7966899b0fa1a` and so part id `c7a6aaf092ef8154`; over the inner ciphertext `b3b432abd9ea536a45a933956e21b34dc01e4571e5196d0aa08396` the trailer `000001a0c4506c00` ‖ `cf846332…0a14ff09` verifying as `node-kat-a`, the forger's trailer refused `av_chunk_trailer_invalid`, the inner unit truncated to 20 bytes refused `av_chunk_trailer_missing`. **The post-quantum position.** A call media chunk is accepted while live on its Ed25519 trailer, under an ephemeral key that a composite-signed binding names. A chunk is no evidence, is not kept and enters no statement until a composite-signed `stream:head` covers it. A recording, or any row built from chunks, takes only chunks a head covers. Any other object the chunk key signs is under the same rule. The chunk key is classical and ephemeral, minted per stream and epoch; its authentication need hold only for the stream's lifetime, and the long-lived object that names it, the binding, is composite-signed. [CC 5.3.3.10](#5.3.3.10) E1's hybrid rule is about confidentiality and [CC 5.3.2.8](#5.3.2.8)'s about durable records; a live chunk is neither. The residual, stated: an adversary who breaks Ed25519 online within one stream's epoch, and who also holds that epoch's DEK, could forge chunks of that stream for that epoch; the residual is bounded to a member for one stream and one epoch. One further residual lies between a member's removal from the MLS group and the node's next roll, at most one tick of its roster watch. There a re-announce may send the departed member the current binding, which it already held as a member of that epoch.

**A call and its room's epoch (normative).** A call is keyed by its own call group ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), and a call group MAY exist with no chat group. A binding's `epoch` is that call group's epoch, and its publisher is a leaf of that call group. A call runs at the current epoch of its call group. A member behind that epoch rolls to it on its own. The acceptance of an older binding above covers the overlap of a roll between members that both held the older epoch. It is no way to join: a member that never held the older epoch is reached only at the current one.

#### 5.3.3.6 `chunklayer` — `ChunkLayer` + `ReceiverLayerPolicy` — SVC layer model (normative)

`ChunkLayer` is the 3-byte SVC layer descriptor in the chunk header (`spatial`, `temporal`, `quality`, each `u8`). Each axis is **monotonic**: layer `0` is the base (lowest fidelity, always required); each increment is an additive enhancement. A receiver reconstructs from the prefix `0..=max_spatial × 0..=max_temporal × 0..=max_quality` of cells. The base cell `{0,0,0}` is the **"blinking dot"** — the minimum a participant can subscribe to. For `codec_id = 0xFF` (opaque) the layer MUST be `{0,0,0}` ([CC 5.3.3.3](#5.3.3.3)).

`ReceiverLayerPolicy { max_spatial, max_temporal, max_quality }` (each `u8`) is the per-receiver drop policy. It is **advertised over the existing `federation_session` / `key_grant` entitlement surface — NOT a new wire** — and the sender drops chunks above the cap without re-encoding. `admits(layer)` is the per-axis test `spatial ≤ max_spatial ∧ temporal ≤ max_temporal ∧ quality ≤ max_quality`. Within a stream the receiver has subscribed, a chunk tagged `codec_id = 0xFF` MUST be admitted **unconditionally** regardless of policy (the fan-out filter short-circuits before consulting `admits`). Per-stream subscription comes first: a chunk of a stream the receiver has not subscribed is not forwarded to it, whatever its `codec_id`, and the layer policy applies only inside a subscribed stream. Canonical policies: `BLINKING_DOT = {0,0,0}`, `UNCAPPED = {255,255,255}`. This composes with the inner-once / outer-N fan-out optimization: the inner seal runs once per chunk; the outer seal runs only for the `(receiver, chunk)` pairs the policy admits.

#### 5.3.3.7 `stream-double` — Double-seal + deterministic nonce derivation (normative)

`double_sealed_ciphertext` is **outer-AEAD( inner-AEAD( chunk_plaintext ) )** — two independent AES-256-GCM layers (12-byte nonce + 16-byte tag, standard ring layout each). The **inner** seal is end-to-end (the epoch-DEK content seal); the **outer** seal is the per-RNS-Link transit wrap (a relay sees the outer layer only, never plaintext — the [CC 5.3.3.10 E1](#5.3.3.10) two-layer posture). Both nonces are **deterministic** (no nonce is transmitted — every holder recomputes; collision-safety rides the [CC 5.3.3.2](#5.3.3.2) single-sender-per-`(stream_id, epoch)` invariant).

**One chunk seal (normative).** The inner seal **is** the [CC 5.3.3.1](#5.3.3.1) chunk seal: the STREAM nonce `prefix[7] ‖ counter_be[4] ‖ last_flag[1]`, with `counter` = the chunk's `chunk_seq` (the header's `u64` field carries it; it MUST stay below 2³² within an epoch, the 5.3.3.1 ceiling, with the forced epoch roll before wrap) and `last_flag` set on the epoch's final chunk. There is no second inner nonce, so a live chunk is stored as it was, a stored chunk can be served into a call, and [CC 5.3.3.9](#5.3.3.9)'s reconnect-then-pull works for a call. Live and stored chunks are one object model, differing only by subscriber offset. The **outer** nonce is:

```
outer_nonce = SHA-256( b"CIRIS-AV-OUTER-V1" ‖ link_id ‖ link_seq_be8 )[0..12]
```

The label bytes (`b"CIRIS-AV-OUTER-V1"`, ASCII, no terminator) are a **domain separator pinned by this section**. `link_seq` is `u64` **big-endian** and monotonic per outer key on an RNS Link: one counter for each pair of link and outer key, and one outer key is never live for two streams (transit replay guard).

**Where the two inputs come from (normative).** Neither nonce input rides the frame. `last_flag` is set by the epoch terminator and is not a header field ([CC 5.3.3.1](#5.3.3.1)). `link_seq` is that pair's counter, kept by both ends and never carried in the frame. It starts at 0 for the first frame under a new pair and advances by one per frame; the sender advances it once per frame sealed; the receiver advances it only on a frame that authenticates. After loss, the receiver counts the frames it dropped before its sink and reports that count on its next frame, and the sender's hop tries, in order, `next + dropped`, `next`, and a bounded slack above that — in this edition eight counters, at most ten opens per frame — and never a counter below `next`, so a replay never opens. A frame is tried under at most ten counters, so a forger's chance on one frame and a receiver's work on a forged frame are at most ten times those of one open. Loss neither end observes is covered only by that slack; beyond it the hop ends loudly, and there is no in-band resync. **Conformance is checked against the vector set** for the outer nonce and `to_bytes`, published with the release; the inner seal's vectors are 5.3.3.1's. `codec_id` and `ChunkLayer` stay clear metadata outside both AEADs.

**Keeping a call (normative).** A call is live by default and nothing of it is held past forwarding. **Each stream is kept by its own publisher and by nobody else:** a participant's stream carries that participant's own voice and picture, so the one who may make it durable is its owner, as durability is the owner's per item ([CC 6.1.5.1](part_6_the_coherence_mathematics.md#6.1.5.1)); the room's policy row MAY forbid keeping in that room, never require it; and every participant is told at joining whether streams in this room may be kept, before they publish ([CC 4.5.13](part_4_composition_governance.md#4.5.13), the choice explained before it is made). A screen share is its publisher's stream and is kept the same way: what was on the publisher's screen is in it, the call's own window with the other participants in it included, and a room that forbids keeping forbids it for a share as for a camera. A kept stream is its sealed chunks held under the epoch keys they were sealed with, so **a later joiner reads a kept stream only from the epochs whose keys they hold**. An earlier epoch's key reaches a joiner only by the publisher's own wrap: by `history_on_join: full`, within the catch-up bound ([CC 5.1](#5.1)), or by a later grant. A publisher changes keep mid-stream in whole epochs, one DEK per stream per epoch: turning it on wraps the current and later epochs, turning it off stops wrapping from the next, and neither reaches an earlier epoch ([CC 5.1](#5.1)).

#### 5.3.3.8 `per-stream` — Per-stream log + stream-root (normative)

**A stream's id has one of three forms (normative).** The form says what the stream is, and no reader has to ask. An inline blob's one-leaf log is named by 64 lowercase hexadecimal digits and nothing else: the hex of the blob's at-rest content address. That bare form is reserved for it. It names the log in a delivery ack and never in a head, since a `stream:head` row takes only the two forms below. An A/V stream is `av-` followed by 64 lowercase hex digits ([CC 5.3.3.1](#5.3.3.1)). A chunked file is `file-` followed by the 64 lowercase hex digits of a SHA-256. Its input is the 20 bytes `ciris:file-stream:v1`, the two-byte big-endian length of the producer, the producer, and a nonce of 32 random bytes. The producer is the opening member's identity reference as UTF-8 text, 1 to 1024 bytes. So the id commits to its producer as an A/V stream's does, and to nobody without the nonce does it differ from random bytes. The opener keeps the producer and the nonce with the stream. They travel beside a head as submission material and never in a payload. A node that holds no part of the stream recomputes the id from them and checks that the head's author is that producer. The holder that opens the stream mints that id before any key is registered or any chunk is sealed, since each chunk's seal binds it. A caller never supplies it, and the sealed manifest carries it. A node that receives the stream's chunks or its manifest takes its `file-` id as read, and checks only its form. A stream whose id has none of the three forms is refused. A file's id is not derived from its content: a reader holding a copy of the file could otherwise confirm that it is stored. So the same file put twice is two streams.

A stream is its own log, and its chunks are the leaves. The log is the producer's. It is what makes a producer accountable for what it streamed: each signed head commits the producer to a single chunk history. The root is the [RFC 6962](https://www.rfc-editor.org/rfc/rfc6962) Merkle root over the first `tree_size` leaves. Each leaf is the chunk's SHA-256 in `seq` order, hashed under the `0x00` prefix, and each inner node is hashed under the `0x01` prefix.

**The head is a row (normative).** A stream's head is a signed row of family `stream:head`, wire `stream:head:v1` ([CC 3.1.3](part_3_the_namespace.md#3.1.3)). Its author is the stream's producer, a member's key and never a node's, and nobody else writes a stream's head. Its `sub` is `stream:` followed by the stream's id in the `av-` or the `file-` form. The row that carries the head is a statement of [CC 2.6.1.1](part_2_the_grammar.md#2.6.1.1), signed as every row is, with one composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). Its payload carries these members:

| Member | What it states |
|---|---|
| `author` | the producer's identity reference |
| `asserted_at` | the producer's signed instant |
| `epoch` | the stream's epoch at this head ([CC 5.1](#5.1)) |
| `tree_size` | the count of chunks the root covers, at least 1 |
| `root` | the Merkle root over the first `tree_size` leaves |
| `sealed` | optional, and true on the head that seals the stream |
| `refs.prev` | optional: the head this one follows |
| `room` | optional: the community key id of the room the stream is accountable in |
| `dimension` | `stream:head:v1` |

A head carries no list of witnesses and no proof. The consistency proof from an earlier head is submission material beside the statement ([RFC-9942], label 396), never a payload member ([CC 5.3.1.1](#5.3.1.1)).

A stream's head row is placed at the scope of the stream it heads and is served to whoever is served its chunks.

**An inline file publishes no head.** An inline file is a log of one leaf. Its root is the leaf's own hash, the blob's SHA-256 under the `0x00` prefix, which every holder of the blob computes. A delivery ack over an inline blob is checked against that leaf ([CC 5.3.3.11](#5.3.3.11)), and the file's row carries no head. An inline file of more than 16,384 bytes is a separate blob of one leaf. One of at most 16,384 bytes is carried in its row as `bytes` and has no separate blob ([CC 3.1.3.4](part_3_the_namespace.md#3.1.3.4)). Its leaf is the hash of `bytes`, and a delivery ack over it is checked against that leaf.

**Best-effort and accountable (normative).** A head that carries `room` is **accountable**, and a head without it is **best-effort**. A best-effort head stands on its producer's signature alone: it registers with a service on the ordinary rules and is never counted as accountable. The heads of a stream whose binding's `profile` is 1 carry `room` ([CC 5.3.3.5](#5.3.3.5)). A reader that holds the binding checks that the head's `room` is the room the binding names, and refuses a head that differs, `stream_head_room_mismatch`.

**The services of a room (normative).** A room MAY name `transparency_services` and `receipt_quorum` in its record, for its accountable streams only ([CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4)). The two members are present together or not at all. `transparency_services` is a set of at least two identity references, each to a composite key, and `receipt_quorum` is exactly ⌊n/2⌋ + 1 of the n named. The producer registers each accountable head with those services, and each answers with a Receipt from its own log ([CC 5.3.1](#5.3.1)). An accountable head counts as **published** when `receipt_quorum` distinct services of the room have registered it. A service that the producer runs, or that the producer's owner runs, does not count. A room keeps no attach window, no cadence and no quorum of its own for its roster ([CC 4.4.3.7](part_4_composition_governance.md#4.4.3.7)). So a published head stays published, and no Receipt of it grows stale.

**Starting an accountable stream (normative).** A producer MUST NOT start an accountable stream in a room that names no services, or whose services that count are fewer than its `receipt_quorum`. The producer refuses by name, `stream_accountable_pool_below_quorum`, and never falls back to best-effort silently.

**What a service checks (normative).** A service registers one head for each stream and tree size. The first head it registers for a stream MAY name a `refs.prev` or none, and its Receipt says nothing of the stream's earlier history. Each later head is offered with a consistency proof from the head the service last registered for that stream. The service judges `refs.prev` only where it holds the head that member names. It refuses a head on any line of this table, and it keeps a refused head as evidence.

| Refusal | The fault |
|---|---|
| `stream_head_prev_not_last` | the head names in `refs.prev` a head the service holds that is not the one it last registered for the stream |
| `stream_head_equivocation` | the service has registered a head of the stream at this `tree_size` with a different `root` |
| `stream_head_repeated` | the service has registered a head of the stream at this `tree_size` with this `root`, and this head does not seal the stream |
| `stream_head_epoch_regressed` | `epoch` is below that of the head last registered |
| `stream_head_inconsistent` | the consistency proof from the head last registered is absent or does not verify |
| `stream_head_room_mismatch` | `room` differs from the room of the stream's binding, or from the `room` of the head last registered |
| `stream_head_after_seal` | the service has registered the head that seals the stream |
| `stream_head_interval_below_floor` | the stream states a head interval below 30 seconds |

Two heads of one stream at one tree size with different roots are the producer's equivocation, and both carry its signature. The quorum is a strict majority of the services named, so two such heads are never both published unless one service registered both. That is the **anti-equivocation guarantee**: a producer cannot show a different chunk K to different subscribers, nor rewrite mid-stream. It holds while every service checks consistency before it registers; a service that registers two heads of one tree size breaks it, and its two Receipts name it.

**Cadence (normative).** The producer signs a head at each epoch boundary ([CC 5.1](#5.1)) and at sealing. Between them it signs one head for every head interval or every 1024 chunks, whichever comes first. The head interval is the producer's and is at least 30 seconds. The stream's binding states it, and that member's bytes are an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)). A best-effort stream MAY publish no head.

**Incremental verify.** A subscriber verifies chunk K's inclusion against the nearest held head at `tree_size` K or more, by an inclusion proof under that head's `root`. No commitment structure is needed beyond the chunks' own hashes and the stream's heads.

#### 5.3.3.9 `liveness` — Liveness invariant — entitled vs reachable (normative)

Two sets are NEVER conflated — the durable record of who is *allowed* in, and the ephemeral fact of who is *currently here*. Mixing them would turn presence into a logged, federated attestation, which the fail-secure posture forbids:

- **Entitlement roster** (the store's): signed CEG envelope, propagated by the transport, durable, logged. It's **evidence** — it MUST propagate + be auditable. Per [CC 4.4.3.3–4.4.3.12](part_4_composition_governance.md#4.4.3.3) Policy M community-membership composition
- **Live-reachability set** (Edge-owned): generalizes the holding claim's 72 h liveness ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)) down to seconds-to-minutes for live-multicast. Node-local presence tracker. **NEVER an attestation, never a holding claim, never replicated, never logged**

**Fan-out invariant: `fan_out(C) = entitled(C) ∩ reachable(now)`**.

**Layered multipath (normative).** A member MAY take each layer of a stream from a different parent of the member relay tree ([CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6)). A chunk that a member's parent did not deliver, the member pulls from a sibling under the same parent before it asks the parent again. So a phone publishes a stream once, each first-hop peer carrying a layer and passing it on, and the stream reassembles wherever a member holds every layer it asked for. **The presence floor (normative).** A member's presence is a stream of its own under `codec_id` `0x05`, each chunk one self-contained frame with a payload of 176 bytes ([CC 5.3.3.3](#5.3.3.3)). A publisher sends at most 5 frames in any 1 second and at most 20 in any 10 seconds. While the stream is live, its publisher sends a frame at least once every 5 seconds. A relay forwards no more frames than these bounds allow and MUST drop the excess. It does not refuse or end the stream for the excess. A member's incoming bandwidth follows the streams it chooses to receive and never the size of the room. A receiver subscribes the senders it chooses, and a relay forwards only the streams and layers downstream asked for. Nobody is dropped from a call for bandwidth, and presence is available for every sender a receiver chooses. Neither layered multipath nor the presence floor needs a wire shape beyond the `codec_id` of the blob: the layer header of [CC 5.3.3.3](#5.3.3.3), the tree and the pull of E2 are the mechanisms.

**Who learns a subscription (normative).** A member's choice of which streams it receives is known to the relay that serves it and to no one else. That choice is never a row, and no member-readable list of who is watching whom exists. Offering a stream only to its subscribers MUST NOT produce such a list. The limit is stated: the 4-byte `codec_id` block and the stream id are clear metadata ([CC 5.3.3.5](#5.3.3.5)), so a carrier of a member's link sees which streams cross it.

**Heartbeat-suppression discipline**: this is a **producer-side-refusal invariant** (same class as the [CC 5.2](#5.2) no-holding-claim-leaves-a-cohort rule). Missed (entitled-but-unreachable) members fall back to pull on reconnect — substrate does NOT keep retrying push, does NOT emit a "delivery_failed" attestation, does NOT log liveness state. The reconnect-then-pull catch-up rides CC 5.1 `history_on_join`; under the one chunk seal ([CC 5.3.3.7](#5.3.3.7)) the pulled chunks open with the same nonce as the pushed ones, so it works for a call.

#### 5.3.3.10 `transport-edge` — Transport — Edge layer (normative)

| Decision | Behavior |
|---|---|
| **E2 — pull-only** | Broadcast one-to-many delivery is **pull-only**: producer seals chunks under the epoch DEK → emits holding claims at the stream's scope → subscribers pull via the existing `ContentFetch` path. Broadcast has no relay tree. A call pushes, on direct links in a small group and through the member relay tree of [CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6) in a large one; `fan_out` in E3 names the delivery set, never a relay topology. |
| **E1 — two-layer crypto (security-critical)** | Transit-key is a **hop-by-hop transport wrap around content already sealed under the E2E epoch DEK** (two independent crypto layers); the whole rule is stated as **E1, in full**, directly below this table. |
| **E3 — fan-out = entitled ∧ reachable** | **The store owns durable entitlement** (the roster: signed CEG envelopes, replicated, logged). **The transport owns reachability** via a node-local presence tracker. Fan-out targets the intersection. Reachability is NEVER an attestation, never a holding claim, never replicated, never logged — consistent with the [CC 5.2](#5.2) `cohort_scope: self\|family` structural-invisibility shape |
| **E4 — durable side rides existing federation-attestation path** | Durable entitlement (roster + epoch-key grants) rides the **existing federation-attestation Edge path** — just more `federation_attestations` rows. NO net-new Edge transport for the durable side. Net-new is only on CC 5.3.3.8 streaming-log endpoints |

**The KEM-authenticated handshake.** The per-link seal is a **KEM-authenticated handshake**, chosen over a signature-authenticated one: no party signs the handshake, so it gives no peer a transferable proof that two keys met (the link's identification frame is the stated limit below), which keeps reachability from becoming an attestation, and no identity key is an online signer on every link. The hybrid KEM is X-Wing, the one KEM of [CC 2.6.1](part_2_the_grammar.md#2.6.1); each relaying node's long-term static is the X-Wing transit key its signed binding publishes, `transit_xwing_pubkey` ([CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2)), never a key reused under another combiner, and rotated by superseding the binding. **Two messages, one flight.** The initiator sends an ephemeral public key, an encapsulation to the responder's static, and its own identity sealed under the keys so derived; the responder answers with an encapsulation to the initiator's ephemeral, an encapsulation to the initiator's static where it holds the initiator's binding, and a key confirmation; the session keys derive from every shared secret present. **Known initiator, mutual:** both statics are used and both ends are authenticated by the handshake itself. **Unknown initiator, first contact:** the responder's encapsulation to the initiator's static is omitted, the link is sealed and forward-secret and the initiator is authenticated only by what the first-contact plane then admits ([CC 5.4.6](#5.4.6)), and a later encapsulation to the initiator's static on the same link promotes it to mutual once its binding is held; a node that publishes no transit pair, a client-only phone, is always such an initiator. **What this gives:** forward secrecy against the compromise of either static after the fact, authentication of both ends without a signature, and a handshake that fits one flight of thirteen frames at the Reticulum base size. **What it does not give:** full deniability while the link's identification frame remains a signature, which is stated. It does not keep the initiator's identity from a later compromise of the responder's static. The identity block of the first message is sealed under the encapsulation to that static alone, so a recorded first message then opens. Nothing here charges a shaped link's budget, since the handshake runs before shaping begins. The bindings and sealed invitations of a private room ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)) use no signature either, under a key pair kept for bindings and never under the transit pair. The relay rule of E1 that binds a non-member's static against the initiator's ephemeral stands as written. Decapsulation at a responder runs outside any node-wide lock and behind the receiver rates (per-link, per-sender and node-wide, a set and not a sequence, as rule 9 of E1 states them), since a stranger's first frame is the cheapest way to make a node do expensive work.

**The wire (normative).** The suite is `transit_xwing_hkdf_sha256`: `XW` is X-Wing (public key 1216 bytes, ciphertext 1120, shared secret 32), `H` is SHA-256, `HKDF` is HKDF-SHA256, `MAC` is HMAC-SHA256 and `AEAD` is AES-256-GCM. Every length and integer is big-endian. `S_r` is the responder's static, `S_i` the initiator's static where it has one, and `E_i` the initiator's ephemeral. The transcript is a running hash bound to the link:

```
h0 = H("ciris-transit/v2" ‖ link_id[16] ‖ pk(S_r))
h1 = H(h0 ‖ pk(E_i) ‖ ct1)
h2 = H(h1 ‖ id_ct)
h3 = H(h2 ‖ flags ‖ ct2 ‖ [ct3])
```

**Message 1, initiator to responder,** carries the ephemeral, an encapsulation to the responder's static, and the initiator's identity sealed under it:

```
(ct1, ss1) = XW.Encaps(pk(S_r))
k_id       = HKDF(salt = h1, ikm = ss1, info = "ciris-transit/v2/identity", 32)
id_block   = u16 len ‖ initiator_key_id ‖ u8 has_static ‖ [H(pk(S_i))]
id_ct      = AEAD(k_id, nonce = 0^12, aad = h1, id_block)
msg1       = 0x01 ‖ u8 len ‖ "transit_xwing_hkdf_sha256" ‖ u16 len ‖ responder_key_id
                  ‖ pk(E_i)[1216] ‖ ct1[1120] ‖ u16 len ‖ id_ct
```

`responder_key_id` is in the clear, so the responder can pick its static. `H(pk(S_i))` commits the initiator to one static: the responder proceeds as mutual only when the initiator's binding it holds hashes to that commitment.

**Message 2, responder to initiator,** carries an encapsulation to the ephemeral, an encapsulation to the initiator's static when mutual, and the responder's key confirmation:

```
(ct2, ss2) = XW.Encaps(pk(E_i))
(ct3, ss3) = XW.Encaps(pk(S_i))     iff the initiator's binding is held and matches
flags      = u8: bit 0 = mutual (ct3 present); any other bit is refused
bound      = u8 len ‖ suite ‖ u16 len ‖ initiator_key_id ‖ u16 len ‖ responder_key_id
prk        = HKDF-Extract(salt = h3, ikm = ss1 ‖ ss2 ‖ [ss3])
k_i2r      = HKDF-Expand(prk, "ciris-transit/v2/initiator-to-responder" ‖ bound, 32)
k_r2i      = HKDF-Expand(prk, "ciris-transit/v2/responder-to-initiator" ‖ bound, 32)
k_conf     = HKDF-Expand(prk, "ciris-transit/v2/confirm" ‖ bound, 32)
confirm_r  = MAC(k_conf, "responder" ‖ h3)
msg2       = 0x02 ‖ flags ‖ ct2[1120] ‖ [ct3[1120]] ‖ confirm_r[32]
```

The initiator checks `confirm_r` in constant time and closes the link on a mismatch. **The initiator's confirmation** is its first sealed frame, under `k_i2r`: `"CTKC" ‖ MAC(k_conf, "initiator" ‖ h3)`. The responder holds the initiator authenticated from the first sealed frame that opens under the session keys; that frame is the initiator's key confirmation, and it adds no flight. A first frame that is anything else closes the link. At first contact the same frame is computed under keys without `ss3`, and shows only that the initiator holds its ephemeral.

**Promotion.** Once the responder holds a binding whose static hashes to the commitment of message 1, it sends a third message on the sealed link, and both ends rekey; any other binding is refused for promotion:

```
(ct3', ss3') = XW.Encaps(pk(S_i))
msg3         = 0x03 ‖ ct3'[1120]
h3'          = H(h3 ‖ "promote" ‖ ct3')
prk'         = HKDF-Extract(salt = h3', ikm = k_i2r ‖ k_r2i ‖ ss3')
```

From `prk'` both ends derive the three keys under the labels of message 2, and the initiator's first frame under the new keys is `"CTKC" ‖ MAC(k_conf', "initiator" ‖ h3')`.

**The framing.** Each message travels in parts, at most 8 KiB a message, within one budget for both messages that scales with the interface's bitrate:

```
start        = "CTKX" ‖ 0x02 ‖ 0x00 ‖ total_len u32 ‖ bytes
continuation = "CTKX" ‖ 0x02 ‖ 0x01 ‖ bytes
```

**Three safeguards.** A first sealed frame that is not a valid `CTKC` closes the link. Until `CTKC` verifies, the responder serves only the first-contact plane, even when the handshake is mutual. A promotion whose binding names a different static from the commitment of message 1 is refused. Message 2 is 1,154 bytes at first contact and 2,274 bytes when mutual. The known answers of this wire are the verifier's, published at its tag ([CC 2.6.5](part_2_the_grammar.md#2.6.5)): three handshakes, one promotion, two framing cases and 38 refusals.

**The per-frame seal (normative).** Every frame after the handshake travels under this seal, keyed by message 2 or by the promotion:

```
frame = 0x02 ‖ phase u8 ‖ counter u64_be ‖ AES-256-GCM(k, nonce, aad, pt) ‖ tag[16]
k     = HKDF-SHA256(ikm = k_dir(phase), salt = link_id[16], info = "CIRIS-E1-LINK-SEAL-V2")
nonce = lane u8 ‖ 0x000000 ‖ counter u64_be
aad   = 0x02 ‖ lane u8 ‖ phase u8 ‖ link_id[16]
```

`k_dir(phase)` is `k_i2r` or `k_r2i` for the frame's direction, from the keys of the phase the frame names. Phase 0 holds the keys of message 2. Phase 1 holds the keys of the promotion, and a link is promoted at most once.

**Lanes and counters.** The lanes are Channel 1, Resource 2, Request 3, Response 4 and Datagram 5. Each lane keeps its own counter, and the counter continues across the phase change. The phase changes the key and the lane and counter make the nonce, so no key and nonce pair repeats.

**Switching.** A sender switches every lane to phase 1 once it has sent or received the promotion's confirmation. A receiver keeps phase 0's keys on a lane until a phase-1 frame opens there, or until the handshake budget expires.

**The receiver's classification.** The receiver reads the clear phase byte before it opens a frame:

- a phase-0 frame on a lane whose phase 0 is retired is dropped and counted as `seal_stale_phase`, and the link stays open, because such a frame is late, not forged;
- a phase of 2 or more (`seal_unknown_phase`), or a phase-1 frame before the promotion (`seal_phase_before_promotion`), closes the link;
- a frame of a held phase that fails to open (`seal_open_failed`) closes the link;
- a frame of version 0x01 (`seal_v1_refused`) closes the link.

**The replay window.** Each lane has a window of 128 counters, shared by both phases. The AEAD opens a frame first. A frame that opens but repeats a counter, or is 128 or more behind the lane's highest, is dropped and counted, and the link stays open. A frame that does not open never moves the window.

The known answers of this seal are the verifier's, published at its tag ([CC 2.6.5](part_2_the_grammar.md#2.6.5)): 25 scripted receiver sequences.

**E1, in full.** The two-layer rule, in numbered sentences:

1. Transit-key is a **hop-by-hop transport wrap around content already sealed under the E2E epoch DEK** (two independent crypto layers). It MUST NOT replace the cascade — a relay never sees plaintext. *Relay* in E1 means a transport node forwarding Link frames. A **member relay**, a member forwarding a call's chunks over the member relay tree ([CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6)), is a different object with its own name. Transit-key is for path-confidentiality; epoch-DEK is for end-to-end content confidentiality.
2. **PQC in transit — the layered posture (normative).** The RNS link layer is classical (ephemeral X25519, Ed25519, AES-256-CBC + HMAC) and is **not relied on for post-quantum confidentiality**: the RNS link request is a fixed X25519‖Ed25519 layout, and a link-level ML-KEM would break interoperability with Python RNS.
3. The guarantee is carried above it, in three layers, all of them required: every content key that is wrapped is wrapped X25519 + ML-KEM-768 (the at-rest cascade, `wrap_algorithm: v2`, [CC 5.1](#5.1)); every federation record carries the composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)); and **every byte an edge sends over an RNS link, apart from the handshake and the one route exchange of item 9, MUST be under a hybrid transit seal** keyed by an X25519 + ML-KEM-768 exchange bound to that link's `link_id` and to a transit pair **authenticated to the identity the initiator means to reach** (that identity's own hybrid-signed binding, a Rooted binding, or a pairing pin — never a bare or unsigned announce). An unrecorded live call's key is wrapped for no one and is derived inside its MLS group under the hybrid suite ([CC 5.1](#5.1)).
4. That seal is the [CC 3.3.6.2](part_3_the_namespace.md) transit KEX, run once per link as its first frame and covering every frame that follows (replication, membership, pairing and the device-join request, chat row headers, the A/V outer seal alike), not only the A/V hop. On the pairing plane the initiator has no owner yet; the seal still binds its self-signed node key, never an anonymous one ([CC 3.2](part_3_the_namespace.md), adding a device, (e)). The transit-key wrap E1 names is that seal.
5. **The pre-seal route fetch.** A dialler that holds no pair for the node it means to reach — two strangers on a bare mesh, each holding only the other's announce, which cannot carry a post-quantum pair — opens the link and sends, as its first frame, a **route request** naming the dialled key and saying whether it holds that key's record; the responder answers with its own hybrid-signed `transport_destination` row (and its own key record, when the dialler says it holds none) and nothing else, and only for its own key, from its own live row carrying a pair.
6. A stranger cannot check a row's hybrid signature without the signer's public record, which an announce does not carry; the key record is the same self-signed public row any holder serves to whoever asks for it, so sending it discloses nothing more. A record so received authenticates nothing by itself: an adversary who could forge the classical signature at connection time would mint a record carrying the real Ed25519 key and its own ML-DSA-65 key and sign both. The dialler therefore binds the received record to what it held before dialling: the commitment of the code that named the key, where that code carries one ([CC 2.6.8](part_2_the_grammar.md#2.6.8)), a record it already holds from the key plane, or a Rooted binding ([CC 5.3.4](#5.3.4)); a dialler holding none of these fails closed, as a code with no commitment fails closed at the pull check. The exchange itself is post-quantum against a passive adversary whatever the dialler held; the binding of the responder's identity is only as strong as that anchor.
7. The dialler checks that the signer and subject of each row equal the dialled key before it stores anything, admits the key record through the key door (proof of possession and the [CC 2.6.8](part_2_the_grammar.md#2.6.8) fingerprint), admits the route row through authenticated admission, verifies it under the rule above (fingerprint, in-row separation, signature), and only then runs the handshake; a row signed by or about another key is refused and never stored.
8. The responder answers a route request at most once per link and rate-limits route requests node-wide before parsing them past their tag.
9. That public, self-authenticating row is the one thing besides the handshake that crosses a link unsealed: it is the row a relay would hand over and an announce already makes public, so the round trip discloses nothing an announce does not; the three receiver rates (per-link, per-sender and node-wide) run before it as a set and not a sequence, each charging only the budget it names, so a frame a per-link or per-sender rate refuses spends no node-wide budget and one prober cannot spend the strangers' share; the responder serves nothing and delivers nothing until the seal completes, and what it holds for a link still keying is sealed frames in a bounded hold that refuses on overflow by name and never trims; and a link whose first frame is anything else is dropped.
10. Where even that fails — no reachable responder — the pairing pin ([CC 3.2](part_3_the_namespace.md) adding a device, (f)) is the failover, the only path for two nodes that cannot exchange a single public frame.
11. With that, there is no classical-only fallback for any content and no advisory phase: a node that does not run the seal cannot talk to the mesh until it upgrades; and there is no public classical lane — a standard LXMF client that cannot run the seal is outside the mesh and is not served by an edge's LXMF path. Classical-only transport is rejected for streaming.
12. The in-transit **KEX** identifier names a *different* construction from the at-rest `wrap_algorithm` and carries its own identifier string; the two MUST NOT be compared, substituted, or accepted in each other's field ([CC 5.1](#5.1) one-construction-one-identifier rule).
13. **Which key binds a non-member relay:** the relay's transit KEX pair published on its signed `transport_destination` binding ([CC 3.3.6.2](part_3_the_namespace.md)), static against the initiator's ephemeral; never a KeyPackage init key, never an ephemeral-only exchange; a node with no valid transit pair cannot relay.

#### 5.3.3.11 `delivery` — Delivery acknowledgements (normative)

A `delivery_ack:{stream_id}` Contribution is a subscriber's signed acknowledgement that they received chunk K under the named stream + epoch. **Best-effort default**; opt-in for **accountable** profiles (registry propagation, emergency). A stream is accountable when its binding's signed `profile` is 1 ([CC 5.3.3.5](#5.3.3.5)), and the receipt guard below reads that member. The word Receipt is a Transparency Service's ([CC 5.3.1](#5.3.1)), so a subscriber's acknowledgement is an ack.

**The payload (normative).** The ack is the row's payload: `stream_id`, `epoch`, `k` and `chunk_root` ([CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4)). The subscriber's own statement is its signature, and the row carries no inner signature and no length-prefixed preimage. `received_at` is not signed: it is the receiving node's local note and no part of the payload. The earlier form's signing bytes are [CC 8.11.30](part_8_appendices.md#8.11.30).

Both `epoch` (key-rotation index — for per-epoch entitlement / billing) and `K`/`chunk_root` (chunk position + its committed root) are independent indices — both required (each names a distinct authorization scope).

**Verify check is a JOIN, NOT a sig-check**:

1. **Signature valid** over the payload (the subscriber's one composite signature, [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). Necessary but **not sufficient**.
2. **`chunk_root` is the root of a held head.** It MUST equal the `root` of a held `stream:head` row of that stream at `tree_size` K or more ([CC 5.3.3.8](#5.3.3.8)). An ack over a root that no held head carries concludes nothing: it is kept and stays void until such a head is held, so a phantom or self-invented root never counts. For an accountable stream the head counts only once it is published: Receipts for it from `receipt_quorum` of the room's named services are held. So the subscriber cannot collude with the producer on a private root. An ack over an inline blob is checked against the blob's one leaf, since an inline file publishes no head.
3. *(Recommended for accountable)* **Inclusion proof** chunk K → `chunk_root`. Upgrades the ack from "subscriber saw a root" to "subscriber saw a root that provably commits to chunk K".

**Semantics — proof of acknowledged root, not proof-of-CONSUMPTION**: the ack attests that the subscriber signed over a published root at `tree_size ≥ K`. Receipt of chunk K is shown only with its inclusion proof, and then as a commitment: the root commits to chunk K. It does NOT prove they decrypted those bytes (they may not hold the epoch DEK). Consumers MUST NOT overclaim a delivery ack as proof of consumption. Per the fail-honest invariant + [CC 1.7](part_1_foundation.md#1.7) "Verify authenticates origin, does not compose 'delivered'/'owes N'", Verify's role is validation-not-adjudication: emit the validated ack as an attestation on `delivery_ack:{stream_id}` — the "delivered" verdict is consumer policy.

**The accountable quorum** is the room's `receipt_quorum`, a strict majority of the services the room names ([CC 5.3.3.8](#5.3.3.8)). No other count applies to a stream.

#### 5.3.3.12 `normative` — Framing (normative)

A stream is **its own log**: its chunks are its leaves, and its heads are `stream:head` rows ([CC 5.3.3.8](#5.3.3.8)). A `live_stream` MUST NOT append chunks into a node's audit log or into the log of any Transparency Service ([CC 5.3.1](#5.3.1)). Millions of media chunks would swamp either. A service registers a stream's heads and never its chunks. A stream's log and a service's log are separate logs under the same RFC 6962 hashing.

The 1+4 wire-format lockdown holds: there are no new `attestation_type` values. Stream chunks ride content addressing; a stream's head is a row of family `stream:head`; delivery acks ride `scores` against the `delivery_ack:{stream_id}` reserved prefix ([CC 3.4.6](part_3_the_namespace.md#3.4.6)).

#### 5.3.3.13 `documents-what` — What the streaming surface documents

Scope pointer: the CC 5.3.3 streaming surface — delivery axis ([CC 5.3.3.8](#5.3.3.8)–[CC 5.3.3.9](#5.3.3.9)) — does **not** change the 1+4 primitive set ([CC 2.4](part_2_the_grammar.md#2.4)) (delivery rides existing primitives) and does **not** bundle the streaming-half substrate implementation. The surface keeps broadcast fan-out pull-only, while a call's A/V chunks push through the member relay tree ([CC 5.3.3.2](#5.3.3.2)), and leaves the head interval above its floor and `MAX_CHUNKS_PER_EPOCH` operator-tunable.

### 5.3.4 `multi-steward` — Trust-root discovery — the GenesisBundle + accord holders

These endpoints publish the trust root itself — the accord-authorized GenesisBundle, and the accord holders it names — so a verifier can discover *whom* to trust before trusting anything. A consumer MUST verify the bundle's quorum against its own records before promoting any field to a trust root. This is the fidelity / fail-secure floor for the whole discovery surface. Nothing a serving install signs on its own account is a root.

### `GET /v1/trust-root/bundle` — the portable trust root (`/v1/steward-key` is an alias)

Returns the **GenesisBundle**: the accord holders' statements over one `ceg-genesis-bundle/2` payload, which carries the roster, the seats and the charter ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), and the rows it names. A registry publishing its own key as its own root, `hardware_class` self-attested, is the weakest form of a producer claim ([CC 4.2.2.1](part_4_composition_governance.md#4.2.2.1)). The registry is a conferred slice of a canonical node, not a root. The same body is served at both paths.

Response (`200 OK`):

```json
{
  "bundle": {
    "statements": [ "<hex: holder A's ceg-genesis-bundle/2 statement>", "<hex: holder B's>", "..." ],
    "rows": [ "<hex: each statement of each row the bundle names: the holders', seats' and transparency services' key records, each seat's binding>" ]
  },
  "charter_root_key_id": "<read off the bundle; verify it>",
  "served_by": { "node_key_id": "<relaying node>", "accepts_this_root": true }
}
```

`charter_root_key_id` is the bundle's object id ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), served for the consumer to recompute; its member is an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)).

**Authority lives inside `bundle` and nowhere else (normative).** The bundle is **tamper-evident, not authentic** ([CC 3.2](part_3_the_namespace.md#3.2) T5). Its holders' statements over its payload prove the bundle is internally consistent, and an attacker's self-consistent bundle under the same identifiers verifies identically.

*The out-of-band anchor.* A consumer therefore MUST hold an **out-of-band anchor before accepting a bootstrap bundle**: either the pinned object id of the `ceg-genesis-bundle/2` object ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)) or the pinned thumbprints of the accord holders' composite keys. The anchor is the consumer's own, what it was built or configured to trust, and never a member of the response. A release carries a default anchor, and a consumer may be re-rooted to another. The default anchor is the set of the holders' thumbprints, which exists once the holders mint their keys and before the bundle is signed. The bundle's object id is published after signing, and a later release may carry it as the anchor. Under a thumbprint anchor, a first bundle verifies only where its holders equal the anchored set and every one of them signed it. Two such bundles are a fork and select nothing, and with nothing selected the consumer runs no agent and serves nothing of that mesh until its owner re-anchors it ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). The `bundle_fingerprint` of the earlier form is [CC 8.11.24](part_8_appendices.md#8.11.24). The consumer MUST compare the received bundle against the anchor it holds at attach time. `ciris-canonical` and `humanity-accord` are **names, not anchors**, and a consumer with no anchor MUST NOT promote anything in the response to a trust root. With the anchor held, the consumer re-derives the quorum from its *own* records (`verify_bundle_quorum` — the holders' statements counted against the roster the consumer holds or has just pinned). From then on the root is valid until revoked (T4) ([CC 3.2](part_3_the_namespace.md#3.2)).

*Outside `bundle`.* Everything outside `bundle` — the served object id, the charter root id, `served_by` — is unsigned convenience metadata the consumer recomputes (the object id against its pin) or ignores. The served object id is never itself the anchor. There is deliberately **no `response_signature`**. Signing the wrapper would prove only that the relaying node said it, which is worthless as a root. It would also invite consumers to check the envelope instead of the artifact. `hardware_class`, `signature_mode` and `threshold_policy` MUST NOT appear on the outer envelope. A holder's custody class rides that holder's signed key record and is corroborated, or not, per [CC 4.2.2.1](part_4_composition_governance.md#4.2.2.1). `served_by.accepts_this_root: false` is a legitimate state: a node MAY relay the bundle of a lineage its owner has not accepted ([CC 3.2](part_3_the_namespace.md#3.2) T3). Acceptance is the owner's one row, and the node reads it. That state is the owner's un-trust lever made visible.

**What a consumer pins.** A consumer's trust policy names the bundle's lineage by `family_key_id`. Its holders and seats are read from the bundle in force ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), and a consumer never hard-pins a serving install's fingerprint. `ciris-canonical` is a room of the canonical installs and no part of the pin ([CC 3.2](part_3_the_namespace.md#3.2)). A root is valid until revoked, never until a timer lapses ([CC 3.2](part_3_the_namespace.md#3.2) T4). What freshness gates is *attaching*, under T4a, and the object that carries it is served beside the bundle.

**The lineage head beside the bundle.** The accord's genesis head is the first bundle itself: its `holders` and its `charter` are the accord's roster and charter at version 1 ([CC 3.2](part_3_the_namespace.md#3.2) T6: the signed roster record at a version is the head). Its charter carries `attach_window_secs` and, where it names services, the three transparency members ([CC 5.3.1](#5.3.1)). All are therefore pinned by the bundle's object id with everything else in it.

The route serves, outside `bundle`, a `lineage_head` member. It is the **head chain since genesis** of each lineage: every later bundle in order by `prev`, each with the Receipts held for it ([CC 5.3.1](#5.3.1)). The same chain is served at `GET /v1/trust-root/lineage-head` (with `?since=<digest>` for a consumer refreshing before it attaches), any object in it fetchable by digest.

*Checking the head chain.* The chain is unsigned convenience like everything outside `bundle`: the consumer walks `prev` from the genesis head it holds from the bundle. It counts each head on its **predecessor's** holders ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). It counts each Receipt against the services its **predecessor's** charter names, never the head's own charter, which a fork head chooses. It counts only independent services and applies [CC 3.2](part_3_the_namespace.md#3.2) T4a. Fewer than `receipt_quorum` is `trust_root_head_unreceipted`. A newest counted Receipt older than `attach_window_secs` is `trust_root_head_stale`. In either case the consumer fetches a fresher head or refuses; it never attaches on the stale one. A consumer SHOULD obtain at least one counted Receipt directly from the service that issued it ([CC 3.2](part_3_the_namespace.md#3.2) T6).

**Charter defaults.** A charter that names no services ([CC 5.3.1](#5.3.1)) attaches through the consumer's out-of-band anchor (above), with `attach_window_secs` **604800**. The accord's charter carries `halt_fuse_secs` **86400** (24 hours, [CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)). Services are named by an amend, a later bundle counted at a strict majority of the predecessor's live holders. With transparency members present, the accord charter's defaults are:

| Charter member | Default with transparency members present |
|---|---|
| `attach_window_secs` | **604800** (7 days) |
| `receipt_cadence_secs` | **86400** (24 hours) |
| `transparency_services` | **exactly three** independent services |
| `receipt_quorum` | therefore **2** (⌊3/2⌋ + 1 — a fourth service raises it to 3, since two of four is not a strict majority) |

All four are charter members, changed only by a later bundle. The window exceeds the cadence plus skew as T4a requires. Once attached, T4 governs: the served head's age is a liveness signal on the trust surface, never an expiry ([CC 3.2](part_3_the_namespace.md#3.2)).

**The bundle is the Rooted seed for transit pairs (normative).** Under the per-link hybrid seal of [CC 5.3.3.10](#5.3.3.10) E1 a node dials only a peer whose transit pair it holds **authenticated to the identity it means to reach**:

- that identity's own hybrid-signed `transport_destination` row ([CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2)), from any source;
- or a Rooted binding;
- or a pairing pin ([CC 3.2](part_3_the_namespace.md#3.2) (f)).

Such a row otherwise arrives over a sealed link, so a device that knows no one needs a first row from somewhere. For the seated serve nodes it is this bundle. Each serve seat's binding in the bundle therefore carries `dial_hints`, signed with the binding: an ordered list of places to dial in the hint types of the node code ([CC 2.6.8](part_2_the_grammar.md#2.6.8)), with at least one `tcp` hint. The list is a cold-start seed and nothing more. The seat's live signed route row supersedes it once a link is up, an operator's own configuration overrides it, and a counted re-bind MAY carry a new list.

*A canonical node is one source of route rows, never a required party.* The premise of this document is a network with no company in the middle. A trust decides what a node serves ([CC 3.2](part_3_the_namespace.md#3.2) T8), not whether two keys may speak privately. Two peers holding each other's signed route rows seal, exchange their allegiance rows and root each other directly. They hold those rows from a contact code, from the owner's own hand at first contact (the contact rule of [CC 5.4.6](#5.4.6)), or, for an unowned node, from any relay of the bootstrap kinds.

*What the bundle names.* The bundle names, by row id in `refs`, each seated serve node's signed `transport_destination` binding ([CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2)), each carrying its transit key. Every holder's statement covers the payload that names them, so the count that seats a node seats its binding ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). At bundle verification each binding MUST be authored by a serve node listed in the bundle's `serve_nodes` and MUST carry a key that passes the in-row separation. On any failure the bundle concludes nothing.

*Seeding at first open.* At first open the rows are seeded through the ordinary transport-destination admission and land Rooted. So a fresh node with no network holds a canonical node's pair and dials it first under the seal. From there it holds what [CC 5.2](#5.2) moves to it: what it is required to hold, and what it asks for.

*The two forms of re-mint.* A bundle re-mint comes in two forms. A **fresh genesis** is the final-genesis ceremony: every holder signs the bundle. Every holder signs because only each holder can give their own recovery commitment and successor seat. Unanimity is what that ceremony gathers. The genesis of this edition is a fresh genesis with no predecessor ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Its charter commits a new recovery commitment for each holder, and it names the holders' key records and the seats' key records and bindings, all of this form. Its count is each seat's conferral ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Outside it, a change to the charter or the roster is an accord threshold: a strict majority of the standing accord roster ([CC 4.2.6](part_4_composition_governance.md#4.2.6)).

An **amend** is a later bundle. It names the verified bundle as `prev`, carries a `version` one greater, and names afresh every row it seats ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). It counts at a strict majority of the predecessor's live holders. Each holder it adds, and each holder whose recovery commitment it changes, signs it too. An amend cannot change `family_key_id`: a different accord is a fresh genesis. A roster change of the accord is such an amend ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). A recovery is the one exception to its count: it counts on the recovering holder's recovery key alone ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Seeding the canonicals' transit pairs is the same class of act as blessing a canonical, already a strict-majority act, so two holders gain no power they lack.

*The rows are each node's own.* The rows the bundle names are **signed** `transport_destination` rows, each the node's own signed self-emission.

*The first seed is emitted offline:* under the seal no existing node can dial a canonical whose pair it does not hold, and the re-mint cannot read a row the canonical has not emitted. So the cycle is broken on the host: a seated canonical's operator emits the node's hybrid-signed row, pair included, from the node's own custody with no network. The transit pair is derived deterministically from the custody seed, so the offline row and the row the node emits live later carry the same pair. The ceremony re-mints from those rows.

*The age of a seeded row.* Bundle verification checks each row's signature and its signer's seat, never its age ([CC 3.2](part_3_the_namespace.md#3.2) T4: valid until revoked). So a row emitted before the ceremony seeds a node opened long after. The node's live row supersedes it on the first sealed link, same pair, later `asserted_at`.

*Overlap rule:* a seated serve node MUST keep the pair the pinned bundle carries valid until a re-minted bundle carrying its new pair has propagated, or make the rotation itself a re-mint. The node does not sign a rotation that would retire the pinned pair before it holds the replacement Rooted. A node that receives one does not count it (`serve_transit_pair_rotation_before_rebind`). The genesis of this edition retires no pair, since the earlier mesh shares no rows with this one ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)).

*A rotation is a quorum act, not a re-mint:* the holders' quorum re-binds a canonical's destination and transit pair by the accord-signed address update of [CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2). That update lands as a Rooted `transport_destination` superseding the bundle-seeded pair on every node that holds the root. The re-mint is needed only to change what a *fresh* node seeds. A fresh node that seeds the old pair follows the supersede chain to the new one once it has sealed to any canonical.

*Before the first sealed link.* The bundle is the only standing seed before the first sealed link. Two other ways a transit pair reaches a node before any sealed link are defined. One is the owner's pairing payload at pairing ([CC 3.2](part_3_the_namespace.md#3.2), adding a device, (f)), pinned for that link alone. The other is the pre-seal route fetch of [CC 5.3.3.10](#5.3.3.10) step 5, by which a dialler holding only a stranger's announce receives that key's own hybrid-signed route row as the link's first frame.

**What crosses before Rooted (normative).** A trust decides what a node *serves*, never whether two keys may speak privately ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). On a sealed link to a peer the node has not Rooted, what the peer's own standing admits still crosses:

- the bootstrap kinds and the allegiance rows;
- the pairing plane;
- rows addressed to the peer;
- and every row a bounded cohort delivers to that peer as its member under [CC 5.2](#5.2) — `self`, `family`, `community`, `affiliations` — because cohort delivery is consent and membership, not service.

A node's allegiance rows are its owner's acceptance edges, and its owner-binding where that binding is placed at `federation`. A binding placed at `self`, a family or a room is no allegiance row. It crosses to no link peer by virtue of the link.

What waits for `Rooted` ([CC 3.2](part_3_the_namespace.md#3.2) T8) is what the node serves to a third party: a federation-tier row, and any self-authored row about someone other than the peer.

### `GET /v1/accord-holders`

Returns the named holders with hybrid pubkeys, per-holder `hardware_class` and a `provisioned` flag. A holder not yet provisioned carries a placeholder fingerprint and `provisioned: false`. Consumers MUST NOT honor `constitutional` invocations against placeholders. The holders' authority is the bundle above. This route is a projection of `bundle.holders`, and a consumer cross-checks it against the bundle rather than trusting the projection.

### `GET /v1/accord/holders`

UI wrapper around `/v1/accord-holders` with per-holder `accord_emissions[]` for UI rendering. The same projection rule holds: there is **no response signature**. The wrapper carries no authority, and a consumer cross-checks every holder it shows against `bundle.holders` under the anchor it already holds. `accord_emissions[]` are the holders' own signed rows, verified individually.

### `GET /v1/rotation-history`

Chronological rotation events of the Registry's signing keys.

### 5.3.5 `registry-other` — Other Registry endpoints

`GET /v1/builds/{version}` returns the BuildRecordResponse with a `federation_provenance` block. `GET /v1/provenance/build/{project}/{version}/{target}` is the route for a build manifest, and its answer holds what [CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1) lists. `GET /v1/verify/build-manifest/{project}/{version}/{target}` returns the BuildManifest of the earlier form ([CC 8.11](part_8_appendices.md#8.11)). `GET /v1/agent_files/{kind}?platform_or_target=...` returns the [CC 4.4.3.33](part_4_composition_governance.md#4.4.3.33) trust-composition layers. `GET /v1/partner/{key_id}` composes ProfileScorecard data from existing tables.

Full response schemas for these endpoints are published as a versioned OpenAPI document alongside this one.

### 5.3.6 `common` — Common response shape

All CEG endpoints return:

- **Content-Type**: `application/json` (`Accept: application/json` honored; other types respond `406 Not Acceptable`)
- **Version header**: `CEG-Version: <current spec major.minor>` on every response (this document's version); clients SHOULD echo `CEG-Accept-Version: <pinned-version>` on request, naming the version they were built against. Per [CC 2.6.4](part_2_the_grammar.md#2.6.4) SemVer policy, MAJOR mismatch is a wire-incompat reject; MINOR mismatch is compatible (clients MAY warn).
- **Time-Source header**: `X-CEG-Server-Time: <rfc3339_canonical>` per [CC 2.6.3](part_2_the_grammar.md#2.6.3) for client clock-skew bounds
- **Pagination** (where applicable): `?cursor=` + `?limit=` query params; response includes `next_cursor` (null if exhausted) and `total_estimate` (server's best estimate, may be approximate)

#### 5.3.6.1 `envelope-error` — Error envelope

All error responses MUST conform to:

```json
{
  "error": {
    "code": "<ENUM_VALUE>",
    "http_status": <int>,
    "message": "<human-readable>",
    "request_id": "<server-assigned>",
    "details": {<error-specific fields>}
  }
}
```

| HTTP status | Error code | Meaning |
|---|---|---|
| 400 | `MALFORMED_REQUEST` | Invalid JSON, missing required field, bad field type |
| 400 | `CANONICAL_BYTES_VIOLATION` | Date-time / hex / encoding doesn't match [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2), [CC 2.6.2](part_2_the_grammar.md#2.6.2) or [CC 2.6.3](part_2_the_grammar.md#2.6.3), or, for an earlier-form object, [CC 8.11.10](part_8_appendices.md#8.11.10) or [CC 8.11.11](part_8_appendices.md#8.11.11) |
| 401 | `UNAUTHENTICATED` | Bearer token missing or invalid |
| 403 | `RESERVED_PREFIX_VIOLATION` | Producer attempted to emit under a reserved prefix without authority per [CC 3.4](part_3_the_namespace.md#3.4) |
| 404 | `NOT_FOUND` | Generic resource not found (build, partner, key) |
| 409 | `IDEMPOTENT_CONFLICT` | Replay detected: a request already answered arrives again with different content |
| 422 | `SIGNATURE_VERIFICATION_FAILED` | The composite signature failed to verify; it is one signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) |
| 422 | `CLOCK_SKEW_VIOLATION` | `asserted_at` or `signed_at` exceeds [CC 2.6.7](part_2_the_grammar.md#2.6.7) ±5 minute tolerance |
| 422 | `RECEIPT_QUORUM_NOT_MET` | Fewer counted Receipts are held for the head than its `receipt_quorum` ([CC 5.3.1](#5.3.1)) |
| 413 | `ENVELOPE_TOO_LARGE` | A payload's deterministic encoding exceeds the [CC 2.6.1.6](part_2_the_grammar.md#2.6.1.6) 1 MiB bound, or the octets buffered reach the write path's intake ceiling before the parse completes. Raised at **every** write path (HTTP body, capsule, FFI, tier-ingest), not only at an HTTP gate — the CC 2.6.1.6 rule is an admission bound, not a transport limit. The reason of the refusal is `envelope_too_large` on every write path ([CC 2.6.1.6](part_2_the_grammar.md#2.6.1.6)), and this code is how the HTTP surface carries it. |
| 429 | `RATE_LIMITED` | `X-RateLimit-*` headers set; `Retry-After` honored |
| 500 | `INTERNAL_ERROR` | Server-side fault; request_id usable for support |
| 503 | `SUBSTRATE_LAGGING` | Substrate replication lag exceeds liveness bound |

Admission refusal tokens are refusal reasons carried in the row's refusal, not HTTP statuses, and this table does not map them. That covers every refusal token, for example `attestation_type_unregistered`, `federation_malformed_row` with its closed reason set, `federation_set_semantics_unsorted` ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)), `asserted_at_stale` ([CC 2.6.7](part_2_the_grammar.md#2.6.7)), `trust_root_head_unreceipted` and `trust_root_head_stale` ([CC 5.3.4](#5.3.4)), and the census tokens of [CC 2.1](part_2_the_grammar.md#2.1).

Rate-limit headers on every response: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset` (seconds-until-reset epoch).

## 5.4 `scope-privacy-wire` — Scope-Native Privacy wire profile

The wire-format absorption of the Scope-Native Privacy construction. These are the deterministic, byte-pinned primitives a conformant substrate uses to make real and cover traffic indistinguishable below the cohort boundary — record addressing, per-symbol AEAD, uniform fragmentation, the MLS Welcome wrap, the witness-chain discipline, and announce suppression. They are additive to the wire layer; the 1+4 surface is unchanged.

### 5.4.1 `record-id` — Deterministic `record_id` (CBOR profile, normative)

Scope-native distribution addresses each record by an HMAC-opaque `record_id` rather than any plaintext key. The `record_id` is a deterministic, group-keyed commitment to the record's identity: every member of the MLS group derives the identical `record_id` for a given record, while non-members observe an unlinkable 32-byte tag. This is the addressing argument of the deterministic ALM "directory" — a pure function, never a queryable authority ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4) cohort-scope lattice).

The preimage `record_id_input` is the Core Deterministic Encoding of a fixed four-entry map; `record_id` is its HMAC under the per-epoch key `K_record_id`. The preimage, the key derivation, and the resulting tag MUST be byte-identical across producer, substrate, and every consumer. Any disagreement on CBOR byte order, integer minimal-encoding, major-type selection, or HKDF/HMAC suite yields a different `record_id`, silently partitioning holders of the same record. This is the same byte-exactness hazard class the STREAM nonce derivation guards ([CC 5.3.3.1](part_5_transport_substrate.md#5.3.3.1)).

**Per-epoch key.** `K_record_id` is derived in two stages: an RFC 9420 exporter call under the record label, then a bare HKDF-Expand (no Extract, no MLS KDF-label framing) over that exporter output. `K_symbol` ([CC 5.4.2](#5.4.2)) is the second stage of the same chain under its own label:

```
S_record    = MLS-Exporter(label = "ciris-scope-record-v1", context = "", length = 32)

K_record_id = HKDF-SHA256-Expand(
    PRK  = S_record,
    info = "ciris-edge/scope-privacy/record-id/v1"  (ASCII),
    L    = 32
)
K_symbol    = HKDF-SHA256-Expand(
    PRK  = S_record,
    info = "ciris-edge/scope-privacy/symbol/v1"     (ASCII),
    L    = 32
)
```

The HKDF hash here is **SHA-256** (the ciphersuite 0x004D key-schedule hash). Implementations MUST derive `S_record` by the exporter call under `ciris-scope-record-v1`, and `K_record_id` and `K_symbol` by the bare HKDF-Expand over `S_record`; the second-stage labels MUST NOT be routed through RFC 9420 `MLS_Exporter()`, and the raw `exporter_secret` is never used directly. `S_dest` ([CC 5.4.6](#5.4.6)) is a separate exporter under its own label.

**Preimage and commitment.** Each record:

```
record_id_input = CBOR_dCE({
    "v":   1,
    "epc": mls_group_epoch,
    "iid": internal_id,
    "typ": record_type,    // integer per RecordType table below
})
record_id       = HMAC-SHA3-256(K_record_id, record_id_input)
```

`CBOR_dCE` is RFC 8949, section 4.2.1, Core Deterministic Encoding (shortest-form integer encoding, definite lengths only, no floating-point unless required), with map keys ordered **in the bytewise lexicographic order of their deterministic encodings**. The four-entry map at `v=1` therefore serializes keys in the canonical order `v, epc, iid, typ`.

**Major types are pinned.** Within the map the four keys (`v`, `epc`, `iid`, `typ`) are CBOR text strings (major type 3). The values of `v`, `epc`, and `typ` are unsigned integers (major type 0). The value of `iid` is a **CBOR byte string (major type 2)** — `internal_id` is committed as its raw bytes, never as a text string, even when those bytes are human-readable (e.g. `record-0001`). Encoding `iid` as a text string (major type 3) produces a different preimage and a different `record_id`; the byte-string header is why the vectors below carry `0x4b`/`0x41` (major-2) and not `0x6b`/`0x61` (major-3) at the `iid` value position.

**`RecordType` integer encoding** (pinned for cross-impl conformance):

| Type             | int |
|------------------|-----|
| reserved         | 0   |
| SelfRecord       | 1   |
| FamilyRecord     | 2   |
| CommunityRecord  | 3   |
| FederationRecord | 4   |

Additional record types extend this table by amendment under [CC 2.6.4](part_2_the_grammar.md#2.6.4).

**Conformance vectors (normative).** With `K_record_id = 0x11` repeated 32 times, conforming implementations MUST reproduce these exact CBOR preimage bytes and `record_id` tags (hex):

```
// Vector 1 — CommunityRecord (typ=3), epc=7, iid="record-0001"
record_id_input = a46176016365706307636969644b7265636f72642d303030316374797003
record_id       = 5428ddb514a8f8692cc4f254f3550ea75790f5069673e42afb6ef318517a0b21

// Vector 2 — FederationRecord (typ=4), epc=300, iid="record-0002"
//   (forces 0x19 u16 epc header: bytes[8..11] == 0x19 0x01 0x2c)
record_id_input = a46176016365706319012c636969644b7265636f72642d303030326374797004
record_id       = 04eebeee4d5b83f2fdd0012a205781e6c05fe9a587377e6161b347629a189ff2

// Vector 3 — SelfRecord (typ=1), epc=16909060 (0x01020304), iid="x"
//   (forces 0x1a u32 epc header: bytes[8..13] == 0x1a 0x01 0x02 0x03 0x04)
record_id_input = a4617601636570631a010203046369696441786374797001
record_id       = 79bee8b3f1e815a1df03ca9d83427dc5ab474e184f34e3876d3ef3c36559d6a3
```

The deterministic CBOR profile is normative here; the vectors are published with the release.

### 5.4.2 `symbol` — Uniform symbol AEAD framing for scope-privacy symbols (normative)

Within both encrypted crypto tiers, stored content moves and rests as encrypted chunks, replicated per item to its holders and never split by any node. The two tiers are the self/family **InvisibleEncrypted** tier and the community/affiliations **CommunityDek** tier ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4), resolved through `crypto_tier(cohort_scope, cohort_subkind)` with non-`infrastructure` subkind). On the scope-privacy plane each such chunk crosses a shaped link as symbols: the indexed fragments of [CC 5.4.3](#5.4.3), real and cover alike. Each emitted symbol is sealed under its **own** AEAD key, so a relay or holder lacking the keys holds indistinguishable-from-random ciphertext. The realtime A/V plane ([CC 5.3.3.2](#5.3.3.2)) is not on this path: a sealed A/V chunk rides its link whole under the E1 seal ([CC 5.3.3.5](#5.3.3.5)) and emits no symbol. The two tiers differ in the shape of their roster, not in discoverability to outsiders, which is none for both ([CC 5.2](#5.2)). A community's roster may be larger and a family's is intimate. A `public` room is in neither tier: it is Commons-tier plaintext, discoverable by its listing ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4)). The holder-inspectability principle ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4)) says members hold what they can open and strangers hold nothing, which is what the keep and evict decision enforces. What a carrier forwards for others stays sealed and unreadable to it: a chunk under its own seal, a symbol under the symbol AEAD below without `K_symbol`. The substrate MUST seal every symbol it emits with the framing below. A holder lacking `K_symbol` MUST be unable to open a symbol, or to tell a real fragment from cover by its sealed bytes. That claim is about the sealed bytes alone: `record_id` and `symbol_index` are cleartext on every envelope, and what they show a carrier is stated below.

`record_id` is the per-record HMAC-opaque addressing tag of the group-keyed addressing construction ([CC 5.4.1](#5.4.1)) — `record_id = HMAC-SHA3-256(K_record_id, CBOR_dCE({v, epc, iid, typ}))`. `K_symbol` and `K_record_id` are the per-scope subkeys of the one derivation chain of [CC 5.4.1](#5.4.1) (`HKDF-SHA256-Expand` over `S_record`, the `ciris-scope-record-v1` exporter output, each under its own label); both rebind on MLS Add/Remove.

For each symbol the wire framing is byte-exact:

```
For each symbol:

    symbol_key = HKDF-SHA3-256(salt=record_id, ikm=K_symbol,
                               info="ciris-edge/scope-privacy/symbol/v1"
                                    || u16_be(symbol_index), len=32)
    symbol_envelope = (record_id, u16_be(symbol_index), nonce,
                       XChaCha20-Poly1305(symbol_key, nonce, fragment), tag)
```

Normative constraints:

- **`symbol_key` derivation is byte-identical across every implementation.** `salt = record_id` (the 32-byte HMAC tag), `ikm = K_symbol` (the 32-byte exporter subkey), and `info` is the **exact** concatenation of the UTF-8 bytes of the ASCII label `ciris-edge/scope-privacy/symbol/v1` followed by `u16_be(symbol_index)` (the symbol index as a 2-byte big-endian unsigned integer), with `len = 32`. The same ASCII label is both the second-stage `info` that derives `K_symbol` from `S_record` ([CC 5.4.1](#5.4.1)) and this info-prefix; producer, substrate, and every consumer MUST recompute this exact value. Any BE/LE disagreement on `symbol_index`, or any drift in the label bytes, yields a different `symbol_key` → AEAD authentication failure (silent decryption failure).
- **The AEAD is XChaCha20-Poly1305 with a 24-byte `nonce` and the Poly1305 `tag`** carried in the envelope. The same suite seals **both** real fragments and cover fragments — there is no separate cover cipher, no cleartext cover marker, and no length distinguisher. A holder lacking `K_symbol` holds a ciphertext and a tag indistinguishable from random bytes, under the standard assumptions on XChaCha20-Poly1305 and HKDF-SHA3 extract-then-expand. The sealed bytes of a cover envelope and of a real one have one form.
- **The fragment-set rebinds on MLS Add/Remove.** Because `symbol_key` chains from `K_symbol` and `record_id`, both of which rotate with the group epoch, a removed member's symbol keys do not open post-epoch fragments. Past-epoch `K_record_id` / `K_symbol` are deleted by honest holders per the community's archive policy.
- **`symbol_envelope` field order is fixed: `(record_id, u16_be(symbol_index), nonce, ciphertext, tag)`.** The cleartext `record_id` and `symbol_index` are the addressing argument to the HMAC-opaque directory function (the [CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6) deterministic ALM topology) and are NOT authority-bearing. They name no group, record type or author to a non-member, who cannot derive the corresponding `symbol_key`. They do link the symbols of one record to each other.
- **What a carrier of symbols learns.** A node that carries symbol envelopes without `K_symbol` reads `record_id` and `symbol_index` on each one. It counts the symbols under one `record_id`, which bounds that record's size. It recognises the same record on another link within an epoch. The uniform frames of [CC 5.4.3](#5.4.3) hide size and count from an observer outside the link's seal, and from no node that holds the envelopes.

This framing is the byte-level analogue of the [CC 5.3.3.1](#5.3.3.1) per-chunk stream seal: the costly key agreement is amortized into the MLS exporter, and the hot path is a per-symbol symmetric AEAD with a deterministically derived key. It composes with — and never substitutes for — the at-rest DEK cascade ([CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16)); the symbol AEAD protects the scope-privacy plane's fragments in transit and at any relay that forwards them, the DEK cascade protects the record at rest.

### 5.4.3 `fragmentation` — Uniform-envelope fragmentation & reassembly (normative)

This entry says how a link is shaped, how a payload is cut into uniform frames for a shaped link, and how the frames are put back together. A claim's bytes rarely fit one packet, and the split is where privacy is most easily lost. A naive fragmenter leaks payload size, count, and cadence to anyone on the path. The discipline here is that every fragment on the wire (a real publication fragment or a synthetic cover envelope) is the **same size** and the **same AEAD shape**. So an on-path observer cannot distinguish a large publication from idle substrate maintenance. This composes with the chunk-seal of [CC 5.3.3.1](#5.3.3.1) (a *different* axis: streaming media chunks). Fragmentation is the substrate-emission layer beneath every send on a shaped link, not the streaming codec.

**Fixed frame size on a shaped link (normative).** On a shaped link (below) every frame is one constant size: the shaped frame. The shaped frame is **1,400 bytes** measured before the link's E1 transit seal with the frame header included, or the link's channel payload MDU where that is smaller (about 400 bytes at the Reticulum base MTU). A larger payload is fragmented to that size and a smaller one padded to it. Within a link the size is not a tuning knob, because a variable frame re-exposes the size channel that shaping exists to close. It is one constant for the fleet rather than a class or a negotiated value, because an observer already reads the class from the rate and a negotiated size is the knob this paragraph refuses. An unshaped link carries no padding requirement. There is no fixed envelope size for all outbound traffic: uniform frames add privacy only where both ends shape.

**Why a small frame (normative).** The frame is smaller than a TCP link's MDU (about 16 KB) so that each step of a handshake waits a fraction of a second rather than the link's whole frame gap. The rate is a byte rate. So the byte budget, the cover volume, what the wire's observer sees and the time a volume of bytes takes to cross are the same at any frame size. The frame size moves the first byte only. The budget is a rate of frame bytes. The transport's per-packet header and proof add about a tenth to the bytes on the wire at this frame, against about one per cent at the MDU. A stated cost includes that addition. The smaller frame also costs a seal per frame, a few tens a second at the eight-link bound.

**Link shaping (normative).** Shaping hides when and how much real traffic a link carries by sending a constant stream of identical frames, real or cover.

1. **A link property, negotiated per link.** Shaping is agreed on each link immediately after the [CC 5.3.3.10](#5.3.3.10) E1 handshake, under its keys, not set per node. Each end offers a budget class: `server`, `home`, `phone-wifi`, `phone-cellular` or `off`. Two serve seats offer `seat` to each other (below). The link runs at the lower of the two offers, and a node set to `off` offers its device class to a peer that asks (below). A node runs a bounded number of shaped links (below). The fleet defaults below say which classes shape unless the person chooses otherwise.
2. **Both directions or neither.** On a shaped link both directions are shaped at the negotiated rate. A responder that accepts a shaped link shapes its replies on it. A node that cannot meet an offer declines the link rather than run it half-shaped. One shaped side beside one unshaped side is exposed by the unshaped side's timed replies.
3. **The stream.** Every frame on a shaped link is a constant-size sealed frame. Real frames are fragmented to that size, and cover frames are indistinguishable from them under the seal. Frames leave on a per-link Poisson timer at the negotiated rate λ. Cover dominates by the budget rule: real traffic is at most a fraction ρ of the stream over a window W. So a link carries at most `target_rate = ceil(ρ·λ·W)` real frames per window, counted locally at each end. This real-frame budget is the one rate quantity this Part names. ρ and W are explicit settings, because they trade latency against how much load an observer can infer. The slow tail of delivery comes from W, not from the timer. The defaults of ρ and W are in the table below.
4. **Scope.** Maintenance traffic (anti-entropy, replication, witness, repair) and ordinary rows are shaped. The real-time audio and video plane ([CC 5.3.3.2](#5.3.3.2)) is never shaped.
5. **What shaping does not hide.** Link setup stays observable: the request to open a link to a derived destination is visible, and shaping runs only inside established links. A node with any unshaped link can be told apart from a node that shapes every link. Shaping hides timing and volume inside a shaped link, not which links exist ([CC 5.4.6](#5.4.6), [CC 1.13.3.1](part_1_foundation.md#1.13.3.1)). A link opened for one exchange and closed is shaped like a standing one for its life. A node SHOULD open such links on a schedule that does not depend on whether it has something real to send, since an opening that followed real traffic would be a timing signal outside the link. The claim is stated against an observer of the link. An adversary that drops or delays frames on it is outside the claim.

**Fleet defaults (normative defaults; whether a node offers shaping stays a per-node setting, and the frame size and the device's class are not settings).** Shaping is **on** by default for the `server` class and **off** by default for every other class. A person turns it on for a home node or a phone, on Wi-Fi or on cellular. On cellular the cover at the eight-link cap is about 8 GB a month each way on the wire, stated at the choice. A node that activates the Anonymous Tier shapes its layer links regardless ([CC 5.4.6](#5.4.6)).

**The choice is explained before it is made (normative).** A client that offers the setting states the give and the take in plain words at the moment of choosing:

- what shaping hides (the timing and size of what rides the shaped link, from an observer of that link) and what it does not (the fact of the link, and anything on an unshaped link beside it);
- the latency it adds, stated as the link's own agreed mean, which is the frame size over the class budget;
- the cover traffic it costs (the byte budget below, spent whether or not anything real is sent).

At the 1,400 byte frame the mean is about 0.2 s on a server, 0.5 s at home, 1.0 s on a phone on Wi-Fi and 4 s on cellular. It is less at the Reticulum base frame, so a stated cost never understates the served one. A default is never silent about its cost.

When a node turns shaping on, it offers its budget class with these values:

| Budget class | ρ | W | Byte budget per link |
|---|---|---|---|
| `server` | 0.5 | 600 s | 7,000 B/s |
| `home` | 0.5 | 600 s | 2,800 B/s |
| `phone-wifi` | 0.5 | 600 s | 1,400 B/s |
| `phone-cellular` | 0.5 | 3,600 s | 350 B/s |
| `seat` | 0.5 | 600 s | 33,000 B/s |

**A shaped link is one hop (normative).** A shaped link is one direct hop between its two ends and is never forwarded through a third node. Shaping buys a constant-rate, size-blind link between the two who hold it. A node in between would have to consent to carry the frames, shape them again on its own budget and see their timing regardless. So the property cannot survive a hop. A peer with no direct path gets no shaped link, and what reaches it crosses a forwarder sealed and unshaped under [CC 5.4.6](#5.4.6). The relays of the Anonymous Tier forward packets across several shaped links, each of them one direct hop.

**Who holds shaped links, and what rides them.** Shaped links form among offering nodes (servers by default and the homes and phones whose owners turned shaping on) and with any node that asks. A node that asks is a node set to shaped-only, as the Anonymous Tier requires. Those links carry the identity and consent rows and the public set, cover, the tier's packets and a proxy's traffic ([CC 5.4.6](#5.4.6)). The offering nodes homed on a canonical are its shaped peers and its proxies. Chat and files ride a shaped link only when one end of it is shaped-only. The shaped tier is kept for those who need it. Every other pair's chat and bulk cross one direct unshaped link even where a shaped link exists between them, no cover having been promised to an offering pair. So an offering pair may hold both links.

**A large file never crosses a shaped link**, whole or in chunks. Large is more than 16 KiB (16,384 bytes) by the file's whole size. A small file crosses a shaped link carried inside its row ([CC 3.1.3.4](part_3_the_namespace.md#3.1.3.4)). This document provides no form that splits a file across several rows for the shaped tier, and none that reassembles one. A shaped-only node refuses to fetch a large file by name, the served string reading "This file is too large to access over shaped links". Every other node fetches it over an unshaped link and never sees the refusal. A/V and bulk are unshaped only, since neither fits a budget class without breaking the constant rate or starving the rows that share the link. A failed bulk dial never falls back onto shaped frames: the sender refuses by name, retries on its schedule or goes by a carrier that said yes.

*Why 16 KiB (informative).* The shaped tier is for rows, and the bound keeps the tier's guarantees when traffic is batched across tiers. A file of 16,384 bytes carried inside its row fills 15 shaped frames. On an unloaded link it takes on average 0.6 s on a `seat` link, 3 s on `server`, 7.5 s on `home`, 15 s on `phone-wifi` and 60 s on `phone-cellular`. At the 95th percentile it takes 0.93 s, 4.4 s, 10.9 s, 21.9 s and 87.6 s. Other traffic on the link lengthens it, and a window whose real budget is spent sends cover until it rolls. 16 KiB is about the smallest image that carries journalistic detail.

**Shaping is always available on a direct link.** A node's setting says only whether it offers shaping by default, never whether it accepts it. So a node with shaping off still gives a shaped link to a peer that asks (a shaped-only peer or a relay of the Anonymous Tier), at its own device class. It drops that link ten minutes after the last real frame, cover not counting, and the asking peer dials again on demand. The ten minutes are the operator's to set. When neither end asks, the same classes cross ordinary links. Shaping is offered by default by servers and off by default elsewhere, the cost on screen at the choice:

- beyond eight shaped peers a new peer's link is not covered, what crosses it can be seen for its size and timing and that one talks to more than eight peers is visible;
- with shaping off a peer who shapes everything can still ask for a shaped link, and the device then spends that link's budget past the last real frame for the time its operator set, ten minutes by default.

**The bound (normative).** A node runs at most eight shaped links, each at the full rate of its class. A further peer that offers shaping is admitted by displacement or refused, never run below its class. A relay's layer links in the Anonymous Tier ([CC 5.4.6](#5.4.6)) count within the eight.

**Displacement:** when the slot is needed for a peer of a higher class, the node moves its lowest-class shaped peer to a shaped peer below it, a home or server node that shapes and has a slot. The moved peer keeps shaping. A peer no higher than the lowest held takes no shaped slot. On a node set to shaped-only or to the Anonymous Tier it is refused a row link and told to home elsewhere. On any other node the link is made and runs unshaped, a ninth and a tenth connection as the node needs them. The reason is that the bound protects the shaped budget and an unshaped link spends none of it, and cover is a property of a link, not of a node.

**A refusal is never bare:** it carries the routes of up to three announced nodes that offer relay and report a free shaped slot. So the refused peer has somewhere to make first contact and reach a consent. A referral is a hint, the next is tried when one refuses, and the node's ordinary fallback follows.

**Every refusal may refer**, not only one at the shaped bound: a throttled pull, a shed serve, a seat under load answers with the same up to three referrals. This is how a canonical sheds load: by sending askers to the shaped peers homed on it, which serve as proxies ([CC 5.4.6](#5.4.6)).

**What a referral names.** A referral names a node with evidence that it can be reached. Beside its free-slot report the node carries its own count of unsolicited inbound dials. That count is a live report of the node's and never an attestation ([CC 1.13.3.3](part_1_foundation.md#1.13.3.3)). It is self-reported, which is why a referral stays a hint. Among the nodes it may name, a referrer MAY prefer those with a record of serving the peers sent to them, since any node may hold a federation-tier row and serve it. What the referrer saw itself of its own referrals is its own to use and is no row. A record that is shared is a `capacity:` measurement taken by the peers served, under that stem's two gates ([CC 3.4.5](part_3_the_namespace.md#3.4.5)). So a node is scored only with its consent and never by itself, and the referral carries none of it. A record orders the nodes named and excludes none, since a node that is never named can earn no record. Without it the mesh does not work. Were only unowned nodes referable, nine canonicals would seat seventy-two shaping peers and the seventy-third could make first contact nowhere. A home that offers relay seats seven more, so capacity grows with the mesh. So the shaped mesh has two tiers of size, server links between servers and the slower links to homes and phones, and it uses the first without costing a phone its shaping.

**Two axes, not one:** the size of a shaped link and what it carries are independent properties of the link. The class sets the rate. The carriage, full or consent-only ([CC 5.4.6](#5.4.6), who carries what), sets what may ride it. Any class may run either carriage. So a fast link between two servers may be set to first contact and consent only, and a phone's slow link may carry everything its two ends agree to.

**The class is the device's, universally:** a node offers the class of its hardware class ([CC 4.2.2](part_4_composition_governance.md#4.2.2)) and interface, server, home, phone on Wi-Fi, phone on cellular, the same for every node of that kind. So a link's rate tells an observer only what the occurrence rows and the interface already show, never a person's choice and never what rides the link.

**The `seat` class** is offered only on a link whose two ends both hold a serve seat, proved from the `serve_nodes` of the bundle in force and never self-declared. Its budget sits outside the eight, so replication between seats does not slow because a seat has many shaped peers. A seat beside a non-seat runs at the non-seat's class, by the lower-of-two-offers rule. A faster rate between seats weakens nothing shaping claims. That two seats are linked is what the bundle already says, and the real traffic on the link is hidden by the same frames and the same timer.

**Two planes (normative).** A shaped link carries rows: statements, posts, messages, reactions, small files carried inside their rows, and the control traffic of the planes. Bulk and live media, a file of more than 16 KiB by its whole size, a stream, a call, ride unshaped links of their own and make no shaping claim. Between an offering pair, a row of more than `large_row_bytes`, 64 KiB (65,536 bytes), rides the unshaped link. A row's presented disclosure set counts toward the row's encoded length ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)). The plane of a file's bytes is decided by the file's whole size, its `size` member, never by the row's encoded length. The row of a large file carries no bytes and rides a shaped link as any row does. A file uses the unshaped link wherever one exists, and a file in its row crosses a shaped link only where one end of it is shaped-only. A link belongs to one plane, and the shaped plane's claim is never extended to the bulk plane beside it. A peer in anonymous mode ([CC 5.4.6](#5.4.6)) is confined to the row plane: it publishes and reads rows and carries no stream and no call. Live media through the tier is neither possible at these rates nor consistent with what the tier hides. The client says, when the mode is chosen, that the peer carries no stream and no call.

*Why these values (informative).* They come from a model run on the production scheduler and budget meter over a virtual clock with real row sizes. They are not measurements from a live mesh, and they are revised when live measurements exist. What the model found:

- ρ has to sit above the link's real load with margin. When real load exceeds ρ the link saturates: useful throughput is capped at ρ·λ and the sender is held back. A ρ of 0.25 halves useful throughput and saturates at ordinary load. A ρ of 0.8 leaves the peer almost no uncertainty about the real share. The balance is 0.5.
- Well below ρ, neither ρ nor W changes latency. The Poisson timer sets it, and its mean is the frame size over the class budget (at the 1,400 byte frame about 0.2 s on `server`, 0.5 s on `home`, 1.0 s on `phone-wifi`, 4 s on `phone-cellular`). At a frame of the TCP link's 16 KB MDU the same means are 2.3, 5.8, 11.6 and 47 s. A first contact relayed through a shaped home-class link then waits about seven gaps, some 40 s, against a target of 30 s. The A/B of the two frames at the same byte rate found the real bytes a window admits within three per cent of each other. It found the transit time of a volume of bytes equal, and only the first-byte wait divided by the frame ratio. That is why the frame is 1,400 bytes and not the MDU, and the 16 KB figures are not the figures of this section. In the model, a link's real share at equal byte load is about a tenth at the 1,400 byte frame and a fifth at the 16 KB frame, since a small row does not fill a 16 KB frame. On cellular the seven-gap contact still takes about 28 s at the mean and 47 s at the 95th percentile at the 1,400 byte frame; a phone on cellular shapes only by its owner's choice. Near ρ, W decides: a 60 s window costs one to two minutes at the mean and up to five at the 95th percentile, 600 s costs 6 to 36 s, and 3,600 s returns to the timer's base.
- `phone-cellular` uses W = 3,600 s because at its low rate a 600 s window admits only 75 to 260 real frames. With that window, delay near the limit rose to about 380 s mean and 910 s at the 95th percentile, against 29 s and 54 s at 3,600 s. No phone class uses W = 60 s.
- The cover share is the unused capacity (90 % at 10 % load, 50 % at 50 %), the same at every W.
- An observer of the wire sees, on a shaped link at any setting, that the link exists, its endpoints, and a constant-size frame stream at the rate λ. It does not see the real share or the timing of real frames. The peer learns the real share, bounded by ρ, and the timing of real frames smeared over W; a relay learns what the wire's observer learns and nothing more.

**Uniform AEAD framing across real + cover (normative).** Every envelope — real publication AND synthetic cover alike — MUST use uniform **XChaCha20-Poly1305** AEAD framing ([CC 5.4.2](#5.4.2)). A synthetic cover envelope MUST be marked `type=cover` by the first byte of its sealed body. The `type` discriminator MUST live inside the AEAD envelope so an on-path observer cannot separate real from cover by inspecting cleartext. This XChaCha20-Poly1305 envelope/symbol framing is distinct from the streaming chunk-seal AES-256-GCM of [CC 5.3.3.1](#5.3.3.1) and from the HPKE-layer AES-256-GCM of the MLS Welcome wrap. They are different layers and MUST NOT be conflated.

**Fragment unit — the symbol envelope (normative — wire-exact).** A fragment of this section is a symbol: one frame-sized piece of a real publication, or one cover frame, on a shaped link. Stored content is never split by a node: a sealed chunk travels whole, fragmented to a shaped link's frame size as above, and is replicated per item to its holders ([CC 6.1.5](part_6_the_coherence_mathematics.md#6.1.5)). The realtime A/V plane ([CC 5.3.3.2](#5.3.3.2)) emits no symbols; its chunk rides the link whole ([CC 5.3.3.5](#5.3.3.5)). Each symbol is sealed independently under the `symbol_key` derivation and `symbol_envelope` layout of [CC 5.4.2](#5.4.2), diversified from the group `K_symbol` and the record's `record_id`. Without `K_symbol`, a holder possesses sealed bytes it cannot open, beside two cleartext fields that name nothing. That is the structural basis for a holder's truthful cold-state-ignorance claim.

**The per-symbol KDF (normative — wire-exact).** The per-symbol KDF is **HKDF-SHA3-256**. It is chosen for **hash-family separation** from the SHA-256 key-schedule hash used one layer up (a domain split between layers, so one family's weakness does not reach both), not for harvest-now-decrypt-later. The HNDL exposure of this plane is the KEM's, which is why the KEM is hybrid ([CC 5.1](#5.1), the hybrid X25519 + ML-KEM-768 construction). A hash choice inside a KDF has no bearing on it.

**Fragment-set rebinds on MLS Add/Remove (normative).** `K_symbol` and `K_record_id` are bound to the MLS group epoch (derived from the group's `ciris-scope-record-v1` exporter output, [CC 5.4.1](#5.4.1)). On any MLS **Add** or **Remove** the group epoch advances, so the fragment set MUST rebind: `record_id` and `symbol_key` are recomputed under the new epoch, and subsequent symbols seal under the new keying. This carries the forward-secrecy guarantee of [CC 5.1](#5.1) onto the fragment layer. A removed member cannot derive the post-removal fragment set. A newly-added member receives forward keying without retroactive symbol access except as the community's `archive_mode` permits ([CC 3.2](part_3_the_namespace.md#3.2); default `rotate-forward`, 30-day window).

**Reassembly (fail-honest).** A receiver holding `K_symbol` + `record_id` opens each `symbol_envelope` under its recomputed `symbol_key` (XChaCha20-Poly1305 verify; a failed tag MUST discard that symbol, never accept partial plaintext). A record whose symbol set is not whole is a loss, dropped whole, never a partial decode. A chunk so reassembled is then handled as stored content: a consumer pulls the item's sealed chunks from any holder ([CC 5.3.2.1](#5.3.2.1) holder discovery), decrypts them with the cohort key it holds, and verifies the full digest ([CC 5.3.2.11](#5.3.2.11)). When no holder is reachable, the fetch MUST resolve to a `ContentMiss` — an honest miss, never a silent gap or a downgrade to unverified bytes (fail-honest).

### 5.4.4 `welcome-wrap` — MLS Welcome HPKE wrap under invitee static X-Wing key (normative)

MLS Welcome messages MUST be wrapped by **HPKE `mode_base`** ([RFC 9180](https://www.rfc-editor.org/rfc/rfc9180), section 5.1.1) encrypted to the invitee's **static X-Wing KEM** public key (ML-KEM-768 + X25519; [draft-connolly-cfrg-xwing-kem](https://datatracker.ietf.org/doc/draft-connolly-cfrg-xwing-kem/); confirmed in [draft-ietf-hpke-pq](https://datatracker.ietf.org/doc/draft-ietf-hpke-pq/), section 7.2). This is the admission-ceremony half of the MLS construction whose epoch rekey is specified in [CC 5.1](part_5_transport_substrate.md#5.1) — the same hybrid KEM (X25519 + ML-KEM-768) the MLS ciphersuite uses as its HPKE KEM.

**`mode_auth` is structurally unavailable.** X-Wing has no `AuthEncap` (per draft-connolly-cfrg-xwing-kem; confirmed in draft-ietf-hpke-pq, section 7.2), so HPKE `mode_auth` cannot be used. Sender authentication therefore MUST NOT be claimed at the HPKE layer. It is the Welcome row's own signature: the row of `mls:welcome:v1`, whose author is the committer ([CC 5.1](#5.1)). The KEM is the MLS ciphersuite's own ([CC 5.1](#5.1)), and the AEAD is this section's.

**HPKE parameters (cross-impl pinned; RFC 9180 identifiers):**

```
mode     = mode_base
KEM      = X-Wing        (kem_id  = 0x647a)
KDF      = HKDF-SHA256   (kdf_id  = 0x0001)
AEAD     = AES-256-GCM   (aead_id = 0x0002)
suite_id = "HPKE" ‖ I2OSP(kem_id, 2) ‖ I2OSP(kdf_id, 2) ‖ I2OSP(aead_id, 2)
         = b"HPKE\x64\x7a\x00\x01\x00\x02"
```

X-Wing is the construction of draft-connolly-cfrg-xwing-kem revision 11. Its HPKE `kem_id` is 0x647a, as [draft-ietf-hpke-pq](https://datatracker.ietf.org/doc/draft-ietf-hpke-pq/) lists it, and the MLS ciphersuite that carries it is 0x004D ([CC 5.1](#5.1)). No other identifier names either. The `suite_id` is RFC 9180's own and MUST be used, byte-for-byte identically on both sides, in every `LabeledExtract` / `LabeledExpand` call. X-Wing's shared secret is HPKE's `shared_secret`, and `enc` is the X-Wing ciphertext `ct_M ‖ ct_X`, 1120 bytes. The invitee's static key is generated from its 32-byte seed by X-Wing's key generation (section 5.2 of the draft), never by HPKE `DeriveKeyPair`. This is the only Welcome construction. It is required for every Welcome in every room kind, of a chat group and of a call group alike. In a private room ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)) the invitee's static X-Wing key is the `kem_xwing_pubkey` of its room key's record. Outside a private room it is the `kem_xwing_pubkey` of the joiner's `mls:key_package` row that the Commit spends. The HPKE-layer AEAD is **AES-256-GCM** — distinct from the XChaCha20-Poly1305 of the scope-privacy envelope framing ([CC 5.4.3](#5.4.3)); the live A/V chunk is sealed with AES-256-GCM at every layer ([CC 5.3.3.7](#5.3.3.7)).

**The HPKE inputs (normative).** The HPKE `info` is the deterministic encoding of the array `["CEG-mls-welcome/2", group_id, joiner]`. `group_id` is a byte string of 32 bytes, the group id of the chat group or of the call group ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). `joiner` is a text string, the joiner's identity reference as the row's `sub` states it. The HPKE `aad` is the row id of the Commit the Welcome row cites, as its raw digest bytes with no wrapper, 32 bytes under SHA-256. The row's `message` is the deterministic encoding of the two-element array `[enc, ct]`: `enc` is the X-Wing encapsulation, a byte string of exactly 1120 bytes, and `ct` is the AEAD ciphertext, a byte string. A `message` of any other shape, or a row that cites no Commit or more than one, is malformed, `edition2_payload_invalid`.

**A Welcome that does not open (normative).** A Welcome that does not open under the `info` and `aad` its own row gives concludes nothing at the joiner, `mls_welcome_unopened`. Only the joiner holds the key, so that outcome is the joiner's own, and the row stays Valid for every holder.

### 5.4.5 `witness-content` — Witness-chain content discipline (privacy witness, normative)

A witness chain that names *what* a peer holds leaks the existence of its records as surely as a holder-discovery attestation does ([CC 5.2](#5.2)). The content a witness chain may commit to is therefore scoped by tier, and no chain carries a count of activity: the *amount* a node carries is hidden by link shaping ([CC 5.4.3](#5.4.3)), not by any chain.

> **Distinction (normative — do NOT conflate).** This is the **privacy witness chain** — a content-and-rate discipline on what a peer's witness commitments may reveal. It is NOT the [CC 6.1.1](part_6_the_coherence_mathematics.md#6.1.1) **wholeness witness** (`wholeness_witness:`, the self-published divergence-detection state-root that triggers [CC 5.3.2.3](#5.3.2.3) quorum-merge), and it is NOT a [CC 5.3.1](#5.3.1) **Transparency Service**, which registers a head in its own log and issues a Receipt. The three surfaces are distinct constructions, MUST NOT be cross-verified, and MUST NOT be substituted for one another.

**Federation witness chain — commits to federation-scope `record_id`s only.** A federation witness chain MUST commit only to federation-scope `record_id`s: no per-community `record_id`, no count of non-federation activity, no rate counter. Where a chain pads its commitments, a cover leaf commits to `HMAC-SHA3-256(witness_signing_key, leaf_position || epoch_id)`. Such a cover leaf is indistinguishable from a real Merkle root under the standard assumptions on HMAC-SHA3-256, so an observer of the chain cannot tell which leaves are real.

**Per-community witness chain — member-only visibility, signed inside the group.** A per-community ([CC 3.2](part_3_the_namespace.md#3.2)) witness chain MUST commit to the community's `record_id` set with **member-only visibility**. A per-community witness chain MUST be **signed inside the community's MLS encryption** ([CC 5.1](#5.1) epoch keying / [RFC 9420](https://www.rfc-editor.org/rfc/rfc9420) TreeKEM). The chain — like the in-group trust graph, attestation, and eviction machinery — runs *inside* the same encryption boundary that delivers outsider opacity. A non-member cannot read the community's `record_id` set off the chain, because the chain never federates beyond the group's encryption. No tier's chain carries a rate counter; what a link carries is hidden by link shaping ([CC 5.4.3](#5.4.3)).

This is a normative substrate discipline, composing with the [CC 5.2](#5.2) structural-invisibility promise: the witness-content discipline keeps the *witness* surface from re-leaking, at federation scope, what the discovery surface withholds.

### 5.4.6 `announce-suppress` — Announce suppression for group-scoped destinations (normative)

This section decides what the network is told about a destination, a device and a publisher: which destinations are announced, which devices are listed, who is handed a route, and how a publisher stays unnamed.

A Reticulum **announce** is the broadcast that tells the whole network a destination exists and is reachable. Announcing a *group-scoped* destination therefore leaks one fact to an outsider who holds no envelope of the cohort: that the group exists at all. The cohort tiers withhold that fact from every outsider but an observer of its traffic ([CC 5.2](#5.2)). The discovery discipline closes that leak — group destinations are resolved from a **cached directory + per-group HKDF**, never from an announce. This is the transport-layer realization of [CC 5.2](#5.2) structural invisibility on the *addressing* plane: a bounded cohort's holding claims already never leave it; here the **destination itself** is suppressed at the announce plane.

**No announce for group-scoped destinations (normative).** A destination whose `cohort_scope` is below federation (the InvisibleEncrypted and CommunityDek tiers — `self`, `family`, `community`, `affiliations`) MUST NOT emit a Reticulum announce, **directed or broadcast**. **The prohibition binds the emission, not the addressing mode.** The substrate MUST suppress the announce that would reveal a group-scoped destination's existence. Only federation/Commons-scope destinations (`species`, `biosphere`, `federation`, and the `infrastructure` opt-out) MAY announce normally — they carry no anonymity claim.

**The device roster is public exactly for the devices announced — per node (normative).** A person's device roster is public because it has to be for them to be contactable. It is not thereby *exposed*: it follows this section's lightnet/darknet split **one node at a time**. Each node's setup chooses whether that node **announces**, which in this section means one thing: its owner-binding ([CC 3.2](part_3_the_namespace.md#3.2)) is carried at `cohort_scope: federation`, owner-signed at that audience. The public roster of a person is **exactly the set of their nodes whose owner-binding is federation-scoped** — the devices they chose to be reachable on — and nothing else.

**An occurrence follows its bindings (normative).** An identity occurrence is served by its stated `cohort_scope` alone, and no reader derives its placement from bindings. A revocation of an occurrence is served by its own stated scope. A room key's occurrence states its room ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)). An occurrence that states no `cohort_scope` is Invalid, save a seat's binding that the first bundle of a lineage names ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Which rows exist is the owner's duty, and it follows the bindings ([CC 3.2](part_3_the_namespace.md#3.2)). The owner's nodes sign one occurrence row of each device at each cohort where a binding of any node the owner owns is placed, and one at `self` always. That is each group the owner re-signed a binding at and each contact a binding was addressed to, so each of a person's devices is held wherever one of them is placed. At `federation` a node's own occurrence is signed only where that node's live owner-binding is placed there. Where a binding is addressed to a contact, the occurrence it yields is addressed to that contact. An occurrence row at a cohort stands only while a binding that calls for it stands there, and the owner withdraws it when that binding is withdrawn. A producer that does not withdraw such a row leaves it served there, which is the cost of reading the stated scope alone. A seat in a room places no device there. The co-members of a room hold the occurrences placed at that room, which is how they wrap content keys to them ([CC 5.2](#5.2)). The first setup of a node asks its owner which cohorts its bindings are placed at, and the owner changes the answer as they change a binding.

**What an unannounced identity does without (normative).** A fedID with no announced node is reached only by handing its node code directly, a contact code or its QR form passed by the owner's own hand ([CC 3.2](part_3_the_namespace.md#3.2) (f)). That is the only way, since no forwarder serves a route for it and no stranger can find it. A request to reach an identity with no announced node and no code is answered as not reachable without a code, and the answer does not say whether such an identity exists. The code names the unannounced node and its route. The owner-signed identity occurrence and owner-binding that tie the node to its person ride sealed inside the contact request and inside the acceptance. They are placed addressed to that contact and held by the owner's nodes and the contact alone, inside the audience check. They need no transport destination of their own, are served by no forwarder and no public read, and an announce makes them redundant in reach and leaves them standing ([CC 3.2](part_3_the_namespace.md#3.2)). So a person who never announces still chats with the contacts they chose, node code by node code. An unannounced node's key renews as any node key does ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Its renewal reaches only those who already hold its record. A renewal shows its holders that the key's private half is still held. A fresh key shows nothing and inherits nothing. An unannounced identity cannot take part in a public group. That is because a public room's rows are served to anyone at the Commons tier ([CC 4.4.3.17](part_4_composition_governance.md#4.4.3.17)), and a key whose binding no third party can verify is withheld there, not served to be refused. These are the two costs a client states when announcing is declined.

**An announcement is a binding.** A node's announcement is its owner-binding placed at `cohort_scope: federation`. It is the owner's row, and it is live until withdrawn.

**Un-announcing** is the owner withdrawing the binding's `cohort_scope: federation` row, the `self` row standing, and withdrawing the grants that carried it to the roots they trust, one act in the client. What others already hold they keep, so it makes a node unfindable from then on and never unknown. The Reticulum announce of a node's transport destination, which every routing node emits, places nothing on the roster by itself.

**A node the bundle names in `serve_nodes` MUST have an announced owner:** the point is that a named human is responsible for the node and can be found. While the node holds the seat, a live owner-binding for it MUST exist at `cohort_scope: federation`; it need not be part of the genesis and can be requested at any time. The test is evaluated live, never at a past instant ([CC 2.7.5](part_2_the_grammar.md#2.7.5)): a binding made after the node was seated satisfies it, and a withdrawn binding stops satisfying it. While no such binding exists the node does not serve under the seat, refused `serve_seat_owner_unannounced`; nothing in the genesis bundle or the holders' ceremony carries or seeds the binding, which is the owner's own row. Such a node's own report, a `hard_case` or a `system:*` self-report, exercises a standing it holds from its owner. With no owner-binding it names no head and concludes nothing, `act_names_no_head` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1); [CC 4.2](part_4_composition_governance.md#4.2), "A canonical seat is no exception"). A node that boots seated and owned but unannounced announces itself if its owner's key is present and otherwise raises an alarm. The substrate makes the check and the serving layer gates on it.

A node whose owner-binding is held only at `self` stays on the derived plane: reachable by the person's own nodes and by whoever holds a `CIRIS-V4-` code they issued ([CC 2.6.8](part_2_the_grammar.md#2.6.8)), **never listed**. A directory, serve policy or read route MUST NOT enumerate it to any node outside the owner's `self` cohort ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). This mirrors the roster discipline (a roster other than a public room's is never enumerable outside its cohort) at the identity plane, where re-signing the binding at federation scope *is* the opt-in. It is the `self` cohort over the owner-binding graph that decides who reaches the unannounced remainder.

**Composition with the minors floor:** a federation-scope owner-binding makes its owner contactable and discoverable by unconnected adults, which the [CC 3.4.13](part_3_the_namespace.md#3.4.13) Q5 hard floor forbids for a minor and no steward, guardian or stacked consent may lift. So a node that carries the occurrence of a `user` key a row on record places in a minor band MUST NOT carry a federation-scope owner-binding, whoever owns it. The promotion concludes nothing while that row stands ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). Such a person is reachable only on the derived plane, through their own nodes and the codes they hand out. Their own key holds no seat in a public room, and they take part there only through a guardian's seat ([CC 3.4.13](part_3_the_namespace.md#3.4.13) Q5). A person with no age assurance on record is not placed in a minor band, and their node MAY be announced, which is the one exception the fail-secure rule of [CC 3.4.13](part_3_the_namespace.md#3.4.13) states. So this floor binds only a person a row on record places in a minor band, and a minor with no row on record can be announced and found.

**Serve-side dependency closure (normative).** A node offers an `identity:occurrence:v1` row to a peer only when it would also relay the row's attester key to that peer ([CC 2.7.5](part_2_the_grammar.md#2.7.5)) — the attester's owner-binding announced at `cohort_scope: federation`, by the per-node rule above. A row whose attester the receiver can never verify is withheld, not served to be refused. The test is the same when the attester is an agent identity. An agent's key carries a live steward-binding ([CC 3.2](part_3_the_namespace.md#3.2)), and it is relayable exactly when its owner-binding is announced, by the per-node rule, no differently from any device of a person's.

**Discovery is directory-cached, not announced (normative).** Group members resolve each other's destinations from a locally cached directory plus a deterministic per-group derivation — no announce, no per-resolution query:

- Every participating L1 peer maintains a COMPLETE local copy of the federation directory's X-Wing public keys, refreshed via the existing `federation_keys` anti-entropy. The directory remains federation-public.
- A group destination is resolved DETERMINISTICALLY from (cached directory entry + per-group HKDF) — every member derives the same destination; outsiders, lacking the group key, cannot.
- NO per-invitation / per-resolution directory query is emitted.
- Phone-class peers that cannot hold the full directory resolve through their L1-relay parent over a relay-blinded path.

**The derivation (normative).** The destination is derived per member, per group epoch, from the group's MLS exporter and the member's `key_id` (the cached directory entry). Its golden vector is published with the release:

```
S_dest        = MLS-Exporter("ciris-scope-destination-v1", context = "", L = 32)
k_destination = HKDF-SHA256-Expand(PRK = S_dest,
                  info = "ciris-edge/scope-privacy/destination/v1", L = 32)
destination   = HKDF-SHA3-256(IKM = k_destination, salt = "",
                  info = "ciris-edge/scope-privacy/destination/v1"
                         || u32_be(len(member_key_id)) || member_key_id,
                  L = 16)
```

The expand step is bare `HKDF-SHA256-Expand`, not RFC 9420 `ExpandWithLabel`. `S_dest` is a **separate** exporter from `S_record` (`"ciris-scope-record-v1"`, which feeds `K_record_id` and `K_symbol`, [CC 5.4.1](#5.4.1)). Storage holds the record secret and only transport holds the destination secret, so a compromise of the record layer cannot recompute or link the addresses a node has used. Two members of one group get unrelated addresses. A destination is derived once per `(group, epoch)` at a membership or epoch change, never per packet; it rotates with install-next, activate, seal, so an epoch advance never silences a group.

**What an outside observer of link traffic still sees (normative framing).** Every node emits a Reticulum announce of its identity destination, so an observer sees that each member node exists and is reachable. For a group it sees link requests to 16-byte derived destinations that it cannot map to a group or a member, the identity of the node that opened each link, and then sealed frames with their timing and sizes. It cannot fetch the content. What this section hides is the group's content, its membership and its address-to-group mapping. It does not hide the fact that node X opens links to some derived destination, or the shape of that traffic, which is the relationship-existence and traffic-analysis boundary of [CC 5.2](#5.2) and [CC 1.13.3.1](part_1_foundation.md#1.13.3.1).

**The anonymity target is outsiders, not in-group members (normative framing).** Trust-enforceability to insiders and anonymity to outsiders are the same property viewed from opposite sides of the cohort encryption boundary ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)). In-group members already hold the per-group key and resolve every peer's destination from the cache — they see the group fully. The construction hides the group's existence, membership, and `querier → invitee` edges from **outsiders only** — an outsider who holds no envelope of the cohort — including a subpoena against the federation-public directory. Because no announce is broadcast and no resolution query is emitted, the directory exposes no edge linking a resolver to the resolved destination. *Outsiders* here means the directory and any reader of wire identifiers; against an on-path forwarder's observation of link traffic the claim is [CC 1.13.3.1](part_1_foundation.md#1.13.3.1)'s, not this section's. What an outsider can still learn is that some group exists, and it learns that from traffic alone, which is the non-goal stated at [CC 1.13.3.1](part_1_foundation.md#1.13.3.1). A group's membership-change events are placed at the group's own scope and reach its audience only ([CC 3.4.2](part_3_the_namespace.md#3.4.2), [CC 3.4.4](part_3_the_namespace.md#3.4.4)).

**Fail-secure.** A peer with a stale or incomplete directory cache resolves *fewer* destinations and reports an honest miss; it MUST NOT fall back to emitting a group-scoped announce or a per-destination query to recover reachability. Per-destination announce control is a small substrate extension (informative); its absence MUST fail toward suppression, never toward announce.

**A directed announce inherits the prohibition (normative).** A targeted announce inherits the prohibition rather than escaping it. The purposive sentence above — suppress *the announce that would reveal* — is the prohibition's rationale, not a directed-announce exception, because on Reticulum transport no directed announce can satisfy it. First, multi-hop path learning **is** outsider observation — non-member transport nodes have to observe the announce and retain path state for the destination, route entries a subpoena then reaches. Second, the epoch-bound derivation (above) forces a dilemma. A derived destination that rotates with the MLS epoch emits a synchronized roster-wide re-announce wave on every Add/Remove (cardinality, timing, membership churn — the group-existence facts this section withholds). One that does not rotate leaves a removed member holding every peer's addressing indefinitely, breaking the [CC 5.4.3](part_5_transport_substrate.md#5.4.3) rebind discipline on the addressing plane.

The fail-secure rule bans the targeted, non-broadcast per-destination *query* in the same breath: the object is the emission class, not the broadcast. What a directed announce offers is a trade of *no emission exists* (structural, honestly claimable) for *emissions exist but resist analysis*. The second is traffic-analysis privacy, which remains a live goal and is precisely the claim base CEG/RET declines to make ([CC 1.13.3.1](part_1_foundation.md#1.13.3.1); the Anonymous Tier is its opt-in). A reading MUST NOT spend a claimable guarantee to purchase an unclaimable one. An emission that never leaves the group's encryption reveals nothing to outsiders, and that object already exists here as the cached-directory discipline; in-group distribution of addressing material over MLS is not an announce and is not prohibited. Multi-hop reach for a group-scoped destination is therefore an **amendment-plane design question** — its bar: no outsider-observable emission, no outsider-retained path state, no epoch-correlated wave — never a reading of this clause. Announce-free reach (direct link; relay-blinded resolution) is the sanctioned posture.

**A scoped body MAY ride the identity-plane link when no direct path exists, and the intermediary's only role is reachability (normative).** The derived address above is the zero-observer path. Where a direct link exists between two members, a scoped body crosses it and nothing else. Where the only path between two members runs through a non-member transport node (two phones behind NATs with no member node between them), a scoped body MAY ride the members' **identity-plane link** on three terms. It rides end-to-end encrypted between the two endpoints. The room is discriminated *inside* the link encryption. The receiver admits it against the same address table the derived-address arrival path consults. The non-member transport node is a relay in the sense of [CC 5.3.3.10](#5.3.3.10) E1, called the forwarder below. Nothing about the derived address is emitted, resolved or retained by anyone; this rule changes what a link *carries*, never what is announced, and the prohibition above is untouched. What the forwarder learns is exactly what [CC 1.13.3.1](part_1_foundation.md#1.13.3.1) already concedes at federation scope — that a link exists between two announced endpoints and that ciphertext flows on it at certain times and sizes — and nothing more. It cannot read the body, cannot tell a room body from a replication round, and holds no identifier that names the room.

**The intermediary's sanctioned role is reachability, never custody of the conversation.** A non-member transport node exists to help two members reach each other: it answers the path request and carries link establishment. Where the endpoints can bring the link direct — a shared interface, or a direct dial on an address the path exchange revealed — the link MUST be brought direct and the forwarder drops out. Where they cannot, the forwarder carries link ciphertext only, retains nothing beyond the transport table the substrate keeps for every link it forwards, and MUST NOT be handed anything that names the room.

**Who carries what (normative).** A node stands to a frame in one of three ways:

- as one of its two ends;
- as a carrier that has said yes, which is a contact that offers relay, a serve seat, or a relay in the Anonymous Tier that has not opted out;
- or as a stranger, which has said nothing.

A stranger carries, on a shaped link, only what needs nobody's consent to carry:

- the link's own key exchange and route fetch and its cover;
- the public self-authenticating rows, which are key records and revocations, occurrences, a sender's own allegiance rows ([CC 5.3.4](#5.3.4)) and the routes of unowned nodes;
- the sealed asks and answers by which a consent is reached, which are a device-join request, a contact request and its acceptance, an invitation and its answer and a group key wrap;
- and the accord's rows and tombstones. The accord's rows are the halt, the notify and the drill, and the roster's confirmation, resumption and decisions ([CC 3.4.1](part_3_the_namespace.md#3.4.1), [CC 4.2.6](part_4_composition_governance.md#4.2.6)). A node carries an accord row only when its signature verifies as a seated holder's of the roster the row names ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)), and carries none it cannot verify. That is the bound on this path: only a holder can mint such a row. The holders' key records and the roster version that seats them are public rows of this set, so a node outside the root can verify and carry. Carrying is not obeying: only a node that holds an edge latches ([CC 4.2.1](part_4_composition_governance.md#4.2.1)).

A row of that set carries no `context` member and is of bounded size, so a carrier can check what it carries without opening it. A scoped body, a room body and a live stream's chunks included, crosses a forwarder only one that has said yes, a consented contact or, as last resort, a serve seat; a stranger is offered none. A relay on a route of the Anonymous Tier is a carrier that has said yes (item 1 of the tier: relaying is the default). What it carries is a fixed-length packet it cannot read, a room's rows inside it included. It is a relay, not a forwarder, and the forwarder rule does not reach it. Carriage is a property of the link and not of its class ([CC 5.4.3](#5.4.3)): a link of any size may be set consent-only, a link between two serve seats included. The two ends or a carrier that has said yes choose the carriage of their link. Nothing in this rule narrows what the two ends send each other. Every road to a consent, first contact, adding a device, joining a room, the halt and the revocation of a key, runs on strangers alone, so consent never waits on a consent.

A live stream's chunks ([CC 5.3.3.2](#5.3.3.2)) are scoped bodies like any other: a forwarder that has said yes, a consented contact or a serve seat, MAY carry one member's link to another member when no direct path exists. It is never a fan-out node of the member relay tree ([CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6)), it buffers nothing beyond the frame it forwards and drops a chunk past its window, and it is handed no stream binding, which names the room. A publisher's binding and each chunk's authentication are verified by members, the tree's relays and the receivers, never by a forwarder. The binding also fixes the tree's root: the publisher it names is the only member at depth zero, so an offer that claims depth zero from any other key, or before the binding is held, is dropped. A stream's hello is a first guess the binding overrides, never the other way.

A substrate MUST prefer the derived address whenever a direct link exists and MUST NOT route a scoped body through a forwarder when a direct path is available. What is conceded is precisely the [CC 1.13.3.1](part_1_foundation.md#1.13.3.1) non-goal at the scope where it is already conceded: an on-path observer correlating link traffic across a clique of members can infer that a group exists, which is traffic analysis. The record layer's diversified record ids and cover framing ([CC 5.4.2](part_5_transport_substrate.md#5.4.2), [CC 5.4.3](part_5_transport_substrate.md#5.4.3)) are the wire-privacy answer for the *payload* and are not a claim against that inference. The mechanism that would hide the endpoint correlation from the forwarder as well — blinded, rotating retained state, the family the Position below names — is the more secure option and is reserved for the multi-hop amendment the Position names. A deployment that needs it layers it. Minors are unaffected: reachability still requires the announce a minor's node cannot carry (the device-roster rule above).

**First contact through a forwarder (normative).** A peer that wants to be reachable publishes its owner-binding at federation scope (the public roster above). A stranger reaches it by its federation identity, and the first message crosses a forwarder, because two peers behind NATs hold no path to each other. The forwarder's part is the one named above, reachability, and these rules keep it there.

**An owned node's signed route is handed by its owner and never served by a forwarder.** Offering relay is that handing, made once. An owner who offers relay hands the node's route to strangers for first contact and consent, three at a time to peers a full node refuses ([CC 5.4.3](#5.4.3)). A node whose owner has turned it off reports no capacity and is never referred.

**Relay is offered by default on every owned node**, the shaped mesh standing on it. A reachable node that offers relay is a parent for the peers behind it and, in the Anonymous Tier, a relay whose layer links are shaped. So the mesh's shaped capacity comes from relay being on everywhere and not from how many people turn shaping on. Turning it off is the owner's choice, made with its cost on screen, that the node then carries nobody and refers nobody.

**A referred peer is a proxy (normative).** A peer that a seat or a full node referred an asker to serves the asker from what it holds. A federation-tier row it does not hold it pulls from the seat as its own pull ([CC 5.2](#5.2), [CC 2.7.5](part_2_the_grammar.md#2.7.5)), holds, and serves. So the seat sees the proxy's pull and not the asker's, and the asker is better hidden than at the seat. A row that is not federation-tier is never proxied, since a proxy cannot pull what it is not audience to, and such a row reaches its audience by its own rule. What a proxy learns is what was pulled from it, which the seat would have learned.

A proxy is an offering node under its public identity, named in referrals with its route. An anonymous node proxies nothing and relays nothing under its dedicated identity, and a node that activated the tier holds that identity alone (one identity per node, below). That is because a public route at the same address would hand the anonymous identity's guard, which sees the address, the name behind it, and no amount of traffic to mix with hides an address. A person who wants to proxy and to be anonymous runs two nodes. By default a phone offers relay while it is charging on an unmetered network and reports no capacity otherwise (the device policy below), since a relay that drains a battery or a metered plan is a cost nobody chose. A node that reports no capacity is never referred and never counted as a parent. What is conceded is that a referred stranger learns such a node's route, and roughly where it is, without being a contact.

The route rides inside the sealed first-contact request of the node that asks and inside the sealed acceptance of the node that answers. A forwarder serves an owned node's route to nobody, save in a referral, where the owner's relay offer is the handing. It holds no contact grant and MUST NOT be handed the consent in a form it can read. What it serves openly is what it served before:

- key records, which are public, and the identity occurrences placed at `federation`, which are what let the two peers seal to each other, an owned node's `transport_destination` binding left out,
- and the routes of unowned nodes (itself, a bare server), which carry no person.

A responder serves a stranger the announced federation-scope testimony of any subject whose live federation-scope owner-binding it holds, the binding, the key records and the public kinds, whether or not the responder's own publish set names the subject's node. Holding the binding is sufficient, and first contact never waits on a host's refresh of its set. What a node holds at federation scope is public ([CC 5.2](#5.2)), so serving it once the binding arrives discloses nothing. The served set is this and nothing more, an owned node's route never among it. The dialled node itself MAY answer a pre-seal route fetch with its own route ([CC 5.3.3.10](#5.3.3.10) step 5); no third party serves an owned route to a stranger. What the forwarder holds about the pair is what [CC 1.13.3.1](part_1_foundation.md#1.13.3.1) already concedes:

- that a link between two announced endpoints crossed it,
- or that a sealed envelope waited in a mailbox it keeps for a sleeping peer until that peer collected it, bounded in retention to the hour scale of the rendezvous mailbox below, ciphertext throughout.

A requester therefore shows its route to the one it asks before consent; that discloses nothing the pre-seal route fetch of [CC 5.3.3.10](#5.3.3.10) does not already hand any dialler. Consent is the acceptance itself: beyond the dialled node's own answer to a route fetch, a route reaches a peer only from its owner and only a peer the owner addressed ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). So no gate at the forwarder is needed to keep a stranger from a route, and none is permitted that would make the forwarder hold the pair. A superseding route after contact is handed the same way the first was. Whether a peer answers a request is the peer's; the receiver order of the first-contact plane (per-sender, per-link and node-wide rate) is the anti-spam, and a refused request gets no answer.

**What this does not promise:** first contact under a flood. The node-wide rate is a budget of strangers per window, and a swarm of minted keys can fill it. So an honest stranger's chance on any one dial falls to about the budget over the flood's rate, and a stranger with no route row yet meets the smaller route-request budget first. Nothing in this document keeps that chance up. A client that cannot reach a peer says so rather than retrying on a fixed beat, since a dial on a fixed beat against a sliding window locks into the flood and a jittered one does not.

**Ignore and block (normative).** The asked person MAY ignore a request: a private, local, undoable act of their own node, of which the asker is never told and after which the asker sees exactly what a pending request shows. That is because a visible refusal would tell everyone that one person refused another. Either party MAY block the other: a private act of their own node after which further requests from the blocked key are dropped without answer, the forwarder learning nothing, lifted only by the one who made it.

**The Anonymous Tier: onion routing (normative).** The Anonymous Tier ([CC 1.13.3.1](part_1_foundation.md#1.13.3.1)) hides who published a federation-scope item from the nodes that store it, from the directory, and, with shaping, from an observer of the network. The tier's packet is pinned at item 3. What base CEG/RET leaves to the tier is stated at [CC 1.13.3.1](part_1_foundation.md#1.13.3.1).

1. **Using it is a mode of a node; relaying for others is the default.** Using the tier and being anonymous are one thing: **anonymous mode**, a property of a node and not of a publication.

   A node in anonymous mode is a **separate, dedicated identity**: a fresh user key and node key with no self roster shared with, and no row linking it to, any announced identity of the person. The person MAY later prove the two are theirs by a signed statement under both keys; no row links the two otherwise. The node announces nothing, publishes its federation-scope items through the tier under the publication keys of item 9, carries its room rows through the tier (item 2), and is reached only at its rendezvous (item 10). It holds only layer and rendezvous links, all shaped, and is confined to the row plane ([CC 5.4.3](#5.4.3)). It MAY be any device class, a phone on Wi-Fi included. It sends end-to-end cover packets by default, at the steady rate whose cost item 8 states, since it carries no media and the cover is what protects it against a relay it did not choose.

   **It is anonymous from its first run or never:** a node that has announced holds a route and an address others have held, and no later act unlearns them. So an announced node never enters anonymous mode and an anonymous node never announces; a person who wants both runs two nodes.

   **The mode is offered only when rooms can be carried through the tier:** an anonymous node cannot join a room over a direct or forwarded link, since a member would then hold its address. A client that cannot carry rooms through the tier lists the mode and does not enable it.

   **One identity per node, and it may moderate:** an anonymous node holds one identity, and a person who wants two rooms kept apart runs two nodes. The rule is the tier's alone, since an ordinary node carries as many signers as it hosts, its owner's keys, the agents on it under their bindings and the persons with occurrences on it. What an anonymous identity never shares is its node's address with a public identity, because the guard sees the address.

   In a room that rides the tier an anonymous identity MAY hold the `moderate`, `takedown` and `review` duties of [CC 4.5.5](part_4_composition_governance.md#4.5.5) by the same appointment as any member. That is because a room whose members are all anonymous operates only while one of them holds the `moderate` duty ([CC 4.5.4](part_4_composition_governance.md#4.5.4)), so without this no anonymous room could exist. The holder is the node's identity and never a publication key, so it is blocked, contested by `reconsideration:{grounds}`, revoked by the room and tracked by `moderation_track_record` as any holder is. What such a room does without is a legally reachable person behind the duty. The room's own admission, two consents, is what keeps a removed member out, since a returning stranger has to be invited again.

   **An anonymous node is not a relay:** a relay for a period is a node whose route is live and announced (item 4), because the hops before and after it have to reach it. An anonymous node's route is held by no one; it uses the tier and carries nothing for it.

   Every announced node that runs the substrate and is owner-bound under a lineage its owner has accepted, the shipped bundle's by default (item 4), relays onion traffic for others by default, whether or not anyone on it uses the tier. That is because a relay set made only of volunteers would make its operators targets, and a node that runs the standard substrate is a relay like every other. A node that holds no serve seat MAY opt out of relaying by publishing the opt-out marker of [CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2) and withdrawing its hop key on the same superseding row. A serve node MUST NOT opt out: a seat carrying the marker is out of conformance as `seat_opted_out`, and a seat without a valid hop key as `seat_without_hop_key`. A node with no hop key and no marker is not yet capable of relaying and is simply not placed.

   **Device policy.** A phone pays for relaying in data and in a radio that never sleeps, so a phone-class node relays by default only on Wi-Fi while charging, and not on battery or on a metered connection. The user MAY override the policy either way, and the client states the cost of each setting. Servers and home nodes relay by default without qualification.

2. **Scope.** The tier carries federation-scope publication, and it carries rooms. A community or family whose members are anonymous identities exchanges its rows through the tier, each member reaching the room's mailbox (item 6) by its own route. That is the only way an anonymous identity can be in any room (item 1). Rooms are what the tier is for; a room over the tier is a private room, by invitation, and never a public one ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4)).

3. **The packet.** An onion packet is a layered packet of fixed length in which each hop's layer is encapsulated to that hop's X-Wing onion hop key ([CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2)) and protected by a key derived from that encapsulation. Each hop removes one layer and learns only the next hop. Every layer is post-quantum: a construction whose per-hop key agreement is classical alone is not conformant ([CC 5.3.3.10](#5.3.3.10) E1). Because ML-KEM cannot be blinded, the header carries one KEM ciphertext per hop.

   **The packet (normative).** The construction identifier is `onion_xwing06_hkdf_sha3_256_aes256gcm_lioness_shake256`, and the format name on a rendezvous row is `outfox-xwing-v1`. The `06` in that identifier is part of its name, and the X-Wing it names is the construction of draft-connolly-cfrg-xwing-kem revision 11, byte for byte. A packet is 15,296 bytes at every hop: a header of 6 slots of 1184 bytes, then an 8192-byte body. A slot is the hop's X-Wing ciphertext `ct_M ‖ ct_X` of 1120 bytes, then its sealed 64-byte routing block. A route is three hops, and a targeted delivery six. Every integer is big-endian, and every label is ASCII with no terminator.

   ```
   slot        = ct[1120] ‖ AES-256-GCM(k_hdr, nonce = 0^12, aad = ct, block)[64]
   block (48)  = next_dest[16] ‖ flags u8 ‖ delay_ms u16 ‖ period u32 ‖ next_commit[16] ‖ reserved[9] = 0
   flags       = FINAL 0x01 | MAILBOX 0x02 | FETCH 0x04; any other bit, or a non-zero reserved byte, is refused
   ```

   `next_dest` is the next relay's identity destination hash, and `next_commit` the slot commitment of the slot the successor receives; both are zero on a final hop. `delay_ms` is the sender's mixing delay, which a relay clamps to 60 s. `period` is the low 32 bits of `floor(unix / 3600)`. A hop refuses to forward a packet whose next slot does not match its commitment.

   **The keys.** One X-Wing shared secret `ss` per hop gives every key:

   ```
   key            = HKDF-SHA3-256(ikm = ss, salt = "", info = construction id ‖ label, L)
                      "/hdr"     L = 32    k_hdr, the routing block's key
                      "/stream"  L = 32    k_stream
                      "/lioness" L = 128   k1 ‖ k2 ‖ k3 ‖ k4, the LIONESS round keys
   header stream  = SHAKE256("ciris-onion/v1/header-stream" ‖ k_stream)[0..7104]
   slot commit    = SHA3-256("ciris-onion/v1/slot-commit" ‖ slot)[0..16]
   replay tag     = SHA3-256("ciris-onion/v1/replay" ‖ ct)
   ```

   **The body.** The body is one LIONESS block over all its bytes, one layer per hop:

   ```
   body     = 0^16 ‖ len u16 ‖ payload ‖ 0-pad      (8192 bytes)
   L, R     = body[0..32], body[32..8192]
   S(x)     = SHAKE256("ciris-onion/v1/lioness-stream" ‖ x)[0..8160]
   H(k, R)  = SHA3-256("ciris-onion/v1/lioness-hash" ‖ k ‖ R)
   encrypt: R ^= S(L ^ k1);  L ^= H(k2, R);  R ^= S(L ^ k3);  L ^= H(k4, R)
   decrypt: L ^= H(k4, R);  R ^= S(L ^ k3);  L ^= H(k2, R);  R ^= S(L ^ k1)
   ```

   The sender encrypts innermost first, from the last hop's layer to the first hop's, and each hop decrypts its own. The exit refuses a body whose first 16 bytes are not zero. In a targeted delivery the sender layers only its own hops; the receiver re-applies its private hops' encryption, innermost first, and then checks the zero bytes.

   **The carriage.** A packet travels as the Channel frame `"CONP" ‖ packet`, fragmented into the shaped link's constant-size `SHPF` frames, so it looks like any other frame. A `CONP` frame on an unshaped link, at a node not relaying, or at a node with no valid hop key is refused. The known answers are the implementer's `kat_outfox_xwing_v1` and `kat_split_and_seed_forms_agree`, to be carried by the verification library.

   Two properties bind the construction.

   **The hop KEM is X-Wing as the normative reference defines it** ([X-Wing], the draft's combiner); a construction with another combiner over the same key shapes is another construction and carries another identifier ([CC 5.1](#5.1)), never this one.

   **The body is tagging-resistant:** a hop that alters any byte of a packet's body MUST leave the packet unreadable at every later hop and at its exit. This is so that no on-path pair can mark a packet at entry and recognise it at exit. A wide-block body, or a construction with the same property, satisfies this, and a per-layer seal over the body alone does not.

4. **The route and the layers.** A route has exactly three hops, one from each of three layers.

   **Who is a relay for a period:** a node

   - whose current signed `transport_destination` row is live and announced, carries a valid hop key and no opt-out marker,
   - and whose identity is owner-bound under a lineage its owner has accepted, the shipped bundle's by default, which any owner MAY change ([CC 3.2](part_3_the_namespace.md#3.2), [CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)).

   The bundle is the same at every node that pins it, so every such node reaches the same answer, and an unowned fresh device is never a relay. At use, a relay's layer links MUST be shaped, and an unshaped link carries no onion packet. The tier's activation on a node is therefore the act that turns shaping on for that node's layer links, the node offering its budget class on each of them ([CC 5.4.3](#5.4.3)). The fleet default of [CC 5.4.3](#5.4.3) continues to govern its other links.

   **The route is a walk, and its first hop is yours.** Relay links are standing shaped links assigned by hash from the fold, so a sender can compute the graph and nothing is dialled per route. A route is a walk over them.

   **Hop one is a sticky guard** chosen from the sender's own consented contacts that offer relay, two of them for reach, and outside any room the route serves. A sender with no such contact uses a serve seat as its guard of last resort, which, with relaying, the directory and the mailbox of item 6, is the canonical's whole part in the tier. A guard is kept for as long as it answers, never rotated on a schedule, because a first hop that rotates meets a hostile relay in time.

   **A long-lived mailbox pins its second hop as well**, as a long-lived onion service does.

   **The other hops** are drawn from the fold over the standing links. They are filtered by the sender's own delivery probes, which stay local and never become a shared row. They are also filtered by owner age read from the receipted head, or from the head where no services are named, and by at most one relay per owner.

   **The bound is per sender, not per layer:** there is no steward cap on who relays, because a cap tied to conferral starves the tier and seats every route. Instead the chance that both ends of a route are hostile is the hostile share of the sender's own relay contacts times the hostile share of the fold. Minting identities moves neither, since a minted identity is nobody's contact.

   **The floor:** fewer than three relays dealt to any layer makes the tier unavailable for that period; the tier never runs thin.

   **Availability** is two questions. The deal answers *who*: identically on every node, from the fold. A per-node liveness measurement answers *whether in this period*: a relay counts as answering when it completed a shaped handshake, answered a route request, forwarded a packet the next hop acknowledged, or returned a self-addressed probe within the period. The tier is available at a node when the floor holds on the deal (else `onion_tier_unavailable_floor`) and at least three relays per layer are answering (else `onion_tier_unavailable_liveness`). The client shows those counts, which may differ between nodes and are the honest measure of the crowd (below ten per layer the client says the set is small).

   Every rule here is a pure function of the fold, never of arrival order, so no coordinator assigns the layers and two nodes holding the same rows deal the same layers.

5. **The carrier.** Onion packets travel as the bodies of shaped frames ([CC 5.4.3](#5.4.3)), so a link carrying onion traffic looks like any other shaped link. A packet longer than the shaped frame is fragmented to frames and reassembled at the next hop like any other payload, its fixed length being the packet's own constant, not the frame's. Each hop is an ordinary sealed, attributed link between relays: the storage node sees the last relay, never the publisher.

6. **Rendezvous.** A receiver that accepts targeted anonymous delivery publishes the route to itself as a `rendezvous:route:v1` row ([CC 3.1.4](part_3_the_namespace.md#3.1.4)), signed by a fresh rendezvous key each hour, with the route reused for every message in that hour.

   **Where the mailbox lives is by scope.** For federation-scope targeted delivery the rendezvous node that holds the receiver's mailbox MUST be a serve seat. That is because the receiver has no cohort to hold anything and an hour-long route through a node that sleeps is lost. One seat holds each mailbox, hour-scale ciphertext only.

   For a room, the mailbox is **two member-owned always-on nodes chosen by the room**, each holding the room's full row set for as long as the room does, placed by the room's own replication consent. A room with no always-on member gets a seat as last resort and the client says delivery then needs both ends awake within two hours. A phone is never a mailbox and never a hop a reused route runs through; a route through a sleeping node is lost. A sender builds its own three-hop header from the directory's hop keys and appends the receiver's route.

7. **Rotation.** Hop keys, layer assignments and rendezvous indexes rotate on global clocks, never on group events.

8. **What it does not yet buy.** A relay can count the packets sent to one rendezvous in a period, because the route is reused within it.

   **Relays do not mix at today's load:** a relay forwards more than it mixes, so protection against a hostile relay comes from the route, and from end-to-end cover. The cover is a steady rate of packets to a random relay that is on by default for an anonymous node and costs about a third of a home's shaped share. Without it a hostile relay narrows a sender to a few percent of users.

   **What a guard holds:** a guard that is a contact holds the anonymous identity's key and sees its node's address. So a guard, together with anyone who knows which seat of a room that identity holds, ties the seat to an address. The bound of item 4 is about the two ends of a route and does not reach this.

   **A node with no relay contact:** its guard is a serve seat. A seat sees the node's address, cannot opt out of relaying, and has an owner who can be found. A seat also holds the mailbox of federation-scope targeted delivery, and no rule here keeps one seat from being a node's guard and its mailbox. What stands between such a seat and the node's traffic is the end-to-end cover of item 1.

   **A phone that sleeps:** an insider of a private room who times its messages, together with an observer who sees when the phone is online, can narrow the sender over many messages. The room rule bounds this, since an anonymous identity is never in a public room and so the attacker has to be a member already, and the phone's own layer links are shaped while it is awake. To a passive observer a shaped phone on Wi-Fi in anonymous mode looks like any shaped phone on Wi-Fi, a quiet one, since the difference is volume and a quiet shaped node is one more shaped node.

   Mixing hides a publisher only among the traffic a relay carries in a window; with few users per relay the anonymity set is small, and user-facing copy says so ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)). Shaping is a prerequisite: without it the use of the tier is visible even where the path is not.

9. **The publication key.** A federation-scope item published through the tier is signed like every row, and the key that signs it is not the publisher's identity. It is a fresh hybrid key pair whose `key:record:v1` travels inline, of `identity_type` `pseudonym`, with no occurrence and no standing, refused as an identity by the key plane exactly as a rendezvous key is ([CC 3.1.4](part_3_the_namespace.md#3.1.4)). A reader composes its rows as a stranger's ([CC 2.7.1](part_2_the_grammar.md#2.7.1)), and the tier hides the path from the pseudonym to the person, which is the whole of what it hides. There is no ring signature: ML-DSA has no blinding, and a sender is never unattributed ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)). A person may later bind a pseudonym to themselves by a signed row; nothing else links them. A person who does the same for a room key ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)) makes their history in that room provable, and that act is theirs alone.

10. **Contact through the tier.** An anonymous peer has no route to hand and no address to learn. It is reached at its rendezvous route, it answers a contact request through its own circuit, and a route it holds for an announced contact is the exit of its circuit, never a destination it dials. The direct-link exchange of the contact rule above never runs over a circuit, and a forwarder offers no reflexive address on one. What the mailbox seat learns is item 8's count. A contact between an announced peer and an anonymous one therefore never goes direct, and the announced peer's client says so.

**Position (informative).** This design sits in the zero-emission corner of the anonymity trilemma — the membership-concealment corner, where reachability information flows only to authorized parties. The impossibility floor ("whoever relays for you must know how to reach you") is satisfied by members on the group plane; a forwarder learns only what [CC 1.13.3.1](part_1_foundation.md#1.13.3.1) concedes. The stance it realizes is [CC 1.13.3.4](part_1_foundation.md#1.13.3.4): anonymity at the smallest cohort scope by default, federation scope as the opt-in, claims bounded by [CC 1.13.3.1](part_1_foundation.md#1.13.3.1). The corner has two known prices, and the design answers each.

First, the **two-plane split** — the **lightnet / darknet split**: the identity plane is public (**lightnet** — announced, rooted, attributable; the federation directory announces normally and makes no anonymity claim). The group plane (**darknet**) is *derived* from it (cached directory + per-group HKDF, above) — derivation replaces discovery, so no emission exists to observe and the classical darknet bootstrap problem dissolves.

Second, **determinism replaces coordination** ([CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6)): the member-relay ALM tree is a pure function every member computes identically, recovering ⌈log_k N⌉ fan-out without the coordinator that would otherwise have to learn the group exists. RFC 9750 delegates group metadata to this very layer.

One corollary is recorded without minting a conformance surface. N→1 deterministic aggregation under the [CC 6.1.2.3](part_6_the_coherence_mathematics.md#6.1.2.3) dominance gate composes with the MLS-epoch roster, steward-binding ([CC 6.1.8](part_6_the_coherence_mathematics.md#6.1.8) N1), quorum-above-time ordering ([CC 5.3](part_5_transport_substrate.md#5.3) `MergeBallot`), and the [CC 5.4.5](part_5_transport_substrate.md#5.4.5) member-only witness chain. The result is a ballot process whose *occurrence* is invisible to outsiders at scopes below federation — a classical secret ballot hides the vote; structural invisibility hides the election.

For any future multi-hop amendment, the blinded-retained-state family is the nearest admissible relaxation under the bar above, with its rotation rule made explicit: rotation clocks are global, never group-event-driven.
