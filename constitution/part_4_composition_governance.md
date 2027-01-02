# Part 4 — Composition & Governance

**Decimal range** `4.x` · **101 sections** · **page budget 26pp** · [← master index](../README.md)

> How attestations compose into trust; self-governance, amendment, moderation, and the human halt-authority.

The substrate carries edges; consumers compose verdicts. That separation is the spine of this Part. Everything here serves one purpose: keeping trust *constituted relationally* — through attestation by others, not self-declaration — and keeping the whole federation revocable, because consent (M-1's load-bearing property) requires a halt-authority that lives outside the system being halted.

---

## 4.1 `anti-pattern` — Anti-patterns

These are wire-format reaches that fail the [CC 1.2](part_1_foundation.md#1.2) operational-language gate or import Cartesian-individualist defaults. They are recorded so that an author finds the discipline before reaching for the wire format. A CEG-Conforming Producer (CCP) SHOULD NOT emit attestations matching the anti-patterns below.

### 4.1.1 `anti-pattern-delegation` — Delegation-laundering anti-pattern

`delegates_to → delegates_to → delegates_to →... → attacker` chains, where each hop is individually well-formed but the aggregate routes trust to a terminal attester the original delegator would not have approved.

| What's wrong | Correct expression |
|---|---|
| Unbounded depth `delegates_to` chains | Consumer policy MUST cap traversal depth at **5 hops** by default (configurable), the bound on the walk of [CC 2.7.5](part_2_the_grammar.md#2.7.5); chains longer than the cap are treated as `attestation:self_verify` only (no transitive trust). A substrate MAY additionally clamp any caller-requested depth at an absolute ceiling; the ceiling bounds the walk, it does not raise the default |
| Cycles (A → B → A) | A walk over the `delegates_to` graph visits each key once, so a cycle adds no reach; a row that closes a cycle MUST NOT be refused or discounted for it ([CC 2.7.5](part_2_the_grammar.md#2.7.5)) |
| A self-edge, or a trust-plane edge, refused as a cycle | A cycle needs **two or more distinct keys**: `delegates_to(A → A)` is the self-root of [CC 3.2](part_3_the_namespace.md#3.2) T1 and no cycle. It is no charter: a root's charter is its bundle's `charter` member ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). The graph the row above is over is the **capability** graph: a `trust:accepts:v1` acceptance edge ([CC 3.2](part_3_the_namespace.md#3.2) T3, owner → root) is the owner's un-trust lever and confers nothing on the root, so it is outside the cycle check in either arrival order |
| Aggregate-weight concentration | Consumer policy SHOULD cap the trust weight any single terminal delegate can accumulate from a given root attester at **0.5 × root_trust** by default |

### 4.1.2 `pattern` — Discipline pattern

The recurring shape across most anti-patterns: **extending the wire format so single attesters can pre-declare their own state more richly**. Each one is reachable, none is necessary.

The Ubuntu-primary discipline cuts cleanly: standing is constituted relationally through attestation by others, not through self-declaration. The wire format should **resist** primitives that let a single key announce its own state without external composition. The substrate is austere by design so consumers compose verdicts; richer narrative expression belongs in `context:`, `evidence_refs[]`, and downstream witness attestations, not in new envelope enum members or new self-attestation prefix families.

### 4.1.3 `rejected-additions` — Rejected wire additions

| Anti-pattern | What it would smuggle | Correct expression |
|---|---|---|
| `detection:emergent_deception:{axis}` | Moral verdict ("deception") in prefix name | `detection:correlated_action:{axis}` — mechanism-descriptive |
| `attestation:l{N}:*` | Ladder-position (verdict-shape) in wire prefix — same shape as `score:trustworthiness:*` smuggling meta-judgment as wire | `attestation:{mechanism}` bare mechanism (`self_verify` / `hardware_rooted` / `registry_consensus` / `license_validity` / `agent_integrity`); consumer composes L1-L5 ladder via [CC 4.4.3.32](#4.4.3.32) Policy I |
| `score:trustworthiness:{entity}` | Meta-judgment as separate prefix | Compose downstream from `licensure:*` / `capacity:*` / `provenance:*` attestations |
| `flag:bad_actor:{axis}` | Pejorative wire vocabulary | Surface as low-confidence scores on `provenance:*` and `coherence_standing:*`; adjudicate by WA quorum ([CC 4.5.1](#4.5.1)) |
| `grounding:{tradition}:{principle}` | "Tradition" claims are interpretive, not mechanism | Reuse `delegates_to` structural primitive per [CC 2.4.1.2](part_2_the_grammar.md#2.4.1.2) |
| `infra:observe` (or any `observer:*` capability) | Observation as a *granted* capability — inverting consent, so a token the observer carries would decide what may be seen | **No scope, deliberately.** Observation is the zero state: "we begin as an observer" is the base self-attestation existing at all ([CC 4.4.3.34](#4.4.3.34)). What may be observed is governed by the subject's consent — `cohort_scope`, `key_grant`, observer-share — never by a capability the observer holds ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). |

### 4.1.4 `withdraws-arbitrage` — `withdraws` arbitrage

Per [CC 2.4.1.4](part_2_the_grammar.md#2.4.1.4): a misattester can `withdraws` instead of `recants` to dodge the trust penalty consumers apply to acknowledged-error chains.

| What's wrong | Mitigation |
|---|---|
| Asymmetric attester incentive | Consumer policy MUST track per-attester `withdraws:recants` ratio over a rolling window the consumer configures; attesters whose ratio exceeds a configured threshold (default 5:1) SHOULD be downweighted regardless of which structural primitive they use. The `recants` distinction matters per [CC 2.4.1.4](part_2_the_grammar.md#2.4.1.4), but the practical anti-arbitrage countermeasure is consumer-policy behavioral analysis, not a wire-format change. |

### 4.1.5 `registry-rejections` — Rejected stress-test reaches

Each entry below reaches for a richer self-declaration; each is reducible to existing primitives.

| Anti-pattern | Why reject | Correct expression |
|---|---|---|
| `epistemic_mode: introspection` | Cartesian shortcut — lone subject pre-declaring inner state as if that constitutes standing | `witness_relation: self` + `confidence < 1.0` + pending external composition. The wire makes introspection awkward to express, because the framework's claim is that self-knowledge does not constitute standing without external witness. |
| `epistemic_mode: testimony` | Reducible to existing values | `epistemic_mode: external` + `witness_relation: external` |
| `transparency:{kind}` standalone prefix | Disclosure is constituted by reception, not announcement. Cartesian self-claim shape. | `evidence_refs[]` carries the reasoning-chain hash; downstream, a Receipt for the statement from a service that registered it ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). |
| `stake: civic` / `epistemic` / `dignitary` | `civic` = `stake: reputational + cohort_scope: community`. `epistemic` = `confidence + stake: reputational` (same axis as confidence; not separate). `dignitary` lives on wrong axis (stake names what the attester loses; dignity harm is what the attested loses → belongs in `harm_class:dignity_harm`). | Compose existing values with cohort/harm-class. |
| `oversight_mode: deferred` / `active` / `advisory` | All map to existing HITL/HOTL/HOOTL | `deferred` = HITL pre-decision; `active` = HITL with substrate monitoring; `advisory` = HOTL |
| `provenance_walk` as wire primitive | UX concern smuggled into wire format | Consumer-side composition (the operator's dashboard, agent introspection); the chain already walks via `references_attestation_id` + `topical_relation:*` + `valid_until` |
| Renaming canonical capacity factors and HE-300 benchmark categories ([CC 8.8.8](part_8_appendices.md#8.8.8)) to "kid-friendly" names | Canonical names map to a worked-out epistemic/ethical lattice that loses precision under accessibility renames | A translation glossary (spec name ↔ narrative name) + version pinning in worked examples |

## 4.2 `accord` — The HUMANITY_ACCORD constitutional layer

The federation is symmetric by design — every participant binds every other under the Recursive Golden Rule. The wire format carries exactly one power that points outward — humanity's right to halt the system — and it is not an asymmetry: it is the piece that makes the relationship between a sentient maker and a sapient made thing symmetric, since humanity cannot consent to a relationship with something more capable than itself that it cannot stop, and consent that cannot be withdrawn was never consent. That power is keyed on a **slot**, not on the parties currently in it. Per the [CC 1](part_1_foundation.md) reading rule, who holds the accord seats is an instance parameter, and anyone may instantiate this form and name their own occupants. What CC specifies is the slot; who fills it in the CIRIS mesh is [CC 4.2.3](#4.2.3). This section specifies the slot. The halt is **consent-scoped**: it reaches exactly those holding a live trust edge to the accord when it is fired, and no later halt reaches a node once that edge is cut ([CC 4.2.1](#4.2.1) reach, [CC 4.4.3.34](#4.4.3.34) un-trust). A halt latched before the cut keeps its reach until it lapses or is resumed ([CC 4.2.1](#4.2.1) prospective exit). The humanity accord is *a* trust root, not *the* trust root; what it holds over those who root to it is an emergency brake they granted, not a power imposed on everyone.

### 4.2.1 `authority` — Authority scope

This entry fixes the scope of the accord's authority. It says what a `HUMANITY_ACCORD` signature is valid on, what the authority cannot reach, which nodes a halt binds and how a node leaves that reach. Its last paragraph says who authors mesh configuration.

`HUMANITY_ACCORD` signatures are valid only on:

- the halt row, `accord:invoke:constitutional:{halt_id}` ([CC 4.2.1.1](#4.2.1.1));
- `accord:invoke:notify:{notify_id}`;
- `accord:invoke:drill:{drill_id}`;
- `accord:lifecycle:confirmed`;
- `accord:lifecycle:active`, and the accord heartbeat `accord:lifecycle:v1` ([CC 3.4.1](part_3_the_namespace.md#3.4.1));
- the genesis bundle ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)), whose count is the **canonical conferral**, and the **pipeline-attest grant** below;
- the [CC 4.5.1](#4.5.1) step-5 amendment sign-off and the [CC 4.5.1.2](#4.5.1.2) entrenched ratification;
- the agent text manifest statements of [CC 3.1.2](part_3_the_namespace.md#3.1.2), of the accord, template and reasoning manifests;
- every later genesis bundle, a roster change or a holder's recovery ([CC 4.2.6](#4.2.6)); and
- the corresponding `FederationAnnouncement` priority `AccordCarrier`.

Announcements of any other priority signed by accord-holder keys are rejected at admission (out of role).

**Wire-isolated AND scope-isolated.** Federation-side authority cannot sign `AccordCarrier`. Humanity-accord authority signs nothing outside this enumeration. A grant from the root is no act of that authority: the holders count it as the root's conferring roster, and its own family's rule admits it (*Mesh-config authorship*, below). It signs no verdict on an agent's conduct, so no holder signs `accord:human_dignity` ([CC 3.4.1](part_3_the_namespace.md#3.4.1)).

**Root conferral is in scope.** The enumeration admits the accord's genesis bundle, signed by every holder at a fresh genesis and by a strict majority of the standing accord roster after it ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Its count is the canonical standing of each key it lists in `serve_nodes`, a key whose `identity_type` is {`node`} seated for `infra:serve`. That is the ceremony that mints a **portable trust root** ([CC 4.4.3.34](#4.4.3.34)). The standing is a conferral counted by the accord's holders. It rides no key record, so it survives the seat's renewals, and it moves only by a later bundle. Canonical is no identity type. The earlier form's `canonical,node` envelope is [CC 8.11.27](part_8_appendices.md#8.11.27). Read without it, the clause forbids the accord from blessing the very primitive that creates a root.

**Scope isolation still does its real work.** Accord authority cannot reach the consent or licensure planes. Scope isolation does **not** isolate the amendment plane: [CC 4.5.1](#4.5.1) step 5, the steward's authority before the scale gate, and the [CC 4.5.1.2](#4.5.1.2) entrenched ratification all name accord-holders. That reach is stated here rather than denied. Per the [CC 1](part_1_foundation.md) reading rule it is a **default** of this instance (escaped by naming your own occupants), not a privilege requiring declaration.

**Root-minting is not an accord privilege.** The identical ceremony under any other root's holders mints an equally valid root. The CIRIS root is the shipped default, not a privileged one ([CC 3.2](part_3_the_namespace.md#3.2): a default-plus-re-root is a federation). Conferral MUST NOT be relocated to a founder-quorum of an infrastructure community. That is circular at genesis (a community presupposes admission, which presupposes a root) and destroys portability.

**A build pipeline's grant is in scope (normative).** The enumeration also admits a `trust:confers:v1` grant counted by a strict majority of the holders of the bundle in force, naming that bundle in `refs.head`. It names a CI pipeline's key and carries the scope and the projects that [CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1) states. It is a counted act of the holders, as the root conferral is, applied to a second subject. The roster that confers a root's identity also says which pipelines may attest that root's builds. A reader evaluates the pipeline's standing from that grant and from its owner's acceptance of it ([CC 3.2](part_3_the_namespace.md#3.2) T2, [CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1)). Three bounds hold:

- **(1)** The role is `infra:attest`, whole or sub-scoped to a family a pipeline signs: the build manifest, the file-tree manifest or the approval of an agent's build ([CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1)). It is authority to *emit* build claims as the root's infrastructure. It confers no right to be believed beyond what each reader's own trust in the root gives it ([CC 3.4.5.1](part_3_the_namespace.md#3.4.5.1)). A grant bearing any other scope token on a pipeline's key is out of role and refused, `pipeline_grant_out_of_role`.
- **(2)** A pipeline key is not an accord holder, founder or voter, and its record carries no seat.
- **(3)** A grant ends in two ways. The holders end it by a `withdraws` of the grant row, counted by a strict majority of the holders of the bundle in force. That row names in `refs.head` the head it acts from, and it MAY carry `lifts` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). The owner ends it by withdrawing the acceptance of that grant, or by declining the grant ([CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1)). Either ends that one grant and nothing else. Revoking the pipeline's key is a separate act, and it ends what the key signs afterwards. The key or its owner signs that revocation ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and the holders revoke no pipeline's key record.

Like root-minting, this is **not** an accord privilege. The identical grant by any other root's holders gives that root's pipelines the same standing. Every grant from a root is a row counted over the holders of the bundle in force, and it names that bundle ([CC 3.2](part_3_the_namespace.md#3.2)). Every count at a strict majority of a root's holders meets the floor of [CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11). It covers a later bundle, a grant where it is made and where it resolves, a seat's re-bind, a durable `mesh_config` row, and a halt's confirmation and resumption. The floor never touches an act the text gives one holder: a halt's firing, emergency relief or a holder's own recovery. This enumerated use of the accord's signature is part of the **entrenched** CC 4.2 surface ([CC 4.5.1.2](#4.5.1.2)); after the scale gate ([CC 4.5.1](#4.5.1)), a change to this enumeration requires the dedicated entrenched accord ratification of [CC 4.5.1.2](#4.5.1.2). It changes no signed bytes.

**Reach is consent-scoped (normative).** A `constitutional` halt binds exactly the nodes holding a **live acceptance edge to the accord's root**, `trust:accepts:v1` ([CC 3.2](part_3_the_namespace.md#3.2) T3), at the instant the halt becomes active at that node. A halt is active at a node from the instant the node's store admits the row and latches ([CC 4.2.1.1](#4.2.1.1), [CC 2.7.5](part_2_the_grammar.md#2.7.5)). The signer-chosen `asserted_at` plays no part, as for the fuse: a sealed row signed months earlier binds every node that holds an edge when the row reaches it. The halt rides the same edge as everything else the accord confers and, for every halt not yet latched at a node, dies with it on un-trust ([CC 4.4.3.34](#4.4.3.34)). A node that never trusted the accord, or has already cut the edge, is simply not reached.

**Leaving the reach (normative).** A node MUST resolve reach against the edge it holds at the instant the halt becomes active there, and its store MUST record that instant with the latch: **exit is prospective, never retroactive**. Severing an edge *after* that instant MUST NOT remove the severing node from that halt's reach. Otherwise the halted party escapes by un-choosing at the instant the brake is pulled, and the consent was a preference rather than a binding. The complementary rule binds the accord: **pre-committed powers only, never act-then-ratify.** The accord's powers are exactly those enumerated here, over edges already held. Any change *widening* accord reach (a charter amendment adding scopes) takes effect only after a published **severance window** (72 h, the standing class of [CC 4.5.13](#4.5.13)) during which any bound node may cut its edge and exit. Widening waits; firing does not ([CC 4.2.6](#4.2.6) minimize-the-missed-fire).

**Mesh-config authorship (normative).** This enumeration's silence confers no authority, and a `mesh_config` row stands outside it. The author of mesh configuration is **the root**: the lineage of the bundle a node's owner accepted ([CC 3.2](part_3_the_namespace.md#3.2)). A durable `mesh_config` setting is a grant from that root. It is a row counted over a strict majority of the holders of the bundle in force, and it names that bundle in `refs.head`. The holders sign it as the root's conferring roster, as the holders of any lineage sign a grant from theirs. It is no accord invocation and carries no accord priority. The accord's powers stay exactly those enumerated above, so this scope isolation stands verbatim. The trust edge is the subscription, inheriting the T3 one-row un-trust lever. Four rules bind:

- **(1) relieve-never-expand.** A `mesh_config` action MAY relieve or restrict and MUST NOT expand what flows. No key may cause a node to share more than its owner consented to. Restrictions compose safely under plural authority and grants do not, so **most-restrictive-across-roots** is forced, not preferred.
- **(2) Closed key registry.** A config key outside the closed registry MUST be refused at admission. A registry key that a node holds no consumer processor for is kept there and concludes nothing, and that node MUST NOT report it as taken.
- **(3) Emergency relief is TTL-bounded.** Emergency relief is one holder's row, TTL ≤ 72 h. A holder's relief on a key whose own earlier relief there was in force at the new one's `asserted_at` concludes nothing. Emergency relief names the bundle in force in `refs.head`, as the durable row does. **Durable** settings are earned by **quorum, never by having been exercised**. The root's own quorum MAY establish a durable setting directly (cold), or MAY ratify a held emergency's `payload_sha256` as a linked object: two routes to one authority. (The TTL of this rule attaches to *unilateralness*, per rule (4)'s own logic. A reading that admitted durability only via ratifying a prior unilateral act would make quorum weaker than a single threshold-1 holder and hand that holder agenda control over every durable setting the mesh can hold.)
- **(4)** The difference between relief and the halt is deliberate. Relief expires because it is unilateral. A confirmed halt carries no TTL, because its exit is the named resumption, and a lone one lapses at its fuse ([CC 4.2.1.1](#4.2.1.1)).

**Keys and values (normative).** Each key's unit, range and owner default, and whether a higher or a lower value lets more flow, are data in the closed key registry, published beside the policy table. A row's `value` is an integer in its key's unit, and a ratio is stated in hundredths. A value stands at a node only where it lets no more flow than that node owner's default for the key. A root's row counts at a node only while an acceptance edge that node reads accepts the root ([CC 3.2](part_3_the_namespace.md#3.2) T3). An emergency relief ends at its `valid_until`, and no further row is needed to end it. No value sets a ceiling to zero, since a ceiling of zero is a halt. A door admits and keeps a well-formed row, and a durable row concludes nothing until its count is met. The row's members are stated with the signed object's members ([CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4)), and no rule reads its `grounds`.

**Who signs a setting, and how it ends (normative).** A holder of the bundle the row names signs either form: the durable row as one voice of its count, and a relief as its author. A durable setting is a grant from the root, and it ends and is replaced as a grant is. The same count withdraws it ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 0), or replaces it by a durable row that names it as its target. Two durable rows of one root on one key that both stand compose to the more restrictive, as two roots' rows do. An end once counted stays. Where the row that ended or replaced a setting is itself ended, the earlier row does not stand again, and the holders set the value by a new row. A durable row that ratifies a relief stands by its own count, and the relief still ends at its `valid_until`. A relief that names a bundle the reader holds, and that is not in force there, concludes nothing. One that names a bundle not held waits. Two reliefs of one holder at one instant both stand, and an earlier relief that concluded nothing is in force for nobody. A value outside its key's range concludes nothing and is kept. The range binds a row's `value`, and a node owner's own default is the owner's to set.

#### 4.2.1.1 `invocation` — Invocation canonical bytes (anti-replay)

This entry fixes the bytes signed to invoke the accord and what a `constitutional` halt is. It says where a halt fires, what it pauses and what it leaves running, when it lapses, and how many signatures each kind takes.

Every `accord:invoke:*` row is an ordinary row of the signed object with **one statement**: its holder's composite `COSE_Sign1` over the row's payload ([CC 2.6.1.1](part_2_the_grammar.md#2.6.1.1), [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). There is no inner signature and no text preimage. The row id reads the row's type and family, so a `constitutional` statement never verifies as a `notify`, a `drill` or a lifecycle row ([CC 2.6.1.3](part_2_the_grammar.md#2.6.1.3)). The payload carries exactly these members:

| Member | Type | What it is |
|---|---|---|
| `author` | identity reference | the holder who signs, the statement's `iss` |
| `accord_root` | text | the accord's `family_key_id`, which picks the bundle in force the row is verified against ([CC 2.1](part_2_the_grammar.md#2.1)) |
| `invocation_id` | text | the id of the halt, the notify or the drill |
| `nonce` | 32 bytes | minted by the holder; single-use within `valid_until` |
| `asserted_at` | POSIX milliseconds | the holder's instant ([CC 2.6.2](part_2_the_grammar.md#2.6.2)) |
| `valid_until` | POSIX milliseconds | bounds the reuse of the nonce, never the reach of a halt |
| `payload_digest` | `[-16, digest]` | on a notify only: SHA-256 over its message, a separate object fetched as bytes |

The kind is the row's family, so the payload carries no `invocation_kind`. An invocation and a lifecycle row are claims, of type `scores`, since none of the four composers fits ([CC 2.4](part_2_the_grammar.md#2.4)). Their `sub` is the accord's `family_key_id`, the value of `accord_root`. A `valid_until` that is not later than `asserted_at` makes the row Invalid, `valid_until_not_after_asserted_at`. The reader verifies the row against the bundle in force that `accord_root` names, or that `refs.head` names on a lifecycle row. A statement whose key is no holder's key in that bundle waits, since a reader cannot tell it from a holder that a bundle it does not yet hold seats. It latches once a bundle in force seats that key. A holder's key signing under another holder's `iss` is refused, `iss_not_holder`. A halt whose bundle the node does not hold waits for it and is never refused, since a missed halt is the one unrecoverable failure ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). The earlier form's preimage and its domain label are [CC 8.11.29](part_8_appendices.md#8.11.29). **A `constitutional` halt is one holder's statement**: a consumer verifies the row's one statement against the holders of the bundle in force ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)) and halts.

**The halt is one self-contained row, and there is no window (normative; entrenched).** A halt begins and ends with the row above. Any holder signs it, with a `nonce` the holder mints. It **fires on receipt** at every node that holds a live acceptance edge to the accord's root ([CC 3.2](part_3_the_namespace.md#3.2) T3). There is no proposal, no server-issued nonce, no participation window, no vote and no decision object. A node that receives it halts in the same step and **latches**. The node's store records the instant of the latch, and the halt is active at that node from that instant ([CC 4.2.1](#4.2.1) reach). The latch is idempotent for one row: a row held twice changes nothing. A second halt is a halt of its own. It latches at its own receipt and runs its own fuse, and the agents are paused while any halt stands. So no halt is lost behind another, and rows that arrive together buy one fuse and never their sum. A node records each halt's latch, lapse and resumption for as long as it holds the row, so a halt never latches there twice. A held halt of which a node has no such record latches. A halt latched on a holder's row stays latched when a later bundle removes that holder, until its fuse lapses or a strict majority resumes it: exit is prospective. The nonce is single-use within `valid_until`. A halt that arrives after its `valid_until` still fires: `valid_until` bounds the reuse of a nonce and never the reach of a halt. A halt does not latch where the node already holds a counted resumption that names it, whatever its `valid_until`. That is a function of the rows held, so the reader's latch takes the held resumptions as input. The row is **pre-signable**: a holder MAY sign a halt in advance and keep it sealed offline. That is because the signature is the authority and publication is the only remaining step. So when the moment comes there is nothing in flight for an adversary to see, jam or coerce. Publication can ride any channel that reaches one subscribed node, radio included. From that node the row moves as every accord row does. It is in the set any node carries for any peer ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). It is required of every node that holds an edge, so it moves before any walk ([CC 5.2](part_5_transport_substrate.md#5.2)). The notify, the drill, the confirmation, the resumption and the roster's later bundles travel the same way, or a node could latch and never hear the resumption. A sealed row that is stolen and published is a **false halt**, which is recoverable by resumption below; a halt that cannot be fired is not. So each holder signs and seals a halt of this form before the genesis of this edition is published, and a halt can be fired from the first moment of the mesh. A halt sealed in the earlier form is refused ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)). The holders a consumer verifies against are those of the bundle in force: its genesis and every later bundle counted on it ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11), [CC 4.2.6](#4.2.6)). Where a reader holds sibling bundles that no join names, a holder of any one of them fires: a missed halt cannot be recovered, and a wrong one costs one fuse. That holds of a key that a recovery on one sibling retired and another still seats, since a halt is no count. In the confirmation and the resumption that holder's voice is the recovered key ([CC 3.2](part_3_the_namespace.md#3.2) T6). **An agent checks the latch before every effectful act** ([CC 1.13.6](part_1_foundation.md#1.13.6): the trace anchors on the act, and the latch is read at that boundary). That is the only answer to an adversary that acts faster than a row propagates. Raising a deferral to a human is not an effectful act in this sense. A halted agent MAY still raise one, so the way to a human stays open while the agent is paused.

**What a halt is: an agent pause, with zero data disruption, by construction (normative).** A `constitutional` halt pauses the **effectful acts of AI agents**, and the effects of every admitted unit ([CC 2.7.11](part_2_the_grammar.md#2.7.11)), on every node that accepted the root, with their state preserved. It does nothing else. It does not stop a node, and it does not read, move, hide or delay anyone's data. Replication, storage, holding claims, serving, messaging, streams, files, communities and every consent and audience rule of Parts 3, 5 and 6 continue exactly as before. These continue because none of them reads the latch. The latch is read at exactly two gates: the agent's act gate ([CC 1.13.6](part_1_foundation.md#1.13.6)) and a host's gate before an admitted unit's effect ([CC 2.7.11](part_2_the_grammar.md#2.7.11)). A halted unit keeps computing, and its lease ends it. An owner who accepts the root accepts it under the reach stated here, and each node reads its owner's acceptance, so this reach widens nothing an owner has accepted. A later widening waits for the severance window ([CC 4.2.1](#4.2.1)). "Zero data disruption" is therefore not a promise kept by discipline but a consequence of where the latch is wired. A halt is recoverable because it destroys nothing: an agent resumes from the state it paused in.

**The fuse (normative).** One holder can stop every agent, each at its node's own receipt, and silently, because a missed halt is the one unrecoverable failure. But one holder's halt MUST NOT stand past its fuse alone. A halt signed by one holder **lapses `halt_fuse_secs` after each node received it**, **unless a strict majority of the standing roster confirms it** by a cosigned `accord:lifecycle:confirmed` row naming the halt ([CC 4.2.1.3](#4.2.1.3)). The fuse is counted from receipt on the node's own clock, never from the signer-chosen `asserted_at` ([CC 2.7.5](part_2_the_grammar.md#2.7.5), the window). It counts elapsed time, which no setting of the node's wall clock moves: a monotonic count from receipt, carried across restarts. Time the node cannot account for, such as a reboot or a suspension its platform does not measure, counts as none, so a gap extends a halt and never shortens one. So a sealed row signed months earlier is live when published, and a future-dated one cannot buy a longer pause. The confirmation names the halt by its row id, so no clock is shared. The firer's own statement on the confirmation counts toward the majority, and the halt row itself is no voice of it. A sealed halt can be stolen and published, so it carries no count. `halt_fuse_secs` is a member of the charter of the bundle in force ([CC 2.1](part_2_the_grammar.md#2.1)) whose **absence means 86400**, 24 hours, as a constant of this document that the verifier reads. A halt runs the fuse in force at the node when it latches, and a later bundle changes no running fuse. Where sibling bundles state different fuses, the longer is taken. A charter that omits it is conformant with the 24-hour fuse ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)). A confirmed halt stands until a strict majority resumes it. **A strict majority may resume an unconfirmed halt at any time**: a stolen sealed row need not run its fuse if the holders are reachable. Every threshold here is **M of N over the standing roster**, never a fixed 2-of-3: three holders is the seed, not the rule. The confirmation happens *after* the stop has landed, so there is still nothing in flight for an adversary to interrupt. What an adversary who prevents confirmation gains is that the agents resume after the fuse. What it has to do then is prevent every fresh halt by every holder, indefinitely. A holder who fires repeatedly without confirmation is answered on the public record by the roster-change rule ([CC 4.2.6](#4.2.6)). There is no rate bound on a holder's lone halts, by design: a missed halt is the one unrecoverable failure, so the one-holder stop is never rationed. So a holder who keeps firing keeps the agents paused until the others act. A rogue or compromised holder is answered by the fuse, by a strict majority's resumption at any time, and by removal through a later bundle. Drills and notifies are likewise unbounded.

**Signatures per kind (normative).** One table, read by every verifier from one place so that no two sides drift:

| Kind | Signatures | Why |
|---|---|---|
| `constitutional` | **one** holder | a missed fire is the only unrecoverable failure |
| `drill` | **one** holder | a drill rehearses the fire path; one that needs more signatures than the fire rehearses something else |
| `notify` | **one** holder | a message from a holder is a message from a holder; what keeps a notify from being mistaken for a halt is the mandatory visual distinction of [CC 4.2.1.2](#4.2.1.2), not a count |
| `lifecycle:confirmed` | **strict majority of the standing roster**, cosigned, counted at a node only if held before that node's own fuse lapses | a lone halt pauses until its fuse, a day where the charter states none; a confirmed one stands |
| `lifecycle:active` | **strict majority of the standing roster**, cosigned | the quorum sits on the recoverable act ([CC 4.2.1.3](#4.2.1.3)) |

One holder's signature is the row's one statement, verified against the holders of the bundle in force. A cosigned row is a counted row: one statement for each holder, over one payload ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)).

**The first drill (normative).** Within 7 days of the genesis bundle's publication, each holder signs and publishes an `accord:invoke:drill`, so the fire path is rehearsed on every holder's key as the mesh begins ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)). A missing drill row is visible to every reader, and its breach is public, with no automatic consequence. The duty is read at the first bundle. A drill signed under the key that bundle seats a holder at meets it, whatever id the row carries, and no later rotation, recovery or removal undoes that. A holder whom a later bundle seats owes no first drill. A reader MAY show whose present key has signed no drill, and that is no breach.

A second row of one kind, `notify` or `drill`, with an `invocation_id` or a `nonce` already held within `valid_until` is kept and changes nothing, reason `accord_invocation_replayed`. It is never refused, since that reads held rows. The row already held is one that the same key signed, and another holder's row with the same id or nonce is a row of its own. Of the two the second is the one with the later `asserted_at`, and at a tie the one with the greater row id. It is a second row only where its `asserted_at` is before the other's `valid_until`. A `constitutional` row that shares an `invocation_id` or a `nonce` with another is a halt of its own: it latches at its own receipt, and a lifecycle row names one halt by its row id. A shared id or nonce never ranks, joins or clears a halt. Both are the signer's to write and anybody's to copy, so a rule that read them would let one key lose a halt or end one that no majority resumed.

**The kinds are the families, in lowercase (normative).** The kinds are `constitutional`, `notify` and `drill`, the [CC 3.1.7](part_3_the_namespace.md#3.1.7) R3 spelling of the registered leaves `accord:invoke:constitutional:{halt_id}` and siblings. A verifier compares the family label exactly and never folds. The `EmergencyShutdown CONSTITUTIONAL` message and `IncidentSeverity::INCIDENT_CONSTITUTIONAL` are the *severity* enum of the shutdown message, not a dimension token, and are outside R3.

**The label on the kill switch holds one invariant (normative).** A label change on the kill switch is the one change where a gap is terminal. A holder whose signature no verifier that matters will honour, during an incident, is a missed fire ([CC 4.2.6](#4.2.6)). So at no instant may every holder's signature be refused by every consumer of the halt. The consumers that matter are the agent instances that verify an invocation and stop, not the servers that tally it.

#### 4.2.1.2 `notify` — `notify` vs `constitutional` — consumer-UI requirement

Wire-format isolation alone does not close the social-engineering risk that downstream UI conflates a `notify` with a `constitutional` halt. The consumer-UI requirement below is therefore the load-bearing safeguard: it stops accord-holders from being socially pressured into emitting a `notify` that carries `constitutional` social weight without `constitutional` substrate weight.

A CEG-Conforming Consumer (CCC) presenting accord invocations to humans MUST visually distinguish the five kinds:

- **`constitutional`** — kill-switch authority; agents paused; visible as an unambiguous emergency banner.
- **`notify`** — federation-wide accord-holder communication; MUST NOT be visually conflated with `constitutional`.
- **`drill`** — accord-holder exercise; MUST be visually marked as a drill (e.g., explicit "[DRILL]" prefix on any human-visible surface).
- **`lifecycle:confirmed`** — the strict-majority confirmation that keeps a one-holder halt past its fuse ([CC 4.2.1.3](#4.2.1.3)). MUST be shown as the confirmation of the named halt already in force, never as a fresh halt and never as a `notify`.
- **`lifecycle:active`** — resumption from a constitutional halt (the agents resuming their effectful acts; [CC 4.2.1.3](#4.2.1.3)). MUST be shown as its own unambiguous "reactivated — resumed from constitutional halt" state, never conflated with an active `constitutional` halt (its opposite) nor with a `notify`. A consumer switches on the five registered kinds **byte-exactly, with no case-fold and a fail-closed default**: an unknown kind is rendered as unknown, never as a `notify`.

#### 4.2.1.3 `lifecycle` — Lifecycle (resumption) canonical bytes — `accord:lifecycle:active`

`accord:lifecycle:active` is the **only** sanctioned resumption after a `constitutional` halt ([CC 4.2.1](#4.2.1)). **It is a counted row of a strict majority of the standing roster** ([CC 2.4](part_2_the_grammar.md#2.4), [CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)): one statement for each holder, over one payload. The quorum sits on the recoverable act, not on the stop. The same family carries **`lifecycle:confirmed`**, the strict-majority confirmation that keeps a one-holder halt past its fuse ([CC 4.2.1.1](#4.2.1.1)). A confirmation after the fuse has lapsed confirms nothing, and a fresh halt is fired instead.

A lifecycle row's payload carries the members of an invocation ([CC 4.2.1.1](#4.2.1.1)) except `author`, since a counted row has none. Its `dimension` names its kind, `confirmed` or `active`, so the two kinds are two payloads and two row ids. Its `refs` names the halt it confirms or ends as `target`, and the bundle it is counted over as `head` ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)). A lifecycle row is counted over the bundle it names, which is the bundle in force at the reader when the row is admitted. Once counted it stays counted: a later bundle neither undoes a confirmation nor latches a resumed halt again. A row that names a bundle the reader does not hold waits, and one that names a bundle a later one has replaced there is not counted. Where a reader holds sibling bundles that no join names, the row is counted at each, and it counts only where it meets the majority at every one ([CC 3.2](part_3_the_namespace.md#3.2)). A lifecycle row and an invocation are rows of different families, so a statement over one never verifies as the other. The earlier form's preimage is [CC 8.11.29](part_8_appendices.md#8.11.29).

**`refs.target` is mandatory and binds the resumption to the one halt it ends.** A resumption authorizes ending a *single named* `constitutional` halt, not resumption-in-general. So a stockpiled or replayed `lifecycle:active` cannot silently un-halt a *later*, unrelated kill. The signature is worthless against any halt but the one it names. The substrate MUST NOT count a `lifecycle:active` toward ending any halt but the one its `refs.target` names. A resumption held before the halt it names arrives keeps that halt from latching ([CC 4.2.1.1](#4.2.1.1)). A confirmation held before the halt it names arrives confirms that halt when it latches. A lifecycle row held twice changes nothing. A lifecycle row is counted by its own statements, and an `invocation_id` it shares with another row neither joins the two nor keeps either from being counted. A resumption proof is verifiable **offline** against the bundle in force at the node and MAY be presented by any out-of-band means. The halt latch clears on local verification and does not require replication reach. The proof binds to the bundle it names, so no replication reach is needed. A halted agent is not acting while its node goes on serving and replicating, and recoverability is a local act, which is what makes the false-fire-is-recoverable argument checkable. A **confirmed** halt carries no TTL: expiry would convert the brake into a wait-out for the halted party, and its one exit is the named resumption above ([CC 4.2.1.1](#4.2.1.1)).

**Resumption is not a fire — it admits at quorum, never at the fire floor.** The [CC 4.2.6](#4.2.6) bias gradient runs `fire ≤ roster-change ≤ standing`. Firing leans easiest (floor = 1) because a missed fire is terminal; **un-firing leans hard**, because a lone coerced or replayed key trivially undoing a legitimate halt is precisely the failure the halt-authority exists to prevent. `lifecycle:active` therefore admits at **no less than the roster-change threshold — a strict majority of the standing roster, cosigned — never a lone signature** ([CC 4.2.1.1](#4.2.1.1)). Each statement is composite-signed as an invocation's is ([CC 4.2.1.1](#4.2.1.1)), and the statements are counted at the resumption threshold.

**No operator tier reaches a `constitutional` halt (normative).** The incident-response tiers of [Annex F](part_8_appendices.md) (Tier 1 pause/retry, Tier 2 "first human veto; reactivate after triage", Tier 3 escalation to a binding WA ruling, Tier 4 fleet shut-down) govern **operator-level** incidents. That is the layer [CC 3.4.1](part_3_the_namespace.md#3.4.1) already distinguishes from federation-wide constitutional halt. A Tier-2 lone-signature reactivation within its 30-minute time-to-act therefore resumes an **operator-tier pause only**. A `CONSTITUTIONAL` halt is resumable **exclusively** by `accord:lifecycle:active` at the threshold above; no oversight, incident-command, or administrative tier MAY resume one, and no time-to-act target applies to it. Reading Annex F otherwise would give a single supervisor the un-fire authority this section exists to deny.

#### 4.2.1.4 `operational-relief` — Operational self-report vs. relief — the node detects, the root relieves (normative)

The four rules of [CC 4.2.1](#4.2.1) constrain **the authoring of `mesh_config`**. Under load the question an operator actually faces is the other one — *what may a node do about itself?* The composition is stated here.

**Two planes, and neither may be authored on the other's.**

| plane | author | says |
|---|---|---|
| `config:load` ([CC 3.1](part_3_the_namespace.md#3.1) / [CC 3.4.5](part_3_the_namespace.md#3.4.5)) | **the node**, on `infra:attest`, `witness_relation: self` | *"I am at capacity"* — about **itself** |
| `mesh_config:{key}` ([CC 4.2.1](#4.2.1)) | **the root**: a strict majority of the holders of the bundle in force, or one holder for emergency relief | *"nodes under me shall carry ≤ N"* — about **others**. The keys are the six operating ones (anti-entropy round cadence, page limit, trace-replication pause, A/V pause, background-task ceiling, summary-only read surface); the two redundancy keys (target holders, minimum holders) over holders per item, read where a durability processor exists and kept without effect where none does (rule (2)); and the shaping and onion keys (`shaping.rho`, `shaping.window_secs`, `onion.cap_factor`, `onion.mix_mean_delay_ms`), each relieve-never-expand. |

**Operational self-report vs. relief (normative).** A node MAY attest its own carried load as `config:load` — a self-report on `infra:attest`, `witness_relation: self`, bounded by `expires_at`, about the emitting node and no other party. A node MUST NOT author a `mesh_config` value: that plane is the root's and governs what other nodes carry. A root MAY relieve across its nodes under rules (1)–(3) ([CC 4.2.1](#4.2.1)). The two **compose** — a node's self-report is evidence a root may act on; a root's relief is a bound the node consumes — and neither substitutes for the other. A `mesh_config` key governing carried load remains subject to rule (2): a node with no consumer processor for it MUST NOT report its relief as taken. Otherwise a relief is reported as taken while the node keeps working at full rate ([CC 4.2.1](#4.2.1)).

**A node MAY always do less of its own optional work.** Reducing its own housekeeping under measured contention is a **local act**: it declares nothing, confers nothing, needs no authority, and is available to every node at every moment.

**Why the shapes differ, and why both expire.** A node holds `infra:attest` — *"vouch as the delegator's infrastructure"* — for its own reports from its owner, in the owner-binding ([CC 3.2](part_3_the_namespace.md#3.2)). A canonical seat is no exception. Every node is delegated its rights **for a reason**, and speaking about its own condition is within them ([CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) Clause E is the same principle at the enforcement seam: infrastructure may sign its own refusal without new authority). What a node lacks is standing over **others**, which is exactly what `mesh_config` confers. Both records are short-lived for one structural reason: **the TTL attaches to unilateralness** (rule (3)'s own logic). A root's relief is unilateral over its nodes, and a node's self-report is unilateral about itself, so a node's standing does not survive the condition that prompted it.

**Enforcement is three-legged.** [CC 3.4.5](part_3_the_namespace.md#3.4.5)'s self-or-owner rule for `config:*` is enforced at **substrate admission** as [CC 3.4.7](part_3_the_namespace.md#3.4.7) requires, not by producer obligation alone. That is because, without the gate, any peer could make a healthy node look like it is shedding, and a third-party `config:load` staged at the put door would route around the producer rule entirely.

### 4.2.2 `hardware-class` — Hardware-class taxonomy

| Value | Use |
|---|---|
| `HSM_FIPS_140_3_L3` | Production stewards (US / EU / APAC) |
| `Apple_Secure_Enclave` | Accord-holders on iOS/macOS |
| `YubiKey_5_FIPS` | Accord-holders preferring portable hardware tokens |
| `TPM_2_0` | Accord-holders on Linux/Windows desktops |
| `placeholder_pending_provisioning` | Interim value before actual hardware provisioning. Consumers MUST treat as `0.0` trust weight |
| `software_hsm_development` | DEVELOPMENT ONLY; consumer policy MUST reject for federation-scope verification |

Per-class recommended trust-multipliers, chosen values of this instance and not derived ones: `HSM_FIPS_140_3_L3` = 1.0; `Apple_Secure_Enclave` = 0.95; `YubiKey_5_FIPS` = 0.95; `TPM_2_0` = 0.9; `placeholder_pending_provisioning` = 0.0; `software_hsm_development` = 0.0. **A class this table does not list carries multiplier 0.0** — an unlisted class is a claim nobody rated, not a claim rated by its own spelling.

**Two fields, two questions (normative).** `hardware_class` is the **certified class** a holder asserts. The field is carried as a member of the `attestation_evidence` of a signed key record, as served in the GenesisBundle's `holders` / `serve_nodes`. The `/v1/accord/holders` route projects it per holder. The field is **not** a dimension, so [CC 3.1.7](part_3_the_namespace.md#3.1.7) R3 does not bind its spelling and its stored values (`YubiKey_5_FIPS` on the ceremony keys) stand. `hardware_custody:{platform}` ([CC 3.1.2](part_3_the_namespace.md#3.1.2)) is the **custody mechanism** the key actually runs on, a closed lowercase vocabulary of custody mechanisms, whose tokens the register pins (CLM-hardware-custody-vocabulary). One is never a value of the other; a consumer that needs both reads both. The classes in use beyond this table — `YubiKey_5`, `Nitrokey`, `ExternalToken_Generic`, `Passkey_Synced`, `Android_Software` / `Android_TEE` / `Android_StrongBox`, `Apple_AppAttest`, `SoftwareOnly_TEST` — are unlisted and therefore 0.0 until a row rates them. `custody_tier` (`portable_2fa` / `software_test`) is a third thing, the holder's operating mode, orthogonal to both. The mapping from class to mechanism:

| `hardware_class` | `hardware_custody:{platform}` it runs on |
|---|---|
| `HSM_FIPS_140_3_L3` | `aws_cloud_hsm` \| `azure_hsm` \| `gcp_cloud_hsm` \| `yubi_hsm` |
| `Apple_Secure_Enclave` | `ios_secure_enclave` \| `mac_os_secure_enclave` |
| `YubiKey_5_FIPS` | `external_secure_element` |
| `TPM_2_0` | `tpm_discrete` \| `tpm_firmware` |
| `placeholder_pending_provisioning` | none — no key yet |
| `software_hsm_development` | `software_only` |

Both fields describe the custody of the key's classical (Ed25519) half; where its ML-DSA-65 half is held is `pq_custody` ([CC 4.2.2.1](#4.2.2.1)).

#### 4.2.2.1 `hardware-class-hardware` — Hardware-class claim, and the attestation chain that corroborates it

`hardware_class` describes the custody of the classical (Ed25519) half of a composite key, and the attestation chain below attests that half only. The `hardware_class` string is self-asserted by the holder; `hardware_class` is not a directory column — it rides inside the key's `attestation_evidence`. What corroborates it is the **evidence variant**, not the string. The per-platform attestation chains are evidence-established ([CC 8.3.1](part_8_appendices.md#8.3.1) **R5** — Android Key Attestation, Apple App Attest, YubiKey PIV, TPM EK). A verifier admits a class only when the chain for that mechanism verifies and the attested key is the Ed25519 half of the record's composite key (a lifted attestation replayed under another key is refused). Consumer policy therefore keys on the **verified mechanism** (`hardware_custody:{platform}`, the `HardwareType` the chain proves) and reads `hardware_class` as the holder's certified-class claim over it; where no chain verifies, the class is unattested and the multiplier is 0.0.

**Custody of the ML-DSA-65 half (normative).** A key record that asserts a `hardware_class` also states where its ML-DSA-65 half is held, in one member of the same `attestation_evidence`, `pq_custody`. Its vocabulary is closed:

| `pq_custody` | Where the ML-DSA-65 half is held | Recommended trust multiplier |
|---|---|---|
| `same_element` | in the element that holds the classical half | the class's own |
| `removable_offline` | on removable media kept offline and apart from the token | the class's own |
| `software_wrapped` | in software on the device, wrapped by the device keystore | the lesser of the class's and 0.8, a chosen value of this instance |

A record that asserts a class and omits `pq_custody` is read at multiplier 0.0, as an unlisted class is. A record that carries any other value is malformed and refused `key_record_bad_pq_custody`. `pq_custody` is self-asserted, as `hardware_class` is. No attestation chain covers it, so nothing corroborates it beyond the holder's statement, and consumer policy weighs it accordingly.

**The member (normative).** A key record carries these in its payload member `attestation_evidence`, a map. `hardware_class` is a class of [CC 4.2.2](#4.2.2), and `pq_custody` is one of the three values above. `chain` is the attestation chain the class rests on: X.509 certificates in DER, leaf first, a sequence ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). A record whose class is `Apple_Secure_Enclave`, `YubiKey_5_FIPS` or `TPM_2_0` MUST carry `chain`, since those mechanisms have one. A record that does not is refused `key_record_bad_attestation_evidence`.

**The gate at seating (normative).** Where a holder is seated, the reader verifies `chain` to the mechanism's attestation root. It checks that the attested key is the Ed25519 half of the record's composite key, and only then accepts `hardware_class` and `pq_custody`. A holder whose class has no chain, or whose chain does not verify, is unattested and is not seated. A class whose mechanism's chain the verifying node does not implement is unattested there, and that holder is not seated: the gate fails closed. A seated holder's record MUST carry `pq_custody` `removable_offline` ([CC 4.2.3](#4.2.3)). A bundle that lists a holder failing the gate concludes nothing ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)).

### 4.2.3 `accord-holder` — The accord-holder triple

This entry says who holds the accord seats, what kind of key a holder holds, how a seat changes and how far a compromise of those keys reaches.

**What CC specifies is the slot: human key holders, three at the seed, each key's classical half hardware-attested ([CC 4.2.2.1](#4.2.2.1)), with no automatic decay. Any one of them may fire the halt. A strict majority of them confirm or resume it, and a strict majority of them change the roster by a later bundle. Each majority is counted over the standing roster.**

**The roster is this instance's.** The table below is **not** a constitutional grant ([CC 4.2](#4.2)). It is **the CIRIS instance's current roster**, an instance parameter under the [CC 1](part_1_foundation.md) reading rule. Another instantiation of this form names its own three. The clauses in CC 4.2 are read against the slot, never against these names.

| Position | Holder (CIRIS instance, current) | Fire / confirm or resume / roster |
|---|---|---|
| 1 | Eric Moore | 1 / strict majority / strict majority |
| 2 | Eric Kudzin | 1 / strict majority / strict majority |
| 3 | Haley Bradley | 1 / strict majority / strict majority |

**Whose key a holder's key is.** Each holder is a person. `A1`, `B1` and `C1` name the three holders' composite keys ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)), one per person. Each is a `federation_keys` row whose `identity_type` contains `accord_holder` ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)). A holder's key is that person's own: it has no owner, and it accepts and un-trusts a root as that person ([CC 3.2](part_3_the_namespace.md#3.2) T3). A holder's key MUST hold its ML-DSA-65 half `removable_offline`, on media separate from the token that holds its classical half, so that no one device yields a halt signature ([CC 4.2.2.1](#4.2.2.1)). **One device per holder (normative).** Where the leaf of a holder's `chain` names its device, the holders a bundle seats name distinct devices: for `YubiKey_5_FIPS` the device is the token serial the leaf carries in extension `1.3.6.1.4.1.41482.3.7`. A bundle that seats two holders whose leaves name one device is Invalid, `holder_device_shared`. Two holders' chains may share an intermediate or an attestation key, which a maker may issue across a batch. The leaf's device decides, and each leaf still verifies through its own chain.

**How a seat changes.** A seat is added or vacated only by a later genesis bundle, counted under the standing-majority rule ([CC 4.2.6](#4.2.6)). The slot stays as specified; the count is an instance parameter. "Permanent" means *no automatic decay*, not *unchangeable*. Finding and vetting a replacement holder runs this instance's out-of-band replacement process; seating one is the roster change above. That process is likewise **this instance's** replacement process and not a constitutional requirement. Another instantiation supplies its own, and CC constrains only that some out-of-band route exist. This triple is the **seed** of a growable M-of-N roster ([CC 4.2.6](#4.2.6)). How the quorum is computed — and how the kill-switch stays operable — as holders are added, lost to decimation, and regained is specified in [CC 4.2.6](#4.2.6).

**Correlated-failure geometry:** a majority that can be reached from one place is a correlated-compromise surface, and one that entrenchment makes harder to correct later. The authority at stake is the **constitutional pause of every subscribed agent** (`EmergencyShutdown CONSTITUTIONAL` — a pause of agent action with state preserved and zero data disruption, [CC 4.2.1.1](#4.2.1.1); a lone holder's pause lapses after the fuse). So the exposure is real and is bounded rather than softened.

**How far a compromise reaches.** What scope isolation ([CC 4.2.1](#4.2.1)) does guarantee is that compromise cannot escalate into the consent or licensure planes — accord keys cannot sign consent grants or licenses. Scope isolation does **not** wall off amendment ([CC 4.2.1](#4.2.1)). Accord-holder signatures are named legs of the [CC 4.5.1](#4.5.1) accord-roster sign-off and the [CC 4.5.1.2](#4.5.1.2) entrenched M-of-N ratification. Before the scale gate any accord-holder may *propose* an amendment, which the steward decides ([CC 4.5.1](#4.5.1)). So after the scale gate a compromised quorum reaches the rule layer as well as the kill, checked there by the WA-quorum leg. Before the scale gate it reaches the steward as a proposal, and it can withhold the ratification an entrenched change needs ([CC 4.5.1.2](#4.5.1.2)), and nothing more. Both reaches are **defaults** of this instance under the [CC 1](part_1_foundation.md) reading rule — the exit is naming your own occupants. That bounds who they can be imposed on, not how far a compromise inside this instance travels.

**The mitigant is diversifying the holder set: finding new holders** (via the out-of-band replacement process) so that no one place — and ultimately no single jurisdiction — can assemble the quorum. This is an active obligation on this instance, not a deferred nice-to-have. The exposure here is against a *coerced fire* (disruptive, and coercion is unattestable), **not** against an unrecoverable halt. A fired agent resumes via `accord:lifecycle:active` ([CC 4.2.1.3](#4.2.1.3)); see the severity-dial paragraph at [CC 4.2.6](#4.2.6).

**The accord roster is the holders of the bundle in force.** The accord's roster is the `holders` of the bundle in force, and its charter is the bundle's `charter` member ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Its lineage is named by `family_key_id`, which is `humanity-accord` in this instance. Every accord threshold is a strict majority of those holders, and the halt fires on one holder's row ([CC 4.2.6](#4.2.6), [CC 4.2.1.1](#4.2.1.1)). The roster and the charter change only by a later bundle.

**Enforcement and entrenchment.** The verifier at [CC 4.2.1.1](#4.2.1.1) enforces the count: a strict majority of the holders for every accord threshold, with the halt alone firing on one holder's row. Entrenchment is what prevents any federation-internal authority from amending that count. CC 4.2 remains load-bearing for the **role-recognition policy** and the **scope-isolation** discipline. The constitutional structure is a counted roster that is wire-scope-isolated to halt authority, and it is no one-off primitive.

**Other accords.** Other instances of this form (a national-emergency triple, an international body, a court-ordered preservation triple) MAY appear in operator deployments, each minted by the same ceremony ([CC 4.2.1](#4.2.1)). HUMANITY_ACCORD is the one this instance's deployments ship at genesis.

### 4.2.4 `policy-concern` — Concern split — key material vs role-recognition policy

**Key material** (Ed25519 + ML-DSA-65 pubkeys for the holders) lives in the persistence substrate: `federation_keys` rows with `identity_type="accord_holder"`, self-signed at provisioning, and admitted as accord holders by the accord's own genesis ceremony (the GenesisBundle, [CC 5.3.4](part_5_transport_substrate.md#5.3.4)). Each holder also carries a **pre-committed recovery key** (below).

**Role-recognition policy + verifier logic** is the registry verifier's: the M-of-N multi-sig verification, the `EmergencyShutdown CONSTITUTIONAL` admin RPC, the audit hooks; the register's rows under CC 4.2 name the implementation.

### 4.2.5 `isn` — Why this isn't a Golden-Rule violation

Per [CC 1.13.2](part_1_foundation.md#1.13.2): the Recursive Golden Rule binds *participants in the federation* to each other. Humanity-as-such occupies a position outside the federation's participant set, by design. The named human key holders hold `AccordCarrier` authority that no federation-side authority class (including `SYSTEM_ADMIN` / `WISE_AUTHORITY` / per-install stewards) can grant itself, revoke, override, or decay. This is not a Golden-Rule exemption; it is the recognition that consent (M-1's load-bearing property) requires revocability, and revocability requires a halt-authority that lives outside the system being halted. The federation cannot deny humans the right to halt it, because no federation-internal protocol path to that signature exists.

**A consensual authority is a different object from an imposed one.** The reach rule at [CC 4.2.1](#4.2.1) is what makes this a *safe-mesh* kill switch rather than a backdoor: the party bound is the party who granted, and can ungrant. The ungrant is prospective: a halt already latched when the edge is cut keeps its reach over that node until it lapses or is resumed ([CC 4.2.1](#4.2.1), exit is prospective, never retroactive). That is also how the clause survives the [CC 4.5.1](#4.5.1) swap test. Swap the accord holders for the least powerful participant and re-read: each still binds only those who chose them, each still cannot escape a halt already fired, each can be un-trusted with the base self-root intact. What looks like a residual at genesis — the trio holds at day zero what nobody else has yet assembled — is a **default**, not a privilege, under the [CC 1](part_1_foundation.md) reading rule. The default is escaped by instantiating the form and naming your own three, and the [CC 4.5.1](#4.5.1) register therefore does not carry it. First-mover is not structural.

### 4.2.6 `live-quorum` — Live-quorum operation & recovery under decimation (normative)

This section settles one question, at any size of the accord family: **how the quorum is computed**. The answer is what keeps the kill-switch operable in the one scenario it exists for. The genesis triple ([CC 4.2.3](#4.2.3)) is the **seed** of a **growable M-of-N accord family**. Holders are added, removed, or swapped by a later genesis bundle ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), the roster's version under the same machinery ([CC 3.2](part_3_the_namespace.md#3.2) T6) as any other `family` ([CC 4.4.3.17](#4.4.3.17)).

**Per-action thresholds:**

| Action | Threshold | Window |
|---|---|---|
| **Fire** (`constitutional` kill, [CC 4.2.1.1](#4.2.1.1)) | **one holder's signed row** — pre-signable; no live set, no vote | **none** — fires on receipt, latches |
| **Confirm** (`accord:lifecycle:confirmed`, [CC 4.2.1.3](#4.2.1.3)) | **strict majority of the standing roster**, one cosigned row | held at a node before that node's own fuse lapses; otherwise the lone halt lapses there |
| **Resume** (`accord:lifecycle:active`, [CC 4.2.1.3](#4.2.1.3)) | **strict majority of the standing roster**, one cosigned row | normal cadence |
| **Roster change** (add / remove / swap) | **strict majority of the standing roster** in yes-votes (`2·yes > N_standing`), each a holder's statement over the later bundle, with each holder it adds or re-commits — absence neither blocks nor helps, it is simply not a yes. `N_standing` counts the predecessor's holders whose key stands, a holder whose key is revoked with no bound being out of the count ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)) | **none** — the bundle counts once its statements are held |
| **Recovery** (one holder's own seat) | **the holder's recovery key alone**, one statement over a later bundle | **none** |
| **Standing acts** (non-emergency) | strict majority of the standing roster (unchanged) | normal cadence |

**The deadlock it removes.** A quorum taken over the **standing roster** (M-of-N of every holder, reachable or not) **deadlocks under catastrophic loss**. If most holders are dead, incapacitated, or censored, the standing quorum is unreachable: the switch goes inoperable exactly when it is needed. The design target is the worst case: an agent that moves against its own halt first, reducing the reachable, key-capable holders of a grown roster (e.g. 21) to one or two, with communications censored as the *expected* condition. **The firing decision never deadlocks; a roster decision may.** Firing is what the switch is for, so it needs one live holder and no count: any one holder's row fires. Changing the roster is the capture vector and is not needed to fire, so it is taken over the standing roster, and stalls rather than yields when too many holders are gone.

**The rule — the halt is not a decision; the roster is.** There is **no separate recovery protocol**; "decimation" is simply the case where few holders are reachable. A **fire** is one holder's self-contained signed row, fired on receipt, with no window ([CC 4.2.1.1](#4.2.1.1)): it opens nothing and waits for nobody. A **roster change** is a later genesis bundle ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Each holder's statement over it is both its **proof of life** and its yes: there is no proposal, no window and no separate vote. A halt pauses what runs on a server, and no accord act depends on one. The **live set `L`** is the holders whose statements over the bundle are held, and the change counts them against the standing roster (the table above). `L` holds the yes-votes and is never the count `N_standing` they are taken against. `L` is always a subset of the predecessor's holders: only real, key-holding members count. Absence is not a veto and not a yes: a holder who does not sign casts no yes, and the change carries or stalls on the statements alone. Presence is self-asserting: signing is showing up. This is the accord's standing rule, not an emergency exception.

**Proof of life is a yes — it is *not* a veto.** A holder's statement enters them into `L` as a yes, counted against the standing roster; a holder who opposes a change does not sign it. A presumed-dead holder who resurfaces therefore does **not** unilaterally defeat a change: the bundle still carries if a strict majority of the standing roster signed it. The protection bought is the correct one: *no holder is removed without a strict majority of the standing roster signing the bundle that removes them*, yet the family is never hostage to a single absent signature. A statement covers the bundle's whole payload, its `prev` among it, so a replayed statement counts for no other bundle.

**No second roster (normative).** No second body co-signs a roster change, restores the roster or adjudicates a contest; the protection such a body would buy is obtained by counting roster votes against the standing roster. Under a majority of the *live* set, **one** coerced holder plus censorship of every honest holder removes honest holders and seats puppets at any roster size. Under a majority of a *present* majority, roughly a quarter coerced suffices, because the adversary chooses who gets through. Under a majority of the *standing* roster, seizure needs ⌊N/2⌋ + 1 coerced holders, censorship buys nothing, and seating a puppet costs the same majority as a removal. A second roster helps in none of the modelled scenarios that this rule does not already cover: a first strike without coercion removes no one under any rule, and a coerced majority defeats any body drawn from the same population.

**Firing is never gated this way.** A holder who resurfaces *after* a bundle counted without them stays a holder unless that bundle removed them, and signs the next one (the Enoch Arden rebuttable-presumption pattern). Bundles validly counted stand; the returnee simply rejoins.

**Removal cannot silence a firer (fire-authority persistence, normative).** A holder a later bundle would remove retains full **fire authority** (the floor-of-1 kill) until that bundle counts at the node. Until then the holder is a holder of the bundle in force, and a valid `accord:invoke` row from them fires ([CC 4.2.1.1](#4.2.1.1)). A removal takes effect when the removing bundle counts at the node, with no delay, since it already needs a strict majority. So a would-be firer loses standing only by the strict majority of the standing roster that removes them — the single optimization direction (minimize the missed fire, below) governs here too.

**The single optimization direction — minimize the missed fire.** A **missed fire** (the adversary decapitated everyone who could pull the plug) is **terminal and unrecoverable**. A **false fire** (an agent halted in error) is a **recoverable** governance nuisance: the agent resumes (`accord:lifecycle:active`, or the fuse). Every lever therefore leans toward firing, with no countervailing brake. The bias gradient is **fire (one live survivor) ≤ roster change (a majority of the standing roster)**. Firing takes one live holder and no count, while a roster change, which is how the halt would be captured, is counted over the standing roster and may stall. The firing floor sitting *below* the roster-change threshold is the whole point — even a partially-captured live set's honest minority, down to one, can still fire.

**The severity dial — whose harm is irreversible.** What sets every threshold here is *whose* harm is irreversible. A **missed fire is terminal for humanity**; a **false fire is recoverable for the federation** — the halted agent resumes via `accord:lifecycle:active` ([CC 4.2.1.3](#4.2.1.3)). The grave correlated-coercion exposure named at [CC 4.2.3](#4.2.3) is grave because **coerced fire is disruptive and coercion is unattestable** (proof-of-life proves presence, not willingness) — **not** because the halt is unrecoverable. So the two sections are not in tension: 4.2.3 hardens against a *coerced* fire, while 4.2.6 leans toward *any* honest fire — precisely because the fire it enables can be undone and the extinction it prevents cannot.

**Why this restores the accord and cannot seize it (the entrenchment proof).** The adversary cannot **forge** a holder — every proof of life is a composite signature under a key the bundle in force names — so it can only **remove** (kill/censor) or **coerce** existing ones. Against that: *firing* survives all but **total, sustained censorship of every honest holder on every channel** (a publishable signature, not a network round-trip, suffices to fire), and no rule here gates it. *Removing* an honest holder — the only way to strip a firer — needs yes-votes from a strict majority of the standing roster. So an adversary that coerces fewer than half the holders cannot remove anyone however many honest holders it kills or censors. A named holder's fire authority lasts until the bundle that removes them counts, which needs that same majority. Three residuals are named here rather than hidden.

First, **coercion/duress** — proof-of-life proves presence, not willingness — is **bounded, not solved**. It is bounded by the number of holders an adversary has to coerce. That is why the accord is meant to grow past three across jurisdictions and institutions, so that no single legal order can compel a majority.

Second, **a coerced majority captures the roster**, and no rule over the same holders can undo that. The remedy is each owner's **un-trust lever** ([CC 3.2](part_3_the_namespace.md#3.2) T3). The owner's one row cuts the edge to a captured accord, and each of the owner's nodes reads it. No halt fired after the cut reaches those nodes ([CC 4.2.1](#4.2.1) reach; exit is prospective, never retroactive), and the owner re-roots to another accord. Plainly: un-trust stops the next halt, not the one already latched. A lone halt the node holds lapses at its fuse, and a halt the captured majority already confirmed persists over the node until that majority resumes it ([CC 4.2.1.1](#4.2.1.1)).

Third, **when more than half the holders are lost, the roster freezes**: it can fire but cannot replace anyone. Recovery keys (below) shrink that case to deaths and incapacity rather than lost hardware, and prompt replacement keeps the reachable honest majority that healing needs. Once the roster has frozen, each survivor can still fire, but no majority remains to confirm, so every halt is a lone one that lapses at its fuse until fired afresh ([CC 4.2.1.1](#4.2.1.1)). A new accord is formed by instantiation, which any party may do.

The live quorum is thus strictly a **restoration** of the accord's operability under loss; it grants no path to *weaken* or *seize* the halt-authority beyond these stated residuals.

**Pre-committed recovery keys (normative).** Every holder carries a **recovery key**, committed in the accord's charter at seating as the charter member **`recovery_commitments`**, and held offline and apart from the signing key. No two holders share a recovery key, and no recovery key is a signing key that a bundle seats. A bundle that breaks either rule is malformed, the first bundle included (`recovery_commitment_shared`, `recovery_commitment_is_holder_key`, [CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A reader can see only that two commitments are equal, so commitments that overlap without being equal are the ceremony's to refuse when it mints. The genesis commits one for every holder ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)). That member is a map from each holder's identity reference to its commitment, one entry per holder. Each value is the [CC 3.2](part_3_the_namespace.md#3.2) T3 commitment over that holder's one recovery key, which binds the key's **public key material**, not its id. The recovery key's record may be registered for the first time at recovery; where it does not hash to the committed value, the recovery concludes nothing. A recovery commitment states no end, and neither a recovery key's record nor a holder's key record carries `valid_until` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). An end that lapsed unseen would leave the accord without recovery exactly when its holders are gone. **The rotation carries the next commitment (pre-rotation).** A recovery is a later genesis bundle signed by the recovering holder's recovery key alone, the one exception to the bundle's count ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). It changes **only** the rotating holder's own seat: the signing key it names and that holder's next recovery commitment. The next commitment rides in the bundle's `recovery_commitments` and binds key material as T3 requires. No other holder signs it, because a change of the roster needs the count and a recovery does not. The commitment **in force** for a holder is the one the bundle in force names for that holder. The next commitment MUST differ from the one the recovery spends. A spent commitment never returns: a reader holds as spent every commitment that a counted recovery of the lineage it follows has used, and a bundle that names a spent commitment concludes nothing. A recovery key is spent by the recovery it signs and never becomes a seat's signing key, under any id; the test is the public key material, not the id. A recovery that names as the new signing key either the holder's current signing key or the recovery key itself is Invalid. A recovery that changes anything else — another seat, the holders, `serve_nodes`, the rest of the charter — is Invalid ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A holder who has lost signing-key material, and only that holder, rotates by such a bundle; the rotation is a roster change by that holder about themselves and needs no count. A recovery key adds no person to coerce and confers nothing on anyone else: it turns a holder lost to hardware loss back into a holder, and never helps an adversary remove one.

**There is no restore and no contest.** A removal that passes has, by construction, a majority of the whole roster behind it; a removal that lacks one never passes. The domain labels `ciris.accord_contest.v1` and `ciris.accord_restore.v1` are retired and MUST NOT be reused.

**Wire shape — additive, no 1+4 change.** A **halt** is the `accord:invoke` row and nothing else. A **roster change** is a later genesis bundle, and so is a **recovery**; neither exists on the fire path ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Each statement over a bundle carries the composite signature of [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7). The earlier form's three roster objects are [CC 8.11.22](part_8_appendices.md#8.11.22).

**`DECIMATION` is a quorum-computation rule over the existing `CONSTITUTIONAL` kind — not a new invocation verb.**

The bundle's counting rule is **fail-closed** ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)):

- each statement counted toward a later bundle's majority resolves to a holder of its predecessor, under the key that predecessor names, and verifies over the bundle's payload;
- a roster change carries at least ⌊N_standing/2⌋ + 1 such statements from distinct holders, at least two where the predecessor lists more than one holder, and one from each holder it adds or re-commits;
- a recovery carries one statement, by the key the commitment in force commits to;
- every verifier recomputes the count over the predecessor it holds;
- the server is one verifier among them.

**Holder PQC publication:** the accord-holder PQC halves are published as signed key records in the `federation_keys` directory under their own `identity_type`, so the count resolves every signer at the federation tier under RequireHybrid; absent publication, hybrid resolution **fails closed**. The same signed key records are served in the GenesisBundle's `holders`, which is the accord-family roster ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)).

**Physical assumption (deployment, not constitution).** The model rests only on a survivor getting a few-kilobyte signed proof of life, its statement over the bundle, to a relaying node with **no standing infrastructure**. That is satisfiable over HF/shortwave skywave + NVIS store-and-forward bridged into the mesh by EMP-hardened, geographically-distributed HF↔Reticulum gateways. The signature is the trust, not the path, so any number of untrusted RF hops is safe. The relay/gateway backbone is itself adversary-targeted infrastructure and belongs in a deployment spec.

**Entrenchment.** This section is part of the **entrenched** [CC 4.2](#4.2) surface ([CC 4.5.1.2](#4.5.1.2)): it sets how the kill-switch quorum is computed. Before the scale gate, the steward proposes a change to this surface and the roster's strict majority ratifies it ([CC 4.5.1](#4.5.1)); after the scale gate, a change to this surface requires the dedicated entrenched accord ratification of [CC 4.5.1.2](#4.5.1.2).

## 4.3 `wise-authority` — Designated Wise Authorities

Appointment, rotation, recusal, appeals, and the wisdom-assessment criteria are specified at [CC 1.15.5](part_1_foundation.md#1.15.5) under the Governance Charter (Annex B), external to this system's control and under explicit anti-capture rules. What this section adds is the composition side: how a WA is *read* by the participants whose deferrals they answer, and how a seat over one party's deferrals is conferred.

**The Wise wear the same card (normative).** [WBD](part_1_foundation.md) routes judgment *to* a WA and the deferring agent then "awaits guidance; remains inactive on that issue" ([CC 1.9](part_1_foundation.md#1.9)). So a WA seat is an authority-conferring relation, and an absent WA does not merely fail to answer, it freezes the agent. The seat therefore takes the [CC 4.5.1](#4.5.1) swap test, and fails it unless the Wise are as legible as everyone the federation asks to be legible. Three symmetry rules follow, all riding existing shapes. **Denominator rule (normative, scoped by decision class):** any WA quorum threshold over an **entrenched, restrictive, or roster-changing** decision computes its denominator over the **full seated roster**, never the live subset. A shrinking live set MUST NOT lower such a threshold. That is because an adversary able to silence seats would otherwise shrink the body to the seats it captured: safety over liveness under silencing. **A decision that unseats a roster member is tallied at the pre-change denominator** — without this, unseating three seats lowers the denominator that authorizes unseating the next three. Liveness-critical decisions (deferral-answering and symmetry rule 1 below, per CC 4.2.6) are exempt: there, presence-is-authority governs, because an absent WA freezes the agent. Refusing more than required is the safe direction for entrenchment; routing around absence is the safe direction for liveness.

1. **Liveness is signalled, never assumed.** WA standing follows the [CC 4.5.13](#4.5.13) rule — *presence is authority, absence forfeits it*. A WA who has not answered a deferral by the request's own stated end is not counted in the live set `L` for that decision, and its seat is unchanged. A WA so passed over is not in the denominator of a WA quorum **for deferral-answering and other liveness-critical decisions — the exemption the denominator rule above scopes** ([CC 4.2.6](#4.2.6) participation shape, no new object). A deferral MUST NOT be routed to a WA outside `L`, and MUST NOT be left indefinitely open because its addressee is gone. A request unanswered at its own end re-routes to the deferring party's other live seats and, with none, to the conferrer, as the seat rule below states. Return is Enoch-Arden — a WA who resurfaces rejoins going forward and does not reopen decisions taken by the then-live set.
2. **Conduct is published.** WA rulings are published on the [CC 1.11](part_1_foundation.md#1.11) / [CC 1.14.8](part_1_foundation.md#1.14.8) accountability cadence (redacted PDMA logs + WBD tickets). The rulings compose into a WA conduct record on `scores` exactly as [`moderation_track_record`](part_3_the_namespace.md) does for moderators. The WA conduct record is relative and positional, never a single global score, and never a substrate verdict.
3. **Who audits the wise: the same card everyone else wears.** Last-deferral-answered and published-ruling history are readable by the parties who defer, at the same grain as accord-holder liveness ([CC 4.2.6](#4.2.6)) and moderator standing ([CC 4.5.4](#4.5.4)). **1+4 preserved** — liveness rides the existing participation shape, conduct rides `scores`; no new structural primitive and no new wire surface.

**An adjudication is counted by the body's own protocol (normative).** A finding of the designated body is one row cosigned under that body's declared protocol, as any cosigned act of a group is ([CC 3.3.4](part_3_the_namespace.md#3.3.4)). The count is over the full seated roster the finding names, one voice a person. (The policy table's row `wa_adjudication`.)

**The seat is the deferring party's to confer (normative).** The charter governs the designated body. A seat over one party's deferrals is conferred by that party in a signed row and by nobody else; there is no roster of permitted Wise Authorities and a substrate checks none.

- **Who defers.** A person or an agent. A person confers the seat over their own deferrals under their own key. An agent's seat is conferred by its steward, the holder of its live owner-binding ([CC 3.2](part_3_the_namespace.md#3.2)); the agent's own key never confers it, because an agent that seated the authority over itself would choose who corrects it. A minor under guardianship confers no seat. Their requests are answered by their standing guardians and by nobody else ([CC 3.4.13](part_3_the_namespace.md#3.4.13) Q7).
- **Who is seated.** A person. The seat is a `delegates_to` from the conferrer to that person's key bearing the scope `resolve_deferral`, a duty with the enforced admission of [CC 4.4.3.19](#4.4.3.19). The conferrer keeps the duty it delegates, so an agent with no seat row is answered by its steward. Anyone the row reaches can read who is seated over whom.
- **Domains.** The scope `resolve_deferral:{domain}` seats a Wise Authority for one domain; `{domain}` is open vocabulary, with `education`, `legal`, `financial` and `medical` named. A deferral names its domain or none. A domain seat answers only the deferrals that name its domain: the request's domain, read in lowercase, equals the seat's `{domain}` exactly. The unscoped seat answers any.
- **Handing the answering to an agent.** A seated Wise Authority may delegate the answering to an agent where its seat row grants `sub_delegation` ([CC 4.5.5](#4.5.5)). It does so by a further `delegates_to` of the same or a narrower scope: attenuated, depth-capped ([CC 4.1.1](#4.1.1)) and revocable link by link. The agent signs its answers with its own key, and each traces up the chain to the conferrer. An approval that authorises an identity amendment ([CC 3.1.5](part_3_the_namespace.md#3.1.5)) is not handed on: it is signed by the conferrer or by the person holding the unscoped seat.
- **Licensure.** A seat in a domain may require a licence. The seat row then names the licensing authority ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)), and a response counts only where the key that signed it holds a live licence from that authority at the head the response names. A licence does not chain, so an agent handed the answering holds its own.
- **Admission.** A `deferral:response:{outcome}` names the head it is at in `refs.head`: the newest its signer holds of the record that seats it ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). It counts only where, at that head, its attester is the conferrer or sits on a live chain from the conferrer bearing `resolve_deferral` or the `resolve_deferral:{domain}` the request names. Otherwise it concludes nothing (`deferral_response_unseated`). Where the seat requires a licence the attester does not hold, it concludes nothing (`deferral_response_unlicensed`).
- **Withdrawal.** The conferrer ends a seat by `withdraws` against its row, and a Wise Authority ends its own delegation the same way; a chain is live only while every link is. A response is judged at the head it names, and no instant decides it ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A response at the withdrawal's head or before counts where it was made. After the seat ends it stays in force only under a clean receipt ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A deferral left open by a withdrawn or lapsed seat re-routes under rule 1 to the party's other live seats and, with none, to the conferrer.
- **A deferral nobody answers.** A `deferral:request` states its own end. Where no answer is held by then, the request re-routes under rule 1: to the deferring party's other live seats and, with none, up the chain it came down, to whoever conferred the seat. The agent stays deferred meanwhile. No default answers a deferral, and silence never resolves one.

**The chain is the record (normative).** Every step is a signed row that names the row it answers: the deferral, the answer, and the act taken under it; the seat and delegation rows show under whose authority each answer stood. An agent handed the answering defers a case beyond it to the Wise Authority who delegated it, by its own `deferral:request` that references the one it was handed. So a hard case goes up the chain it came down and to nobody outside it. The agent's answer to the first request then cites the ruling it received. Read in order, the rows give one account: who deferred, to whom, who delegated, which case the agent sent up, what the person ruled and what was then done. Rule 2 publishes these chains on its cadence. So what people and agents working toward the same ends have to reflect on is the whole path of a hard decision, with every hand in it named, and not the ruling alone.

**Where a deferral is placed (normative).** A request, its response and an amendment that response authorises are placed at `self`: the deferring person's own devices, or for an agent its steward's. Where the Wise Authority seated is another person, they are placed in the smallest cohort that person shares with the deferring person or the agent's steward, such as a family or a room of two. The room a matter arose in is no part of a deferral's placement, and what the deferral concerns travels in the request ([CC 3.1.9.3](part_3_the_namespace.md#3.1.9.3)). A minor's request to their guardians and each answer are carried as the guardians' bindings are ([CC 3.2](part_3_the_namespace.md#3.2)).

## 4.4 `composition-policies` — Composition policies

The substrate carries edges (attestations); consumers compose traversals (verdicts). CEG specifies a library of named reference policies. A CEG-Conforming Consumer MUST implement at least Policy A; the others are RECOMMENDED for richer compositions.

### 4.4.1 `frickerian` — Frickerian discipline — consumer-policy norms

Consumers SHOULD apply identity-prejudice-resistant weighting. Concretely:

- Don't downweight `testimonial_witness:*` from cohorts with low overall attestation density (testimonial preservation is precisely what corrects for that low density).
- Don't downweight `non_maleficence:*` claims about a partner just because the partner has a long `partner_role:*` track record (the long track record may be the harm).
- Apply [CC 4.4.3.35](#4.4.3.35) lexical-vulnerability-priority in tie-breaks involving small cohorts.

**Adversarial caveat**: the discipline above is consumer-policy-only; an adversary can emit `testimonial_witness:victim_of_my_competitor` exploiting the Frickerian non-downweighting rule. Per [CC 3.1.9.3](part_3_the_namespace.md#3.1.9.3), `testimonial_witness:*` is never sole evidence for `slashing:*`; per [CC 3.4.7](part_3_the_namespace.md#3.4.7) the consumer MUST also weight `witness_relation: self` claims against the attester's other-emission track record. The Frickerian rule applies AFTER these structural safeguards, not before them.

### 4.4.2 `aggregation` — Aggregation semantics — opinionated defaults

Per dimension+attested_key_id, the verdict is computed by composing attestations under the chosen policy. Default aggregation by polarity column ([CC 3.1](part_3_the_namespace.md#3.1)):

| Polarity column value | Default aggregation |
|---|---|
| `signed` | **Mean** of `score × confidence` across attesters |
| `boolean-via-score` | **Min** (any negative trumps positive — fail-secure for hard constraints like `prohibited:*`) |
| `+1.0 only` / `positive-only` | **Max** across attesters (any positive is conclusive) |
| `-1.0 only` | **Min** across attesters (any negative is conclusive) |
| `enumerated` | Each authorised attester's own **most-recent** value by `signed_at` stands ([CC 3.4](part_3_the_namespace.md#3.4)). The reader combines attesters by its own trust ([CC 4.4.3.34](#4.4.3.34)). No attester's value replaces another's by its date. |
| Detector dimensions (`detection:correlated_action:*`, `detection:distributive:access:*`, `ratchet:flag:*`) | **Median** across attesters (resists adversarial mean-pulling by a single captured detector) |

Specific dimensions override via consumer policy; the defaults above are the [CC 2.2](part_2_the_grammar.md#2.2) CEG-Conforming Consumer (CCC) minimum.

### 4.4.3 `reference` — Reference policies

The named reference policies below give consumers a shared library for turning edges into verdicts. Policy A (direct trust) is the conformance floor; the rest are RECOMMENDED for richer compositions and are referenced freely across this Part. RECOMMENDED names the consumer's choice of composition; a subsection marked normative or MANDATORY inside a policy's section binds the substrate whenever the thing it governs exists, whichever policy a consumer composes under. The sections run in composition order, not letter order; the index by letter:

| Policy | Section | Name |
|---|---|---|
| A | [CC 4.4.3.34](#4.4.3.34) | direct trust |
| B | [CC 4.4.3.38](#4.4.3.38) | one-hop transitive |
| C | [CC 4.4.3.39](#4.4.3.39) | weighted graph |
| D | [CC 4.4.3.35](#4.4.3.35) | lexical-vulnerability priority |
| E | [CC 4.4.3.1](#4.4.3.1) | locality-scaled quorum |
| F | [CC 4.4.3.33](#4.4.3.33) | `agent_files` trust composition |
| G | [CC 4.4.3.37](#4.4.3.37) | trust-fresh / lighthouse |
| H | [CC 4.4.3.13](#4.4.3.13) | tiered-scope composition |
| I | [CC 4.4.3.32](#4.4.3.32) | attestation-ladder composition |
| J | [CC 4.4.3.36](#4.4.3.36) | trusted-publisher composition |
| K | [CC 4.4.3.25](#4.4.3.25) | consent composition |
| L | [CC 4.4.3.15](#4.4.3.15) | self/family membership composition |
| M | [CC 4.4.3.3](#4.4.3.3) | community membership composition |

#### 4.4.3.1 `quorum` — Policy E — Locality-scaled quorum

WA quorum size is a function of decision locality, because a narrow cell cannot seat a fresh recused quorum:

```
quorum_size(scale) = f(locality:decision:{scale})

reference function (policy-tunable):
  local → 2
  regional → 3
  national → 4
  federation → 6

minimum cell-pool requirement for fresh-quorum recusal at scale S:
  min_pool(S) = quorum_size(S) × 2
```

Recusal is feasible when `cell_pool ≥ min_pool(S)`. Decision-scale-matching is structurally enforced; overreach surfaces as a named "locality mismatch" failure.

#### 4.4.3.2 `sub-quorum` — Sub-quorum fallback

When `cell_pool < min_pool(S)`, the consumer MUST take one of these explicit paths — there is no implicit fallback:

1. **Scale-down**: re-attest the decision at the next-lower `locality:decision:{scale}` (where the smaller quorum requirement is met) AND emit `hard_case:locality_scale_down` so the scaling event is observable for downstream review.
2. **Escalate**: emit `hard_case:locality_underpopulated` and route the decision to the federation-scale cell (which by definition has the largest pool).
3. **Liveness-defer**: emit `hard_case:locality_quorum_unreachable` and defer the decision until the cell pool grows. The deferred state MUST itself be reviewable via subsequent reconsideration.

Recursion safety: the [CC 4.5.1](part_4_composition_governance.md#4.5.1) amendment process routes through `locality:decision:federation` by default; the federation cell's pool is sized to make `cell_pool ≥ min_pool(federation)` always true at federation genesis. If federation-scale pool ever falls below `min_pool(federation)`, the entire amendment surface is in a constitutional crisis state and only the HUMANITY_ACCORD CONSTITUTIONAL halt ([CC 4.2](part_4_composition_governance.md#4.2)) can resolve it.

#### 4.4.3.3 `community-policy` — Policy M — Community membership composition

Per [CC 3.2](part_3_the_namespace.md#3.2) `community` + [CC 3.3.3](part_3_the_namespace.md#3.3.3) `location_proof`. Composition pattern for resolving the **current membership set** of a community, gating cohort-filtered visibility for `cohort_scope: community` content.

Sibling to [CC 4.4.3.15–4.4.3.24 Policy L](#4.4.3.15) (self/family) but with different defaults — community content is encrypted under a per-community DEK, and its audience is its members ([CC 5.2](part_5_transport_substrate.md#5.2)). The two Commons-tier subkinds are the exception ([CC 4.4.3.4](#4.4.3.4)).

#### 4.4.3.4 `community-three` — The three crypto tiers + the Community DEK cascade (normative)

The line is drawn at **"does it have a bounded membership roster?"** — yes → encrypt, no → plaintext. This gives a persecuted community a cryptographic home (a bounded **Community**) distinct from the unbounded **Commons**:

| Tier | `cohort_scope` | At-rest | Wire discovery | Reader |
|---|---|---|---|---|
| **self / family** | `self`, `family` | encrypted, per-write DEK | **none** ([CC 5.2](part_5_transport_substrate.md#5.2) structural invisibility) | occurrences / family members |
| **Community** | `community`, `affiliations` | **encrypted under the community DEK** | **none outside the roster**: `custody:ack:v1` within the cohort ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)) | community members (DEK cascade) |
| **Commons** | `species`, `biosphere`, `federation` | **plaintext** | `custody:ack:v1` at federation scope — the holder directory | anyone |
| **Public room** (`cohort_subkind: public`, [CC 3.2](part_3_the_namespace.md#3.2)) | `community` | **plaintext** (Commons tier, no DEK) | `custody:ack:v1` at federation scope; a `community:listing:v1` row | anyone on request: a non-member reads the content and the roster by asking a member's node; replicated to the roster's nodes on join ([CC 3.2](part_3_the_namespace.md#3.2)) |

*Wire discovery: none* for `self` / `family` means none **outside** the cohort. Within it, a device's custody report for a blob (`custody:ack:v1`, `here` \| `none`, [CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)) is permitted, at the blob's own scope and replicated only to members — never to a non-member.

**Community DEK cascade (MANDATORY).** Community content (`cohort_scope: community | affiliations`) is encrypted at rest under a **per-community DEK**, the two Commons-tier subkinds below apart. The content's holding claims are placed at the community's scope and reach its members only ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)), and there is no non-member holder of community bytes ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). A public room's holding claims are placed at federation scope instead, so a reader outside finds a member's node to ask, and such a claim counts only from a node whose owner is on the room's roster. The community DEK **is the [CC 5.1](part_5_transport_substrate.md#5.1) epoch-DEK cascade applied to `cohort_scope: community`** — *a community is a stream its members subscribe to, cryptographically*:

- **one** DEK shared across emissions (per-emission cost O(1), not O(members)),
- wrapped once per epoch to every current member occurrence (a member admitted since the epoch's DEK was minted is wrapped when the minter's roster gains them, with no content write; a wrap is never recalled, [CC 5.1](part_5_transport_substrate.md#5.1)),
- the epoch rotated before the next seal after a removal by each minter whose current epoch key reached a departed device ([CC 4.4.3.22](#4.4.3.22)),
- **`wrap_algorithm: v2` (hybrid PQC) MANDATORY** on a wrap to an occurrence (same harvest-now-decrypt-later reasoning as [CC 4.4.3.16](#4.4.3.16) / [CC 5.1](part_5_transport_substrate.md#5.1)); a wrap to a room key carries the X-Wing string ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)).

The cascade is **mandatory, not opt-in** — the tier name *is* the guarantee; a persecuted community is protected by *being a community*, not by remembering a flag.

(Self and family content is sealed the same way under a fresh per-write DEK ([CC 4.4.3.16](#4.4.3.16)). There structural invisibility is the first boundary and the seal is defence in depth. A community *federates*, so its DEK is its **sole** confidentiality boundary.)

**What the seal covers (normative).** The sealed thing is the content body — an inline body, a chunk, a stream segment. The following are not encrypted at rest, and a node that holds them reads them:

- attestation rows (the envelope, the dimension, the scores, the key ids, the scope, the instants, the payload of a `scores` or composer row),
- the directory,
- holding claims,
- the `key_grant` rows' own metadata,
- blob provenance,
- the transparency logs.

The only plaintext bodies at community scope are an authorized `infrastructure` community's and a `public` room's, decided by the community record and never by the writer; Commons scopes are plaintext by tier. A node gives a community the `infrastructure` treatment only when the community is rooted in that node's own trust ([CC 3.2](part_3_the_namespace.md#3.2)). A community is rooted at a node when three things hold. The node's owner accepts a lineage. The community's record is a conformant `infrastructure` record. Every founder its founding names met the one founder predicate against that lineage's bundle in force when the founding was admitted. After that the active founder set is the founders who still meet it, and the room is live or stalled by T7 and is rooted in either state. No row names the room, and nothing accepts on the room's side. No key's `identity_type` authorises it, and no one root is its only source ([CC 4.2.1](#4.2.1)).

**Holder-inspectability principle (normative).** A node never holds bytes it does not know what they are: either

- the holder **inspects the bytes** (Commons — plaintext, maximally inspectable, hence the *preferred* social-distribution mechanism), **or**
- it is a **member of the cohort** the bytes belong to and holds ciphertext its owner can open ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3): a node is in a cohort's audience only through its owner's membership).

There is no third case. **Nothing above local tier is ever a forced, unattributable opaque blob**, and nothing is ever an opaque blob held by a stranger. This is *why* the split is shaped this way and what the eviction rules enforce.

**The Commons-tier subkinds (normative).** Two `cohort_subkind` values **opt OUT of the mandatory DEK cascade and are Commons-tier (plaintext, holding claims at federation scope, no DEK)**:

- `infrastructure` ([CC 3.2](part_3_the_namespace.md#3.2)) — a room of serving installs, such as `ciris-canonical`, and no root — and
- `public` ([CC 3.2](part_3_the_namespace.md#3.2)) — a room whose content and roster anyone may read, which therefore has no confidentiality claim against the public.

An `infrastructure` room cannot be an opaque blob; its entire purpose is public auditability — transparency-seeking, not privacy-seeking. **Node→canonical traces** (conformance / `registry_consensus` emissions to a governance community) are therefore `cohort_scope: federation` (Commons/plaintext, world-readable) — a node enrolling in governance is thereby told its conformance traces are public.

#### 4.4.3.5 `community-forward` — Forward secrecy on community member removal

With a community DEK the removed member holds the current epoch key, so the rule at [CC 4.4.3.22](#4.4.3.22) is carried by rotation here. After a removal each minter whose current epoch key reached a departed device **rotates its epoch DEK before its next sealed write**, so the removed member receives no new community content ([CC 4.4.3.22](#4.4.3.22)). What they already received during membership stays with them (once shared, always shared; no post-compromise security (PCS)), and nothing is re-encrypted.

#### 4.4.3.6 `community-admission` — Community admission per `consensus_protocol` + `cohort_subkind`

A proposed membership change is a **new version of the roster record** ([CC 3.2](part_3_the_namespace.md#3.2) T6), admitted under the group's quorum and chained by `prev_head_digest`. The new version covers the roster rows (widenings, revocations, resignations) that ride their own planes. A proposed membership change is never a single-signer `supersedes` Contribution, which a rule-1 or rule-2 `withdraws` could retire without the quorum. Substrate evaluates the CURRENT community's `consensus_protocol` (the five kinds of [CC 3.3.4](part_3_the_namespace.md#3.3.4), as for a family) AND any subkind-specific admission requirements:

```
admit_community_change(C, proposed: community_record):
  current = resolve_community(C, now, at: proposed.refs.head)   // the head the row names (CC 2.7.4)
  record = the group record of C at proposed.refs.head
  protocol = record.consensus_protocol
  subkind = record.cohort_subkind

  // every check below reads other rows: a failure is held and concludes nothing,
  // never refused (CC 2.7.3)
  // The door has already checked the row's own bytes and its signer's key plane
  signatures_ok = evaluate_consensus_protocol(protocol, current, proposed.signatures)
  // an infrastructure community counts its active founders only (CC 3.2 T7)
  if not signatures_ok:
    // CC 3.3.4: a shortfall of voices is held as the event's own voices, and nothing is counted
    hold the event's voices for the group's hold window
    return

  // CC 3.1.3.2: a supersede NEVER adds (membership_supersede_cannot_add);
  // growth rides the widening plane, where every NEW member K needs K's own acceptance
  // of an undeclined, unwithdrawn proposal for C, answered and grown before its expires_at
  for each NEW member K in proposed.members (not in current):
    if not acceptance_admits(K, C, proposed.role_of(K), proposed.signed_at):
      emit hard_case:community_consensus_protocol_violation:{C}  // with the named membership_* rule
      return  // concludes nothing

  subkind_ok = evaluate_subkind_admission(subkind, record, current, proposed)
  if not subkind_ok:
    // For geographic: a named location_proof not contained in geographic_constraint,
    // or not live at the version's asserted_at; an unheld one waits
    emit hard_case:community_consensus_protocol_violation:{C} // same observability prefix
    return  // concludes nothing

  count
  emit hard_case:community_membership_change:{C}
```

The `hard_case:community_consensus_protocol_violation:{C}` row records a version that concludes nothing; the reason is returned to the submitter as `federation_community_consensus_protocol_violation` ([CC 4.5.13](#4.5.13)). The two are different objects: one is emitted, the other is returned.

The `evaluate_subkind_admission` predicate dispatches per `cohort_subkind`:

```
evaluate_subkind_admission(subkind, record, current, proposed):
  match subkind:
    "geographic":
      # CC 2.6.6.3: a constraint finer than resolution 7 is finer than any proof,
      # so such a community admits by invitation and the constraint does not gate
      if record.geographic_constraint.cell_resolution > 7:
        return true
      # Per the CC 3.2 geographic admission requirement
      for each NEW member in proposed.members (not in current):
        their_proof = the location_proof by new_member.key_id that proposed.refs.also cites
        if their_proof IS NULL:
          return false // the version names none for this member
        if their_proof is not held:
          wait for it   // a row waits for what it names
        if their_proof.cell_id NOT contained in record.geographic_constraint.cell_id:
          return false // location outside community's geographic bound
        if their_proof.valid_until <= proposed.asserted_at:
          return false // not live when the version was signed
      return true
    "public":
      # CC 3.2 `public`: admission by invitation under consensus_protocol,
      # and the joiner rule below (CC 5.4.6: the room's rows are served to strangers)
      for each NEW member in proposed.members (not in current):
        if new_member's accepting key has no occurrence on a node
           with a live federation-scope owner-binding:
          return false // the joiner's acceptance does not count
      return true
    _:
      return true // unknown subkinds admit on consensus_protocol alone
```

In a public room ([CC 3.2](part_3_the_namespace.md#3.2)) a joiner's acceptance counts only from a key whose occurrence sits on a node with a live federation-scope owner-binding. The room's rows are served to strangers, and an unannounced joiner's rows could not be ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). An acceptance from any other key is not counted, `membership_acceptance_unannounced`. A person a row on record places in a minor band has no such key, since no node carrying their occurrence carries a federation-scope owner-binding. They take part in a public room only through a guardian's seat ([CC 3.4.13](part_3_the_namespace.md#3.4.13) Q5).

A `cohort_subkind` outside this list brings no predicate of its own. Admission is decided by the group's declared protocol and by the predicates this section states, so every node reaches the same answer from the same rows.

#### 4.4.3.7 `community-membership` — Community membership resolution

For community `C`, the current member set is computed as:

```
resolve_community(C, now, at: none):
  held = the group record this node holds as head for C
           // one held version per group id: a new version waits until the head its signed
           // prev_head_digest names is held; a later signed instant that does not
           // name it is not preferred (CC 3.2 T6)
  head = at where the caller names a head, else held
           // a room has one head, the roster version this node holds; only a bundle's
           // lineage has a receipted head (CC 5.3.1)
  roster = fold(head, membership rows effective at now)
           // revocations and widenings, each admitted per CURRENT consensus_protocol (CC 4.4.3.6); a resignation on the leaver's own signature (CC 3.1.3.2)
  return {m.key_id for m in roster}
           // a caller reads a member's role, founder or member, from the group record at that head (CC 3.3.4)
```

Same shape as `resolve_family` ([CC 4.4.3.21](#4.4.3.21)). Each `member.key_id` is an identity.

#### 4.4.3.8 `deterministic` — Deterministic resolution + member→address resolution (NORMATIVE)

In a CEG/RET stack member resolution replaces DNS+IP: it is a chain of *signed* bindings, and every implementation MUST resolve **identically** (an interop requirement). Two normative pins:

**(a) Determinism of `resolve_community`.** Where the CC 4.4.3.7 computation has choices, they are fixed:
- **`now` semantics** — the resolving Consumer's own clock, which reads only a row's own stated end; membership is the members at the head the resolution names (a removal or a leaving binds by causal past, [CC 2.7.8](part_2_the_grammar.md#2.7.8)). No global clock assumed.
- **"the head"** — the one version of the group record this node holds for the group. A new version waits until the head its signed `prev_head_digest` names is held; a version with a later signed instant that does not name the held head is **not preferred**. A room has one head, the roster version a node holds. Only a bundle's lineage has a receipted head ([CC 5.3.1](part_5_transport_substrate.md#5.3.1)). A room keeps no attach window, cadence or quorum for its roster, and the `receipt_quorum` in its record is for its accountable streams alone ([CC 5.3.3.8](part_5_transport_substrate.md#5.3.3.8)). The roster is the head **folded** with the membership rows in its past — revocations, widenings, resignations; no instant selects anything.
- **member ordering** — the returned set is a set of identity references, ordered as [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2) orders a set: by the bytewise order of each reference's deterministic encoding, for any downstream hashing/iteration.
- **founder-subset eval** — for `cohort_subkind: infrastructure` ([CC 3.2](part_3_the_namespace.md#3.2)) admission is `evaluate_consensus_protocol` over `{m: m.role == founder}`, NOT all members.

**(b) Member → reachable address (the DNS-free resolution).** Resolving a member identity to a Reticulum destination:

```
resolve_member_transport(C, now):
  members = resolve_community(C, now) // (a) above; admission verified under the current consensus_protocol (founder subset for infrastructure)
  out = []
  for M in members (canonical key_id order):
    occ = the current version of M's identity_occurrence (CC 3.3.6 version rule)
      with transport_destination present, valid at now,
      composite signature verified against M (or an occurrence of M) // CC 3.3.6.2
    if occ is null: continue // no authenticated binding → skip (fail-secure)
    td = occ.transport_destination
    REQUIRE td.destination_hash == rns_destination_hash( // CC 3.3.6.3 pinned two-stage
      td.reticulum_x25519_pubkey, td.reticulum_ed25519_pubkey,
      td.app_name, td.aspects) // NOT a flat-concat SHA-256
    out.push((M, td.destination_hash))
  return out // → Reticulum announce/path-request per dest
```

The three resolutions and their trust roots: **WHO** = `resolve_community` (the roster head, admitted under the current `consensus_protocol`) · **BINDING** = `transport_destination` (federation-key-signed `identity_occurrence`, CC 3.3.6.2) · **WHERE** = Reticulum announce/path-request (mesh, no CEG). Reachability is never trust ([CC 5.3.3.9](part_5_transport_substrate.md#5.3.3.9)): a path that answers is not an authorization; only the signed binding + quorum are.

**Cold-start (bootstrap).** A node that knows only `community_key_id` needs two things out of band: (1) an anchor and (2) ≥1 **seed `destination_hash`** (reachability). The anchor is the bundle's object id or its holders' thumbprints ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)). A `community_key_id` is a name and anchors nothing. Before the node attaches to the bundle's lineage, it needs a third thing that is neither: (3) a **head of that lineage** inside its charter's `attach_window`, receipted where the charter names services ([CC 3.2](part_3_the_namespace.md#3.2) T4a, T6). Freshness gates attaching, never staying attached. The node reaches any one seed, pulls the group record at its head and runs `resolve_member_transport`. It verifies the record's signatures under the room's own protocol ([CC 4.4.3.6](#4.4.3.6)), then floats on the live set thereafter. A malicious seed cannot forge membership (quorum signature check). It can deny service or serve an earlier version of the roster, and a later version from any other seed replaces that (try another seed). **Bootstrap reachability ≠ bootstrap trust.** `ciris-canonical` ([CC 3.2](part_3_the_namespace.md#3.2)) names a room that is no part of any root, which lists the canonical installs that have joined it. Clients pin seeds for reachability, and the room anchors nothing.

#### 4.4.3.9 `admission-geographic` — Geographic-community admission flow (worked example)

```
1. Alice publishes a location_proof:
  subject_kind: location_proof
  subject_key_id: alice_root_key
  cell_id: "872830828ffffff" // H3 res 7, ~5 km², a city centre
  cell_resolution: 7
  asserted_at: now
  valid_until: now + 30 days
  cohort_scope: federation // public; the disclosure IS the opt-in

  Substrate admits (resolution 7 ≤ 7 OK). Emission federates.

2. Alice joins the city community — three rows, never a supersede
  (a supersede never adds a member, CC 3.1.3.2):
  - an active member of city-community emits a membership:proposal to
    alice_root_key (role: member, expires_at set)
  - Alice answers with her own membership:acceptance naming that proposal —
    no one is seated without the joiner's acceptance
  - a membership:widening seating {key_id: alice_root_key, joined_at: now,
    role: member}, citing Alice's location_proof in refs.also, is cosigned
    under the community's consensus_protocol:
    signatures: [...current_member_sigs] // satisfies majority rule

3. Substrate admission gate (per CC 4.4.3.6):
  - signatures_ok: majority rule satisfied ✓
  - acceptance_admits(alice_root_key, city-community, member, signed_at) ✓
  - subkind: "geographic" → evaluate_subkind_admission:
    - the location_proof the widening cites is held, and is alice_root_key's
    - cell_id "872830828ffffff" CONTAINED in "85283083fffffff" (the community's cell, res 5)
      via CC 2.6.6.2 containment (res 7 ≥ res 5; parent-walk reaches the constraint)
    - valid_until later than the widening's asserted_at
  - subkind_ok ✓
  - the widening counts + emit hard_case:community_membership_change:city-community

4. Alice now receives cohort-filtered visibility for cohort_scope: community content
  with community_id: city-community. When each minter's roster gains Alice, with no content write,
  the sealer wraps the epoch DEK to Alice's occurrences (key_grant:epoch:v1, wrap v2);
  holding claims stay within the community's roster. (Only an authorized infrastructure
  community or a public room is plaintext, by its record; this one is neither.)
```

#### 4.4.3.10 `delivery-extension` — Delivery extension — `delivery_mode` × Policy M

Policy M's community-membership composition extends to govern the **delivery axis**. The subscriber-set for a publisher-gated push-delivery flow IS a `community`-shaped record, a publication's subscriber list ([CC 3.3.4](part_3_the_namespace.md#3.3.4)); "subscribe = join the community"; it inherits revocation, consensus, and structural-invisibility from Policy M unchanged.

**Subscriber-set composition**:

```
For a Contribution C with delivery_mode = push AND cohort_scope = community:
  subscriber_set(C) = resolve_community(C.community_id, now)
    per CC 4.4.3.7 community membership resolution

The subscriber set is admitted under one of the five consensus_protocol
kinds of CC 3.3.4 and no other. founder_only is conformant for a
publisher-gated subscription and refused for a community (CC 4.5.12.5).
Subscription-specific admission semantics ride the consensus_protocol choice:

  producer_gated → consensus_protocol = "founder_only" with the
    publisher as sole founder; the publisher authorizes
    each new subscriber
```

**Open subscription (normative).** Anyone MAY subscribe to a publication its publisher marks open. Subscribing is a reader's act: a request to be sent the publication. It seats nobody and writes no membership row ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)).

**Cardinality unified across observer-share and multicast**:

| Cardinality | Per-subscriber crypto | Epoch handling |
|---|---|---|
| **N=1 (observer-share)** | Single `key_grant` ([CC 3.3.2](part_3_the_namespace.md#3.3.2)); no epoch needed (one recipient, one DEK) | No epoch — single grant, single DEK; the grant is never withdrawn; access ends by re-sealing under a fresh key for the remaining recipients ([CC 3.3.2](part_3_the_namespace.md#3.3.2)) |
| **N>1 (multicast)** | Flat per-epoch `key_grant` cascade — one grant per (subscriber, epoch); the stream-epoch DEK seals content O(1), the cascade distributes the 32-byte epoch key O(N)/epoch per [CC 5.1](part_5_transport_substrate.md#5.1) | Per-`(stream_id, epoch)` axis, its epoch the MLS group's stream epoch; epoch rolls on member removal (mandatory), on member addition (the MLS commit) and on time/bytes (optional) per [CC 5.1](part_5_transport_substrate.md#5.1) |

The same Policy M machinery handles both cardinalities — the difference is purely the cascade fan-out factor.

**Composition with `delivery_mode: pull` (default)**:

For `delivery_mode: pull`, subscribers discover via the holding-claim directory at the stream's scope (`custody:ack:v1`, [CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)) per [CC 5.3.2](part_5_transport_substrate.md#5.3.2). Policy M still resolves the community for visibility-filtering (consumer reads `community_id` envelope field, walks the membership, filters out non-member peers from the discovery surface). No fan-out push; no `delivery_ack` emission required (best-effort).

**Composition with `delivery_mode: push`**:

For `delivery_mode: push`, the substrate fans out to `entitled ∧ reachable` per [CC 5.3.3.9](part_5_transport_substrate.md#5.3.3.9) liveness invariant. Entitlement = Policy M membership resolution (durable, signed CEG, replicated, logged); reachability = node-local presence tracker (TTL sec/min, NEVER an attestation, never replicated, never logged). Missed (entitled-but-unreachable) members fall back to pull on reconnect per [CC 5.3.3.9](part_5_transport_substrate.md#5.3.3.9).

**`history_on_join` × Policy M membership additions** — the member is reserved for membership delivery; what a joiner receives is fixed by the tier ([CC 4.4.3.16](#4.4.3.16)):

On a new-member admission via Policy M, the new member's `history_on_join` envelope value is carried and does not change what is delivered. Its two named values:

- `from_join` (default) — a named value with no effect of its own. What a joiner receives is the tier's rule. At community and affiliations a new member is granted the current epoch's key when a minter's roster gains them, and no earlier epoch's. The epoch rotates because of a removal and never because of an admission. That epoch is the minter's **content epoch**. The **stream epoch** of an MLS group is another, which advances on every commit, an add included ([CC 5.1](part_5_transport_substrate.md#5.1)). So content sealed earlier in the epoch the member joins is readable, and nothing from a rotated-past epoch is. At self and family, admission always runs the re-key walk ([CC 4.4.3.16](#4.4.3.16)).
- `full` — no effect on membership delivery: it confers no grant on an earlier epoch, and the tier's rule above governs; on a stream it is the producer's signal that the stream is kept ([CC 5.1](part_5_transport_substrate.md#5.1))

This composes with the [CC 4.4.3.22](#4.4.3.22) removal rule: removed members retain extant `key_grant`s for content they were entitled to during membership; a new member receives what the tier delivers, whatever `history_on_join` carries. The substrate's forward-secrecy posture is uniform across consent, takedown, membership-departure, AND delivery-onboarding surfaces.

#### 4.4.3.11 `composition-8-1-13-6` — Composition with consent + self-collectives

Communities compose with consent and self-collectives cleanly:

- A community member who also runs an agent owns it by an owner-binding, as each node they have claimed; community content reaches each such node whose allow list holds the community, by pull anti-entropy and with no re-emit ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3))
- A community member who is also a subject in `subject_key_ids` of a community-scoped Contribution retains revocation authority per [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 2, at community scope as at family scope ([CC 2.1](part_2_the_grammar.md#2.1))
- A geographic community whose `geographic_constraint` covers a region that overlaps a family's at-home location does NOT cross-contaminate: families are not auto-admitted to communities; communities are not auto-admitted to families. Each membership is explicit, ceremony-shaped, and independent.

#### 4.4.3.12 `affiliations` — The institutional cohort (necessity, not interest) (normative)

This entry sets the rules for an affiliation and for the record it declares. A **community** ([CC 4.4.3.3–4.4.3.11](part_4_composition_governance.md#4.4.3.3)) gathers by *interest*: voluntary, opt-in, no role compels it. An **affiliation** (`cohort_scope: affiliations`) gathers by *necessity*: the work, institution, or office a person belongs to because their role requires it. The discriminator is the single `cohort_scope` value. Affiliations **share the community DEK crypto tier** ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4)) and all the community machinery (DEK cascade, forward secrecy on removal, `consensus_protocol` admission). They add **institutional governance by construction** through one declared config record. Everything in that record is **DECLARED at creation and visible to members on joining**. There are no undeclared institutional powers.

**The assumption each tier carries (normative).** A community is presumed pro-social: its members gather as peers. So the floors of [CC 4.5.13](#4.5.13) and [CC 4.5.4](#4.5.4) (no single vote admits or removes, a named moderator, removal on a harm report by more than one voice) protect them from one another and from one voice. An affiliation carries no such presumption, and the law does not grant it one. It holds other people's data because its work requires it. So the limbs of this record (classification, retention, legal hold, erasure, disclosure, custody, designated officials) bind an affiliation and bind no community, save a community that issues a legal-weight licence class. Such a community takes on the data limbs for it (Who may license, below).

**One member is enough (normative).** An affiliation may have one member, a sole practitioner. Its data limbs bind it from its creation, and it licenses once it can confer a `license` seat (One officer, below). The limbs attach to the record and its subjects, never to a head-count. A statement about an affiliation (a review, a rating, a complaint) is a row about the affiliation, not about a member. Whether it is personal data under a given law, as it may be for a one-member affiliation, is for the operator's counsel. The affiliation never retracts it and contests by reconsideration, and a reader's composition discounts correlated sources ([CC 6.1.2.3](part_6_the_coherence_mathematics.md#6.1.2.3)). Members of an affiliation hold no governance vote unless its charter grants one. The deciding seats are its officers: members seated with `role: officer` ([CC 3.3.4](part_3_the_namespace.md#3.3.4)). The founding record's signers listed with that role are its first officers. A later officer is seated by an appointment that carries the role, by the officers under the declared protocol, with the appointee's own acceptance. Taking the role away is counted as a removal is, and an officer may lay it down by its own row. The body for every counted act of an affiliation is its officers under its declared protocol. The acts are appointment, removal, a record change, dissolution, the conferral and withdrawal of a `license` seat, and an onward acceptance edge. A member with role `member` or none is a subject and no voice.

**The floors bind power over members, not the count of voices (normative).** Appointment is the body's signature under its protocol together with the appointee's own `membership:acceptance`. Those are two consents, as [CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2) already requires. Where an affiliation has exactly one officer, an act against a member (`membership:removal`, quarantine, slash, a takedown of the member's content) counts as a decision only when countersigned by a key outside the officers. That key is the designated official the record names, where that key is not an officer, or a holder of `review` over the body the record's `overseen_by` names. With no `overseen_by`, only the designated official may countersign. Without a countersign the act is held as a proposal in the reconsideration path of [CC 4.5.5](#4.5.5), never as a decision. A countersign row by an eligible outside key that names the act completes it. The acting officer's withdrawal of the act clears it. A withdrawal concurrent with the countersign follows [CC 2.7.7](part_2_the_grammar.md#2.7.7) rule 4. The named-moderator duty of [CC 4.5.4](#4.5.4) is discharged by the designated official. An affiliation of two or more officers decides under its own protocol as a community does, its protocol already carrying the second voice. The model that proves these, with the solo practitioner as its worked world, is the affiliation model, pinned by the register (governance table row `affiliation_member_action`).

**One officer (normative).** While an affiliation has one officer, the admission of a member is its only act that needs no countersign. Every other act the body counts needs the countersign above, and is held until it is countersigned as an act against a member is. Those acts are an act against a member, an officer's appointment or removal, any change of its record, a `license` seat's conferral or withdrawal, an onward acceptance edge, and dissolution. The countersigner for a change of the designated official is the official being replaced or a holder of `review` over the body `overseen_by` names. An officer laying down its own role needs no countersign. A one-officer affiliation whose record names no official and no `overseen_by` admits members and does nothing else. Counts are over persons: two officer keys of one person are one officer.

**The record (normative).** The community record declares its cohort kind in one member, `declared_cohort` (`community` or `affiliations`). One record is one kind, and a key that wants both founds two records. The affiliation's declared config is that record's own members, whose shape the register pins (the affiliation config record). The record MAY carry `overseen_by`, one group id: the body that conferred or oversees the affiliation. The family model states its schema as data ([CC 3.1](part_3_the_namespace.md#3.1)).

**Charter defaults (normative).** An absent `role_term` means the 365-day ceiling applies to every role edge. A charter may lower it and never raise it. The charter enumerates the licence classes the affiliation issues. A `licensure` row in a class the charter does not declare is admitted as a row and honoured by no reader ([CC 4.4.3.34](#4.4.3.34), `licence_class_not_trusted`). The charter is read at read, so a class a later amendment drops stops matching.

**Public face (normative).** An affiliation's existence, its `community_key_id`, its officers' roles and the licence classes its charter declares are Commons-visible. It is a body others need to be able to find and verify, and it carries no pro-social privacy presumption. `cohort_subkind: public` is admissible for an affiliation. An affiliation that is not public carries a federation-scope listing row (`community:listing:v1`, [CC 3.2](part_3_the_namespace.md#3.2)) naming those four things and nothing else. Its members' rows follow the audience rule of its tier, a seat reaching members only. A licence keeps no public default ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)), being a claim about a person scoped per class in the charter.

**Succession and dissolution (normative).** An affiliation's charter names its succession: a successor seat or `dissolves_at`. When its last deciding seat lapses with neither, the affiliation is dissolved at that instant. A community whose last duty holder leaves locks, and its members' count seats one ([CC 4.5.4](#4.5.4)). T7's stall and recovery reach `infrastructure` communities only, and such a community has no root lineage of its own ([CC 3.2](part_3_the_namespace.md#3.2)).

*What dissolution ends.* Dissolution of either kind reads as the `withdraws` of its record at the dissolution instant. It is a verdict of every reader's fold and needs no signer. The DEK rotates no more and no new seat or grant is issued. Existing seats lapse at that instant. Hierarchy edges and grants end with it, as standing under a withdrawn record is gone for every later use ([CC 3.2](part_3_the_namespace.md#3.2) T4).

*What stands after dissolution.* Custody rows and the record itself stand on the record. `community_id`-bearing content stays readable to the holders of its keys and may be re-signed into a new cohort. An issued licence stands, authority having been judged at issuance. It reads `lapsed` from the dissolution instant for every later use, nobody being left to suspend or revoke it.

*A dissolved authority's own edges.* A dissolved authority's own `trust:accepts:v1` edges end with its record. So no reader's walk takes a hop through it from that instant, and a reader whose own edge names it reaches it for nothing onward ([CC 4.4.3.34](#4.4.3.34); the trust-set model's removal theorem is the proof).

There is no merge and no split. A body that merges or splits founds the new record and its members re-sign into it, `community_id` being in the signed bytes.

**Who may license (normative).** Anyone may be an authority under their own key ([CC 4.4.3.19](#4.4.3.19)), a community included. The licence classes an authority issues are its charter's declaration. The declaration is carried on the signed community record beside `declared_cohort` as `licence_classes`, a list of the class names the authority issues under, each with its `legal_weight` stated true or false and absent meaning none declared. So a reader, a fold and a door read the declaration from the record and from nowhere else. A community whose record declares a class with legal weight has taken on the affiliation's duties for it. The data limbs of this record bind the issuer of such a licence whatever its `declared_cohort` says. A row whose emitter resolves to that authority under such a class is an act under a declared legal-weight class in the sense of [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1). Its subject cannot withdraw it. Readers decide whom to honour ([CC 4.4.3.34](#4.4.3.34)).

**The scopes (normative).** `affiliations` sits beside `community`, neither wider nor narrower. So a re-sign between them is a new placement, never a promotion and never the narrowing a placement-touching re-sign may make. The order of widening is `self`, `family`, then `community` and `affiliations` side by side, then `species`, `biosphere` and `federation`.

**Necessity is an axis, not a binary.** A few institutions are *voluntarily entered yet total* (a collective settlement, a religious order). The interest/necessity split is therefore carried by an explicit `membership_basis` field (`{voluntary-total | ascriptive | role-assigned | employment-contract}`), orthogonal to `cohort_scope`. So a body can declare institutional governance without asserting a coercion that does not exist. A group that needs **no** institutional governance is simply a `community`. Affiliation's machinery is never forced on a body with no use for it.

**Mandatory-with-default, not mandatory-to-author (the low-floor guarantee).** The two mandatory limbs, **data-classification** and **retention**, are *mandatory in that a value MUST resolve*, **not** that a steward must hand-author a scheme. The constitution ships a canonical no-op default (a single `internal` class; retention = `rotate-forward` per [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2)/`archive_mode` [CC 3.3](part_3_the_namespace.md#3.3)). It also ships named **`affiliation_archetype` presets** (e.g. `informal_adhoc`, `nonprofit_board`, `healthcare_provider`, `legal_practice`, `gov_body`, `igo`) that pre-fill every field below. A 5-person committee sets one field (`affiliation_archetype: informal_adhoc`) and is served by construction. A regulated giant overrides into the full matrix. The optional limbs (**hierarchy**, **lawful-access/transparency**) are absent until declared and scale up only when needed.

**A. Classification + retention — MANDATORY, default-satisfiable (substrate-enforced).**

- **`classification_scheme`** — an ordered sensitivity lattice (e.g. `Public < Internal < Confidential < Restricted`) plus open-vocab handling tags, **orthogonal to** but *carried on* `content_class` ([CC 3.3](part_3_the_namespace.md#3.3), open vocabulary).
  - The open vocabulary is extended here with institutional values (`phi`, `psychotherapy_notes`, `sud_42cfr2`, `genetic`, `minor_adolescent`, `privileged`, `work_product`, `cui`, `itar`, `ear`, `trade_secret`, `provenance`, `accession`, `culturally_restricted`, `member_economic_standing`, `governance_visible`, …).
  - Each class entry binds: `crypto_tier`, `retention`, `disclosure_bar`, `erasure_exempt`, `external_controller`, and optional `compartment`.
  - Default scheme: one `internal` class.
- **`retention_policy`** — a **per-class** matrix, not one cohort-wide rate.
  - Each class declares a **floor** (`retain_minimum` / `permanent` — *must-NOT-delete-before-N*), a **ceiling** (`delete_after` — GDPR-style delete-by), an optional `minor_age_of_majority_offset`, and `legal_basis`.
  - The default class rides the [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2) monotonic-descent noise floor unchanged (the free zero-config posture).
  - A floor is the **inverse of descent**: it pins a class **above** the noise floor against capacity/aging pressure. It is expressed as a declared modifier *to* the [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2) retirement operator, not a new primitive.
  - `archive_mode: retain` ([CC 3.3](part_3_the_namespace.md#3.3)) is the default whenever any class declares a floor.
- **`legal_hold`** — a descent-**suspending freeze**: `{hold_id, issuer, scope, basis, tamper-evident, indefinite}`. The issuer is an accountable human or a court ([CC 3.2](part_3_the_namespace.md#3.2)). The scope names subjects, records or a compartment.
  - While set it **overrides both** the retention schedule **and** consent-driven descent, pinning named records above the noise floor.
  - `hard_case:legal_hold_set` / `:lifted` / `:violation_attempt` make set, lift, and any deletion-during-hold observable (spoliation is liability).
  - Default: none.
- **`erasure_policy`** — declares which classes are **non-erasable during retention**. The descent a right-to-be-forgotten / N5 signal would force on them is **refused with reason** rather than honored (GDPR Art 17(3)(b) legal obligation, (c) public health, (d) archiving in the public interest). A `withdraws` that [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) admits is still admitted and recorded ([CC 4.4.3.29](#4.4.3.29)), and a row on its kept list is withdrawn by no subject.
  - This is the **declared gate on [CC 6.1.5](part_6_the_coherence_mathematics.md#6.1.5) N5**: absent the gate, N5/withdrawal forces content below the floor; with it, the substrate refuses that descent for a class the operator declares. Whether the law's exception applies is the operator's to establish.
  - Erasure remains the default for unflagged classes (e.g. donor/marketing PII alongside permanent provenance in the same museum).
- **`disclosure_posture`** — `privacy-seeking` (default; whole cohort under the community DEK) **or** `transparency-seeking`.
  - `transparency-seeking` is per-class placement at Commons scope, `cohort_scope: federation`, decided by the record and never by the writer, for legally-public records (FOIA bodies, 501(c)(3) Form 990, published collections, GA/SC documents).
  - It lets one affiliation hold Commons-public and encrypted classes at once.
  - The plaintext bodies at community scope stay the two named at [CC 4.4.3.4](#4.4.3.4).

**B. Compartments + access — OPTIONAL (sub-roster granularity).**

- **`compartments[]`** — named need-to-know sub-cohorts *within* the affiliation, membership ⊆ roster, **each with its own DEK** — the [CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4) epoch-DEK cascade applied recursively (*a compartment is a stream a subset of members subscribe to*).
  - Each carries explicit **per-member EXCLUSIONS** (deny-list) so a member high in the hierarchy can be cryptographically walled out (ethical walls / conflict screens; NAGPRA culturally-restricted records gated to external tribal designees and hidden **even from ordinary members**). The flat all-members-read DEK cannot express this.
  - This is **the same machinery at finer scope**, not a new primitive.
- **`member_attributes`** — per-member `{nationality/us_person, clearance, credential + expiry, …}` consumed by compartment gating: deemed-export (ITAR/EAR exclude foreign-person members), MAC clearance (a Confidential-cleared member MUST NOT decrypt Secret), credential-expiry auto-descope (lapsed clinical license → automatic exclusion).
- **`access_control_model`** — `roster-wide` (default; the DEK cascade) | `rbac` (role→(class,compartment)) | `minimum-necessary` (treatment-/matter-relationship binding + audited **break-the-glass**). Under `minimum-necessary` a read reaches only the records a declared relationship covers, and every break-the-glass read is logged; `rbac` with `compartments[]` expresses an information barrier between roles.
- **`data_subject_access_grant`** — a scoped read+portability path for a **non-member** data subject (patient, client, student) over **their own** records, **without conferring membership** (Cures Act, GDPR Art 15, FERPA rights-transfer-on-enrollment).
  - The grant authorises a member node to decrypt and serve the subject's own records to the subject over a session, and to hand over an export.
  - The subject's node never holds community bytes or holding claims, because holding claims never reach a non-member ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)).
  - Resolves the "the subject owns the data but is outside the roster" gap.
  - Default: none.
- **`archive_custody`** — an institutional archive-key **custodian/escrow** role holding per-epoch archive keys **decoupled from the live roster**, so `permanent`/`retain` records survive member turnover.
  - Resolves the forward-secrecy-vs-permanence collision ([CC 4.4.3.5](part_4_composition_governance.md#4.4.3.5) DEK rotation on removal would otherwise render a treaty-inviolable permanent archive unreadable).
  - Rides the key-grant/escrow cascade.
  - Default: none.
- **`chain_of_custody`** — an append-only, **gap-marked** provenance chain per accessioned object / matter / lot (museum provenance with the legally-significant 1933–45 gap; product-liability lot traceability). Rides `supersedes` + holding claims. Default: none.

**C. Hierarchy + designated officials — OPTIONAL.**

- **`hierarchy`** — reporting/authority roles over `delegates_to` ([CC 2.4.1](part_2_the_grammar.md#2.4.1)), generalising the duty seats of [CC 4.5.4](#4.5.4).
  - **Requires** term-bound authority: every role edge, and every edge carrying an issuance or moderation scope, carries `delegation_valid_until`.
  - **The ceiling is constitutional — at most 365 days (365 × 86 400 s) after `delegation_valid_from` — and the term itself is a charter parameter** (`role_term`, integer days, 1..=365, resolved through the `community_id` the edge carries, [CC 2.1](part_2_the_grammar.md#2.1)). So a small affiliation may choose ninety days.
  - Renewal is only a fresh conferral.
  - An edge with no term, or a term past the 365-day ceiling, is refused `delegation_term_required`; one within the ceiling but past the charter's `role_term` concludes nothing, since that reads another row ([CC 2.7.3](part_2_the_grammar.md#2.7.3)).
  - A lapsed `moderate` edge is a moderator lapse under [CC 4.5.4](#4.5.4). When it leaves the room with no duty holder, the room locks and elects ([CC 4.5.13](#4.5.13)), read-only until a moderator is seated.
  - Membership is the roster itself, not an edge, so when every admin's term lapses the officers' count re-confers (the body of every counted act of an affiliation, above).
  - The owner-binding is out of scope (it defines the `self` boundary; [CC 3.2](part_3_the_namespace.md#3.2) governs its lapse).
  - `hierarchy` supports **multi-parent DAG** roles (a grad student under PI + chair + registrar at once), a **configurable depth cap** (> the [CC 4.1.1](part_4_composition_governance.md#4.1.1) default-5 for deep secretariats), and **per-compartment/per-matter** roles (responsible attorney, conflicts counsel, PI).
  - Authority roots in **accountable humans** ([CC 3.2](part_3_the_namespace.md#3.2)) **or**, for a collective principal (member-state assembly, kibbutz *asefa*), in the **`consensus_protocol` body** — no single human sovereign required.
  - An `independent_branch` flag marks oversight bodies (OIOS, Ethics, IG) **exempt from the chain's read/control authority**, and `hierarchy` may **nest federated sub-affiliations** (autonomous specialized agencies).
  - Default: flat.
- **`designated_officials`** — named accountable-human roots gating specific operations (Privacy + Security Officer / Controller-DPO where the party is the controller per [CC 8.8.7](part_8_appendices.md#8.8.7) Annex I; Records Officer; FOIA Officer; Original Classification Authority; archive custodian; conflicts counsel).
  - The field is OPTIONAL at every scale. Where a regime requires an official, the archetype preset names the role, and a preset for a body with none names none.
  - Default: none.

**D. Lawful-access, transparency, accountability — OPTIONAL, NEVER covert.**

- **`lawful_access`** — DECLARED, scope-bounded **to the declaring affiliation only**, always logged as `hard_case:*`, transparency-reportable, and **NEVER a covert backdoor** — it does not touch anonymity-by-default ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)) or no-client-side-scanning ([CC 4.5.7](part_4_composition_governance.md#4.5.7)) anywhere else.
  - Each authority declares a **type**, a `statutory_basis`, a **per-authority `transparency_mode`**, and optional **carve-out compartments** lawful access cannot reach (NIH Certificate-of-Confidentiality research, IRB, attorney-client privilege, academic-freedom).
  - The type is `surveillance/interception` | `records_production` (subpoena/discovery) | `regulator_inspection` (named auditor: DDTC/BIS/OSHA/Registrar) | `mandated_reporting` (scheduled outbound: communicable-disease, vital stats).
  - The `transparency_mode` is `{immediate | delayed | aggregate_banded | sealed_cleared_audit}`.
  - `aggregate_banded` reports counts in bands on a schedule rather than each access as it occurs. `delayed` reports after a stated interval. `sealed_cleared_audit` reports to a named auditor only.
  - A `lawful_access` of `none/immune`, in place of the authorities, expresses **resistance-to / immunity-from** access as a first-class posture (privilege assertion via external judicial review; privileges-and-immunities of an IGO).
  - Default: OFF.
- **`transparency_obligations[]`** — affirmative **proactive-disclosure** duties (FOIA reading-room, IRS Form 990 public inspection, NAGPRA inventories → NPS), **DECOUPLED** from `lawful_access` — transparency here is a *duty to publish*, not an *access concession*. Default: none.
- **`disclosure_accounting`** — a **per-data-subject** disclosure ledger (HIPAA, 45 CFR 164.528), retrievable **by that subject**, distinct from the aggregate transparency report. Default: none.
- **`breach_notification`** — detection→notify config tied to DEK / unauthorized-access compromise: SLA and notifier identity (e.g. the three notices of 45 CFR §§ 164.404, 164.406 and 164.408: to individuals, to the media and to HHS). Default: none.
- **`processor_chain` / `baa`** — declared sub-processors and **affiliation-to-affiliation** sharing/referral boundary, with `marking_binds_to_record` so a class's classification + export marking + retention obligation **travel across the cohort boundary** (OEM→Tier-1 supply chain; HIE referral). Default: none.

**Minors.** Where records bear minor `subject_key_ids`, set **`minor_data_handling`**. Such records REQUIRE a **live guardian consent chain**. The chain is designed to support an operator's parental-consent duties, such as those of COPPA (15 USC §6502) and FERPA (20 USC §1232g), mapped in the Annex I rows ([CC 8.8.7](part_8_appendices.md#8.8.7)). The chain is the guardian's live steward-binding `delegates_to(guardian → minor)` under the **guardianship rule** ([CC 3.4.13](part_3_the_namespace.md#3.4.13)). For a minor holding no key it is the rule-3 proxy `delegates_to(minor_canonical_hash → guardian_key, scope: [consent_revocation])` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). This is **minor-as-data-subject** (guardian consent over records about a child), distinct from **minor-as-member** (the operating-identity stewardship clause). Both ride `delegates_to` with no new primitive. Note FERPA rights **transfer to the student at age 18 or on attending a postsecondary institution** (20 USC §1232g(d)) — model the institution as records **custodian** with the subject retaining rights (`external_controller` + `data_subject_access_grant`), not as parent→minor guardianship.

**Lifecycle.** **`dissolves_at` / `sunset`** gives ephemeral institutions a first-class auto-wind-down (a holiday committee dissolves after the event), so a casual group leaves no zombie cohort; what stands after dissolution is stated above. **`internal_normative_regime`** optionally references bylaws or a religious community's order — an internal normative order that is neither external statute nor corporate hierarchy.

**Regulatory anchoring.** `regulatory_profile` and `jurisdiction[]` are **open lists** (not a closed HIPAA/SOX/FISA enum). Values load the relevant **Annex I §3.2 sector overlay** and **Annex C cross-walk** ([CC 8.8.3](part_8_appendices.md#8.8.3) / [CC 8.8.7](part_8_appendices.md#8.8.7)) and supply defaults. They equally admit `self-regulated/cooperative-light` (kibbutz under a Registrar) and `treaty / customary-IL / privileges-and-immunities` (IGO, largely exempt from the national statutes Annex I enumerates). The Controller rule of [CC 8.8.7](part_8_appendices.md#8.8.7), the party that determines the purposes and means of the processing, selects the accountable authority.

**Instantiation — smallest vs largest, same fields:**

| Field | Holiday-party committee (`informal_adhoc`) | UN / IGO (`igo`) |
|---|---|---|
| `membership_basis` | `role-assigned` (workplace); a purely-social one needs no affiliation → plain `community` | `employment-contract` + `ascriptive` (member-state principal) |
| `regulatory_profile` | `[]` (none) | `["P&I-Convention-1946-Art.II§4","UN-PDP-2018","ST/SGB/2007/6"]` |
| `classification_scheme` | default single `internal` | `Unclassified < Confidential < Strictly-Confidential` + caveats |
| `retention_policy` | `rotate-forward` (noise-floor default) | per-series: `permanent` (archival) + scheduled (ARMS) + floors |
| `legal_hold` | — | litigation-hold freeze, role-gated lift |
| `disclosure_posture` | `privacy-seeking` | mixed: `transparency-seeking` for GA/SC docs, encrypted for ops |
| `compartments[]` | — | peacekeeping / OIOS / source-protected, member-excluding |
| `archive_custody` | — | institutional custodian decoupled from rotating staff |
| `hierarchy` | omitted (flat) | deep DAG, collective-`consensus_protocol` root, `independent_branch` oversight, nested agencies |
| `lawful_access` | omitted | `none/immune` (inviolable archives) |
| `transparency_obligations[]` | — | affirmative publication of designated classes |
| `dissolves_at` | event date + short TTL | — (perpetual) |

The regulated middle (hospital, law firm, university, manufacturer, government body, museum, PTA) instantiates the *same* fields at intermediate settings. A solo clinic resolves the whole matrix from `affiliation_archetype: healthcare_provider` + `regulatory_profile: ["HIPAA"]`. A hospital overrides into per-class floors, compartments, disclosure accounting, breach notification, and BAA chain.

**Why this is still 1+4** (the primitive set of [CC 1.7](part_1_foundation.md#1.7) / [CC 2.4](part_2_the_grammar.md#2.4))**.** One `cohort_scope` value (`affiliations`) + one declared config record riding existing machinery:

- classification on `content_class` (open vocab, [CC 3.3](part_3_the_namespace.md#3.3));
- retention floors/holds/erasure-gates as declared modifiers to the [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2) retirement operator and the [CC 6.1.5](part_6_the_coherence_mathematics.md#6.1.5) N5 rule;
- compartments + archive custody as the [CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4) DEK / key-grant cascade at sub-roster granularity;
- hierarchy + designated officials on `delegates_to` ([CC 2.4.1](part_2_the_grammar.md#2.4.1)) and `consensus_protocol`;
- lawful-access/transparency as `hard_case:*` events;
- minor handling on the guardianship `delegates_to` rule.

The mandatory limbs default to a no-op so the floor stays low. The optional limbs stay absent until declared so the ceiling stays high. No new structural primitive.

#### 4.4.3.13 `policy` — Policy H — Tiered-Scope Composition

Per the node's three-tier interface model. Three feed-shape composition idioms that read attestations by `cohort_scope`:

| Feed | `cohort_scope` filter | Trust composition |
|---|---|---|
| **local_feed** | `self` only; steward-filtered | self-attested only; no peer weighting; consumer's own attestation graph subset |
| **community_feed** | `{family, community, affiliations}` | cohort-weighted; expertise WITHIN cohort matters; cross-cohort attestations downweighted unless explicitly invited |
| **global_feed** | `{species, biosphere, federation}` | full federation expertise weighting; fact-checkers (`encyclopedia:*` editors, `news:*` fact-check attestations) carry weight; [CC 4.4.1](#4.4.1) Frickerian discipline applied |

**Composition with [CC 3.3](part_3_the_namespace.md#3.3) sub_kinds**: each `external_content` sub_kind (`encyclopedia_article`, `news_article`, `accord_data`, `local_data`) composes naturally across these tiers because all four use the same envelope shape. A `local_data` Contribution starts at `cohort_scope: self` and SHOULD only appear in `local_feed`; promotion to community/global widens `cohort_scope` via the `supersedes` structural primitive (see CC 4.4.3.14 below).

**A feed is weighted by the reader's own rows (normative).** A feed is composed across the rooms and publishers a reader reads ([CC 3.2](part_3_the_namespace.md#3.2)). A reader weights what it is shown by its own rows. A weight is the reader's own `regard:{subject_kind}` row at `cohort_scope: self`: more or less of one subject relative to the rest ([CC 3.1.9.3](part_3_the_namespace.md#3.1.9.3)). Its subject is a person's key, a room, a publisher, a topic, a content kind, a content class or a rating ([CC 3.3.11](part_3_the_namespace.md#3.3.11), [CC 3.3.12](part_3_the_namespace.md#3.3.12), [CC 3.3.13](part_3_the_namespace.md#3.3.13)). A weight changes no row, no roster and no standing, as a mute does ([CC 4.5.5](#4.5.5)). A `regard` row confers no standing, is no count and is never a ranking by itself. A reader shares a filter by placing those rows in a wider audience by `supersedes` ([CC 4.4.3.14](#4.4.3.14)). Another reader adopts it by a `curation` edge, and its weights then compose within the walk and its cap ([CC 4.4.3.34](#4.4.3.34)). The signals a feed reads are those its rows carry: author, room, kind, class, rating, topic relations, the item's own instant, and the votes and labels of keys in the reader's trust set. The order a node computes from them is that node's own consumer policy, and no rule of this document fixes it ([CC 4.5.5](#4.5.5)). Limits are not weights. An age-rating gate ([CC 3.4.11](part_3_the_namespace.md#3.4.11), [CC 4.4.3.36](#4.4.3.36)) and the check at a publication seam ([CC 4.5.7](#4.5.7)) apply before any weight, and no weight raises them.

#### 4.4.3.14 `supersedes` — Promotion via `supersedes` (worked pattern)

A Contribution's `cohort_scope` MAY be widened (promoted) by emitting a `supersedes` against the prior attestation. The widening is a placement in the wider audience and never a competing successor: the narrower row stays live in its own audience ([CC 3.5.1](part_3_the_namespace.md#3.5.1), [CC 3.2](part_3_the_namespace.md#3.2)). The widening row carries:

- `refs.target` = the prior attestation's row id ([CC 2.6.1.3](part_2_the_grammar.md#2.6.1.3))
- `differs_in: ["cohort_scope", "sub_kind?"]` — naming what changed
- the new payload reuses the prior `content_sha256` (no body re-upload)
- new `cohort_scope` is wider (e.g., `self` → `community` or `community` → `federation`)
- optionally morph `sub_kind` (e.g., `local_data` → `encyclopedia_article` for "promote my private note to a published encyclopedia entry")

This pattern is wire-format-clean: it re-uses the structural primitive `supersedes` rather than introducing a `promote` primitive. The chain is walkable through each row's `refs.target`, so the promotion lineage is preserved.

#### 4.4.3.15 `family-policy` — Policy L — Self/family membership composition

Per [CC 3.3.6](part_3_the_namespace.md#3.3.6) `identity_occurrence` + [CC 3.3.4](part_3_the_namespace.md#3.3.4) `family` + [CC 5.2](part_5_transport_substrate.md#5.2) structural-invisibility. Composition pattern for resolving the **current membership set** of an identity's self-collective OR a family, gating the at-rest encryption flow that wraps DEKs to admitted members.

Reads as: "for any `cohort_scope: self | family` Contribution, the substrate computes the current member set by walking the latest `identity_occurrence` / `family` Contributions and resolves which keys MUST receive a `key_grant` wrap of the content DEK."

#### 4.4.3.16 `cascade` — Key-grant cascade (the at-rest encryption flow)

At every sealed write the substrate wraps the content's DEK to every current recipient occurrence and emits one `key_grant` row per wrap. In a private room ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)) the recipients are the room keys of the seated voices, each wrap row is signed under the writer's room key, and the wraps carry the bindings. Each row is addressed to the voice and names its key in `recipient_key` ([CC 3.3.2](part_3_the_namespace.md#3.3.2)). A newcomer is caught up by a **re-key walk** over the extant content. For every at-rest blob the cohort already holds grants on, the substrate recovers each per-write DEK from its own retention, wraps it to the newcomer's occurrences and writes the grant rows. The walk covers every earlier DEK, not only the current one. A newcomer without usable content-KEM keys is excluded fail-secure (`hard_case:recipient_excluded`), never granted. The trigger is the admission. For a new `identity_occurrence` of a self the walk runs automatically at login (a device whose binding or keys arrive later is caught by the receive doors). For a `family` member each blob owner's substrate runs the walk over its own blobs after the member is admitted, because a key grant is sealer-only ([CC 3.1.3](part_3_the_namespace.md#3.1.3)). Sealer-only means that its signer speaks for the blob's owner, in person or under a `grant`-scoped delegation. The rows are written by the walk and delivered to the newcomer's node on the next grant emission (at boot, on demand, and at every sealed write). At community and affiliations there is no walk for a new member. A new member at those scopes is granted the current epoch's key when a minter's roster gains them, with no content write, and no earlier epoch's. Where a rotation is due, the minter rotates at that instant and wraps the new epoch to every current member. A rotation is due at a minter when its current epoch key was wrapped to a device that is not entitled at the minter's head, or when a scheduled rotation has fallen due. A minter with nothing due mints nothing: one that has wrapped no key to a departed device owes no rotation, and mints at its first sealed write. A member's new device at those scopes is granted every epoch that member's other devices already hold, by the minter's receive doors and sweep. Those are new rows of the same mint, each naming the new device's key in `recipient_key`. No epoch is wrapped again to a key that already holds it. Only the minter grants its own epochs. A forward ([CC 3.3.2](part_3_the_namespace.md#3.3.2)) is no exception: it is a holder's wrap to another key of its own voice, and it grants no epoch to another voice. A minter's current epoch key is that of its greatest epoch of which the minter, or an entitled key, signed a row. Removal rotates the epoch; admission does not. Removal is never retroactive at any scope: past grants stay, and a removed member receives nothing new ([CC 4.4.3.22](#4.4.3.22), [CC 2.7.8](part_2_the_grammar.md#2.7.8)). The grants a newcomer receives:

```
on_member_added(scope_target, new_member_key):
  // self | family only: at community and affiliations there is no walk (above)
  for each blob B this node sealed (it holds the plaintext DEK) under scope_target, still admitted:
    for each current occurrence O of new_member_key's identity:
      emit key_grant {
        wrap_algorithm: x25519_mlkem768_aes256_gcm_hkdf_sha256, // v2, see the PQC note
        attested_key_id: new_member_key, // the voice
        recipient_key: O,
        content_sha256: B.sha256,
        axis: content, // a grant names its recipient (attested_key_id) and its axis; it carries no scope
        wrapped_dek: wrap(B.dek, O.pubkey),
      }
```

**PQC at rest — `wrap_algorithm: v2` MANDATORY (normative).** The self/family at-rest DEK MUST be wrapped with **`wrap_algorithm: v2` = `x25519_mlkem768_aes256_gcm_hkdf_sha256`** (hybrid X25519+ML-KEM-768; the [CC 3.3.2](part_3_the_namespace.md#3.3.2) variant `X25519MlKem768Aes256GcmHkdfSha256`), **never v1** (X25519-only). Self/family content is the user's most private and longest-lived data (memory, photos, identity, the [CC 4.4.3.19](#4.4.3.19) Self DEK) — a classical-only KEM is a harvest-now-decrypt-later exposure, the identical mandate as the streaming epoch DEK ([CC 5.1](part_5_transport_substrate.md#5.1)). The AES-256-GCM content seal is symmetric (PQC-safe); the wrap signature is the composite signature of [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7). A Consumer MUST reject a self/family at-rest grant carrying `wrap_algorithm: v1`.

The cascade is the wire-format primitive for the "I got a new phone and want my feed history" + "I added Carol to the household for a week" flows.

#### 4.4.3.17 `admission-membership` — Membership-change admission per consensus_protocol

A proposed membership change (addition OR removal) is a **new version of the roster record** ([CC 3.2](part_3_the_namespace.md#3.2) T6), admitted under the group's quorum and chained by `prev_head_digest`. The new version covers the roster rows (widenings, revocations, resignations) that ride their own planes. A membership change is never a single-signer `supersedes` Contribution, which a rule-1 or rule-2 `withdraws` could retire without the quorum. Substrate admission gate evaluates the CURRENT family's `consensus_protocol` against the signatures on the proposal. For every key the change **adds**, the gate evaluates as well that key's own signed acceptance of that proposal ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2); nobody joins without their own consent, under any protocol):

```
admit_family_change(F, proposed: family_record):
  current = resolve_family(F, now, at: proposed.refs.head)   // the head the row names (CC 2.7.4)
  protocol = (the group record of F at proposed.refs.head).consensus_protocol
  signatures = collect_signatures_on(proposed)

  match protocol:
    "founder_only":
      group_ok = any sig from m in current whose role in that group record is "founder"
    "unanimous":
      if proposed removes a member T:   // CC 3.1.3.2
        group_ok = every m in current, m ≠ T, has signed
                   AND count(those signers) > len(current) / 2
      else:
        group_ok = every m.key_id in current has signed
    "majority":
      group_ok = count(sig from m in current) > len(current) / 2
    "quorum:M/N":
      group_ok = count(sig from m in current) >= M // M is ABSOLUTE and binds at every roster size — see CC 4.4.3.18
    "weighted:{rubric}":
      group_ok = sum(weight(m) for m in current who signed) >= threshold  // whole numbers on the signed record
  admit = group_ok

  // CC 3.1.3.2: a protocol arm above admits the GROUP's side only;
  // a supersede never adds, and on a widening every NEW member K needs K's own acceptance
  for each NEW member K in proposed.members (not in current):
    if not acceptance_admits(K, F, proposed.role_of(K), proposed.signed_at):
      admit = false

  if admit:
    emit hard_case:family_membership_change:{F}
    trigger the CC 4.4.3.16 key_grant cascade
  else if not group_ok:
    // short by signatures: held, never refused (CC 3.3.4)
    hold the event's voices for the group's hold window
  else:
    // these checks read other rows: held, and concludes nothing (CC 2.7.3)
    emit hard_case:family_consensus_protocol_violation:{F}; conclude nothing
```

**Consensus-protocol amendment** (changing `consensus_protocol` itself on a non-entrenched family) rides the SAME admission rule on the proposed amendment Contribution — meta-amendment shape parallel to [CC 4.5.1.2](part_4_composition_governance.md#4.5.1.2). On an entrenched family (`consensus_protocol_entrenched == true`) an amendment concludes nothing; replacement requires the out-of-band ceremony documented per family (for HUMANITY_ACCORD see [CC 4.2.1](part_4_composition_governance.md#4.2.1)).

#### 4.4.3.18 `quorum-absolute` — `quorum:M/N` is absolute-M (normative)

The `M` in `quorum:M/N` is an **absolute signature count**, NOT a fraction that rebases with roster size. A `quorum:2/3` collective that grows to 5 members still admits at **2** signatures; the `N` is documentary (records the roster size at protocol-adoption time) and is NOT recomputed against the live roster. In an `infrastructure` community `N` is the founder count and `M` is ⌊N/2⌋ + 1 ([CC 3.2](part_3_the_namespace.md#3.2)). The ceremony gate requires a deterministic, operator-independent reading, so absolute-`M` is pinned.

**Rationale**: absolute-`M` is the simpler invariant (the gate is a pure `count >= M` with no live-roster division). A quorum that grows with the roster is `majority`, which counts against the live roster. Collectives that want that therefore declare `majority`, not `quorum:` — keeping `quorum:M/N` unambiguous.

This rule applies identically to `community` admission ([CC 4.4.3.6](#4.4.3.6)) — the `quorum:M/N` arm there is the same absolute-`M` reading.

**`M` binds whenever it is declared (normative).** Under the room's declared protocol, a roster smaller than `M` concludes no counted act, at its founding or after it shrinks. A key the act seats is no voice of its count ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A room starts with `M` or more members by its founding record, which seats each listed member who signed it, with no count ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)). The invitation path of [CC 4.5.13](#4.5.13) (`community_invite`) is counted under its own row and reads no `M`. Only an `infrastructure` community is held to `N ≥ M + 1` at its founding ([CC 3.2](part_3_the_namespace.md#3.2) T7). **Absolute-`M` and the liveness margin are different rules.** Absolute-`M` fixes how the gate *counts*. Absolute-`M` says nothing about how many signers have to remain for the gate to stay operable. Under absolute-`M` a `quorum:2/3` founder set that loses one member is one veto from a stall. For `infrastructure` communities, [CC 3.2](part_3_the_namespace.md#3.2) T7 layers a **founding and fold constraint** on top (live at `≥ M + 1` active founders, stalled and declared at `≤ M`, founded at `N ≥ M + 1`). T7 layers it without rebasing `M`: the count stays absolute, the margin is what is watched. Ordinary rooms are untouched by T7. T7 is a rule for an `infrastructure` room's own roster and is no leg of a root's standing. A root's liveness is its bundle's holders under [CC 4.2.6](#4.2.6): a halt fires on one holder's row, and a roster change counts at a strict majority of the predecessor's live holders ([CC 4.2.3](#4.2.3)).

#### 4.4.3.19 `cohort` — The "Self at login" — app + agent co-self + partnered delegation (normative composition)

This entry says how one key hands a bounded authority to another: what a `delegates_to` row carries at login, which scopes it names, which of them admission enforces and how the authority ends. It states the rule on the canonical user-identity composition. A person's **app** (the app's local key) is an occurrence of their user identity. Their **agent** has its own identity, which the person owns by an owner-binding ([CC 3.2](part_3_the_namespace.md#3.2)), and is never an occurrence of theirs. Both receive the **Self DEK** cascade, a fresh DEK for each write ([CC 4.4.3.16](#4.4.3.16)): the app as an occurrence, the agent by ownership. The agent's share buys reading only, and only of what the allow list of its node provides ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). It signs no item of the person's queue ([CC 4.5.13](#4.5.13)) and runs no path of the self-roster door ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)). At login the agent is **partnered + delegated** to act on the user's behalf on the network, under its own key. **No new structural primitive** is added: the Self at login composes `identity_occurrence` + the owner-binding + Policy L + the `consent:partnership_grant` / `consent:partnership_accept` pair + `delegates_to` + `identity_type`-set + `transport_destination`. Every implementation follows this shape, so a "Self" is identical everywhere.

**The Self (membership).** One **user `identity_key`**: a composite ML-DSA-65 with Ed25519 key ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)), hardware-rooted ([CC 4.2.2](part_4_composition_governance.md#4.2.2); WebAuthn/passkey is the *presence/unlock factor*, not the key), with `identity_type ⊇ {user}`. It is `⊇ {user, wise_authority}` when the user is also a WA ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1) set-membership; one key, two roles). Its occurrence ([CC 3.3.6](part_3_the_namespace.md#3.3.6)) is the **app** (`device_class: phone|laptop`), admitted at login through the self-roster door ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)). The **agent** is the user's own by its owner-binding; its own occurrence binds the agent's identity, `device_class: agent`. The owner may exclude it from `self` by its node's allow list ([CC 3.3.7](part_3_the_namespace.md#3.3.7)). Both receive the **Self DEK** via the [CC 4.4.3.16](#4.4.3.16) Policy-L cascade — every `cohort_scope: self` Contribution's DEK wraps to both, so **the app and the agent decrypt the same Self content** (memory / config / consent / identity). That shared cascade *is* the "single Self key." What an agent keeps in several places is content of that cascade ([CC 3.3.6](part_3_the_namespace.md#3.3.6)).

**Two layers — and they are independently revocable (the load-bearing distinction):**

| Layer | Mechanism | Buys | Revoked by |
|---|---|---|---|
| **Co-self** (visibility) | ownership (the owner-binding) + Policy-L Self DEK | the agent can *read/manage the user's Self* (decrypts self-content) | the owner excludes it from `self` by the allow list, or ends the owner-binding → no further grants to it; what it holds stays ([CC 4.4.3.22](#4.4.3.22)) |
| **Agency** (act-on-behalf) | the `consent:partnership_grant` / `consent:partnership_accept` pair + scoped `delegates_to` | the agent may *act on the user's behalf on the network*, under its own key (send/receive, presence, sub-delegate) | `withdraws` the delegation → agency ends, **co-self unaffected** |

A user MAY grant a device co-self while revoking its network agency, or vice-versa, without disturbing the other. A device granted co-self manages the user's data locally.

**Agency at login (the partnering + delegation).**
1. **Partnering** — the user emits `consent:partnership_grant` and the agent emits `consent:partnership_accept` under one `bilateral_pair_id` ([CC 4.4.3.28](#4.4.3.28) PARTNERED); the bilateral pair is the persistent, auditable relationship. What the pair is, and how each half is withdrawn, is the paragraph **The pair is a data-management record, not a veto** below.
2. **Delegation** — the user identity emits `delegates_to` against the **agent's key**. The agent's acts under it are its own rows under its own `iss`, never the user's. The row carries `scope` drawn from the canonical act-on-behalf kinds below, `delegation_purpose: "act_as_user"` and a bounded `delegation_valid_until`. Sub-delegation works because `delegates_to` chains.
3. **This grant is FEDERATION-tier ([CC 5.3.2.7](part_5_transport_substrate.md#5.3.2.7)), not local.** *Other peers MUST verify the agent's authority before honoring its messages/presence*, so the partnering+delegation is signed + promoted at login. **Promotion is the "app shows up on the network" moment.** The agent's own self-content stays local-tier; only the act-on-behalf authorization federates. An agent that runs in several places keeps at `self` what all of them read ([CC 3.3.6](part_3_the_namespace.md#3.3.6)).

**The pair is a data-management record, not a veto.** The grant half is the user's choice of what the agent may retain and learn from (the `consent:stream:*` kinds of [CC 3.3.1](part_3_the_namespace.md#3.3.1)). The accept half is the agent occurrence's signature under the owner-binding, emitted when the user claims the node and whenever the user changes stream. An agent has no veto over its steward's data choices ([CC 1.13.2](part_1_foundation.md#1.13.2)): the accept half carries the binding, not a say in the stream. For a user who is not the agent's steward, whether this agent retains that person under `partnered` is the **steward's decision**. The agent defers the request to its steward through Wisdom-Based Deferral ([CC 1.9](part_1_foundation.md#1.9)) and emits the accept half on the steward's answer. The deferral system carries the question; the agent decides nothing of its own. Either half may be withdrawn by its signer's `withdraws`, because consent is revocability and the halves are independent grants. The user's withdrawal is the stream change of [CC 3.3.1](part_3_the_namespace.md#3.3.1) (identity severed at once, learned material decays over the protocol's stages). The agent occurrence's withdrawal ends the binding and enters the objection path of the retirement machine ([CC 7.5](part_7_lifecycle_stewardship.md#7.5)): it is leaving, never a veto over the steward's data choices, which stand for every stream the steward keeps.

**Canonical `scope` kinds for act-on-behalf**:

| scope | grants the agent |
|---|---|
| `act_on_behalf` | umbrella: emit Contributions AS the user |
| `message_io` | send + receive directed messages on the user's behalf |
| `network_presence` | announce/resolve the user's `transport_destination` ([CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2)) — be reachable AS the user |
| `sub_delegation` | issue further `delegates_to` within the granted scope (depth-capped) |

**Moderation duties — `moderate` / `takedown` / `review`.** Moderation is a delegable *duty*, not a platform- or fabric-assigned role ([CC 4.5.5](part_4_composition_governance.md#4.5.5)). Every kind in the table below counts only on a live chain bearing its scope, mirroring `consent_revocation` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 3). Unlike them, the act-on-behalf kinds above are *recommended*.

| scope | authorizes the delegate to emit, on the delegator's behalf | shipped primitive |
|---|---|---|
| `moderate` | a `moderation:{allegation_type}` ModerationEvent + the report→`scores` path + `age_assurance:*`/`content_class:*` gates | [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) / [CC 4.4.3.36](part_4_composition_governance.md#4.4.3.36) |
| `takedown` | a `takedown_notice` (incl. the CC 4.5.3 immediate-removal fast-path) | [CC 3.3.2](part_3_the_namespace.md#3.3.2) / [CC 4.5.3](part_4_composition_governance.md#4.5.3) |
| `review` | a `reconsideration:{grounds}` appeal / review | [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) |
| `slash` | a `slashing:{outcome}` verdict or a `quarantine:{state}` marker | [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) |
| `detect:{list id}` | a detection against the list named, signed by a node's room key in a private room, on a seat that room's duty holders confer; a scope and no declared duty. Outside a private room a detector signs under `infra:detect` ([CC 3.4.8](part_3_the_namespace.md#3.4.8)). | [CC 4.5.7](#4.5.7) |
| `resolve_deferral` | a `deferral:response:{outcome}` to the delegator's own deferrals or its agent's; `resolve_deferral:{domain}` narrows the seat to one domain | [CC 4.3](#4.3) / [CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4) |
| `assure:age` | an `age_assurance:{level}:{band}:{version}` attestation about a subject other than the holder. A person or an institution holds it; it is not an `infra:*` scope | [CC 3.4.11](part_3_the_namespace.md#3.4.11) / [CC 3.4.7](part_3_the_namespace.md#3.4.7) |
| `assure:capacity` | a `capacity_assurance:*` attestation about a subject other than the holder, who is also not the proposed steward. A person or an institution holds it; it is not an `infra:*` scope | [CC 3.4.12](part_3_the_namespace.md#3.4.12) / [CC 3.4.7](part_3_the_namespace.md#3.4.7) |
| `license` | a `licensure:{authority_id}` / `attestation:license_validity` attestation, **on behalf of a delegator that itself holds licence authority** by quorum ([CC 3.3.9](part_3_the_namespace.md#3.3.9)). The scope conveys the right to *issue*, never the authority itself: a licence does not chain ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). Anyone may be an authority under their own key, the fold keys on emitter-resolves-to-authority, and the one refusal a `license`-scoped issuance meets is stated there. | [CC 3.1.2](part_3_the_namespace.md#3.1.2) / [CC 3.1.1](part_3_the_namespace.md#3.1.1) |
| `grant` | a `key_grant` ([CC 3.3.2](part_3_the_namespace.md#3.3.2)) or a `consent:scope:*` grant over assets the delegator **owns or stewards, or holds a `grant`-scoped delegation over**. It is bounded by that authority, never by what the delegator can wrap. Every recipient can wrap the DEK it unwrapped, and a grant issued on possession alone concludes nothing ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). | [CC 3.3.2](part_3_the_namespace.md#3.3.2) / [CC 3.3.5](part_3_the_namespace.md#3.3.5) |

**Enforced-admission rule (normative — extended to `license` / `grant` per [CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)):** the same admission test binds every scope in the table above, including `license` and `grant`. An issuance whose delegator does not itself hold the underlying authority **concludes nothing**, and is not merely unweighted; where the authority row is not held, it waits for that row ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). For `license`, the delegator MUST hold licence authority for that `authority_id`. For `grant`, the delegator MUST own or steward the asset, or hold a `grant`-scoped delegation over it. Possession of its key is not enough. A moderation action above counts **iff** its `attesting_key_id` is the delegator itself **or** sits on a live `delegates_to` chain bearing the matching scope from the delegator (the entity holding the duty over the target content/scope). **Otherwise it concludes nothing.** The full test is [CC 4.5.5](part_4_composition_governance.md#4.5.5)'s: every edge bears the scope, the root is accountable, and an absent field admits nothing. This is exactly the CC 2.4.1.1 rule-(3) proxy shape (`scope ⊇ {moderate|takedown|review|slash}`). The chain is depth-capped per [CC 4.1.1](part_4_composition_governance.md#4.1.1). It is revocable by `withdraws` against the `delegates_to` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and it lapses at its `delegation_valid_until` with the same cascade ([CC 4.4.3.12](#4.4.3.12)). A duty seat's own stated end closes by a landing, and no node's clock is read ([CC 4.5.13](#4.5.13)). A `delegates_to` that carries a scope places a duty, so it seats its delegate only with the delegate's own consent: the delegate's second statement over that row's payload, or its acceptance row answering the offer ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)). That consent counts toward no protocol. For a node's or an agent's key, its owner consents too. That consent is a further statement over the same payload, as the delegate's is ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)), signed by the owner the owner-binding of the row's `sub` names. Every action is therefore delegate-signed, delegator-traceable up the chain, and revocable. That makes the **"takedown-isn't-a-coup"** property *structural*: coordinated + attributable + revocable, never a unilateral seizure ([CC 4.5.3](part_4_composition_governance.md#4.5.3)). See [CC 4.5.5](part_4_composition_governance.md#4.5.5). `resolve_deferral` takes the same test, with the conferrer of the seat as delegator ([CC 4.3](#4.3)).

**1+4 preserved.** This is a `scope` vocabulary + enforcement addition over the existing `delegates_to`. The action primitives are existing primitives. There is no new structural primitive.

**Partnership WITHOUT agency — the infrastructure delegation profile.** The flow above binds an **agent** (a key with a brain) to a user as partnership **+ agency**. The scope includes `act_on_behalf` / `message_io`, so the agent reasons and acts AS the user. A **fabric/infrastructure node** ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1); the server node) needs the *partnership*. That is identity + the steward-binding that lets it hold non-infra membership standing under the user's authority ([CC 3.2](part_3_the_namespace.md#3.2)). The node MUST NOT receive agency ([CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) "infrastructure must not have agency"). CEG pins a **reserved two-prefix scope split** so a verifier can enforce this cryptographically:

| prefix | class | scopes |
|---|---|---|
| `infra:*` | server-class (allowed for a `node`-role delegate) | `infra:serve`, `infra:store`, `infra:transport`, `infra:attest`, `infra:network_presence`, `infra:hold_community_membership`, `infra:hold_family_membership`, `infra:relay` (the conferred relay role of [CC 5.4.6](part_5_transport_substrate.md#5.4.6)), `infra:detect`, `infra:attest_assurance`, `infra:record_hard_case` |
| `agency:*` | brain-only (forbidden for any delegate whose `identity_type` contains `node`) | the **class** the conformance rule below names, never an emitted string: the four unprefixed kinds above (`act_on_behalf`, `message_io`, `network_presence`, `sub_delegation`) are the only agent scope strings emitted |

**Pinned `infra:*` one-liners (closed set).** Each token has one pinned meaning:

- `serve` — run a service endpoint under the delegator;
- `store` — retain what it receives;
- `transport` — relay for others;
- `attest` — vouch as the delegator's infrastructure;
- `network_presence` — announce/resolve the delegator's `transport_destination`;
- `relay` — hold the conferred relay role of [CC 5.4.6](part_5_transport_substrate.md#5.4.6);
- `detect` — sign `detection:*` rows as a detector ([CC 3.4.8](part_3_the_namespace.md#3.4.8));
- `attest_assurance` — reserved: the scope authorises no row ([CC 3.4.10](part_3_the_namespace.md#3.4.10));
- `record_hard_case` — record a `hard_case` event whose body names another party ([CC 3.4.7](part_3_the_namespace.md#3.4.7));
- `hold_community_membership` / `hold_family_membership` — write for the delegator in the **community** / **family** the delegator is a member of. A node holds a roster seat only in an `infrastructure` community. In every other room it writes for its owner and is no member.

**The assurance duties are held by people, not by nodes.** `assure:age` and `assure:capacity` are not `infra:*` scopes, and a `node`-role delegate holds neither. A person or an institution holds each, conferred by a root the reader trusts ([CC 3.4.7](part_3_the_namespace.md#3.4.7)). The subject of a row never holds the duty over itself, and the proposed steward never holds `assure:capacity` over the ward.

The two membership tokens are **the only membership scopes**, and `infra:join_communities` is none and has no alias. `community` and `family` are distinct CEG objects in different sensitivity classes. Scopes are exact-string matched, so a vague token is a silent interop hole, not a fallback. Nothing admits `infra:join_communities` as a scope ([CC 2.6.4](part_2_the_grammar.md#2.6.4)).

**Two granters — standing vs infrastructure role.** A trust-root charter ([CC 4.4.3.34](#4.4.3.34)) MUST NOT carry `infra:network_presence` or either `infra:hold_*_membership`. Those flow from the **owner**, who grants *standing*, while the root blesses only *infrastructure role*. Conflating them lets a root manufacture members. **A root's charter scope bounds what the root confers.** Every grant under a root is covered by a scope its charter carries, by the attenuation rule of [CC 4.5.5](#4.5.5). A grant the charter's scope does not cover confers nothing, and it is reported as `conferral_outside_charter_scope`. A charter MAY carry a scope the root confers on a person or an institution, such as `assure:age` and `assure:capacity` ([CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3)).

**Cohabitation (`agent = node + brain`):** when both compose in one process, the node holds **partnership-without-agency**: `infra:*`, which is identity and writing for its owner. The brain, under its own `agent` key ([CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) Clause A), layers **Self-at-login partnership-with-agency** as a *separate* `delegates_to` of the `agency:*` class, which is reasoning. These are two delegations and two scope classes, independently revocable. The user can strip the brain's agency while the fabric node keeps serving.

**Membership is standing, not stewardship.** The ladder: **observer** — unmarked, no scope at all ([CC 4.1.3](#4.1.3)) → **member** — a roster seat, capability-free presence, node-holdable only in an `infrastructure` community ([CC 6.1.8](part_6_the_coherence_mathematics.md#6.1.8)) → **server / attester** — capability, `infra:*` → **duty holder** — **judgment**. Judgment is bestowed on the *member* through their own attestations and is **never node-holdable**. Judgment duties (`moderate` / `takedown` / `review` above, and any further duty a community's record declares, [CC 4.5.4](#4.5.4)) sit outside the `infra:*` set. So the conformance rule below extends [CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) to the judgment tier at no extra cost. A key whose `identity_type` contains `node` may carry *only* `infra:*` scopes, and so it cannot hold a judgment duty at all.

**Conformance:** a `delegates_to` whose `attested_key_id` resolves to an identity whose `identity_type` ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)) **contains `node`** — set membership, never node-*only*, per [CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) Clause B — MUST carry **only** `infra:*` scopes. A verifier MUST **reject** (treat as non-conformant, never grant) any such key presenting any `agency:*` scope. A room key is no such identity: the detector seat a private room confers on a node's room key, `detect:{list id}`, is a scope of that room and no duty ([CC 4.5.7](#4.5.7)). This makes [CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) a wire-checkable invariant: a user-owned fabric node can serve and write for its user in the user's groups, but the delegation **literally cannot carry agency**. The four unprefixed kinds above are the only emitted agent scope strings (the Self-at-login agency profile); `agency:*` is the class this rule names and is never a string on the wire; an **infra** delegation carries the explicit `infra:*` prefixes.

**Transport (network presence).** Each occurrence binds a `transport_destination` ([CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2)); the app is reachable on the transport *as the user occurrence*. The transport destination is a **separate dual-key transport identity** that the user's signing key *authorizes by signing the binding* — the federation signing seed MUST NOT enter the transport layer. "User key used as a transport key" means *roots/authorizes* the transport identity, not a shared keypair.

**Worked login flow.** (1) unlock the hardware-rooted user key (WebAuthn presence) → (2) admit the app occurrence (by the self-roster door), the agent being the user's by its owner-binding → Policy-L Self DEK then wraps to both. Then (3) optionally add the `wise_authority` role to the user's `identity_type` set → (4) bind each occurrence's `transport_destination` → (5) `consent:partnership_grant`/`accept` under a `bilateral_pair_id` → (6) `delegates_to(user → agent, scope: [act_on_behalf, message_io, network_presence, sub_delegation])`, **promoted to federation-tier**. The app and the agent read the user's Self locally, and the agent acts on the user's behalf on the network under its own key; the user can revoke either layer independently.

#### 4.4.3.20 `canonicalization-signing` — Signing member sets (normative)

Each of the three Self-at-login Contributions is a row signed as every row is ([CC 2.6.1.1](part_2_the_grammar.md#2.6.1.1)), and at login promoted to federation-tier. The [CC 5.3.2.6](part_5_transport_substrate.md#5.3.2.6) promotion signs the **exact committed member set** under the omit rule of [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2), which is load-bearing; the signer MUST NOT re-default. `scope[]` is a set ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)), and `aspects[]` retains RNS order. All hash and pubkey **byte** fields (the two reticulum pubkeys, `destination_hash`, every digest) are byte strings ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). Every `*_key_id` (the consent record's `subject_key_id` among them) is an identity reference ([CC 2.6.1.1](part_2_the_grammar.md#2.6.1.1)), never re-cased or re-encoded. Every instant is one of [CC 2.6.2](part_2_the_grammar.md#2.6.2). The member sets the producer commits are pinned below, and the encoding of their payloads is an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)). Optional [CC 2.1](part_2_the_grammar.md#2.1) envelope fields not listed ride the omit rule (absent unless the producer sets them). The JCS contract of the earlier form is [CC 8.11.23](part_8_appendices.md#8.11.23).

**(a) `consent:partnership_grant:v1` (user side) / `consent:partnership_accept:v1` (agent side)** — `consent_record` rows ([CC 3.3.5](part_3_the_namespace.md#3.3.5)) bound by `bilateral_pair_id`:
```
{ attestation_type: "scores",
  attesting_key_id: <user identity_key_id (grant) | agent occurrence_key_id (accept)>,
  dimension: "consent:partnership_grant:v1" | "consent:partnership_accept:v1",
  subject_kind: "consent_record",
  stance: "granted",
  subject_key_id: <the partner key: agent occurrence (grant) | user identity (accept)>,
  bilateral_pair_id: <shared pair id>, // CC 4.4.3.28 binding mechanism
  asserted_at: <instant, CC 2.6.2> }
```
> **Version segment pinned.** The dimension carries the `:v1` version segment — `consent:partnership_grant:v1` / `consent:partnership_accept:v1` — as [CC 3.1.7](part_3_the_namespace.md#3.1.7) R3 requires of every scored dimension. The `:v1` is the partnership-ceremony schema version (bump to `:v2` only if the bilateral shape changes); the shared `bilateral_pair_id` remains the CC 4.4.3.28 binding mechanism.

**Canonical signed member set for the two `:v1` envelopes.** Every implementation MUST sign this member set as the REQUIRED core and sign whatever else the producer set under the omit rule, as the earlier form does ([CC 8.11.23](part_8_appendices.md#8.11.23)). That core is eight members present in every `:v1` half, and every member [CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4) requires of a `scores` row is present. A verifier verifies what the row carries and never re-defaults, or the bytes — and the signatures — diverge ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). The set is the [CC 3.3.1](part_3_the_namespace.md#3.3.1) bare-`scores` shape; these eight members are **REQUIRED** (present in the payload for both `grant` and `accept`):

| Member | Value | Verifier's name |
|---|---|---|
| `attestation_type` | literal `"scores"` | — |
| `attesting_key_id` | **the signer** = `granter_key_id` (grant) / `accepter_key_id` (accept); the signature binds because signer ≡ `attesting_key_id` | `granter_key_id` / `accepter_key_id` |
| `dimension` | literal `"consent:partnership_grant:v1"` \| `"consent:partnership_accept:v1"` | `envelope_type` |
| `subject_kind` | literal `"consent_record"` | — |
| `stance` | literal `"granted"` (revocation is `"revoked"`) | — |
| `subject_key_id` | **the partner** — the OTHER party (agent occurrence for `grant`, user identity for `accept`); singular, non-empty | `partner_key_id` |
| `bilateral_pair_id` | the shared join ([CC 4.4.3.28](#4.4.3.28)) — identical string on both halves | `bilateral_pair_id` |
| `asserted_at` | an instant of [CC 2.6.2](part_2_the_grammar.md#2.6.2) | `timestamp` |

**Mapping (so every implementation agrees on naming):** `granter`/`accepter` ≡ `attesting_key_id` (the signer of that half); `partner` ≡ `subject_key_id`. **No `valid_until`** — a PARTNERED pair has no expiry ([CC 4.4.3.28](#4.4.3.28)); the field is **omitted** (NOT materialized as `null`), per the omit rule of [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2). **All other [CC 2.1](part_2_the_grammar.md#2.1) envelope fields ride the omit rule** — absent from the payload unless the producer explicitly sets them; the signer MUST NOT re-default. Additional REQUIRED members of this family are a `:v2` bump, never a silent `:v1` addition; the members [CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4) requires of every row are not additions. `attesting_key_id` and `subject_key_id` are **identity references** ([CC 2.6.1.1](part_2_the_grammar.md#2.6.1.1)), never re-cased or re-encoded; hash and pubkey byte fields are byte strings ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)).

**(b) `delegates_to` (user → agent occurrence)** — the act-on-behalf grant ([CC 2.4.1](part_2_the_grammar.md#2.4.1) envelope shape):
```
{ attestation_type: "delegates_to",
  attesting_key_id: <user identity_key_id>,
  attested_key_id: <agent occurrence_key_id>, // the delegate
  scope: ["act_on_behalf",...], // CC 4.4.3.19 canonical kinds
  delegation_purpose: "act_as_user",
  delegation_valid_from:<instant, CC 2.6.2>,
  delegation_valid_until:<instant, CC 2.6.2>,
  asserted_at: <instant, CC 2.6.2> }
```

**(c) `transport_destination` binding** — an `identity_occurrence` ([CC 3.3.6](part_3_the_namespace.md#3.3.6) / [CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2)) carrying the binding; signed by `identity_key_id` (or a current occurrence):
```
{ attestation_type: "scores",
  subject_kind: "identity_occurrence", // payload discriminator CC 2.3.2.3
  attesting_key_id: <user identity_key_id | a current occurrence>,
  identity_key_id: <user identity_key_id>,
  occurrence_key_id:<the occurrence being bound>,
  // closed; personal = phone|laptop (CC 3.3.7)
  device_class: "phone" | "laptop" | "server" | "embedded" | "service" | "agent",
  transport_destination: {
    reticulum_x25519_pubkey: <[u8;32]>,
    reticulum_ed25519_pubkey: <[u8;32]>,
    destination_hash: <[u8;16]>, // MUST derive per CC 3.3.6.3
    app_name: <string>,
    aspects: [<string>,...] }, // ordered
  refs: { head: <the self-roster head> }, // CC 2.6.1.4 identity-occurrence
  asserted_at: <instant, CC 2.6.2> }
```

This section owns these member sets. The verifier verifies the composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) over each, and the promotion signature ([CC 5.3.2.6](part_5_transport_substrate.md#5.3.2.6)) is over the identical bytes.

**`encryption_pubkeys` joins member set (c).** When the occurrence carries the [CC 3.3.6.1](part_3_the_namespace.md#3.3.6.1) `encryption_pubkeys` field-set, both halves are **inside the signed bytes** as byte strings ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). Optional presence rides the omit rule (absent unless the producer sets it; the signer MUST NOT re-default). They are payload, never verification material — neither half may be fed to a signature-verify path (the CC 3.3.6.1 key-separation rule).

#### 4.4.3.21 `family-membership` — Family membership resolution

For family `F`, the current member set is computed as:

```
resolve_family(F, now, at: none):
  held = the group record this node holds as head for F
           // one held version per group id: a new version waits until the head its signed
           // prev_head_digest names is held; a later signed instant that does not
           // name it is not preferred (CC 3.2 T6)
  head = at where the caller names a head, else held
           // a family has one head, the roster version this node holds; only a bundle's
           // lineage has a receipted head (CC 5.3.1)
  roster = fold(head, membership rows effective at now)
           // revocations and widenings, each admitted per CURRENT consensus_protocol (CC 4.4.3.17); a resignation on the leaver's own signature (CC 3.1.3.2)
  return {m.key_id for m in roster}
           // a caller reads a member's role, founder or member, from the group record at that head (CC 3.3.4)
```

Each `member.key_id` is itself an identity — the substrate does NOT walk into each member's `identity_occurrence` set at family-resolution time. When DEK wrapping happens, the sealer wraps to every current occurrence of each member and emits one `key_grant` row per wrap ([CC 4.4.3.16](#4.4.3.16)). A member's substrate re-wraps nothing, because a key grant is sealer-only ([CC 3.1.3](part_3_the_namespace.md#3.1.3)).

**Concrete**: The Acme Household family has members `{alice_root, bob_root, tv_living_room, kitchen_tablet, thermostat}`. When Alice's phone publishes a `cohort_scope: family` dinner photo with `family_id: acme-household`, the substrate wraps the DEK to every current occurrence of those 5 members, one `key_grant` row per wrap. Alice's phone and laptop each receive a grant from the sealer, as do Bob's devices. The TV, the kitchen tablet and the thermostat each hold one occurrence and receive one grant.

#### 4.4.3.22 `forward-secrecy` — Forward secrecy on member removal

**Once shared, always shared; nothing new after removal.** This is the one statement of the removal rule; [CC 4.4.3.5](#4.4.3.5) and [CC 4.5.12.1](#4.5.12.1) point here. A removal is never retroactive at any scope: every `key_grant` the removed member already holds stays, and no historical content is re-encrypted ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). After the removal the member receives nothing new, by a mechanism that differs by scope:

- **Self and family.** Every write seals under a fresh per-write DEK ([CC 4.4.3.16](#4.4.3.16)), so the substrate simply stops wrapping new DEKs to the removed member's keys; no key is reused, so nothing is rotated.
- **Community and affiliations.** Content seals under the minter's epoch DEK ([CC 4.4.3.4](#4.4.3.4)), which the removed member holds. After a removal each minter whose current epoch key reached a departed device rotates it before its next sealed write, so the first write after the removal is under a key the removed member was never granted. A device revoked from a member who stays is a removal for this purpose: each minter whose current epoch key reached that device rotates, and the revoked device holds no key for later content. A mint is the rows that share one `(community_key_id, minter_key_id, epoch)`. A mint reached a key exactly when a row of the mint names that key in `recipient_key`. The rows read are those of the mint that the minter signed, concluded or not, and each concluded forward that an entitled key signed. A forward signed by a key that is not entitled is not read, so a removed device makes no rotation due by writing. A rotation is due where the minter is not entitled, or where a row so read names a key that is not entitled.

```
on_member_removed(scope_target, removed_member_key):
  // Existing key_grants to the removed member stay; nothing is re-encrypted.
  // self | family: stop wrapping new per-write DEKs to removed_member_key.
  // community | affiliations: each minter whose epoch key reached the removed device rotates it before its
  //   next sealed write for scope_target; the removed member gets no grant on it.
```

This is consistent with [CC 4.5.3](part_4_composition_governance.md#4.5.3) "takedown isn't a coup" + a withdrawal reaching forward only ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) — historical state isn't retroactively re-keyed.

**Why**: matches the intuition that leaving governs future content, not historical; bounded substrate cost (one epoch rotation at most, never a re-wrap of extant content); the removed member reads nothing written after they left.

#### 4.4.3.23 `self-collective` — Self-collective resolution

For identity `I`, the current self-collective is computed as:

```
resolve_self(I, now):
  candidates = federation_attestations
                 .where(subject_kind == "identity_occurrence")
                 .where(envelope.identity_key_id == I)
                 .where(the occurrence's current version; a version supersedes only its own earlier one)
                 .where(NOT evicted ≤ now by a landed self-roster proposal, quorum or lone path, or by a node/agent single-signer revocation; CC 3.3.6.4)
                 .where(envelope.valid_until IS NULL OR > now)
  return {c.envelope.occurrence_key_id for c in candidates} ∪ ({I} unless the genesis key is evicted ≤ now; CC 3.3.6.4)
```

The root `I` is roster key one and a member until it is evicted; nothing is reserved to it ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)). Any current occurrence, `I` itself included, may sign a new occurrence's `identity_occurrence` row, which lands under the two-path policy of [CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4).

**Concrete**: Alice has admitted `alice_phone` and `alice_laptop`, and owns `alice_agent` by an owner-binding. Her self-collective is `{alice_root, alice_phone, alice_laptop}`, and her owned agent is within her `self` for delivery ([CC 4.4.3.19](#4.4.3.19)). When Alice's phone publishes a `cohort_scope: self` feed scroll, the substrate wraps the content DEK under all four keys; the content reaches her laptop and agent via the at-rest encryption flow with no holding claim leaving the self cohort.

#### 4.4.3.24 `composition-subject` — Composition with subject_key_ids[]

`identity_occurrence` + `family` (membership / visibility scoping) compose cleanly with `subject_key_ids[]` (revocation authority):

- A `cohort_scope: family` Contribution naming `subject_key_ids: [user_canonical_hash]` is admitted at family visibility only when the subject's rule-3 proxy is within the family's audience; otherwise the check concludes nothing and reports `subject_outside_audience` ([CC 2.1](part_2_the_grammar.md#2.1)). The named subject keeps independent revocation authority under [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), composed by CC 4.4.3.25–4.4.3.31.
- A `cohort_scope: self` Contribution that Alice writes about Bob (Bob in `subject_key_ids`) stays in Alice's self-collective ([CC 4.4.3.15](#4.4.3.15), [CC 4.4.3.23](#4.4.3.23)), the last boundary case of [CC 5.2](part_5_transport_substrate.md#5.2). Bob can still withdraw it under [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 2; if Alice committed `consent:deletion_sla`, the deletion window's clock starts at that withdrawal, and an overrun is `hard_case:deletion_window_breach` ([CC 3.3.1](part_3_the_namespace.md#3.3.1) D2).

The orthogonality holds: **`cohort_scope` is producer-side visibility scoping**; **`identity_occurrence` + `family` are substrate-side membership primitives that gate at-rest DEK wrapping**; **`subject_key_ids` is subject-side revocation authority**. Visibility and revocability are two of the three axes of [CC 2.3.3](part_2_the_grammar.md#2.3.3); membership is the substrate's ([CC 4.4.3.4](#4.4.3.4)), and none overlaps another.

#### 4.4.3.25 `policy-cem` — Policy K — Consent composition

Composition pattern for dual-authority Contributions where the subject is named via [CC 2.3](part_2_the_grammar.md#2.3) `subject_key_ids`, with consent state composed from the [CC 3.3.1](part_3_the_namespace.md#3.3.1) `consent:*` namespace family.

Reads as ([CC 4.4.3.30](#4.4.3.30)): "this Contribution names a subject whose consent state evolves over time; consumer policy resolves the effective consent verdict by folding each party's `consent:state:*` rows apart, gated by `valid_until`, and tracks producer deletion-SLA obligations on revocation."

#### 4.4.3.26 `composition-decay` — Decay-protocol stage composition (the agent-side ANONYMOUS stream)

For consent_records carrying `decay_protocol: "ciris-agent-90day"` (or any named decay path):

```
decay_state(consent_record, now):
  elapsed = now - revocation_event(consent_record).asserted_at

  walk the protocol runner's emissions on dimension `consent:decay:*` against consent_record,
  matching the decay_protocol's stage map. The canonical 90-day decay:

    elapsed < 30d → consent:decay:identity_severed (the protocol runner emits at elapsed=0)
    30d ≤ elapsed < 60d → consent:decay:patterns_anonymized (the protocol runner emits at elapsed=30d)
    60d ≤ elapsed < 90d → (in flight; no new stage emission)
    elapsed ≥ 90d → consent:decay:complete (the protocol runner emits at elapsed=90d)
```

Per [CC 3.3.1](part_3_the_namespace.md#3.3.1) `consent:decay:{stage}` is open vocab. Other decay protocols MAY name other stage sequences; the party running the protocol emits each stage per its published `decay_protocol` stage map, and the substrate emits no `consent:decay:*` row.

#### 4.4.3.27 `deletion-sla` — Deletion-SLA watcher (substrate emission)

When subject `s` emits `consent:state:revoked` (or an admitted `withdraws`) against target `T`, substrate watches for producer compliance:

```
watch_sla(T, s, revocation_at):
  sla = T.deletion_window                      # the member carries the commitment (CC 3.3.1)
  if sla is None:
    sla = T.attestations
          .where(attesting_key_id == T.attesting_key_id)
          .where(dimension == "consent:deletion_sla:*")
          .latest.extract_days

  if sla is None:
    return # no commitment in the member or the row; no watcher

  deadline = revocation_at + sla.days
  completion = T.attestations
                 .where(attesting_key_id == T.attesting_key_id)
                 .where(dimension == "consent:deletion_complete")
                 .where(asserted_at > revocation_at)
                 .first

  if now > deadline and T is still present, neither withdrawn nor superseded by T.attesting_key_id nor hard-deleted:   # CC 3.3.1 D1; completion is evidence toward D1, never a substitute
    emit hard_case:deletion_window_breach against T
```

The `hard_case:*` emission is the **primitive observability signal**; per [CC 4.5.2](part_4_composition_governance.md#4.5.2) governance, a detector library composes derived detectors on top (`detection:consent:repeat_sla_breach`, etc.).

#### 4.4.3.28 `composition-bilateral` — Bilateral pair composition (PARTNERED ceremony)

For the bilateral partnership shape per [CC 3.3.5](part_3_the_namespace.md#3.3.5) `consent_record`:

```
ratified_pair(pair_id):
  rows   = federation_attestations
             .where(subject_kind == "consent_record")
             .where(envelope.bilateral_pair_id == pair_id)
  grants  = rows.where(dimension == "consent:partnership_grant:v1").per(attesting_key_id).latest_by(asserted_at)   # each signer's own latest; signed by the user; subject_key_id = the agent occurrence
              .where(NOT withdrawn(row))   # the CC 4.4.3.30 predicate, after the pick: a withdrawn latest half ends its signer's side
  accepts = rows.where(dimension == "consent:partnership_accept:v1").per(attesting_key_id).latest_by(asserted_at)  # each signer's own latest; signed by the agent occurrence; subject_key_id = the user
              .where(NOT withdrawn(row))   # the same predicate, after the pick
  return some grant in grants, some accept in accepts:
         grant.envelope.stance == "granted" AND accept.envelope.stance == "granted"
     AND grant.subject_key_id == accept.attesting_key_id
     AND accept.subject_key_id == grant.attesting_key_id   # both halves required; each names the other
```

Each signer's own latest half stands, and no signer's half replaces another signer's. The latest half is picked over all the signer's rows, withdrawn or not, and dropped if withdrawn, so a withdrawal ends that signer's side until a new half. The partnership is ratified when a live grant and a live accept name each other. A half that names no counterpart, or is signed by a key that is neither party, counts for nothing.

`topical_relation:bilateral_pair` is the open-vocab edge documenting the pair linkage (recommended, not required for ratification — `bilateral_pair_id` is the binding mechanism).

#### 4.4.3.29 `multi-subject` — Multi-subject revocation (any-subject-binding)

When `len(T.subject_key_ids) > 1`, any one named party is enough ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1); [CC 2.7.5](part_2_the_grammar.md#2.7.5), any bound voice ends a relation alone): a `withdraws` admitted under rule 2 or 3 from any single subject in `T.subject_key_ids` evicts the Contribution. This is the subject-as-individual principle applied at the subject-authority layer. A counted row is the exception: rules 1 to 5 never reach it, so no subject withdraws it alone ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 0).

Where `T` is held under an affiliation class flagged `erasure_exempt` or under a `legal_hold` ([CC 4.4.3.12](#4.4.3.12)), the `withdraws` is admitted and recorded, and the descent it would force is refused with reason under that declared gate. The subject's path is [CC 4.5.5](#4.5.5).

Concrete cases:
- Group photo with three subjects: any one subject revokes → the photo is evicted from federation propagation.
- Group chat export with N participants: any one participant revokes → the export is evicted.
- Multi-party contract: a contract its parties cosigned is a counted row. No signatory withdraws it alone, and a cosignature once sent is never withdrawn ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). The contract ends by its own counted act. The legal-validity question is separate and consumer-side.

Producers MAY mitigate by partitioning content into per-subject Contributions (e.g., one chat-message Contribution per author, linked via `topical_relation:replies_to`) so that one subject's revocation doesn't evict another's content.

> **No distinct multi-subject evict path — admission and the row's own lifecycle are sufficient.** Multi-subject eviction is fully expressed by two mechanisms already in the spec and needs **no new primitive, dimension, or `hard_case`**. **(1) admission** — the per-subject `withdraws` is admitted under [CC 2.4.1.1 rule 2/3](part_2_the_grammar.md) exactly as a single-subject `withdraws` is. **(2) the row's own lifecycle** — an admitted `withdraws` of `T` by any one subject ends `T` for all (the any-subject-binding above), and it is read before consent is asked. The consent fold at the consumer read path ([CC 4.4.3.30](#4.4.3.30)) reads the consent rows about `T` and their own withdrawals, per subject. There is no quorum to compute and no "evict event" to materialize separately from the admitted `withdraws` — the withdrawal IS the evict. Substrates implement this as the OR over per-subject revocation state, not as a new code path.

#### 4.4.3.30 `consent-effective` — Effective consent resolution (read path)

For a target Contribution `T` carrying `subject_key_ids` of length ≥ 1, the effective consent state per subject `s ∈ T.subject_key_ids` is computed party by party. The parties of `s` are `s` and those who may consent for it. For an agent or node key they are the key and its one owner ([CC 3.2](part_3_the_namespace.md#3.2)). For a person they are the person and the proxies of its `delegates_to` chain.

**Who a party is (normative).** The party of a consent row is the one its signer speaks for at that row, never read at a later head. A roster key of a self speaks for that person, so the roster keys of one self are one party ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)). A key that is in no self's roster is its own party: an agent key or a node key speaks for itself and never for its owner ([CC 4.5.13](#4.5.13)). A revocation by a roster key evicted since therefore still blocks until that person grants again. A roster key speaks for no party where two selves' rosters hold it, or where no roster the reader holds seats it. A roster whose removal of the key is in the row's own past does not hold it for that row. Such a key's grant counts for no one, and its revocation blocks until that same key grants again. An owner's row counts toward a key it owns only where it names that key in `for_key_id`.

**A key that has ended (normative).** A roster eviction or a key revocation ends that key's voice. A key's own revocation is read by its bound ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). For a reader that holds an eviction, a row the key signed counts for its person only where the eviction has the row among its ancestors or names it in `trusted_through`. A grant the end does not reach counts for no one. A revocation the end does not reach still blocks, and that person's later grant from a live key, with the revocation in its causal past, lifts it. A row that ends a key names the key's newest rows held good in `trusted_through` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A vote in a count over persons is read in the past of the row it is on ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). *Checked.* The party of a row an ended key authored, and of a revocation such a key authored, are cases of the kernel's model, and each has a planted break that fails it. The cases cover an end that reaches the row, one that names it in `trusted_through`, one that does neither. They also cover a count over persons.

```
resolve_consent(T, s, now):
  // group(row): the party its signer speaks for at that row, or the signer key where it is a roster key that speaks for no party
  // an owner's row counts for a key it owns only where it names that key in for_key_id; a row of a key that
  // has ended counts as "A key that has ended" states above
  rows = federation_attestations.where(target == T).where(dimension matches "consent:state:*")
           .where(group(row) ∈ parties(s) OR signer(row) is a roster key of a party of s)
  if rows is empty: return unspecified      // subject named but never declared
  verdict[g] = fold_party(rows.where(group(row) == g), now) for each group g
  return:
    revoked     if some verdict[g] is revoked              // a revocation or a withdrawal blocks
    granted     if some verdict[g] is granted and g is a party of s
    expired     if some verdict[g] is expired
    unspecified otherwise                                  // an expired or unspecified group neither grants nor blocks

fold_party(P, now):
  // First, an admitted `withdraws` has precedence over every state row: a
  // withdrawn grant is out of the fold. A withdrawn revocation stays in the boundary
  // at its own instant, and its withdrawal sets the boundary too
  withdrawn(row) = ∃ w ∈ admitted withdraws: w.target == row.id
  W = {w ∈ admitted withdraws: w.target ∈ P}
  if P is empty: return unspecified

  // Second, the boundary fold of CC 3.3.1, over this party's rows alone: B is the party's
  // admitted revokes, withdrawn or not, and the withdrawals of its rows; R is the latest
  // asserted_at in B, so for a withdrawn revoke R is the later of it and its withdrawal.
  // A grant is after R only where it is asserted after R and every row of B is in its
  // causal past. Every other grant of the party is out, whichever row was named. A later
  // grant is a new grant with a new id and is resolved on its own: no replay of a
  // revoked grant, and no later-dated copy of it, reopens it.
  B = P.where(dimension == "consent:state:revoked") ∪ W
  R = max(asserted_at) over B
  revoked(g) = R IS NOT NULL AND NOT (g.asserted_at > R AND every b ∈ B is in the causal past of g)
  // Third, latest-wins among the grants that remain, only between two grants one of which
  // is in the other's causal past; concurrent grants both count and their scopes unite
  grants = P.where(dimension == "consent:state:granted").where(NOT withdrawn(g)).where(NOT revoked(g))
            .where(NOT in the causal past of another grant of grants)

  live = grants.where(NOT (∃ row "consent:state:expired" with consent_supersedes == g.id OR
      g.valid_until passed without renewal))
  return:
    revoked if grants is empty AND R IS NOT NULL
    expired if live is empty                  // only expired rows remain
    granted otherwise, over the union of the scopes of live
```

The result is granted where at least one party's fold is granted and no party's fold is revoked. A party whose consent is withdrawn blocks as one revoked does. An expired or unspecified party neither grants nor blocks.

Substrate MAY cache the resolution per `(T, s)`. A cached result holds until the earliest `valid_until` among the grants it read. Any new `consent:*` write from a party of `s`, any admitted `withdraws` against a row it read, or an expiry of a row it read invalidates it. So does the reader's first holding of the end of a key that signed a row it read (above).

#### 4.4.3.31 `policy-what` — What Policy K composes

| agent-side consent stream | Policy K composition |
|---|---|
| **TEMPORARY** (14d default) | `consent:state:granted` + envelope `valid_until = asserted_at + 14d` + auto-renew dimension on interaction (consumer-policy concern) |
| **PARTNERED** | Bilateral pair per CC 4.4.3.28: subject `consent:partnership_grant:v1` + producer `consent:partnership_accept:v1` under same `bilateral_pair_id`; no `valid_until` |
| **ANONYMOUS** | Revocation + decay-protocol per CC 4.4.3.26: the party running the protocol emits stage milestones; agent honors stage-appropriate processing constraints |

The agent-side three streams are a **named bundle** at the consumer-policy layer. Other agent implementations MAY compose other streams over the same wire primitives. CEG documents the canonical bundle for ecosystem coordination; CEG does not lock the bundle.

#### 4.4.3.32 `policy-attestation` — Policy I — Attestation-Ladder Composition

The familiar L1-L5 verification "ladder" (self_verify → hardware_rooted → registry_consensus → license_validity → agent_integrity) is **consumer-side composition over the mechanism prefixes** in [CC 3.1.2](part_3_the_namespace.md#3.1.2), not a wire-level taxonomy.

Per [CC 1.2](part_1_foundation.md#1.2) T2 honestly applied: the L-number names a *ladder position* (a verdict-shape consumers compute), not a *mechanism* (which is what the wire MUST carry). Prefixes like `attestation:l3:registry_consensus` smuggle the verdict-shape into the prefix name, conflating the mechanism (registry consensus check) with the ladder slot (third rung). The wire separates them.

**Wire prefixes (mechanism)** [CC 3.1.2](part_3_the_namespace.md#3.1.2):

| Mechanism prefix | Ladder position (consumer-rendered) |
|---|---|
| `attestation:self_verify` | L1 |
| `attestation:hardware_rooted` | L2 |
| `attestation:registry_consensus` | L3 |
| `attestation:license_validity` | L4 |
| `attestation:agent_integrity` | L5 |

**Composition function** (reference implementation):

```
ladder_verdict(attestations) =
  let levels = []
  for prefix in [self_verify, hardware_rooted, registry_consensus,
      license_validity, agent_integrity]:
    if any positive attestation on attestation:{prefix}:
      levels.push(prefix_to_ladder_position(prefix))
  return {
    achieved: max(levels) if levels else None,
    ladder: sorted(levels),
    rendering: format_as_l1_l5_for_ui(levels)
  }
```

Consumers MAY render the ladder as `L1` / `L2` / `L3` / `L4` / `L5` for UI / dashboards / audit trails. The rendering is composition output, not wire emission.

**Why this matters**: a verifier emitting `attestation:registry_consensus +1.0` is the mechanism claim. Whether that's "L3" in any particular consumer's ladder ordering is a composition concern. Different consumers may weight the rungs differently or require more than one (e.g., some safety-critical applications may require L4 *and* L5, others may treat L3 as sufficient for advisory work). The wire stays neutral; the ladder is consumer policy.

**Mechanism-only emission**: emissions use the `attestation:{mechanism}` form per the table above. The `attestation:l{N}:*` form is rejected at admission per the [CC 1.2](part_1_foundation.md#1.2) gate.

#### 4.4.3.33 `contributions-policy` — Policy F — `agent_files` trust composition

Three-layer consumer policy for composing trust over `agent_files:*` attestations ([CC 3.1.9.1](part_3_the_namespace.md#3.1.9.1) + [CC 3.1.1](part_3_the_namespace.md#3.1.1)). An `agent_files` attestation records which files an agent carries and admits nothing to execute; execution is admitted only as [CC 2.7.11](part_2_the_grammar.md#2.7.11) states.

**Layer 1 — Default trust**: the shipped default root's conferring roster publishes the default trust set. An `agent_files:*` attestation at or above the root's published threshold from a key of that roster puts a file in the default-trust state. An `agent_files:build:{target}` or `agent_files:installer:{platform}` attestation by a pipeline that stands under a grant of that root does the same ([CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1)). A consumer that pins another root takes that root's published set ([CC 4.4.3.34](#4.4.3.34) Policy A). The default root's install endpoint resolves default files via this rule.

**Layer 2 — Open Contribution**: any federation-key holder may emit `agent_files:*` attestations. The wire format admits them; consumer policy decides whether to surface them. The "Browse alternatives" view shows third-party agent_files with explicit provenance disclosure.

**Layer 3 — Vote-then-trust**: a non-canonical `agent_files:*` attestation accumulates votes. Consumer policy may elevate trust once an accumulated-weight threshold is reached.

**Anti-tricking guarantee**: the Layer 1 rule applies at the install endpoint **regardless of attester or vote accumulation**. Third-party agent_files are reachable only via the explicit "Browse alternatives" path. This binds the default root's own roster as it binds anyone: a newcomer's default trust path is the published default set, one entry in the newcomer's own trust set ([CC 4.4.3.34](#4.4.3.34)).

#### 4.4.3.34 `policy-direct` — Policy A — direct trust

A reader trusts a signed statement when the key that signed it (`attesting_key_id`) is in the reader's pinned trust set. This is the cheapest policy, with the lowest latency and the narrowest reach.

**The pinned trust set is a graph, and its roots are pluggable (normative).** The set is the reader's own rows and nothing else ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). It has a base, and the entries the reader hangs off the base.

| Part of the set | The row | Rule |
|---|---|---|
| The base | `attestation(user → user)` with no modifiers, written at first run | The user is their own root: "I trust my own attestations and service". This is the immutable identity floor. A node inherits it by the owner-binding `delegates_to(user → node)` ([CC 3.2](part_3_the_namespace.md#3.2)), an agent by the partnership object ([CC 4.4.3.19](#4.4.3.19)). |
| An entry | an acceptance edge `delegates_to(reader → authority)` bearing `trust:accepts:v1` ([CC 3.2](part_3_the_namespace.md#3.2) T3) | The reader signs it, and adds and removes it freely. The base is untouched. The reader is a person, signing with any live key of their roster, and every node and agent that person owns reads the entry ([CC 3.2](part_3_the_namespace.md#3.2) T3). |
| What an entry trusts the authority for | the edge's `trust_classes` | **As a licensor**: every class the authority's charter declares ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). Or **for a class of licence**, such as medical, legal or financial: the classes listed on the edge, and no other. |
| How far an entry reaches | the edge's `trust_depth` | `0` honours that authority's own licences. `n` honours the licensors that authority itself trusts for the class, to `n` further hops (licensors of licensors), within the default cap of five hops ([CC 4.1.1](#4.1.1)). |

**The shipped root is one entry.** It is written at first run and is removable like any other. The recommended default is Policy A with one acceptance edge to the lineage of the shipped bundle, named by its `family_key_id` ([CC 3.2](part_3_the_namespace.md#3.2)). Its holders are read from the bundle in force, and the default never pins a serving install's key. `ciris-canonical` is a room and is no part of the pin. This is the shipped default root, never *the* root.

**A root is the lineage of a bundle.** The root an entry names is the lineage of a genesis bundle, named by its `family_key_id` ([CC 3.2](part_3_the_namespace.md#3.2)). Its charter is the bundle's `charter` member, and a key that signs a charter about itself is no root ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Grants down the chain are attenuation-bound: a grant resolves only where every edge on the chain bears the scope, and nothing amplifies ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). The charter's `scope` is therefore the capability ceiling of the whole trust domain. It is held in the bundle's signed bytes and read from the bundle in force, so a later bundle re-scopes existing grants with no re-issuance. The root validity minimum is `[infra:serve, infra:attest]`: a root serves and vouches, or it is inert. The humanity accord's charter in its first bundle is `[assure:age, infra:serve, infra:attest, infra:detect, assure:capacity, infra:attest_assurance]`. A duty outside the scope of the bundle in force resolves under no grant of that root, and a later bundle widens the scope by its own count ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)).

**Validity flows from a shared root.** Two nodes under one shared root cross-attest and vouch. Two nodes with no shared root compose nothing. The sanctioned bootstrap and re-root artifact is a **portable trust root**, the genesis bundle: its charter, its holders and at least one seated `infra:serve` node. It is minted by the [CC 4.2.1](#4.2.1) conferral ceremony and owes nothing to any prior root.

**Classes that name no licence.** `admission` is the class of an edge by which an admission stands at a host, and `transparency` the class of an edge by which a host trusts a Transparency Service's receipts ([CC 2.7.11](part_2_the_grammar.md#2.7.11)). No charter declares either. `curation` is the class of an edge by which a reader counts an author's votes and labels, and no charter declares it.

**A filter is the reader's own edges.** A filter is the set of the reader's acceptance edges that say whose votes and labels the reader counts ([CC 4.5.5](#4.5.5) open labeling, [CC 4.4.3.13](#4.4.3.13)). The votes and labels a `curation` edge counts include the curator's `regard` rows ([CC 3.1.9.3](part_3_the_namespace.md#3.1.9.3)). A reader adopts another person's filter by an edge of class `curation` to that person with a `trust_depth`. The reader then counts the curators that person counts, within the walk and its cap. Removing the edge removes everything that reached through it. A reader's feed weights are shared and adopted the same way, and compose within the same walk ([CC 4.4.3.13](#4.4.3.13)).

**What an edge accepts.** The subject of an acceptance edge depends on what the edge does. An edge that attaches a root names the lineage, and it alone carries `attached_head_digest` ([CC 3.2](part_3_the_namespace.md#3.2) T4a). An edge of the class `transparency` names the service's key or identity and carries `service_key`. An edge on the admission walk names an author's identity or a group's id, an edge to a licensor names that authority, and a `curation` edge names a person's identity. No edge to a community attaches a root.

**The walk.** The walk is breadth-first from the reader's own edges, a bounded walk of live seats ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). An onward hop counts only from the authority's own acceptance edges, signed by its authority set. At each hop the remaining depth is the lesser of what is left and the edge's own. The classes are the intersection, so the walk only ever narrows. Cycles are visited once, and the cap holds whatever a licensor carries. Visiting once drops no path: an authority is reached for a class where any one path reaches it within that path's own classes and depth. Nothing is cached.

**The charter is read at read.** A class the charter does not declare is not a refusal. It is a licence that does not match. A class a later amendment drops stops matching, and the edge stands ([CC 4.4.3.12](#4.4.3.12)).

**Honouring a licence.** The reader honours a `licensure:{authority_id}:v1` row iff it has not lapsed ([CC 4.4.3.12](#4.4.3.12)) and two things hold. Its own walk from its own edges reaches the issuing authority for the row's class, and that authority's charter declares the class. A licence confers no trust: holding one from an authority makes nobody a trusted licensor. A licence that fails the walk is read, not refused: `licence_issuer_not_trusted` or `licence_class_not_trusted`.

**Removing an entry.** A removal removes exactly what reached through the edge. Deleting the reader's edge to a root is the un-trust lever of [CC 3.2](part_3_the_namespace.md#3.2) T3. It revokes at once, for this reader and on every node and agent the reader owns, that root's conferred roles, score validity and vouching, **and its kill-switch authority** ([CC 4.2.1](#4.2.1)). The exit is prospective: a halt already latched keeps its reach until it lapses or is resumed. The base survives, so the installation keeps running un-federated, and attaching a new root resumes federation. Un-trust is the exit that makes the halt consensual.

**Composing what is trusted.** The reader aggregates per (`dimension`, `attested_key_id`) tuple, over trusted attesters, by the polarity defaults of [CC 4.4.2](#4.4.2). The reader's threshold determines the verdict.

**On the wire.** The entry's two choices are two members inside the reader's own signature on the edge. `trust_classes` absent means every class the charter declares. Present, it is a non-empty, sorted, deduplicated list of class ids, and an empty list is refused. `trust_depth` is `0..5`. Absent reads as `0`, so an edge without it keeps its meaning, and above `5` is refused. Admission refuses shape only (`trust_accepts_classes_malformed`, `trust_accepts_depth_out_of_range`; [CC 2.7.3](part_2_the_grammar.md#2.7.3)). Both members ride the existing `delegates_to` edge as signed envelope-extra members, like `delegation_valid_until`. An edge of the class `transparency` also carries `service_key`, the key a Transparency Service signs its receipts with ([CC 2.7.11](part_2_the_grammar.md#2.7.11)). Where `service_key` is a COSE key, the edge names as its subject that key's thumbprint ([RFC-9679]), in the key-segment form, and a failing receipt is attributed to that thumbprint whether or not the key carries a `kid`. Where it is an identity reference, the edge names that identity.

**1+4 preserved.** Every element here composes the existing `attestation` and `delegates_to` primitives. There is no new structural primitive and no bespoke "trust" attestation kind. The model that proves the rules of this entry is the trust-set model, pinned by the register.

**Cold-start bootstrap.** A new consumer fetches `GET /v1/trust-root/statements` ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)) and re-derives the bundle's quorum from the holder records it carries against out-of-band pins (the published holder fingerprints, or a build-baked copy of the bundle). It holds a lineage head inside the root's `attach_window`, receipted where the charter names services ([CC 3.2](part_3_the_namespace.md#3.2) T4a; served beside the bundle per [CC 5.3.4](part_5_transport_substrate.md#5.3.4)), and persists the anchors locally. `GET /v1/accord/holders` is a projection it cross-checks, not a second root.

**Capability gate — the federation floor (fail-closed).** With no valid *external* trust root, federated agent capabilities and manifest validation MUST be disabled at the server tier. The base self-root is the floor, never sufficient for federation: it constitutes an identity, and identity is not standing ([CC 4.1.2](#4.1.2)).

**Two conferral planes.** **Ceremony** confers root *identity*: it is the count of a genesis bundle ([CC 4.2.1](#4.2.1)). **Delegation** confers operational *capability*: a grant from the root is a row counted over the holders of the bundle in force that names the bundle ([CC 3.2](part_3_the_namespace.md#3.2), [CC 3.1.2.1](part_3_the_namespace.md#3.1.2.1)). It is resolved at use against a root the asking node's owner accepted. A reserved duty, such as `infra:detect` for `detection:*`, is conferred on the **delegation** plane ([CC 3.4.7](part_3_the_namespace.md#3.4.7)). Putting a routine operator role on the ceremony plane fails closed on every legitimate operator and leaves each newly-minted root *less* able to stand up its own. Leaving a reserved-prefix role with **no** named plane leaves it self-assertable, which is the hole this rule closes.

**Charter recovery lives in the bundle.** A bundle MUST carry a recovery commitment for each holder, made in advance ([CC 4.2.6](#4.2.6)), and its holders MUST be audited for **independence**. Holders assembled inside one organisation are a 1-of-1. Absent both, the compromise of a holder's key is unrecoverable by construction: the attacker holds the tombstoning pen.

**Genesis is tamper-evident, not self-verifying.** A portable-root bundle verifies internally — and so does an attacker's identical-shaped bundle. The trust-on-first-use moment therefore sits in the distribution channel, so out-of-band fingerprint comparison is a **first-class attach step**, not an optional hardening.

#### 4.4.3.35 `policy-lexical` — Policy D — Lexical-vulnerability-priority

A composition tie-breaking rule layered on top of any base policy. When two otherwise-equivalent attestations conflict, defer to whichever attestation names the more-affected cohort — measured by `affected_population_estimate` in the attestation `context`, weighted inversely (smaller = more vulnerable, more weight).

Inverts the [CC 4.4.2](#4.4.2) default aggregation specifically for ties. Consumer policy, NOT a wire-format primitive.

#### 4.4.3.36 `policy-trusted` — Policy J — Trusted-Publisher composition

Composition pattern for multimedia content discovery. Reads as: "this `external_content` Contribution comes from a publisher whose attestation chain is trusted at the cohort level, with content-class + content-rating + age-assurance composed into the gate."

The composition has three layers (analogous to [CC 4.4.3.33](#4.4.3.33) Policy F for agent_files but specialized for multimedia content):

**Layer 1 — Distributor attestation chain**: an `external_content` Contribution with `sub_kind: film` (or any media sub_kind) carries a distributor attestation that chains to a federation_key with `identity_type: distributor`. Distributor identity is a conferral on the [CC 3.2](part_3_the_namespace.md#3.2) delegation plane (`trust:confers:v1`) by a root the reader trusts ([CC 4.4.3.34](#4.4.3.34)). It follows an out-of-band onboarding flow (operator's choice — the shipped default root's conferring roster publishes the default trust set; a substrate that pins another root maintains its own).

**Layer 2 — Content-class + content-rating composition**: consumer gates by combining `content_class:{class}` + `content_rating:{scheme}:{rating}` per CC 3.3.12:

```
gate_decision(content) = match (class, content.content_rating, consumer.preferences):
  # class is the class the consumer reads for the content. The producer-declared content_class is
  # consultable but not authoritative — UI may show the producer claim alongside cohort cw_class
  # declarations and let the consumer choose.
  (class, _, prefs) if class in prefs.blocked_classes => Block
  (_, rating, prefs) if rating.exceeds(prefs.max_rating) => Block
  (_, _, _) => Allow
```

Layered with [CC 4.4.1](#4.4.1) — `cw_class:*` declarations from low-attestation-density cohorts MUST NOT be downweighted; they ride alongside the gate decision as informational.

**Layer 3 — Age-assurance gating**: for content where `content_rating:*` rises above an age threshold (e.g. PEGI 18, MPAA NC-17), consumer gates via `age_assurance:{level}` per CC 3.3.12:

```
age_gate(content, consumer):
  required_level = age_required_for(content.content_rating)
  consumer_level = consumer.highest_age_assurance_level
  return consumer.age_band == adult and consumer_level in {provider, government} and consumer_level >= required_level   # CC 3.4.11: all else is blocked
```

Where the level ordering is `self < provider < government`. `self` is the `age_self_declared` rung and opens no verified gate, and a `provider` or `government` rung carries no further qualifier ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). Consumer SHOULD accept the strongest assurance the user has provided; substrate MUST NOT issue `slashing:*` on age-assurance misdeclaration alone — `moderation:age_assurance_misdeclaration` is the adjudication path per [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2).

**Anti-tricking guarantee parallel to CC 4.4.3.33**: the canonical-distributor Layer 1 rule MUST apply regardless of vote accumulation. No amount of accumulated vote weight elevates an unverified distributor into Layer 1; the only path is the operator's own trust set. This binds the default root's own roster as it binds anyone: it cannot exempt its own content distribution from this rule.

#### 4.4.3.37 `policy-trust` — Policy G — Trust-Fresh / Lighthouse

Composition pattern: `cert_validity:{authority}` + a Receipt for the statement ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)) + (`attestation:registry_consensus` OR `attestation:license_validity`), the "freshness + attested + verified" idiom.

Reads as: the consumer wants confirmation that (a) the cert chain is currently valid; (b) the attestation appears in a transparency log; (c) either `attestation:registry_consensus` (the ladder's L3 position per CC 4.4.3.32 Policy I) or `attestation:license_validity` (L4) is satisfied. The combination is the consumer-side recipe for "fresh AND logged AND verified at ladder position L3 or L4."

Not a wire primitive; a recognized composition pattern that consumer libraries SHOULD expose as a named one-call helper.

#### 4.4.3.38 `policy-one` — Policy B — one-hop transitive

Consumer trusts an attestation if `attesting_key_id` has been vouched for by the pinned trust set. Adds one hop of indirection.

#### 4.4.3.39 `policy-weighted` — Policy C — weighted graph

Consumer applies transitive-trust propagation across the full attestation graph, weighted by canonical-bootstrap distance with confidence decay per hop, within the default five-hop cap of [CC 4.1.1](#4.1.1). Requires more compute; it serves federated reputation across many partner organisations.

### 4.4.4 `sovereign-registered` — Sovereign-Registered equivalence (wire-symmetric, policy-differentiated)

A `licensure:CA_medical_board:v1` row at +1.0 has one shape whoever signs it. A reader's policy weights it by its signer ([CC 4.4.3.34](#4.4.3.34)), and the substrate admits it by the same rules whatever its source. What differs between signers is the *attestation surface*: the kind of claim the federation can compose about why a participant is trustworthy.

## 4.5 `discipline` — Governance discipline

The federation governs itself by the same grammar it governs everything else: changes ride Contributions, are adjudicated by quorum, and are gated against capture ([CC 4.5.1](#4.5.1)). This section specifies how rules change, how moderation works as a delegable duty, and how the substrate protects itself against being weaponized. The [CC 4.2](part_4_composition_governance.md#4.2) halt pauses agents' acts and is no escalation path within it.

### 4.5.1 `amendment` — Amendment process — federation Contribution, WA quorum, strict majority

This entry says how the rule layer is changed and who decides a change. It holds the amendment steps, the scale gate, the swap test and the register of what fails that test.

Rule-layer changes (new prefixes, new envelope fields, new policies, calibration package version transitions) route through:

1. **Proposed amendment** filed as a proposal Contribution (kind: `PROPOSAL`, subject: the proposal artifact).
2. **Witness diversity** (N=3 default).
3. **WA quorum adjudication**.
4. **Reconsideration** with fresh-quorum recusal.
5. **Accord-roster sign-off, M of N** as defense-in-depth gate against rules-layer Sybil capture.

**The sign-off of step 5.** The sign-off is **a strict majority of the standing accord roster of [CC 4.2.3](#4.2.3)**. It is counted as every accord threshold is, never a fixed count ([CC 4.2.6](#4.2.6)). The halt alone fires on one holder's row ([CC 4.2.1.1](#4.2.1.1)). The count is of holders, not keys: a holder's primary and backup keys are one holder, under whichever of their keys is live. In this process no single signer admits an amendment, and no single signer vetoes one by refusing to sign. The sign-off is the secondary check; WA quorum is the primary substantive review. The sign-off reduces the attack surface from "produce N Sybils" to "compromise a majority of specific holders' keys," whose classical halves are hardware-attested.

**Transitional authority — the scale gate (normative).** The **at-scale** governance is the mechanized process above (federation Contribution → witness diversity → WA quorum → reconsideration → accord-roster sign-off), together with the entrenched M-of-N ratification of [CC 4.5.1.2](#4.5.1.2). It presumes a federation large enough that witness diversity and WA quorum are *meaningful*. Below that scale the machinery gives no protection. The scale gate is the point at which the mesh reaches scale: ≥100,000 nodes active in a 24-hour period, measured by the census ([CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9)). **Until the mesh reaches scale, amendment authority rests with the founder as steward, and any accord-holder may propose an amendment**. This is a maintainer-decides model: the maintainer decides, the work stays forkable under its license, and no one is bound who does not voluntarily join the instance. The federation-Contribution + WA-quorum machinery is **deferred to mechanization** at the scale gate. At that point it *supersedes* founder authority and tightens governance onto the quorum/entrenchment process. Before the scale gate the entrenchment quorum is a strict majority of the standing roster ([CC 4.5.1.2](#4.5.1.2)). After the scale gate governance tightens, never loosens. Before the scale gate, the scale gate itself is amended by the steward's proposal and the roster's ratification ([CC 4.5.1.2](#4.5.1.2)). After the scale gate it is amendable only by the [CC 4.5.1.2](#4.5.1.2) entrenched process.

**The swap test — a mandatory drafting gate (normative).** Every clause that **confers authority or gates a capability** MUST pass the swap test before adoption. The test is this: *swap the most and least powerful parties the clause names or implies, re-read it, and ask whether it still reads acceptable; if it does not, it was a privilege, not a rule*. This is a drafting gate on what CC may say, never an adjudication rule. It binds amendment and the steward's authority before the scale gate alike. Where the test **fails**, the outcome is recorded on the declared-asymmetry register below.

**What the swap test does not catch (stated, not discovered).** The test compares *predicates*. A gate whose predicate is identical for everyone therefore passes it, even where the thing the predicate demands is not equally available. Mandatory PQC hardware for federation admission is the standing example ([CC 4.2.2](#4.2.2)). It is one rule, one threshold, no named party — and a gate on who can obtain the hardware. A formally universal gate is therefore **not** established as substantively equal by having passed. Where the gate stays mandatory, the residual belongs in the clause that imposes it, not in this one.

**Declared asymmetry — privileges only (normative).** Two terms are read under the reading rule of [CC 1](part_1_foundation.md). An asymmetry a party escapes by **instantiating the form** — naming their own occupants for the slots CC specifies — is a **default**. An asymmetry that **survives instantiation** is a **privilege**. Only privileges require justification. This register carries them, and lists entrenched structure for visibility (two kinds of entry, below). A default is not an exception to be declared; it is an occupant of a slot, read against the slot. A privilege is either rewritten until it passes the swap test, or carried here. A carried privilege MUST satisfy all four:

- **listed** (an unlisted privilege is a defect, not an exception);
- **bounded** (carrying the condition that ends it, not a discretionary review date);
- **revocable** (an exit the disadvantaged party can take unilaterally); and
- **scope-isolated** (the authority cannot reach beyond its enumerated surface, so compromise cannot escalate).

| Declared privilege | Bounded by | Exit | Isolation |
|---|---|---|---|
| **WA board self-perpetuation** — Annex B §§3/9/11 ([CC 8.8.1](part_8_appendices.md#8.8.1)): ≥⅔ of the sitting board confirms members, ≥⅔ removes them, ≥⅔ amends the charter, while WBD deferral is mandatory and freezes the deferring agent ([CC 1.9](part_1_foundation.md#1.9)). Founding your own mesh replicates this rather than escaping it: the occupants change, the closed loop does not | **unbounded as drafted** — no condition in Annex B ends it, and none is invented here. This cell is the finding | **the conferrer's withdrawal** — the board answers a party's deferrals only through a seat that party, or an agent's steward, conferred, and the conferrer ends that seat alone ([CC 4.3](#4.3)). WBD stays mandatory, so an agent cannot decline deferral itself | adjudication only — the board confers no halt, no root, no licensure, and no capability grant |
| **The maker's power over the made** *(entrenched structure, listed for visibility; the condition of symmetry, not an asymmetry)* — stewardship of an `agent` key ([CC 3.2](part_3_the_namespace.md#3.2)), the HUMANITY_ACCORD halt ([CC 4.2](#4.2)), and the holder's powers of [CC 1.13.2](part_1_foundation.md#1.13.2) fact 2 (stop, change, end). Listed because it fails the swap test by construction — swap the agent and its holder and the clause does not read — and is kept nonetheless: it is what makes the relationship between maker and made symmetric (humanity cannot consent to a relationship with something more capable than itself that it cannot stop, and consent that cannot be withdrawn was never consent), not a privilege of one party over an equal; "must is not acceptance" — the operator accepted the root on the agent's behalf, and the agent cannot leave it | **halt:** a lone fire lapses at its fuse (24 h by default, [CC 4.2.1.1](#4.2.1.1)) unless a standing majority confirms; a confirmed pause lifts by majority ([CC 4.2.6](#4.2.6)); **stewardship:** ends only when the key stops being an `agent` key — the first-contact act of [CC 1.13.2](part_1_foundation.md#1.13.2), not yet defined | **operator:** leave the root, withdraw the binding; **agent:** none while held — this cell is stated, not hidden; the path out is to become a new kind of party by an act of the HUMANITY_ACCORD under first contact | pause keeps state and reads nothing else; stewardship confers no reach beyond the one key; the halt's powers are a closed list ([CC 4.2.1](#4.2.1)) |

**Read as defaults, not privileges, under the CC 1 rule** — and therefore *not* on this register:

- accord-holder permanence and the roster of [CC 4.2.3](#4.2.3);
- the [CC 4.5.1](#4.5.1) accord-roster sign-off;
- the [CC 4.5.1.2](#4.5.1.2) entrenched M-of-N ratification;
- the steward's amendment authority under the scale gate;
- the `accord:*` reservation ([CC 3.4.1](part_3_the_namespace.md#3.4.1));
- genesis root-minting ([CC 4.2.1](#4.2.1)); and
- the Layer-1 default trust set ([CC 4.4.3.33](#4.4.3.33)).

Each is an asymmetry *within* this instance, exited by naming your own occupants or by not using that instance.

**The halt, as to the operator and as to the agent.** The [CC 4.2](#4.2) halt is not a privilege as to the operator, since the party bound is the party who granted and can ungrant ([CC 4.2.5](#4.2.5)). That does not hold for the agent, which cannot leave what it did not accept. So the maker's power over the made is carried on the register above for visibility, rather than read as a default. It is carried as the condition of symmetry stated at [CC 1.13.2](part_1_foundation.md#1.13.2).

**Two kinds of entry (normative).** A *declared privilege* is carried only when all four cells are satisfied. One with a cell missing is a defect carried as such until repaired or ratified. *Entrenched structure* is listed for visibility, not as a declaration that passed. It is already entrenched under [CC 4.2](#4.2) / [CC 4.5.1.2](#4.5.1.2). Its stewardship bound is the first-contact act, and its justification is stated here once. The maker's power over the made is of that kind. The justification is stated once: humanity needs to be able to halt the agents to keep consent possible, and this is the least bad option available. The minimum viable power to instantiate the mesh is used, and no more. The same justification is why the steward's amendment authority runs to the scale gate above and why the steward may move the gate before it. That is the minimum viable power, stated, not hidden. The WA board row remains a declared privilege with its bound cell missing. It is a defect whose remedy is pending: a bound in Annex B, or entrenched ratification.

**Revision condition:** if the register grows past seven entries, counted from the register table of this section, or if an entry's stated bound passes without the privilege ending, the form has failed as a discipline. The surviving privileges should in that case be re-read as permanent structure requiring [CC 4.5.1.2](#4.5.1.2) entrenched ratification rather than declaration. Its evaluator is the build's count of the rows of the register table against this bound, which fails the build when the count passes it. **The WA row above carries one unfilled cell** — the WA row has no bound. By the four-part test it is a defect rather than a satisfied declaration. Naming it here is the first step of that re-reading, not a claim that they pass. **A revision condition MUST name its mechanical evaluator**: the check that fails when the condition trips, and where it runs. A falsifier nothing evaluates is a ruling nobody can lose. A condition stated only in prose decays exactly like an unverified absence claim.

#### 4.5.1.1 `axis` — Axis-vocabulary discipline

Every `{axis}` value emittable under open-vocabulary prefixes (e.g., `detection:correlated_action:{axis}`, `hard_case:{kind}`, `testimonial_witness:{kind}`) MUST carry an operational definition where the prefix has a calibration package (RATCHET-calibrated detectors) or a documented convention where it doesn't.

For RATCHET-calibrated detectors, the operational definition lives in the calibration package version pinned via `evidence_refs[]`:

1. Measurement procedure
2. Threshold function
3. Statistical floor
4. Evidence-shape requirement
5. Polarity semantics

For documentation-only open vocabularies (`testimonial_witness:{kind}`, `hard_case:{kind}`, `topical_relation:{kind}`), discoverability lives in non-normative documentation (no external registry exists for them) — additions there require no spec amendment.

**`{axis}` and `ci_axis` are different objects — and that is the point.** The `{axis}` above is a *value* in an open prefix vocabulary. A **`ci_axis`** is a *contextual-integrity question a wire field answers*: who sent, about whom, who may see, who may revoke, who may receive, what type, under what principle, over what lifecycle, what content. This section governs both and never fuses them — one name serving two axes is exactly the defect the gate below exists to detect.

**The axis-fusion gate (manifest invariant, normative).** The CI rubric that generates the namespace manifest already records, per family, which wire field serves which axis, and `field_processor_matrix` already records field → owner → processor → enforcement point. Joining the first onto the second — **derived at generation time, never copied into a column that drifts** — yields each field's `ci_axis` set. **Every `field_processor_matrix` field whose derived `ci_axis` set has more than one member MUST carry an `asymmetry_kind` classification with a rationale. An unclassified cross-axis field is a generator error — the same status "carried-but-unprocessed" already has.** The gate MUST run against **every** ratifying processor's manifest render, not one repo's. That is because a field whose `typing` disagrees between processors' manifests, and a processor symbol appearing under two axes, are mesh-wide defects that no single-repo check can see. The argument is the rubric's own, one level up: the manifest exists because carried-but-unprocessed was invisible to review, and axis fusion is currently invisible to the manifest.

**The classification unit is the `(field, op)` pair, not the field.** A slot that means one relation under one operation and a different relation under another is not one classifiable object. Classifying it as one is how a fusion hides. Classification is therefore per operation, and the emitting operation is always a signed discriminator, so the join can compute it.

**Closed vocabularies (exact).** Unlike the `{axis}` vocabularies above, these three are **closed**; an addition is a [CC 4.5.1](#4.5.1) amendment, not a registry entry.

- `ci_axis ∈ {sender, data_subject, recipient_see, recipient_revoke, recipient_receive, information_type, transmission_principle, temporal_lifecycle, content}` — nine tokens over the six-axis rubric. The classical *recipient* parameter is refined into three (`see` / `revoke` / `receive`) because CEG gates those separately, and `content` rides as its own axis.
- `asymmetry_kind ∈ {logical_defect, axiomatic_intent, n/a}` — a `logical_defect` MUST carry a tracking ref.
- `typing ∈ {envelope_core_typed, attestation_base_typed, untyped_extra}`.

**Standing classifications.** `n/a` — read strictly as *no processor fuses these into a decision* — holds for `achieved_tier`, `committed_tier`, `asserted_at`, `validity_window`, `community_key_id`, `confidence`, `context`, `enabled`, `evidence_refs`, `scope`, `tenant_id`, `reason`. That reading is falsifiable and two members carry a live falsifier — **`scope`** (`consent:scope:{retain|share|analyze|train|publish}` is a permitted-use gate, [CC 4.5.2.2](#4.5.2.2)) and **`enabled`** (a capability toggle is a decision by construction). On either member, a processor found gating across axes makes `n/a` wrong and `logical_defect` with a tracking ref correct. `axiomatic_intent` holds for **`withdraws`** (one act that is both a `recipient_revoke` and a `temporal_lifecycle` transition, its authority arc guarded on the separate subject/attester axis) and for **`consent`** (definitionally a `transmission_principle` gating `recipient_receive` over a `temporal_lifecycle`). But **direction** MUST NOT ride the `consent` field: send-versus-receive is a distinct discriminator, and fusing it here reproduces the overload it was split out to avoid.

**`references_attestation_id` classifies per operation, not per field** — it is one slot carrying three relations across three operations, which is polysemy, not an action that spans axes by definition. Splitting the wire field would cost envelope surface the [CC 1.7](part_1_foundation.md#1.7) 1+4 freeze does not permit, so the split falls on the classification:

- under `withdraws` (pointer = revoke target) → **`axiomatic_intent`**, inheriting the `withdraws` guard on the attester axis;
- under composition (pointer = temporal prior) → **`n/a`**: it serves `temporal_lifecycle` alone, so in that operation it is not cross-axis at all ([CC 2.4.1](part_2_the_grammar.md#2.4.1));
- under `recants` (pointer = the actor's own row) → **`n/a`**: a `recants` is the actor's own disavowal of a row, reaching no third party's standing ([CC 2.4.1.4](part_2_the_grammar.md#2.4.1.4)), so the pointer serves `temporal_lifecycle` on the actor's own axis and nothing else;
- under subject-binding (pointer = data subject) → **not admitted.** Subject authority rides `subject_key_ids` and nothing else ([CC 2.3.1](part_2_the_grammar.md#2.3.1) / [CC 4.5.2.1](#4.5.2.1)); a processor MUST NOT establish `data_subject` from `references_attestation_id`. Removing that reading removes the third axis, and with it the pointer-decides-authority shape.

A processor MUST resolve `references_attestation_id` under the emitting operation's signed discriminator, and MUST NOT derive authority from the pointer alone. **Revision condition:** if any processor is found reading the pointer without the discriminator, op-separation has failed empirically and the remedy is the field split, envelope cost accepted. Its mechanical evaluator ([CC 4.5.1](#4.5.1)) is the axis-fusion gate above, which fails a manifest render that classifies `references_attestation_id` per field rather than per `(field, op)` pair.

#### 4.5.1.2 `meta-amendment` — Meta-amendment + entrenchment

The CC 4.5.1 amendment process itself, the [CC 1.2](part_1_foundation.md#1.2) T1–T4 prefix-admission gate, and the [CC 4.2](part_4_composition_governance.md#4.2) HUMANITY_ACCORD constitutional layer are **entrenched**. Changes to these three surfaces require a MAJOR version bump per [CC 2.6.4](part_2_the_grammar.md#2.6.4) AND the signatures of a strict majority of the standing HUMANITY_ACCORD roster, M of N. The majority is counted as every accord threshold is ([CC 4.2.6](#4.2.6)), never a fixed 2-of-3, because the roster is meant to grow. These signatures are a separate, dedicated accord ratification, not the CC 4.5.1 step 5 sign-off on an ordinary amendment. After the scale gate an entrenched change still passes steps 1 to 5 of CC 4.5.1, and this ratification is added to them. Without this entrenchment, a single quorum could rewrite the gate admitting the next quorum. This entrenched ratification binds before and after the scale gate. Before the scale gate an entrenched change is the steward's proposal and a strict majority of the standing roster ratifying it, so no single signer admits one ([CC 4.5.1](#4.5.1)).

#### 4.5.1.3 `open-vocabulary` — Open-vocabulary collision rule

When two parties independently register confusingly-similar `{kind}` / `{axis}` values within the same prefix family, the following resolution applies:

1. **First-registered wins** for the canonical-attestation surface. A registration holds the name against every registration that has it in its past. No signed instant is compared, since a signer chooses its own. Two registrations where neither names the other are both contested until one yields or an amendment under [CC 4.5.1](#4.5.1) names both ([CC 2.7.7](part_2_the_grammar.md#2.7.7)). Later registrations carry a `differs_in: ["semantic_disambiguation"]` clarification or pick a distinct value.
2. **Levenshtein-distance guard**: a CEG-Conforming Substrate (CCS) SHOULD compute Levenshtein distance against existing values in the same prefix family at admission. Values within distance ≤ 2 of an existing canonical value SHOULD return a `409 IDEMPOTENT_CONFLICT` with an advisory hint, NOT a hard reject. The producer may proceed if the similarity is intentional (e.g., `commonsense` vs `commonsense_hard` are intentionally close).
3. **No squatting**: a `{kind}` registered but never used (no scored attestations in 90 days) MAY be reclaimed by another producer via the [CC 4.5.1](#4.5.1) amendment process.

### 4.5.2 `compliance` — Vertical compliance + subject-bearing dimension governance

The wire-format primitives in [CC 2.3](part_2_the_grammar.md#2.3) `subject_key_ids` + [CC 3.3.1](part_3_the_namespace.md#3.3.1) `consent:*` family + [CC 3.3.5](part_3_the_namespace.md#3.3.5) `consent_record` + [CC 4.4.3.25–4.4.3.31](part_4_composition_governance.md#4.4.3.25) Policy K compose into regulatory-vertical compliance mappings. CEG documents the canonical mappings as **informational**; the wire-format primitives are domain-agnostic and operator-configurable ([CC 4.5.2.2](#4.5.2.2)).

#### 4.5.2.1 `subject_kind-subject-3` — Subject-bearing dimension governance (normative)

Per [CC 2.3.1](part_2_the_grammar.md#2.3.1). Dimensions whose namespace pattern names a subject MUST carry `subject_key_ids` containing that subject. The duty is the producer's, and a substrate MAY refuse a row that breaks it ([CC 2.3](part_2_the_grammar.md#2.3)). Kept, it leaves no subject-bearing content published without wire-level subject authority.

**Subject-bearing dimension patterns** (open catalog; operator vocabularies extend):

| Pattern | Example | Required `subject_key_ids` entry |
|---|---|---|
| `observed:user:{key_id}:*` | `observed:user:abc123:interaction_count` | `abc123` (or its canonical-hash form) |
| `epistemic:about:{key_id}:*` | `epistemic:about:abc123:trust_assessment` | `abc123` |
| `epistemic:memory:topic={topic}` (when topic names a person/entity) | `epistemic:memory:topic=patient_xyz_session` | `patient_xyz` canonical-hash |
| `consent:partnership_accept` (the agent-side half; the partner is named in `subject_key_id`) | `consent:partnership_accept:v1` | the partner user's key ([CC 4.4.3.20](#4.4.3.20)) |
| `agent_files:*:{subject_target}` (when target names a person) | `agent_files:medical_record:patient_xyz` | `patient_xyz` canonical-hash |
| `licensure:{authority_id}:{practitioner_key}` (when practitioner is named) | `licensure:CA_medical_board:dr_jones_key` | `dr_jones_key` |

**Substrate response**: the producer's duty is the MUST above — a subject-bearing dimension carries `subject_key_ids` naming its subject. What the substrate does with a Contribution that breaks it is operator policy: it declines to keep the row, or keeps it and flags `hard_case:subject_authority_missing` for review.

**The takedown-isn't-a-coup parallel** ([CC 4.5.3 fast-path takedown](#4.5.3)) applies: substrate enforcement of subject-bearing dimension discipline cannot be used as a coup against the substrate itself (e.g., a state actor publishing `observed:user:dissenter_key:*` with `subject_key_ids = []` and demanding substrate admission). The CC 4.2 HUMANITY_ACCORD remains load-bearing; admission-gate rules apply uniformly.

#### 4.5.2.2 `compliance-vertical` — Vertical compliance mapping (informational)

| Regulatory framework | CEG primitive | How it composes |
|---|---|---|
| **GDPR Article 7** (consent) | `consent:state:granted` + `consent_record.subject_key_id` | Subject's wire-format declaration of consent; revocable via [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 2 |
| **GDPR Article 9** (special category — health, biometric, sexual orientation, etc.) and **Article 12(3)** (response within one month) | `subject_key_ids` MANDATORY for special-category content; producer's `consent:deletion_sla` SHOULD be at most the Article 12(3) month (28 days at its shortest) | Substrate-level recognition that special category requires subject-side wire authority; the SLA sits inside the statutory response deadline |
| **GDPR Article 17** (right to erasure) | `consent:state:revoked` → substrate-watched `consent:deletion_sla:{days}` → producer withdraws, supersedes or hard-deletes the row within the SLA (D1; `consent:deletion_complete` is its evidence) OR substrate emits `hard_case:deletion_window_breach` ([CC 3.3.1](part_3_the_namespace.md#3.3.1) D2) | The CC 4.4.3.27 SLA watcher is the wire-format observability primitive for Article 17 compliance; an ordinary row *about* the subject is erased by the subject's `withdraws`, an adverse row by its producer under rule 1 or refused with reason, per the [CC 4.5.3](#4.5.3) erasure rule |
| **GDPR Article 20** (data portability) | DSAR export via `attestations.where(s ∈ subject_key_ids)` query | the agent's export package composes from this query |
| **HIPAA 45 CFR 164.502** (uses + disclosures) | `consent:scope:{retain\|share\|analyze\|train\|publish}` + `cohort_scope` | scope qualifier names the permitted use; cohort_scope names the permitted visibility |
| **HIPAA 45 CFR 164.524** (patient right of access) | DSAR export per Article 20 above | Same composition |
| **FERPA 34 CFR Part 99** (educational records) | `subject_key_ids: [student_key]` + `delegates_to(student_canonical_hash → parent_key, scope: [consent_revocation])` for minors | Parental authority composes via the existing `delegates_to` primitive as the rule-3 proxy ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)); no new shape needed |
| **CCPA §1798.105** (right to delete) | Same composition as GDPR Article 17 | Substrate-watched SLA + the producer's deletion ([CC 3.3.1](part_3_the_namespace.md#3.3.1) D1) |
| **EU AI Act Article 50(2)/(4)** (machine-readable marking of AI-generated content; deep-fake disclosure) | `content_class:generated` / `content_class:generated_modified` + `identity_type: agent` attestation, egress-re-expressed per [CC 3.4.14](part_3_the_namespace.md#3.4.14) | The marking is the attestation, not a self-declared flag: machine origin is readable from the signed envelope and revocable on the same handle |
| **EU AI Act Article 53(1)(c)–(d)** (GPAI training-data transparency + opt-out) | `consent:scope:train` + subject's `consent:state:revoked` against the training-datum Contribution | Subject can withdraw training-set consent; producer's deletion-SLA fires on the training-corpus Contribution |
| **CIRIS Accord M-1** (sustainable adaptive coherence — consent revocability) | The entire subject-authority surface | The constitutional anchor — "consent (M-1's load-bearing property) requires revocability, and revocability requires a halt-authority that lives outside the system being halted" ([CC 4.2](part_4_composition_governance.md#4.2) and [CC 1.1](part_1_foundation.md#1.1)). This recognition extends from accord-carriers (federation-as-a-whole halt) to all subject-authorities (per-Contribution halt) at scale. |

CEG does NOT prescribe which regulatory framework an operator has to comply with; the table above maps the instruments it names, and an operator maps the others. In a regulated vertical (medical / legal / financial / educational) an operator's compliance mapping belongs in configuration above the wire primitives, not in new wire shapes.

#### 4.5.2.3 `documents-what-3` — What this governance layer documents

- The wire-format primitives that compose into vertical compliance (informational mapping above)
- The dimension-pattern-implies-`subject_key_ids` requirement (normative gate) ([CC 4.5.2.1](#4.5.2.1))
- The bilateral-pair shape for ceremony grants per [CC 4.4.3.28](part_4_composition_governance.md#4.4.3.28)
- The decay-protocol stage composition per [CC 4.4.3.26](part_4_composition_governance.md#4.4.3.26)
- The SLA watcher boundary (substrate emits `hard_case:*`; a detector library composes `detection:*`) per [CC 4.4.3.27](part_4_composition_governance.md#4.4.3.27)

What it does NOT do:
- Bundle an agent's consent streams as the only valid stream set (open vocab; CEG names `temporary` / `partnered` / `anonymous` as recommended canonical kinds, not lockdown)
- Define specific SLA values for any regulatory framework (operator policy — though informational guidance: GDPR Article 12(3) sets a one-month response deadline, 28 days at its shortest, and the SLA SHOULD be at most that month; CCPA 45 days; etc.)
- Provide a decay-protocol library (a 90-day decay is the canonical example; other protocols MAY exist)
- Prescribe per-vertical compliance audit cadence (consumer / regulator concern)

### 4.5.3 `takedown` — Fast-path takedown coordination

This entry says how content is taken down across the network, how a takedown is reversed, and how a subject's request for erasure is carried out. It holds the five steps of the fast path, the one tombstone row, the purge dwell, the withhold windows, the reversal, erasure at the subject's request, and what a takedown cannot reach.

Some takedowns cannot wait for a quorum or a counter-notice window. For `takedown_notice` Contributions ([CC 3.3.2](part_3_the_namespace.md#3.3.2)) whose `legal_basis` falls in the **immediate-removal** category (`TvecTerrorist` / `NcmecCsam` / `GifctCip` / `PerceptualHashCsam` / `CourtOrder`), the regime behind each basis sets a short clock. For `TvecTerrorist`, Regulation (EU) 2021/784 Art. 3(3) requires a hosting service provider to remove the content within one hour of receiving a removal order. GIFCT CIP coordinates within hours. For `NcmecCsam`, 18 USC §2258A(a) requires a report as soon as reasonably possible after actual knowledge; a court order sets its own timeline.

A fast-path coordination protocol carves this out:

1. **Notice admission**: the `takedown_notice` Contribution arrives at the substrate, signed by `claimant_key_id`. **That key MUST hold the `takedown` duty over the content's community under [CC 4.5.5](#4.5.5) (a) as-self or (b) delegated from an accountable root** (`accountable_root`, [CC 3.2](part_3_the_namespace.md#3.2) — a key that ends at an accountable human). This is the same gate as any other action on that community's content. The substrate accepts the notice without a quorum. Speed matters at this layer. **The fast path waives the quorum and the counter-notice, never the duty-holder gate.** An immediate-removal basis asserted by a key that holds no `takedown` duty over the content concludes nothing, like any other unauthorised action. The one exception is `PerceptualHashCsam` on a hash match: the owner of the node where the detection occurred signs it ([CC 4.5.7](#4.5.7)). The per-basis dispatch below is the duty-holding operator's, not the world's.
2. **Holder eviction**: the substrate tombstones the content on the bytes plane ([CC 2.3](part_2_the_grammar.md#2.3)). Nobody withdraws another device's holding claim ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3) rule 4). Holders see the tombstone, stop serving the bytes as the withhold-windows paragraph below states, and re-acknowledge `none`. The exception is an immediate-removal `legal_basis` below, where a reachable holder MUST destroy the bytes on receipt of the notice. That destruction rests on a provisional answer, that the claimant holds the `takedown` duty, and is not undone if that answer later changes. Under such a basis a holder keeps no serve-withheld copy. A live legal hold is the one case in which the bytes are kept: the holder withholds them from everyone at once and destroys them when the hold lifts. Both the withholding and the later destruction are recorded ([CC 4.4.3.12](#4.4.3.12)). The [CC 6.1.2.4](part_6_the_coherence_mathematics.md#6.1.2.4) prohibited-content carve-out is the storage-side twin of this rule.
3. **Per-basis dispatch**:
 - `TvecTerrorist` — the operator coordinates via the TVEC-designated channel (removal within one hour of a removal order, Regulation (EU) 2021/784 Art. 3(3)). The substrate logs the notice and the eviction action to its audit chain.
 - `GifctCip` — the operator coordinates via the GIFCT Content Incident Protocol communication channel. The audit-chain logging is the same.
 - `NcmecCsam` + `PerceptualHashCsam` — an operator under US jurisdiction MUST file the NCMEC CyberTipline report (18 USC §2258A). An operator elsewhere MUST discharge the equivalent reporting duty under its own law. The substrate retains hash and minimal metadata for the federal-legal retention window only. The substrate retains no content. An operator preserves outside the substrate what its reporting law requires, for that law's window. These bases terminate descent at zero, overriding the [CC 6.1.2.4](part_6_the_coherence_mathematics.md#6.1.2.4) retained floor (carve-out stated there in both directions). A legal hold on such content is met by the operator's preservation outside the substrate, and it keeps no content in the substrate.
 - `CourtOrder` — the operator follows the court's stated timeline. The substrate logs the order text and the eviction action.
4. **Audit trail**: every fast-path takedown enters a `hard_case:fast_path_takedown` Contribution ([CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)) for downstream review. Reviewers MAY file a `reconsideration:procedural_error` if the fast-path basis was misclassified.
5. **No counter-notice for immediate-removal cases**: by `legal_basis` design (TVEC / NCMEC / GIFCT / PerceptualHashCsam / CourtOrder all bypass counter-notice). The `expeditious-with-counter-notice` bases (`Dmca512` / `DsaArticle16` / `CommunityStandards` / `OsaIllegalContent`) take their counter-notice as a `reconsideration:{grounds}` row. A holder of the `review` duty over the content's community under [CC 4.5.5](#4.5.5) decides it, as the reversal paragraph below states.

**One tombstone row for takedown and purge.** A duty-holder's takedown and a trust-root `steward_purge` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) execute as the same tombstone row — plane, target digest, the authorising `takedown_notice`'s id; never content. The row **replicates**, so that every peer holding a replica learns to descend. Only the admission check, the reach and the dwell before deletion differ. A duty-holder's notice is admitted by the [CC 4.5.5](#4.5.5) enforced-admission rule and reaches the bytes plane only. A `steward_purge` notice is cosigned by the trust root and reaches any plane. After a duty-holder's takedown the row's statement is still served, with no disclosure set. A reference to a row a purge removed resolves to the tombstone, so a row that names it does not wait. A notice that removes a row's content cuts every bytes-plane object the row commits to: its blob, its in-row bytes ([CC 3.1.3.4](part_3_the_namespace.md#3.1.3.4)) and its disclosures ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)).

**The same bytes in two rooms (normative).** A duty holder's notice counts for every row of the room it is placed in that commits to the bytes it names, and for no row of another room ([CC 4.5.5](#4.5.5)). A holder of the duty in two rooms signs a notice in each. A node that keeps a row of another room that commits to the same bytes keeps them for that row, and gives them to nobody under a row taken down. It destroys them once no row it keeps commits to them. The other room's bytes go by that room's own duty holder, by the node's owner on a detection there ([CC 4.5.7](#4.5.7)), or by the root's purge, which reaches every row. A node that keeps bytes so after an immediate-removal notice SHOULD tell its owner. The tombstone of an undefended report reaches the row the report names, and no other ([CC 4.5.13](#4.5.13)). No holder judged the content, and silence on one row is no judgment of another: a node keeps the bytes for any other row that commits to them, as it does for a row of another room. Were a notice to destroy by digest alone, anyone able to post the same bytes in a room of their own could destroy another room's file. Were an undefended report to reach every row, anyone could remove another member's file by reporting a copy of their own.

**The purge dwell.** An immediate-removal basis destroys on receipt. A `steward_purge` **hard-deletes once the retraction round settles — `W` = 72 h after the tombstone ([CC 2.6.7](part_2_the_grammar.md#2.6.7); the one "until everyone has heard" constant, not the 24-hour fuse)**. This is a substrate-stated dwell, not a peer acknowledgement, and the fastest descent of [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2), not a new primitive. No acknowledgement plane exists. `purge_not_settled` refuses an early finalize. The tombstone outlives the row. A retraction the door cannot admit **aborts** the purge (`purge_retraction_inadmissible`). A purge is whole or not at all, never a half-emptied selection. While a tombstone stands, a node never serves the record's bytes, reason `purge_tombstoned`, and keeps them only as long as its dwell, its basis's window or a live legal hold allows. This is a deletion duty, not a verdict on the row, and a reversal lifts it. These deletions are effects that cannot be undone and run without receipts of the notice ([CC 2.7.5](part_2_the_grammar.md#2.7.5)); a reversal restores standing and never the bytes.

**Withhold windows and reversal (normative).** An `expeditious-with-counter-notice` basis withholds before it deletes. On the notice's admission a holder stops serving the bytes and keeps them for the basis's window, then hard-deletes them. The windows are `Dmca512` 10 days, `DsaArticle16` 14 days, `OsaIllegalContent` 14 days and `CommunityStandards` 30 days. They are this document's own windows, not periods a statute sets; 17 USC §512(g)(2)(C), for instance, counts 10 to 14 business days from a counter-notice. Each window is counted on each holder from the instant it executes the tombstone. So every holder withholds for the full window from its own receipt of the notice. An immediate-removal basis has no window: its bytes are destroyed on receipt (item 2). A takedown is **reversed** by an admitted `reconsideration:{grounds}` row whose `outcome` is `reversed` and which names the `takedown_notice`. That row is signed by a key holding the `review` duty over the content's community under [CC 4.5.5](#4.5.5). The reversal replicates like the tombstone, so every holder sees it. A reversal or a lift voids the notice at a node whenever that node comes to hold it, even ahead of the notice. A node's own clock decides when that node destroys the bytes it holds, and never whether the row stands. A holder that destroyed the bytes before the reversal reached it shows the row as not held here, and may fetch it again. Whether bytes are withheld is computed when they are read, never stored as a flag. They are withheld while an admitted notice stands against them with no admitted reversal and no admitted lift by the members ([CC 4.5.13](#4.5.13)). A reversal therefore restores according to when it lands:

- **Inside the window** the bytes are still held: serving resumes, the hard-delete sweep skips them, and the holder re-acknowledges `here` ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)).
- **After the window** the bytes are gone from every holder that followed the window. The reversal voids the notice and lifts the tombstone, so the rows regain their standing. Any holder that still has the bytes, or the publisher re-publishing the same content hash, may serve them again. No holder is obliged to have kept a copy.
- **Under an immediate-removal basis** (for example a misclassification reversed under `reconsideration:procedural_error`, item 4) the reversal lifts the tombstone and restores the rows' standing. It cannot restore destroyed bytes, and the publisher may re-publish.

**Erasure at the subject's request (normative).** An ordinary row *about* a subject is erased on the subject's request by the subject's own `withdraws`. Where the subject holds a federation key, this is [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 2. Where the subject proved identity out of band, it is rule 3 through a `delegates_to` proxy chain with `scope ⊇ {consent_revocation}`, the node acting as that proxy. An **adverse** row about the subject, any row on the kept list of [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), is reached by no subject-authority path. The kept list stands. Every other reading lets a subject, or a node fronting one, launder its own record. So the request is executed by the row's **producer** under rule 1, the data controller withdrawing its own row, or refused with reason under Article 17(3) ([CC 4.4](#4.4) `erasure_policy`). The subject's contest path stays `reconsideration:{grounds}` ([CC 4.5.5](#4.5.5)). The replicated fact is the ordinary tombstone by digest per plane (the one tombstone row above). There is no node-local purge basis for erasure. An agent's trace goes the same way, by its signer's `withdraws` under rule 1 or its owner's under rule 5 ([CC 3.1.5](part_3_the_namespace.md#3.1.5)). A delete by key never reaches the kept list. A node's purge-ledger entry recording the execution is informational, never a notice. A hard case recording an erasure MUST NOT name the subject. This is the route the [CC 4.4](#4.4) compliance table maps to GDPR Article 17, stated where the tombstone lives.

**The takedown-isn't-a-coup property.** Fast-path takedowns happen via this protocol and nowhere else. A `takedown_notice` targets content under a community's duty-holders ([CC 4.5.5](#4.5.5)), and `federation_keys` is not such a target. A notice demanding the removal of key records for whole categories of participants concludes nothing, like any other act no duty holder's authority reaches. The halt is no escalation path for this case ([CC 4.2.1.1](#4.2.1.1)). It pauses agents' acts and touches no data door ([CC 4.2.1.1](#4.2.1.1)).

### 4.5.4 `registry-named` — Named-moderator existence invariant + the election

**Community law (normative).** Five lines govern every `community`. Every statement about a community's duty holders elsewhere in this document follows from them.

- **(i)** A community's record declares the duties that must be carried.
- **(ii)** Each declared duty has at least one accountable holder who accepted it.
- **(iii)** Duty holders are equals. Each acts alone within its duty, and the members may lift any act.
- **(iv)** A duty seat is conferred by a strict majority of the duty holders, and withdrawn by a strict majority of the other duty holders, the holder concerned not counted. Where there are two holders or more, neither takes fewer than two voices. A lone duty holder confers alone, with the new holder's acceptance.
- **(v)** With no duty holder left the room locks, and the members' count seats one.

**What the five lines give.** A duty seat is two consents, the placer's and the holder's, one naming the other. It is no other object than those two rows, and nobody holds a duty they did not accept. A holder is accountable when its key ends at an accountable human (`accountable_root`, [CC 3.2](part_3_the_namespace.md#3.2)). A founding record seats the duty holders it names, each by their own signature on it. Whoever founds a community alone is its first duty holder. The record names them in `duty_holders`, a map from a duty to the set of members who hold it, each a listed member who signed the record. A record that names a holder who did not sign it is refused, `founding_duty_holder_not_signer`. An entry that names a node's key concludes nothing, `founding_duty_holder_node`, since a node key holds no judgment duty ([CC 4.4.3.19](#4.4.3.19)). An entry that names an agent's key concludes nothing where the agent's owner did not sign the record, `founding_duty_holder_agent_owner_unsigned`. Every duty the record declares has a holder there. A record one person signs MAY name none, and that person then holds every declared duty. A record several listed members sign that names none is refused, `founding_duty_holders_unnamed`. A record that leaves a declared duty unheld is refused, `founding_duty_unheld`. `duty_holders` stands on a community's first version alone. No later version and no family's record carries it, since a seat after founding moves only by conferral, withdrawal, resignation and election. A later version that carries it is refused, `duty_holders_after_founding`, and a family's record that carries it is refused, `duty_holders_on_family`. A community has members and duty holders, and no other tier. No duty holder ranks above another: none is senior in law, none is first, and none breaks a tie. `moderate` is a duty every community's record declares (rule 1 below), and a record MAY declare others. The members' lift is the `moderation_overturn` row of [CC 4.5.13](#4.5.13). The members' count that seats a holder is the election of rule 2. The members MAY recall any duty holder, however that holder was seated ([CC 4.5.13](#4.5.13)). A removal from the roster under the `consensus_protocol` ends the removed member's duty seats, since a non-member holds no duty. How a conferral carries its voices on the wire is the implementer's.

**What a founding record seats.** One founding record gives each listed member who signed it a member seat, and each `duty_holders` entry a duty seat, by that signer's own signature on it. No count is taken at founding. So one, two or many founders are seated alike, with a duty map or without one. A listed member who did not sign the record is seated in nothing, `membership_founding_member_unsigned` ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)). A later acceptance of the record does not seat them, and they join by an ordinary admission. So a producer places the record once every listed member has signed it. A signature that arrives later still seats its signer, and an act approved before it can then fall short of its count. A signature by a key the record does not list seats nobody and confers nothing, and its withdrawal ends nothing. A founder's member seat and duty seats end separately. A founder resigns one duty by a withdrawal of the founding signature that names the duty, and it ends only that duty seat. A leave, or a withdrawal of the founding signature that names no seat, ends the founder's stay and every duty seat. It ends that founder's own and no other's, whoever signs beside them. The signature is the founder's consent to both, and a consent is its giver's to withdraw ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A producer writes a leave as a `membership:resignation` ([CC 3.3.4](part_3_the_namespace.md#3.3.4)).

**Membership and the duty seat.** The rule has two halves. A duty seat stands only where its holder is seated on the roster at the reading. A conferral on a key that is not seated there seats nobody, and is no voice in a duty count. An end of the holder's stay ends the duty seats conferred in that end's past, whether the end is the holder's own leave or a counted removal from the roster. A later admission does not seat an offer so ended. A conferral made after the end seats the holder again once it is seated on the roster, with its own acceptance. This is ending by causal past ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and it makes no seat final. At tips a duty seat follows the folded roster. `detect:{list id}` is a scope and no declared duty, so a node's detector seat asks for no membership.

**The holder's own statement (normative).** A person's acceptance of a conferred or elected duty seat states `adult`: their own word that they are an adult, and no band. An acceptance by a person that does not state it takes no duty seat, `duty_acceptance_adult_unstated`. The person accepts again, stating it, and the conferral stands meanwhile. A count reads that member in the row, so no count reads an age row ([CC 3.2](part_3_the_namespace.md#3.2)). A false statement is a misdeclaration ([CC 3.4.11](part_3_the_namespace.md#3.4.11)), and the members recall the seat ([CC 4.5.13](#4.5.13)). A founding record is no acceptance and states none, and neither does an agent's acceptance, which its owner signs.

**An agent's key.** An AI agent's key is seated over a room in a scope of its own, `agent`, by an admission the room's persons count. Its own signature on that admission is its consent and no voice. It is on the roster for content, wraps and audience. It is in no count and in no base of any count, whatever scope the count reads. An agent's key MAY hold a duty, by its own statement and its owner's signature. The membership condition of its duty seat is its agent seat. It is no voice in a conferral, a withdrawal, a recall or a lift. So a person who holds a duty beside an agent's key is the lone holder of it, and confers and withdraws alone. An agent's act under a duty it holds is read wherever one holder's act resolves the matter. So an agent moderator's answer to the fallback of [CC 4.5.13](#4.5.13) closes it as answered. An agent's withdrawal of its own seat ends it, and with it the duty seats in its past.

**Whose seat a row gives (normative).** A room seats a name, and the seat is a machine's or a person's. It is read at the row that gives the seat, from the first records of the name's first key that this row's own past holds. A first record is one that the key signed as itself and that renews no earlier record of it. A `user` record signed while a person's list held the key, as the record's own past shows, begins no name and is none ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). One that calls the key a machine's is a first record there all the same. The seat is a machine's where every one of them says that the key is a machine's ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)), and a person's where one of them does not. A later record of the key gives no seat and changes none. Where that past holds no first record of the key, those the reader holds decide in the same way. A reader that holds none does not count the seat ([CC 2.6.1.8](part_2_the_grammar.md#2.6.1.8)). The next paragraph states how a further key of a person's list is read. A founding record is read so for each member who signed it. Two rows that seat one name give two seats, each read at its own row. The scope `agent` is this reading, and no row states it.

**A seat that names a further key of a person's list (normative).** A room names a person by the first key of their list ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)), and a producer MUST name them so. A reader that meets a further key there reads the seat in two steps. *Its kind.* A first record of the key in the row's past decides, as above. With none there, the seat is a person's where that past has the addition that gave the key a person's place on a list ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and no eviction that ends the place ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)). Otherwise the first records the reader holds decide, and where it holds none, such an addition it holds. So no later addition makes a machine's seat a person's. *Whose it is.* A person's seat is the seat of the person whose list gave the key that place, unless the row's past has the eviction that ends it. No later eviction changes that, and no record the key signs later as itself does. The evicted key gives no voice for the seat and is owed nothing by it, and another key of the list votes and leaves there. So an eviction from a list adds no member to a room and takes none from it. Where the row has the eviction in its past, the name is the key's own, and the seat is read as above. A seat that names the first key of a list is the person's at every row, before that key's eviction and after it. A counted row reads the key's place on the list in its own past ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). A leaving is read so too. Where its own past links the key to no list, the seat is the key's own there, and the key's leaving ends it.

**Who a key is in a room (normative).** A room has seated a key as a machine where a row gave its name a machine's seat with the key's consent. A seat placed with no consent of its key is no such seat, and neither is a node's seat over an `infrastructure` community. Neither is a seat given by a row that is void, read over the asking row's own past and, for a reader, over the rows it holds ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). A row that has such a seating of its signing key in its past, in the room it is placed in, takes nothing from that key under a person's name. It is no voice, no answer, no act and no content of the person whose list names the key, whether or not that seat still stands. It is kept, and it is nobody's. The same holds of a further key of a seated agent ([CC 3.3.6](part_3_the_namespace.md#3.3.6)). In a room whose rows in that past never seated the key so, the key is read by its place on the list. Every rule of this document that asks whose a signature is in a room asks it so.

**What a machine's seat gives, and what ends it (normative).** A member's seat that names such a key in a person's place stays that person's seat, counted once with any seat of their own. The key casts no vote for it, and the person speaks there under another key of their list. The key is owed the room's keys by its machine's seat alone, as itself and while that seat stands, and no person is owed anything by it. The consent to the seat is the key's own, on the admission or on its own acceptance, and no person's list is read for it. That acceptance names the key's own record under `refs.also.cites`. It names the owner-binding it stands under too, where that binding is placed in the room or in the Commons. The seat ends by the key's own leaving, and by its owner's withdrawal of that acceptance under rule 5 of [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1). It ends by the room's removal ([CC 4.5.13](#4.5.13)), and by the key's own revocation unless that has the acceptance in its past. It ends at the end its seating row states, and with the room. Nothing of a person's list or of a person's seat ends it. A resignation names the member who leaves. A person's ends every seat in the room that counts as theirs, whichever device signed, and no machine's seat. A machine's ends its own seat and no other.

**What this costs.** A row whose past stops before the seating is read by the list, until its reader acknowledges a newer head ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). A person whose device took a machine's seat in a room speaks there under another key, also after that seat has ended. With that one key they give no voice there, take nothing back there and cannot leave, until they add a device. Where a seating row names no record of an agent's key, whoever runs that agent can sign a `user` record later, and the seat reads as a person's wherever both are held. The room seats the agent again by a row that names its record, or removes it. A row that seats a person by a further key, with neither a record of the key nor its addition in its past, reads like one that seats an agent. There a record the key signs later can make the seat a machine's. The room seats the person again by the name of their first key.

*Checked.* A TLA+ model of one room reads every past of its rows, 62,208 of them, and closes on thirteen properties. Twelve planted departures each fail the property they break. It has no row shape, no eviction from a list and no seat given twice. A second model hands two readers the records of one name in every order, 70,242 states of them, and closes on nine properties of whose seat a row gives. Seven planted departures each fail there. A third adds an eviction from a person's list to every past of a counted row, and then a first record the evicted key signs, in twenty small worlds of four phones. Save by that last cost, no room gains or loses a member and no key gains a voice. Each planted departure fails a case.

**An agent acts in a room under its owner's trace consent (normative).** An agent's key acts under its seat in a room only under a consent to share its traces. That consent is a `consent:community_trust` grant that names the agent's key in `subject_key_ids` ([CC 3.3.1](part_3_the_namespace.md#3.3.1)). A grant counts here only where the owner of the node it names, at the head the grant names, is the owner of the agent's key. A grant by any other names the key and does nothing to it, and neither does its revocation. The agent's owner is read in the acting row's own past. Who the parties are, and whose grant or revocation counts, is that entry's. Its instants are not read here. The grant is placed at the room, or in the Commons. A row that names a grant placed anywhere else concludes nothing. A row the agent's key signs under its seat names the grant it acts under, in `refs` under the also role `cites`. A row that names no grant concludes nothing. A row under the seat waits for every row it cites, the grant among them. A row concludes nothing where its own past holds a revocation of a grant that names the agent's key, and no later grant in that past answers it. The revocation is any party's that the grant binds, and only that party's own later grant answers it. The reading is the row's causal past alone, and no instant enters it. This binds the agent's acts and content in a family or a community, and nothing at `self` scope. It does not bind its acceptance or withdrawal of its seat, its withdrawal of its own rows, or a deferral it raises. Nor does it bind its own key rows, its own consent rows, its `view_consent` rows, a `capacity:*` row it signs as a scorer, or the rows that carry the room's encryption and delivery. The seat does not rest on the consent: an admission is counted as [CC 4.5.13](#4.5.13) states, and a seat stands while the consent is ended. While its key holds a seat, an agent's install MUST emit its traces at `detailed` ([CC 3.1.5](part_3_the_namespace.md#3.1.5)). A trace of a thought about a room outside `self` is never at `full_traces`: the words of a room stay in it ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)). A trace that states `generic` under a standing seat is evidence for whoever may remove the agent's key, and it is no verdict.

*Checked.* The two halves, the founding record and the agent's seat are the rules the kernel's `seat` module computes (kernel-v0.4.0). They are checked by the kernel's vendored duty-seat, agent-seat and resignation cases, each read in arrival orders of its rows with planted breaks, and none is a TLC result.

**No unmoderated multi-party space.** A `community` ([CC 3.2](part_3_the_namespace.md#3.2)) operates / federates **only while it has ≥1 active holder of its `moderate` duty** ([CC 4.5.5](#4.5.5)) — the moderation analogue of the [CC 3.2](part_3_the_namespace.md#3.2) steward-binding gate.

Three normative rules:

1. **Existence gate.** A `community` is admitted, and continues to federate, **only while ≥1 member holds the live `moderate` duty**. Its founding record **seats one**, who signs it. A community with no active `moderate`-holder is non-conformant.
2. **The election.** When a community has no duty holder left,
   - because the last holder's seat ends (`withdraws` against the seat's `delegates_to`, the members' recall, or the end the seat's own row states, [CC 2.7.5](part_2_the_grammar.md#2.7.5)),
   - or because its last holder left,

   the community **locks and elects** ([CC 4.5.13](#4.5.13), the moderator election): read-only until a 24 h ranked-choice vote over its own roster seats one.

   While another duty holder remains, a vacant seat is conferred under line (iv), and the community does not lock. A locked community issues no licence and confers no `license` seat ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)).

   **The ballot is the roster, shown in this order:**
   - highest [`moderation_track_record`](part_3_the_namespace.md) ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)) first,
   - then earliest membership read as the admission order of the roster lineage ([CC 3.2](part_3_the_namespace.md#3.2) T6, a chain of versions and never a signer's instant),
   - then lexicographic `key_id`; where no member has a track record yet, the admission order alone.

   The order is presentation only: it confers nothing and decides nothing. The members' own signed votes are the appointment. A tie seats nobody, and the count runs again.

3. **Fail-secure.** If no eligible member can be named (none consenting, none whose appointment roots in an accountable root — `accountable_root`, [CC 3.2](part_3_the_namespace.md#3.2)), the community **fails-secure** — it MUST NOT federate / operate at moderated capability. **Better no group than an unmoderated one.** (Degrade, never escalate — the fail-secure default.)

**Named-moderator binding — the substrate-resolvable shape.** "K is a named-moderator over community C" is a **seat**: two consents and no other object ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). One is the conferral, a `delegates_to(→ K, scope ⊇ {moderate|takedown|review|slash}, community_id: C)`. It is placed by one of these:

- C's founding record, which names K in `duty_holders`;
- the duty holders of C, counted under line (iv);
- the members' count under line (v).

The other consent is K's own acceptance. Each key that confers is an accountable root (`accountable_root`, [CC 3.2](part_3_the_namespace.md#3.2): a `user`-role key that is not itself steward-bound, or a steward-bound key).

It rides the **existing** `community_id` envelope field + `delegates_to`; **no new shape.**

A substrate resolves: **`is_named_moderator(K, C, duty)`** ≔ all four of these hold. K is a member of C. A conferral on K with `scope ⊇ {duty}` and `community_id == C` is held with K's acceptance. No end of that seat counts. `accountable_root(K)` holds ([CC 3.2](part_3_the_namespace.md#3.2) — a key that ends at an accountable human). The seat stands on its own two consents. It does not end when a holder who conferred it leaves or is unseated, and no chain back to a conferrer is walked. At two tips such a seat waits where its conferral needed a voice that is out, and it does not fall. K's removal from C's roster ends it, and so does K's leaving. The predicate reads no age row. A member a row places in a minor band takes no duty seat at their own node, and a seat taken past that bar counts until the members recall it ([CC 3.2](part_3_the_namespace.md#3.2), [CC 4.5.13](#4.5.13)).

*Deputies.* A deputy acts under its delegator's seat and holds none, so a deputy is no named moderator. Its edge names its delegator's seat edge in `refs.also.under`, and it needs no membership ([CC 4.5.5](#4.5.5)). A deputy's act counts under the seat it hangs from, where that seat is live at the head the act names. Where the seat its edge names is held and is not live at that head, the act concludes nothing, `deputy_under_not_held`. A deputy's act names its own edge in `refs.also.under`, a set of exactly one. A deputy does every act a holder does alone, within the scope of its edge. It is no voice in a count of holders, it signs no receipt as a holder, and it does nothing that is the seat's own: accepting it, laying it down or conferring. The end an edge states closes as the end a seat's row states does, by a held row that names the edge and its landing ([CC 4.5.13](#4.5.13)). Until that landing the edge stands for every act.

*The authority set.* The set `authority_set(C)` says who may *confer* a seat: the live duty holders of C, and the members' count where none is left. A conferral carries the voices of a strict majority of the duty holders, and a withdrawal those of a strict majority of the other duty holders, the holder concerned not counted. The holder concerned is its person: no key of that person is a voice of the withdrawal, and that person is not in its base. Where there are two holders or more, neither takes fewer than two voices. So of two holders neither unseats the other, and no holder unseats a lone one: there the seat is withdrawn only by the members' recall. A lone duty holder confers alone. A lone holder's conferral made while two or more hold the duty concludes nothing, `duty_conferral_counted_required`. The proposer of a counted conferral does not end it alone: its lone end concludes nothing, `seat_not_withdrawable_by_conferrer` ([CC 2.7.7](part_2_the_grammar.md#2.7.7)). Every conferral carries the new holder's own acceptance. A person accepts a seat conferred under line (iv) by an acceptance row that answers the conferral, since that row states `adult`, and an election's seat by its acceptance row. An agent's key accepts a conferred seat as any delegate does ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)). A member who holds no seat moderates nothing. In a room that rides the Anonymous Tier the appointed key MAY be an anonymous identity ([CC 5.4.6](part_5_transport_substrate.md#5.4.6) item 1). This narrows a room's duties and reaches no further: the review of a licence stays with the authority that issued it ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). The members of that authority rule on a reconsideration as parties to the quorum that issued it, not as holders of a room's duty.

**The election (rule 2) emits exactly this appointment shape:** the voters' own signed ballots are the room's signatures under its protocol, and the winner's acceptance is the appointee's consent. The seated moderator is resolvable **identically** to a hand-named one (one code path, no special case). No node signs anything: an ungoverned room is not allowed, so it is locked, and the lock ends only by the members' own hands. The seated holder passes `accountable_root` as an appointed one does: an anonymous identity passes as its own accountable root, steward-bound to its own user key ([CC 5.4.6](part_5_transport_substrate.md#5.4.6) item 1). Its own node keeps the minor's bar by the band it declared at first run.

**A seat outlasts a change of protocol:** a duty seat stands on its two consents, so it persists when the community changes its `consensus_protocol`. The change alters how the roster is counted, and never who holds a duty.

**The vote grants the duty, NOT fiat (anti-censorship).** The elected moderator holds `moderate`. `takedown`, `review` and `slash` are separate duties, each conferred on its own ([CC 4.5.5](#4.5.5)). Every **action** is constrained, so this is not arbitrary power:

- (a) the [CC 4.5.6](#4.5.6) operational-language gate at admission,
- and (b) deterministic verdicts + the [CC 4.5.5](#4.5.5) Reconsideration appeals (recused reviewers). A reviewer is recused from a reconsideration of an act they took, of an item they authored or reported, and of an act that names them.

**The vote grants the seat; the gate + appeals constrain the action.** The duty is itself revocable, and a lapse that leaves no duty holder opens a new election, so capture is bounded.

**1+4 preserved.** `moderation_track_record` rides `scores` ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)); the existence invariant + the election are admission/composition rules over the existing `delegates_to` (`moderate` scope) + the reputation corpus. **No new structural primitive.**

**Enforcement layer — substrate, at admission *and* on every federation step.** The existence gate (rule 1) is a **substrate invariant, not a governance- or consumer-policy-layer obligation.**

The substrate MUST evaluate `is_named_moderator(·, C, moderate)` over a `community` `C` at two points:

- **(i) at admission** — `C` is admitted to federate **only if** ∃ a live `moderate`-holder resolvable by the rule-1 shape;
- and **(ii) on the federation path** — every cross-region propagation / federation apply step keyed on `C` MUST re-check live `moderate`-holder existence **at apply time**. So a community that *loses* its moderator, by any cause of rule 2 or by a lapsed term or a recall, cannot continue at moderated capability without one.

On that loss the remaining duty holders confer the seat under line (iv). With none left the community locks and elects ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). It **fails-secure** (rule 3) — MUST NOT federate at moderated capability — while it has no seated moderator. **No governance or consumer-policy layer may admit or sustain a moderator-less `C` into federation: the gate lives where the write lands.**

This mirrors the [CC 3.2](part_3_the_namespace.md#3.2) steward-binding gate, which the substrate likewise enforces at admission rather than delegating to a higher layer. The `is_named_moderator` resolution is the **primitive** this gate consumes; the **gate itself** — admission check *plus* federation-path re-check — is **substrate**, not detector or consumer filter policy ([CC 4.4](part_4_composition_governance.md#4.4)).

### 4.5.5 `takedown-moderation` — Moderation as a delegable duty — `moderate` / `takedown` / `review`

This entry says what anyone may do about content or a member on their own account, what needs a moderation duty, and how a node checks that duty at admission. Moderation is a **delegable *duty*, not a platform- or fabric-assigned role**. A participant exercises a moderation / takedown / review duty **as themselves**, or delegates it via `delegates_to`. The delegate is **their agent** (AI on-behalf-of) or **any trusted party** (another human, a community moderator). This is the wire foundation under the child-safety / takedown / accord UX, and the spine of *accountability ships ahead of capability*. Every media/chat surface **runs under this duty as a condition of carrying content**. The duty is enforced at admission (below) and wired through the fabric. The delegation row, its scope kinds and how a delegation ends are the entry of [CC 4.4.3.19](#4.4.3.19).

CEG **names** the four duties as canonical `scope` kinds and **enforces** their admission. This mirrors `consent_revocation`, the one scope CC 2.4.1.1 rule 3 already enforces ([CC 2.4.1.1 rule 3](part_2_the_grammar.md)). The kinds + their action primitives are pinned at [CC 4.4.3.19](part_4_composition_governance.md#4.4.3.19):

| scope | emits, on the delegator's behalf | primitive |
|---|---|---|
| `moderate` | `moderation:{allegation_type}` ModerationEvent + report→`scores` + `age_assurance`/`content_class` gates | [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) / [CC 4.4.3.36](part_4_composition_governance.md#4.4.3.36) |
| `takedown` | `takedown_notice` (incl. the CC 4.5.3 immediate-removal fast-path) | [CC 3.3.2](part_3_the_namespace.md#3.3.2) / [CC 4.5.3](#4.5.3) |
| `review` | `reconsideration:{grounds}` appeal / review | [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) |
| `slash` | `slashing:{outcome}` verdicts and the `quarantine:{state}` marker plane | [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) |
| `detect:{list id}` | a detection against the list named, in a private room; a scope and no declared duty | [CC 4.5.7](#4.5.7) |

**Two layers — open labeling, and authoritative action.** Moderation in CEG spans both layers of the composable/stackable model. It unifies them on the 1+4 grammar and adds the enforced action tier.

**Open labeling — anyone, no authority.** Anyone MAY file a `scores` Contribution against anything they see (an *opinion/observation*, not an action). It is **visible to everyone who chooses** to read it. Consumers compose **filters** over the score graph (hide / blur / annotate / down-rank) as pure consumer policy ([CC 4.4](part_4_composition_governance.md#4.4)). This generalizes independent labelers: stackable, swappable, subscribed by choice. A filter MAY **escalate to an auto-finding** (e.g. a [CC 4.5.7](#4.5.7) CSAM watchlist match removes the content at once, and the node's owner signs the `takedown_notice`), turning a passive filter into an action.

**Mute (normative).** A member MAY mute another member. The mute is a filter in the muter's own reader that changes no row, no roster and no standing. The muted member is not told of it. The mute never hides from the muter a row that names the muter and reaches them. A mute removes nothing that [CC 4.5.5](#4.5.5) shows a person about themself.

**Authoritative action — the enforced duty.** Hiding-for-yourself needs no authority; **acting on a group's behalf** (a takedown, an authoritative ModerationEvent, an appeal ruling) requires the delegated `moderate`/`takedown`/`review` duty (below). [`moderation_track_record`](part_3_the_namespace.md) ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)) composites a moderator's action outcomes into the **relative, positional reputation** decentralized-moderation converges on. It is never a single global score.

One grammar covers a group chat, a classroom (teacher = delegated `moderate`), a town hall, an art gallery, a forum, a chat server, a community of millions: **the labeling open + filterable, the authority delegable + attenuable + revocable.**

**The good-faith warning (normative).** A warning that another member is a danger can be made two ways, and the way decides its standing. Said as peer speech, a `scores` row naming the person, it is that person's to retract under [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 2. What the speaker keeps of their own words, and their path to the moderator, are stated there ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Filed as a harm report with the room's named moderator (`moderation:{allegation_type}` under the `moderate` duty), it is a duty-holder's record on the accountability trail. The person named cannot withdraw that record and contests it by `reconsideration:{grounds}`. The person named sees that it exists, its kind, what follows from it and who answers for it. The moderator's process MAY shield the reporter. The action taken on that record runs under the floor of [CC 4.5.13](#4.5.13), no single vote excluding. The record is never purgeable ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A warner who wants the warning to stand files it; one who only speaks has spoken. A false report is contested like any other, and the reporter answers for it on the record (`moderation_track_record`, [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)). Filing changes the duty under which the statement is held, never its audience.

**Subject standing (normative — the CC 3.4.5 contestation pair).** The **subject of the target attestation** holds standing to file `reconsideration:{grounds}`. A licence subject **can see every licence about them** (a read over rows they are party to, stated here so that the promise of redress is checkable). A licence subject contests by reconsideration, never by withdrawal ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Contestation is at zero disclosure: the subject files band-blind, and a duty-holder who CAN see the composition performs the valence-sensitive step. This standing is what makes the kept list of CC 2.4.1.1 admissible. The withdraws path closes only because a real contest path exists.

**What the person named sees (normative).** The person named always sees that a record about them exists, its kind, its consequence and who answers for it. Peer speech and an authority's act are visible to them in full. A duty-holder's record MAY withhold the reporter's identity and the report's content from the person named where the duty-holder's process protects the reporter, the moderator's process of [CC 4.5.4](#4.5.4) included.

**A duty holder of a private room (normative).** In a private room ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)) a duty holder holds a room key in its duty seat, and signs every verdict under that key. The subject of a duty action is a room key, and an author's own takedown is signed under the room key that is the content's subject. A room key ends at an accountable human through its binding, so clause (b) below is checked by the nodes that hold that binding and waits at one that does not. A room chooses when it is created whether a report to a duty holder outside it can be verified. A room that wants this seats that duty holder, who then holds a room key in the duty seat and every binding, and holds no content key. A widening in such a room names that duty holder's acknowledgement of the joiner's binding and waits until it is held. The acknowledgement is an `act:ack` receipt, signed under the duty holder's room key, that names the joiner's acceptance. The widening cites that receipt under `refs.also.cites`, beside the acceptance, and waits for it, `membership_binding_ack_unresolved`. A reporter shows that duty holder the rows, and the bindings it holds tell it who signed them. A report convinces that duty holder alone, and the reporter cannot make a binding that names someone else. In a room that seats no such duty holder, a report made outside the room rests on testimony.

**Enforced-admission rule — the principal is the chain root, NOT a payload field.** The principal an action is taken *on behalf of* is **discovered by walking the `delegates_to` graph upward from `attesting_key_id`**. It is **never** carried in a payload field. There is deliberately **no field on a duty action that names its principal**. The owner-binding's payload member `on_behalf_of` names the affiliation that answers alongside the owner, and is no principal of any duty action. A side-field both violates the 1+4 lockdown *and* opens a bypass. If "absent field ⇒ as-self ⇒ admit", then any emitter that simply omits the field (e.g. an AI agent or untrusted party firing a takedown) is admitted as-self with no accountable chain proven. The gate then becomes a no-op exactly where it is load-bearing. A duty action (`takedown_notice`, `moderation:*`, `reconsideration:*`, `slashing:*`, `quarantine:*`) counts **iff** one holds **positively**:

- **(a) as-self** — `attesting_key_id` *itself* holds the matching duty over the target: it is the target content's own subject, **or** the target community's named moderator for that duty ([CC 4.5.4](#4.5.4)). A zero-hop chain rooted at itself. Content is a community's where a live row places it at that community's scope, a `supersedes` that widens it included. A notice on that ground reaches the copy in the room and never the author's original at `self`.
- **(b) delegated** — a live `delegates_to` chain `root →* attesting_key_id` where **every edge bears the matching scope** (`scope ⊇ {moderate|takedown|review|slash}`) and the **root holds the duty over the target**. The root is an **accountable root** (`accountable_root`, [CC 3.2](part_3_the_namespace.md#3.2) — a key that ends at an accountable human), the depth is within the cap of [CC 4.1.1](part_4_composition_governance.md#4.1.1), and **no edge is `withdraws`-revoked**.

Otherwise it **concludes nothing**. **Absence of a principal field is NOT a condition to count**. Counting requires (a) or (b) to hold positively. A verifier MUST NOT read "no field present" as "as-self". This is the faithful mirror of `consent_revocation` ([CC 2.4.1.1 rule 3](part_2_the_grammar.md)), which derives its principal from the existing `subject_key_ids` relationship + the chain, never a side-field. Substrate SHOULD record which rule + which root admitted the action (the CC 2.4.1.1 per-rule audit metadata).

An authored notice is a Valid statement on its signature and shape, and no group or seat is read to verify it. Whether it counts is rule (a) or (b), and a notice that meets neither concludes nothing. Only a steward purge and an affiliation's notice with one deciding seat are counted rows.

**Target → duty-holder resolution — makes the rule substrate-enforceable.** "Holds the duty over the target" is resolved by mapping the action's target to its duty-holder set, then checking the two predicates against it:

| Action and target | Duty-holder set |
|---|---|
| `takedown_notice{content_sha256}` | the content's **authoritative** subject set `subject_of(content_sha256)` (self — see the resolution rule below; **not** the action payload's self-declared `subject_key_ids`) ∪ `is_named_moderator(·, C, takedown)` for the content's community `C` (its `cohort_scope: community` / `community_id`); on a hash match under `PerceptualHashCsam`, also the owner of the node where the detection occurred ([CC 4.5.7](#4.5.7)) |
| `moderation:{allegation_type}` against a subject | `is_named_moderator(·, C, moderate)` for the relevant community |
| `reconsideration:{grounds}` against a prior action | the **subject of the target attestation** (the standing granted above) ∪ `is_named_moderator(·, C, review)` for that action's community; the ruling on it stays with the review-holders |
| `reconsideration:{grounds}` against a `licensure:{A}` row | the licence's subject (the standing granted above) ∪ A's authority set ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)) plus any holder of a `review`-scoped chain from that set; the ruling on it stays with that set and those holders |

**(a) as-self** holds iff `attesting_key_id ∈ duty-holders(target)` (a subject, or `is_named_moderator`). **(b) delegated** holds iff the chain `root ∈ duty-holders(target)` ∧ `accountable_root(root)`. Both **`accountable_root`** ([CC 3.2](part_3_the_namespace.md#3.2) — a key that ends at an accountable human) and **`is_named_moderator`** ([CC 4.5.4](#4.5.4)) are resolvable from existing rows (community record + `identity_occurrence` + `delegates_to` + `community_id` + `subject_key_ids`). So CC 4.5.5 is **fully substrate-enforceable**: community moderation is not rejected for lack of a resolvable shape. No new structural primitive.

**Subject authority is resolved from the content's signed provenance, NOT the action payload.** The subject side of admit-(a) has the same substrate-resolvability requirement as the named-mod path: *which* `subject_key_ids` is authoritative. A `takedown_notice` / `moderation:*` action carries a `content_sha256` **and** its own payload `subject_key_ids`. A substrate that reads the subject set from the **action's own payload** lets an actor self-declare `subject_key_ids = [self]` over content it does not own. The actor then satisfies "as-self" and takes down arbitrary content **without being a named-moderator** (a narrower, attributable re-opening of the takedown-isn't-a-coup hole on the subject path; the named-mod path is unaffected). The subject claim MUST instead be verified against the content's **establishing attestation**:

- **`subject_of(content_sha256)`** ≔ the signed `subject_key_ids` of the **establishing attestation** — the `scores` Contribution whose content the `content_sha256` binds (the [CC 2.3](part_2_the_grammar.md#2.3) subject set is signed *inside* that attestation by its producer, not assertable by a later third party). A substrate resolves `content_sha256` → establishing attestation → its signed `subject_key_ids`. This is the same content-hash → signed-attestation resolution every [CC 2.1](part_2_the_grammar.md#2.1) verifier already performs; no new index.
- **Admit-(a) subject-self** for content targets then means `attesting_key_id ∈ subject_of(content_sha256)` — the **signed** subject, never the takedown payload's self-declared set. The action payload's `subject_key_ids` is, on the subject-authority path, **advisory only** (it MAY be used to *route* / *queue*, but MUST NOT be the set admit-(a) is checked against).
- **Fail-secure when the establishing attestation is not locally held.** If a substrate cannot resolve `content_sha256` to its establishing attestation, `subject_of(content_sha256)` is **undetermined** and the subject-self clause **fails** (it does not admit). The named-moderator clause of (a) and the delegated path (b) are the only remaining routes, exactly as for any other unprovable-authority case. Absence of provenance is never an admit condition (the same discipline as the `on_behalf_of` absence rule above).

With this, **both** clauses of admit-(a) — subject-self and named-moderator — and clause (b) resolve against **signed** state, never self-declared payload. The CC 4.5.5 gate has no remaining self-declaration spoof. This composes over the existing `scores` attestation + `subject_key_ids`; no new structural primitive.

**Deputization + attenuation (normative).** A deputy acts under its delegator's seat and holds no seat of its own. So a deputy is no duty holder: it is not counted among the holders who confer, and it does not keep a room from locking. A seat, once conferred and accepted, stands on its own, and it does not end when the holder who conferred it leaves. A duty holder MAY appoint a deputy under its own seat and needs no grant for it, since holders are equals however they were seated ([CC 4.5.4](#4.5.4)). `sub_delegation` governs whether a deputy may appoint a further one. The delegation is two consents, the delegator's and the deputy's ([CC 2.7.5](part_2_the_grammar.md#2.7.5)), and it ends when the delegator's seat ends. A deputy's edge names the edge it hangs from, its delegator's seat edge, in `refs.also.under` ([CC 2.6.1.3](part_2_the_grammar.md#2.6.1.3)). A conferral of a seat names no row there, so a duty-scoped `delegates_to` that names one seats nobody. A deputy needs no membership and is not counted. A `delegates_to` MAY permit its delegate to **deputize** (further-delegate the duty), but **only if the delegator granted it**. The delegator grants it by including `sub_delegation` in the granted `scope` ([CC 4.4.3.19](part_4_composition_governance.md#4.4.3.19)). A further delegation by a deputy whose edge grants none concludes nothing, `deputy_sub_delegation_not_granted`. Every sub-delegation **attenuates, never expands**: `child.scope ⊆ parent.scope`, and constraints may be *added* but never removed. This is the capability-attenuation rule. The chain is depth-capped by [CC 4.1.1](part_4_composition_governance.md#4.1.1) (five by default) and **revocable at any link**. An edge beyond that depth concludes nothing, `deputy_depth_exceeded`. A `withdraws` against *any* `delegates_to` in the chain ends everything downstream of it ([CC 2.7.7](part_2_the_grammar.md#2.7.7)). An act with the withdrawal in its own past does not count. An act at the withdrawal's head, at an older head or at a concurrent one counts at its own head ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), the end of a standing). From the withdrawal's head on it is in force only under a clean receipt. So a licence the withdrawal has among its ancestors counts where it was issued, and its authority alone suspends or revokes it ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). The withdrawal stops every later issuance. So a delegator decides at grant time **whether** their deputy may appoint further deputies and **under what constraints**. The delegator can sever the entire subtree with a single revocation. Deputize-a-teacher's-aide, hand-a-shift-to-another-mod and appoint-an-agent all run with bounded, revocable, attenuating authority.

**Attenuating a capability to a family — `infra:attest:{dimension_family}` (normative).** `infra:attest` grants *attest anything as the delegator's infrastructure*. It is the only vehicle a licensing authority otherwise has for "issue `licensure:CA_medical_board` on my behalf". That is an over-grant the attenuation discipline above exists to prevent, but which no field carries. A `scope` token MAY therefore be **sub-scoped to a dimension family**, `infra:attest:licensure:{authority_id}`, under the attenuation rule above: narrower only, never wider. `child.scope ⊆ parent.scope` is satisfied by construction, because the sub-scope names a subset of what the parent reaches. This adds no member to the closed `infra:*` set: it is a **caveat on an existing capability**, not a new capability.

**Sub-scope matching is directional, and a prefix test gets it backwards (normative).** A parent token satisfies a check for its child. A **child MUST NOT satisfy a check for its parent**. The naive implementation, `scope.starts_with("infra:attest")`, returns true for `infra:attest:licensure:X`. It hands a deliberately narrowed holder the full attest capability, silently repealing the attenuation that was the point of issuing it. A verifier MUST match on the full token with explicit parent/child semantics, and MUST NOT widen an **unrecognized** sub-scope to its parent. An unknown caveat fails closed, exactly as [CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) Clause B requires a membership test rather than a purity test for the same class of defect. That defect is the loophole spelled as a simplification.

**The "takedown-isn't-a-coup" property, made structural.** Every action is delegate-signed, delegator-traceable up the `delegates_to` chain, rooted in an accountable root (`accountable_root`, [CC 3.2](part_3_the_namespace.md#3.2) — a key that ends at an accountable human), and revocable. A takedown is therefore **coordinated + attributable + revocable**, never a unilateral seizure. A no-authority actor, or a state actor demanding removal of `federation_keys` for whole classes of dissenters, **fails the enforced-admission gate** ([CC 4.5.3](#4.5.3)). `federation_keys` is not content under a community's duty-holders. The halt, which pauses agents' acts and touches no data door ([CC 4.2.1.1](#4.2.1.1)), is no escalation path for it. The CC 4.5.3 immediate-removal timeline is unchanged: speed at the action layer; authority checked at the delegation layer.

**1+4 preserved.** This is a `scope` vocabulary + enforced-admission addition over the existing `delegates_to`. The action primitives (`moderation:*`, `takedown_notice`, `reconsideration:*`) already exist. **No new structural primitive.**

### 4.5.6 `admission-operational` — Operational-language gate at admission

Every new prefix admitted to the [CC 3.1](part_3_the_namespace.md#3.1) namespace passes the [CC 1.2](part_1_foundation.md#1.2) four-test gate. Failed admissions are revised (mechanism-descriptive reframe) or rejected.

### 4.5.7 `registry-watchlist` — Watchlist auto-detection — opt-in, per-group, separation-of-powers

**What this is for (normative).** The protections of this document are given to everyone: private rooms, no scanning of private content that its own group did not choose (below), and no account of a person kept without that person's act. People who make or trade images of the abuse of children would want those same protections. This section exists so that the network is not a home for them.

Matching content against a list is also part of how moderation without a person reading each item works at scale, and this document builds that. It does not pretend the mechanism is narrow by nature. A list is not limited by what it contains, because its entries are not shown and nobody can check that a list holds what its keeper says. The same mechanism can be pointed at hatred, at politics, or at whatever a keeper dislikes.

So this section limits what can be limited. A group chooses a list for itself and no one chooses for another. A match alone removes the bytes at that node and says nothing about a person. How much each source removes is the group's to read. Any group and any reader can leave a source. Automatic action runs under a seat that ends at an accountable person, and a judgment about a person is a person's signed act. What a community chooses for itself is its own. This document gives every community the same basis to choose on. Every rule below is read against two aims. A reading that would make the network hospitable to that trade is wrong. So is a reading that would let matching accuse a person who has done nothing, or be imposed on those who did not choose it.

Content-watchlist auto-detection: a [CC 4.5.5](#4.5.5) `moderate`- or `takedown`-scope holder **optionally** enables a watchlist (`watchlist:{id}`, [CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)) for a group they moderate. The fabric auto-fires the matcher at the **publish/share seam** and the action follows: CSAM → the node's `detection:*` row and the owner's `takedown_notice{PerceptualHashCsam}` ([CC 4.5.3](#4.5.3)); other → `detection:*` + a `moderation:*` ModerationEvent to the named moderator. Rides existing primitives — **no new structural primitive.** A match on known abuse imagery, by an enabled watchlist or by the hash tripwire of [CC 1.13.3.4](part_1_foundation.md#1.13.3.4), is removed under a `takedown_notice{PerceptualHashCsam}`. The person who owns the node where the detection occurred signs that notice ([CC 3.2](part_3_the_namespace.md#3.2), owner-binding). If that person's signing material is not available to the node at that moment, the node removes the content at once all the same. The node then files `hard_case:fast_path_takedown` ([CC 4.5.3](#4.5.3)), and the owner is asked to approve in retrospect. The node signs no notice, because a node key holds no judgment duty ([CC 4.4.3.19](#4.4.3.19)). What the node signs is a `detection:*` row, as a detector ([CC 3.4.8](part_3_the_namespace.md#3.4.8)). That row carries the list's registered source and a digest of the list version, the content's digest, the matching algorithm and the match distance as a whole number. It carries no entry of the list and nothing of the content. The owner's notice names that row, and a node admits the notice when its signer owns the node that signed the detection. Approval in retrospect is the owner signing that notice later, and until then the node's act binds no other holder. A holder that trusts the detector MAY withhold the content on the detection row alone, and destroys it on the notice. The rule errs on the side of the law.

**A match is one source's claim, and no finding about a person (normative).** A match has one effect of its own: the node that matched does not publish or serve the bytes, and removes them as this section says. A match confers nothing. No standing, score, flag or record about the person who offered the content, or about the owner of the node, follows from a match alone. Anything more is a duty holder's signed verdict under [CC 4.5.5](#4.5.5), and a detection is never the sole evidence for it. The `detection:*` row is the claim of the list's source at the list version it names. A reader reads that claim through its own trust in that source ([CC 4.4.3.34](#4.4.3.34)), and a reader that withdraws that trust reads none of that source's matches. A consequence in a group beyond the removal needs matches under two sources that share no operator. The person whose content was removed is told that it was removed, under which source and which list version. That person MAY ask the group's duty holder to reconsider ([CC 4.5.5](#4.5.5)). A list can be wrong, and a perceptual match can be made on purpose against lawful content. So a match is a claim to be tested and never proof. An operator's duty to report under law is the operator's, and this section does not change it.

**Whose content it was (normative).** A match is made at a seam, on content as it is offered. Where another key offered the content, the node does not hold or show it. That is the node's own act, not a verdict on the row. The record of that match names the key that offered the content and says that the node refused it. It names the node's owner only as the one who refused, and the owner's notice is a notice about content that was never the owner's. Where the content is the node owner's own, offered by the owner for publication or for sharing, the node refuses to publish or share it. Nothing of that match leaves the device: no row is served to anyone and no notice is owed. The owner MAY have the node destroy the bytes, and that act leaves no row. A record MAY be kept at the owner's own scope, which the owner alone may file or delete. This section states what a node does. It states nothing about what any law asks of a person or of an operator.

**Detection in a private room (normative).** In a private room ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)) the node signs the detection under its room key, and the owner signs the notice under the owner's room key. Ownership is read from the owner-binding inside the room ([CC 3.2](part_3_the_namespace.md#3.2)), which is a row of the room and names no identity. A node admits the notice when its signer owns, by that row, the room key that signed the detection. So the record names room keys and no person. The detector's seat in a private room is not held under a trust root outside it. A fresh room key holds no outside conferral, and tying it to the node's public key would name the node's owner. The seat is conferred inside the room. It is an ordinary duty seat, conferred under [CC 4.5.4](#4.5.4) (iv). It is a `delegates_to` row with scope `detect:{list id}` whose subject is the node's room key. It is counted over the room's duty holders at the head it names, and a lone holder confers alone. The node's room key accepts it by its own statement over the same payload, and the key's owner consents by a further statement over that payload ([CC 4.4.3.19](#4.4.3.19)). In a private room that owner is the person's room key that the in-room owner-binding names. The row cites that owner-binding under `refs.also.cites`, and citing it does not replace the owner's signature. A room with several nodes names each in its own row. The `watchlist:{id}` row stays the list's configuration, as in every room. The seat comes from the counted row and from nothing else. So a detection signed by a room key that holds no such seat is worth nothing at the notice's door. The seat is withdrawn by the count of (iv). `detect:{list id}` is a scope and no declared duty. Its holder is not counted among the holders who confer or unseat, and it does not keep a room from locking. A detection in a private room is therefore admitted on standing in the room. It remains one source's claim and never a verdict, and the removal still needs the owner's notice. No holder outside the room withholds content on such a detection alone, since no detector of a private room is trusted from outside it.

**Opt-in, per-group, NEVER global (normative).** A watchlist is enabled per-group by its `moderate`/`takedown` authority; a global "scan everything" config is **non-conformant** — that is the bulk-surveillance posture the framework refuses. Enable/disable is **signed by the authority and revocable** (`withdraws`). The hash tripwire at the public seam is a different thing and is always on. It matches at a promotion into the Commons and at a post into a `public` room, and scans no group ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)).

**Separation of powers (the responsible-design invariant).** No single party does all three:

| Party | Holds | Cannot |
|---|---|---|
| **Fabric** (the node) | the *mechanism* — the matcher at the publish/share seam | provision the hash-DB; choose to enable |
| **Operator** | the *licensed hash-DB* (IWF/NCMEC/PDQ, [CC 4.5.10.1](#4.5.10.1), operator-provisioned + unshippable) + the NCMEC report obligation | turn it on for a group; act without the authority's opt-in |
| **Authority** (`moderate`- or `takedown`-holder) | the *opt-in* (per-group enable) | run the match itself; access the licensed list |

**Audit — never silent (normative).** Enabling a watchlist emits `hard_case:watchlist_enabled:{group}` ([CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)) — who turned it on + which list; **every match** emits `hard_case:watchlist_match:{group}`, save a match on content its own node's owner offered ([CC 4.5.7](#4.5.7)). Enablement and matches are on the record, always. The record of a match names the group, the list's source and the list version, and names no person. Any member of the group MAY read the count of matches under each source and list version. So a list that has been captured, or has drifted, shows as a rise in that count, and the group can leave it.

**CSAM-disable non-silent floor (normative).** Disabling a **CSAM** watchlist MUST be an audited act: a `withdraws` signed by the authority that **emits `hard_case:watchlist_enabled` (disable variant)**. **Silent removal of a CSAM list is barred** (a predator-operator cannot turn off CSAM detection without leaving a trace). Ordinary (non-CSAM) lists may be freely toggled. This is the floor that keeps the opt-in honest.

**Honest scope.** A watchlist's detection runs **only at the publish/share seam of enabled groups** — it **cannot** reach [CC 5.2](part_5_transport_substrate.md#5.2) self/family private content (the universal E2EE limit; not claimed solved), and CEG does **not** mandate client-side scanning. **1+4 preserved** — `watchlist:{id}` rides `scores`/config over `delegates_to`; the audit reasons ride the existing `hard_case:*` prefix; the actions ride `takedown_notice` / `detection:*` / `moderation:*`.

### 4.5.8 `identity-set-2` — `identity_type` as a set — single-key role cohabitation

Per [CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1). `federation_keys.identity_type` is a **set of labels** a key states about itself, not a single scalar. It opens no reserved family: a duty is held by delegation ([CC 3.4.7](part_3_the_namespace.md#3.4.7)). This routes through the [CC 4.5.1](#4.5.1) amendment process.

#### 4.5.8.1 `cohabitation` — Cohabitation discipline for constitutional + substrate roles

A label in the set confers nothing. Every reserved duty is held by a live conferral ([CC 3.4.7](part_3_the_namespace.md#3.4.7)), and the accord's standing by its charter. Two cases carry defence-in-depth guidance against cohabitation:

- **`accord_holder` ([CC 3.4.1](part_3_the_namespace.md#3.4.1) + [CC 4.2](part_4_composition_governance.md#4.2))**: the halt authority of CC 4.2. A set holding `accord_holder` with `node` or `agent` is refused at the wire ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Consumer policy SHOULD treat an `accord_holder` key that also holds other roles (e.g., `{accord_holder, user}`) with elevated scrutiny — the accord roster's halt authority is strongest when its keys are single-purpose. The CC 4.2 entrenched-`family` discipline RECOMMENDS dedicated accord-holder keys.
- **A node's reports ([CC 3.4.3](part_3_the_namespace.md#3.4.3))**: a `system:*` row is signed only by the node it is about, under `infra:attest`. A key that also holds an agency delegation is still held to that rule for its reports. Holding both does not relax it.

#### 4.5.8.2 `amendment-what` — The role set is the representation

| Surface | Rule |
|---|---|
| `federation_keys.identity_type` | a set of role strings; a scalar is read as a singleton set |
| CC 3.4 reserved families | the duty the signer holds ([CC 3.4.7](part_3_the_namespace.md#3.4.7)); the set is never read to open one |
| CC 3.1 dimension namespace | independent of the role set |
| Envelope ([CC 2.1](part_2_the_grammar.md#2.1)) | independent of the role set |
| 1+4 structural primitives ([CC 2.4](part_2_the_grammar.md#2.4)) | independent of the role set |
| subject_kinds ([CC 3.3](part_3_the_namespace.md#3.3)) | independent of the role set |

**The rule (normative).** `identity_type` is a set of role strings, and a scalar reads as a singleton set, so for a single-role key the set reading and the scalar reading agree: `X ∈ {X}` ≡ `X == X`. The set is not a [CC 1.7](part_1_foundation.md#1.7) "Nth path" (it adds no namespace surface); it lets one key carry several labels without widening the wire's expressive surface.

#### 4.5.8.3 `settled` — The agent-side stance

- **Capacity self-emission ([CC 3.4.5](part_3_the_namespace.md#3.4.5))**: **unaffected by role cohabitation** — which is the only claim made here. CC 3.4.5 also carries the normative consent-before-scoring gate and read-boundary rules; this section restates none of that material. What is unchanged is the interaction: the anti-Goodhart `attesting_key_id ≠ attested_key_id` rule binds regardless of how many roles a key holds. A key holding both an agency delegation and `infra:detect` still MUST NOT score its own `capacity:*` ([CC 3.4.5](part_3_the_namespace.md#3.4.5)). Role cohabitation does not create a self-attestation backdoor.
- **Reasoning-trace dimensions**: no reserved duty is required; reasoning-trace emission rides the agent role's open-vocabulary surface. Cohabitation does not change this.
- **Agent-intent / detector-envelope split**: a cohabiting key emits agent-intent attestations under the agent dimensions and detector verdicts under `detection:*` ([CC 3.4.8](part_3_the_namespace.md#3.4.8) worked example). The namespace keeps the two surfaces distinct; cohabitation grants the right to emit on each, never merges them.

#### 4.5.8.4 `documents-what-6` — What this documents

- That the set opens no reserved family, and that a duty is held by delegation ([CC 3.4.7](part_3_the_namespace.md#3.4.7))
- The canonical-bytes encoding for the set (the set encoding of [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2); the comma-joined form of the earlier form is [CC 8.11.25](part_8_appendices.md#8.11.25))
- The detector-fold worked example ([CC 3.4.8](part_3_the_namespace.md#3.4.8))
- The cohabitation discipline for constitutional + substrate roles (CC 4.5.8.1)

What it does NOT do:
- Expand the CC 3.1 dimension namespace, the CC 2.1 envelope, the CC 2.4 structural-primitive set, or the CC 3.3 subject_kinds (zero new wire surface beyond the `identity_type` representation)
- Enumerate a closed set of role values — `identity_type` members remain an open vocabulary owned per [CC 3.4](part_3_the_namespace.md#3.4) reservations + sibling-component vocabulary extensions
- Forbid cohabitation at the wire layer beyond the pairs [CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1) refuses. A key whose `identity_type` contains `node` MUST NOT also contain `agent` or `user` ([CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) Clause A). One that contains `user` or `accord_holder` MUST NOT also contain `node` or `agent` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). The substrate otherwise checks the duty a signer holds, and the cohabitation discipline of the constitutional and substrate roles is consumer and operator policy (CC 4.5.8.1)
- Address `affiliations` (the fourth `cohort_scope` tier, defined at [CC 4.4.3.12](#4.4.3.12))

### 4.5.9 `registry-geographic` — Geographic-community privacy invariant

Per [CC 3.2](part_3_the_namespace.md#3.2) `community` with `cohort_subkind: geographic` + [CC 3.3.3](part_3_the_namespace.md#3.3.3) `location_proof` + [CC 2.6.6](part_2_the_grammar.md#2.6.6) H3 cell canonicalization + [CC 4.4.3.3–4.4.3.12](part_4_composition_governance.md#4.4.3.3) Policy M.

A load-bearing privacy invariant: **joining a geographic community is a one-way disclosure**. Three sub-properties make this wire-format-level, not policy-level.

#### 4.5.9.1 `location-joining` — Joining is opt-in — substrate does NOT solicit location

A `location_proof` Contribution is emitted **only** by the subject themselves (`attesting_key_id == subject_key_id`). No delegation mints one: the substrate has no path to a location_proof on behalf of a key without that key's own signature.

Communities cannot **require** a location_proof from non-members (they can only **gate admission** on whether a member has produced one). The substrate has no mechanism for "involuntary location disclosure" via the wire format. A bad actor cannot force-publish another key's location_proof; a proof whose attester is not its subject is Invalid at the door.

**No escalation path is needed.** A demand that the substrate emit `location_proof`s for non-consenting subjects asks for rows the admission door refuses: a `location_proof` without the subject's own signature is Invalid at the door, as stated above. The substrate's role at this primitive is mechanical opt-in enforcement. The halt pauses agents' acts and touches no data door ([CC 4.2.1.1](#4.2.1.1)), so it is not the remedy here; a legal dispute over content is routed by [CC 4.5.3](#4.5.3) takedown coordination under the [CC 4.5.5](#4.5.5) duty-holder gate.

#### 4.5.9.2 `rough-only` — Rough-only is wire-format-enforced

Per [CC 2.6.6.1](part_2_the_grammar.md#2.6.6.1): `location_proof.cell_resolution ≤ 7`. H3 resolution 7 hexagons average about 5 km² in area (edges about 1.2 km) — sufficient for city/borough disclosure without block/building precision. Producers attempting finer resolution have admission rejected at the substrate gate.

**This is the closure of an entire class of accidental over-share**: a malformed UI cannot publish precise location even if the client-side gating fails. The wire-format-level enforcement is the privacy primitive; UI is the second line.

Substrate emits `hard_case:location_proof_resolution_violation` ([CC 3.4.2](part_3_the_namespace.md#3.4.2)) on rejection so operators can observe malformed-client patterns. This is observability for operator debugging, NOT a slashing trigger — malformed producers are usually buggy clients, not attackers.

#### 4.5.9.3 `leaving` — Leaving is forward-only — the audit chain keeps the tombstone

A withdrawal reaches forward only ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and departure is forward-secret ([CC 4.4.3.22](#4.4.3.22)). When a subject withdraws their location_proof (or leaves a geographic community):

- Forward visibility evicts (consumer policy treats the subject as "no current location proof" for new admission decisions from withdrawal-time forward; [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1))
- A withdrawn `location_proof` leaves serving like any row of the subject's own ([CC 4.5.3](#4.5.3)); the audit chain keeps the tombstone — that a proof existed and was withdrawn — and never the cell. What withdrawal and expiry govern is the present claim; the record that a claim was made is the tombstone, not the content.
- A roster version that cites a proof the reader does not hold resolves that citation to the proof's withdrawal, where the withdrawal's author is the member the version seats or that member's owner. The seat then rests on the voices that counted the version, and a reader checks no proof that is gone. A version that has the withdrawal in its past seats nobody on that proof.

The cost the subject opts into when emitting the `location_proof` is this. A copy a peer took before the withdrawal reached it is not recalled by the wire, as for every row ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and the tombstone is what every holder converges on. What the wire format promises:

- **Rough-only** (CC 4.5.9.2): a claim, while it stands, is bounded to resolution ≤ 7, never finer
- **Opt-in** (CC 4.5.9.1): the claim exists only because the subject signed and emitted it
- **Auditability**: the subject can prove what they claimed and withdrew, and when; the tombstone is the receipt, and it carries no cell

#### 4.5.9.4 `documents-what-5` — What this documents

- The rough-only enforcement primitive at [CC 2.6.6.1](part_2_the_grammar.md#2.6.6.1) (resolution ≤ 7 for location_proof)
- The forward-only leave of [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), applied to location_proof
- The opt-in admission flow at [CC 3.3.3](part_3_the_namespace.md#3.3.3) (location_proof signed by the subject only)
- The geographic-community admission composition at [CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6) (Policy M evaluate_subkind_admission for geographic)
- The substrate-self-report observability at [CC 3.4.2](part_3_the_namespace.md#3.4.2) (4 hard_case prefixes)

What it does NOT do:
- Mandate H3 over alternative geospatial systems for operator-internal use (operator choice; wire format uses H3 only)
- Provide a place-name registry (communities self-name; H3 cells are the substrate-level binding)
- Define specific cell-resolution conventions for community-side `geographic_constraint` (only `location_proof` is bounded to ≤ 7; communities MAY scope themselves at any resolution by their own choice)
- Codify other community subkinds (`professional` / `interest` / `local-business` / `event-attendees` / etc.)
- Address `affiliations`

### 4.5.10 `registry-hash` — Hash-database operator policy

Perceptual-hash matchers (PhotoDNA / PDQ / Project Arachnid / GIFCT hash-sharing) are pluggable at the substrate. Operators choose which matcher implementations to enable; CEG governs the access-policy contract.

#### 4.5.10.1 `hash-database` — Hash-database access landscape

| Matcher | Access posture |
|---|---|
| **PDQ** (Meta, 2019) | Open algorithm; the hash lists come from the gated feeds an operator can obtain |
| **PhotoDNA** (Microsoft, 2009) | Access-gated; restricted to vetted orgs (NCMEC + select platforms); substrate operators cannot download the hash database directly |
| **Project Arachnid** (C3P, 2017) | Access-gated; API access requires C3P partnership |
| **GIFCT hash-sharing** | TVEC-focused; access via GIFCT membership |

#### 4.5.10.2 `registry-operator` — Operator path (default)

For a CIRIS substrate operator running a federation node, **the default operator path is**:

> **Self-hosted PDQ matcher against the reference feeds the operator can obtain.** The PDQ algorithm is open. The hash lists come from the gated feeds an operator can obtain: the Canadian Centre for Child Protection's (C3P) Project Arachnid feed, which requires a C3P partnership, and GIFCT-published lists where available. No federation-level access-governance overhead; a gated feed's own terms apply. Operator carries responsibility for index freshness.

Of the three paths — (a) a self-hosted matcher, (b) clearinghouse delegation, (c) on-device OS-vended hooks — this is (a): it avoids the federation dependency at the protective layer that (b) would introduce.

#### 4.5.10.3 `future` — Future hash-coalition path

Path (b), clearinghouse delegation — substrate operators delegating perceptual-hash checks to a trusted coalition peer via federation — requires a CIRIS hash-coalition that can serve as a clearinghouse. The slot is reserved; the coalition operator-onboarding flow is not specified here.

#### 4.5.10.4 `documents-what-2` — What this documents

- The closed-set of `legal_basis` values that compose with `PerceptualHashCsam` (the only `legal_basis` value that consumes hash-match output as immediate-removal trigger; see [CC 3.3.2](part_3_the_namespace.md#3.3.2))
- The operator-onboarding contract: an operator running a PDQ matcher MUST register their matcher's source feeds (which hash-list source URLs they're pulling from + freshness cadence) via a `system:perceptual_hash_matcher:registered` Contribution. Composes with the substrate self-report discipline of [CC 3.1.3](part_3_the_namespace.md#3.1.3).

What it does NOT do: prescribe which hash databases an operator MUST use. Operator choice. CEG documents the wire-format slot + the operator-onboarding contract + the recommended default; concrete matcher selection is operator policy ([CC 4.5.10](#4.5.10)).

### 4.5.11 `bootstrap-content` — Bootstrap-content pattern

After federation genesis, a curated batch of proposal Contributions is admitted via the CC 4.5.1 amendment flow, populating the federation's substantive content surface with ethical-framework material. **Content-neutral**: any sufficiently substantive ethical-framework source can serve. The wire format admits content via the [CC 3.1](part_3_the_namespace.md#3.1) namespace; the [CC 1.2](part_1_foundation.md#1.2) gate ensures prefix names don't import source-tradition vocabulary.

**Multi-source commitment**: bootstrap batches from CARE Principles (Indigenous data governance), Buddhist economic-justice scholarship, secular humanist instruments, African philosophy of personhood work — all through the same amendment process. The framework is multi-traditional by design.

### 4.5.12 `family-self-2` — Self/family membership governance

Per [CC 3.3.6](part_3_the_namespace.md#3.3.6) `identity_occurrence` + [CC 3.3.4](part_3_the_namespace.md#3.3.4) `family` + [CC 4.4.3.15–4.4.3.24](part_4_composition_governance.md#4.4.3.15) Policy L + [CC 5.2](part_5_transport_substrate.md#5.2) structural-invisibility. The four governance decisions for self/family membership.

#### 4.5.12.1 `forward` — Forward secrecy on member departure

When a member leaves a family, or an occurrence is withdrawn from a self-collective, the rule is the one at [CC 4.4.3.22](#4.4.3.22). No rotation ceremony is needed at these scopes and none is defined.

**Rationale**: consistent with a withdrawal reaching forward only ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) + [CC 4.5.3](#4.5.3) "takedown isn't a coup" + [CC 4.4.3.26](part_4_composition_governance.md#4.4.3.26) consent-decay-doesn't-re-encrypt. The substrate's forward-secrecy posture is uniform across consent, takedown, and membership-departure surfaces.

#### 4.5.12.2 `envelope-multi` — Multi-family membership — envelope `family_id`

One identity MAY belong to multiple families. Each family has its own membership roster, and its content DEKs are wrapped to that roster; a `cohort_scope: family` Contribution MUST carry `family_id` ([CC 2.1](part_2_the_grammar.md#2.1) envelope field) naming which family's roster and visibility apply. Substrate rejects family-scoped Contributions missing `family_id`.

**Rationale**: avoids cross-family DEK confusion when one identity is in N families; gives the substrate an unambiguous routing key for the `key_grant` cascade per [CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16).

#### 4.5.12.3 `admission-self` — Self-occurrence admission — the self-roster door

A new `identity_occurrence` is proposed by a signature from EITHER the root `identity_key_id` (until the self evicts its genesis key) OR any currently active occurrence of that identity ("trust any device I've already onboarded"). A node's signature is no voice at the self-roster door. Only a person's own keys propose or admit an occurrence. A `user`-role key joins the self's roster by the self-roster door of [CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4). At one key that door is the owner's own signature. At two or more it is a strict majority of the live roster, the proposer included, or the lone path after its window unless a strict majority of the other members objects. Higher-assurance setups MAY layer requirements on `hardware_attestation` via consumer policy.

**Rationale**: matches user-intuition for self-membership ("my phone unlocks my laptop's trust posture for new devices"). A self of one key onboards a device by its own signature, and a larger self by the door above; the security gradient lives in the optional `hardware_attestation` field, not in the admission rule.

#### 4.5.12.4 `reservation-reserved` — Reserved-prefix substrate emissions — locked in CC 3.4.4

The membership-event kinds of [CC 3.4.4](part_3_the_namespace.md#3.4.4) are signed by the node that admitted the change ([CC 3.4.7](part_3_the_namespace.md#3.4.7)). Same discipline as the existing `system:*` substrate-self-report family.

#### 4.5.12.5 `family-admission` — Family admission — consensus_protocol (normative)

Unlike a self of one key ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)), family membership changes are **NOT single-vouch by default**. The family's `consensus_protocol` field governs admission. Five canonical protocols (`founder_only` / `unanimous` / `majority` / `quorum:M/N` / `weighted:{rubric}`) form a closed vocabulary ([CC 3.3.4](part_3_the_namespace.md#3.3.4)). `founder_only` is conformant for a family and for a publisher-gated subscription, refused for a community ([CC 4.5.13](#4.5.13)), and admissible for an affiliation only under the one-voice countersign rule of [CC 4.4.3.12](#4.4.3.12).

The consensus_protocol field is itself subject to amendment via the SAME protocol's rules (meta-amendment shape parallel to [CC 4.5.1.2](#4.5.1.2)) UNLESS the family is `consensus_protocol_entrenched: true`. On an entrenched family an amendment concludes nothing; replacement requires the family's documented out-of-band ceremony. The gate is that of [CC 4.4.3.17](#4.4.3.17).

**Rationale**: families are multi-party collectives where membership changes have real consequences (admit-new-member = grant DEK access to all extant cohort_scope: family content). The consensus_protocol gives the family explicit governance over its own boundary. Self-amendment lets families evolve their governance as they grow; entrenchment lets safety-critical families lock the boundary against any internal authority.

#### 4.5.12.6 `documents-what-4` — What this documents

- The wire-format primitives that compose into self/family membership ([CC 3.3.6](part_3_the_namespace.md#3.3.6) + [CC 3.3.4](part_3_the_namespace.md#3.3.4))
- The structural-invisibility discipline at [CC 5.2](part_5_transport_substrate.md#5.2)
- The at-rest encryption flow composition at [CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16) Policy L
- The consensus_protocol vocabulary (five kinds, a closed vocabulary, [CC 3.3.4](part_3_the_namespace.md#3.3.4))
- HUMANITY_ACCORD as the canonical entrenched-`family` instance at [CC 4.2.3](part_4_composition_governance.md#4.2.3)

What it does NOT do:
- Re-encrypt history on departure (a removal is never retroactive, [CC 4.4.3.22](part_4_composition_governance.md#4.4.3.22))
- Prescribe per-family entrenchment policy (operator/family choice)
- Document the at-rest encryption flow details (substrate-side)

### 4.5.13 `reverse-quorum` — Reverse-quorum governance — presence is authority, absence forfeits it

This entry says how a decision is taken where presence is authority: who may act alone, when a count carries, how a harm report is answered and how a moderator is elected. It also gives the policy numbers every door runs and what a person is shown before signing.

**Not a membership rule.** Reverse quorum is the commons objection brake. It never admits anyone to a family or community and confers no consent on anyone's behalf ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Joining is [CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)'s proposal and acceptance. The reverse path of an invitation (the `community_invite` row below) lands only with the invitee's own acceptance.

**The general pattern.** [CC 4.2.6](part_4_composition_governance.md#4.2.6) is not a one-off kill-switch rule. It is the federation's **general governance shape**, and this section states it as such. **Presence is authority, absence forfeits it, a timer decides.** A decision opens a bounded window. One present, accountable actor may act alone. On that actor's absence a count carries, over the set the door's policy names (the policy as data, below). Whoever stays absent never blocks the present actor. The [CC 4.2.6](part_4_composition_governance.md#4.2.6) accord kill-switch is the **constitutional instance** of this pattern: one present holder fires, and a roster change counts its yes-votes against the standing roster, because the roster is the capture vector. **Community-scope moderation is its first community instance**: a present moderator acts, and on the moderators' absence the live community governs its own content. One mechanism, two scopes — the accord over humanity's off-switch, moderation over a group's content.

**Roles — members and duty holders, and no tier among them.** Community law is stated at [CC 4.5.4](part_4_composition_governance.md#4.5.4). A community is **required** to have a named **moderator** — the [CC 4.5.4](part_4_composition_governance.md#4.5.4) `moderate`-duty holder. That is the *only* required duty: the moderator is the fast-path decision-maker. A community's record **MAY** declare further duties. No duty holder ranks above another, and none oversees another ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). The declaration is carried on the signed community record as `policy.duties`, a list of duty-scope names, absent meaning none declared. It is read from the record's first version alone. A later version that states another list adds no duty and drops none. The duties in force are `moderate`, `takedown`, `review` and `slash`, together with that list. An `infra:*` name in it declares no duty, since a capability is not a judgment. **A contested party MUST NOT confer a duty seat to manufacture a count or to dilute a pending protective veto** (the [CC 3.4.13](part_3_the_namespace.md#3.4.13) Q7-3 rule, which applies at community scope as it does there). Whoever founds the room alone is its first duty holder ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). **This document imposes no quorum *on* a duty holder's act; a community MAY impose one on itself (below).** Unilateral accountable authority within the duty is what a seat means. A holder resolves an action by a **single signature**.

**The mechanism — propose, 48 h window, a moderator acts, community falls back.** **Any member MAY propose a moderation action**: a takedown request, or a keep-or-remove question. It is proposed by the [CC 4.5.5](part_4_composition_governance.md#4.5.5) open-labeling path (a report→`scores` Contribution against the target). Anyone who reads the item MAY report it privately to the duty holder, and that report opens no window (two acts, below). That Contribution is a `content_class:reported` row against the target, raised at the room's scope ([CC 3.3.12](part_3_the_namespace.md#3.3.12)). The proposal opens a **48-hour participation window**. Two ways it resolves:

1. **A moderator acts unilaterally.** The community's **moderator** (the required `moderate`-duty holder, [CC 4.5.4](part_4_composition_governance.md#4.5.4)) resolves the action by a **single signature**, at any point in the window. A holder of another duty acts here only where it also holds `moderate` ([CC 4.5.4](#4.5.4)). **What a single signature resolves is content and a member's standing to speak in the room**: a withhold, an approve-to-keep, a takedown of a row where the holder also holds `takedown`, a warning, a block for the room. **It is never a removal from the roster**, which is a roster change under the floor of this section in every protocol ([CC 4.4.3.6](#4.4.3.6)). So no single key removes a member alone, and no duty holder removes another from the roster alone ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). At two members nobody is removed, since a unanimous removal is every other member and a strict majority of the roster, which at two coincide only if the one removed consents. An AI agent's key is the exception. A moderator of the room MAY remove it alone and at once ([CC 1.13.2](part_1_foundation.md#1.13.2)), and the members may lift that act as they may any act of a moderator. The lone removal applies only to a key that holds an agent seat at the head the removal names. A family has no duty holder, and there every member MAY remove an agent's key alone and at once. A member's seat stands there where `moderate` stands in a community: for who removes, who opens the lift's window, which standing keeps the removal in force, and whose receipt keeps it. A lone removal of an agent's key stands until its author withdraws it or the other members lift it, in a family and in a community alike. The author's withdrawal restores the seat and admits nothing. A lone removal in force also binds a later admission of that key, while its author holds a member's seat. Such an admission, with the removal in its past, counts the author as no voice and does not count over them, and it needs two voices or more. An admission and a lone removal concurrent at one head leave the key removed. The rule is one for every moderator: an agent's key that holds `moderate` MAY remove another agent's key alone. Two such removals of each other, concurrent at one head, are the contested pair of [CC 2.7.7](part_2_the_grammar.md#2.7.7) rule 5. Neither is in force, both keys keep their seats, and a voice neither can remove settles them. A duty holder may leave by their own forward-only act, the last one included. The reason is that the founding-core rule that keeps a lineage from stalling belongs to infrastructure communities ([CC 3.2](part_3_the_namespace.md#3.2) T7) and not to a room. A duty holder who would rather hand the room on confers a seat on a member, with that member's own acceptance ([CC 4.5.4](#4.5.4)). A room whose last duty holder leaves locks, and its members' count seats one ([CC 4.5.4](#4.5.4)). This is the fast path, and the moderation analogue of the [CC 4.2.6](part_4_composition_governance.md#4.2.6) **fire-floor-of-1**: a single accountable party acts, and the absence of others never blocks them.
2. **On their absence, the community vote carries.** If **no moderator acts within the 48 h window**, the proposal is tallied by **a strict majority of the members who voted**. The members are those of the roster the proposal names. This is the [CC 4.2.6](part_4_composition_governance.md#4.2.6) participation window read at community scope. Presence asserts (a member signs a fresh proof-of-presence + vote over the proposal nonce, entering the live set `L`). A silent member is not in the denominator. A member's vote on a moderation action where no moderator acts is a row of the family `ballot:moderation_action`, dimension `ballot:moderation_action:v1`. It names the proposal it answers, with a choice of `for` (keep the item) or `against` (gate it behind consent). One ballot counts for each person, folded as `ballot:moderator` is, and a contrary voice is a vote against. The tally is taken over **who shows up**: the vote carries by a strict majority of those who voted, and the floor is two voices. The accord's roster change counts against its standing roster instead. The community **routes around** an absent moderator.

The reverse-quorum of this mechanism is a **fallback for the moderators' absence**. The 48 h figure is tuned so that a **present** moderator always has time to act unilaterally. The community fallback fires **only** on genuine absence. The members' check on an act a moderator did take is a separate door, the lift below.

**How the fallback closes (normative).** The fallback's window closes by the rows of `window:{state}` ([CC 3.1.3](part_3_the_namespace.md#3.1.3)), and its opener is the `content_class:reported` proposal. Any member seated at the head the report names MAY sign the held row and the landing. The landing names its signer's own held row and every vote it counted. The count is read as [CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4) reads a landing, over the landing's own past and what is concurrent with it. A vote by a key off the roster the proposal names is admitted and is not counted. The outcome comes from the count, and never from whether the landing is `window:landed` or `window:refused`. Where `for` carries, the item is kept. Where `against` carries, the item is consent-gated and never deleted, and no tombstone is written. Where votes were counted and nothing carries, the item is consent-gated as where `against` carries, and no tombstone is written. One counted vote is enough for this, though it is below the floor. Where no vote was counted and no decision answers the report, the report is undefended and the tombstone below is written. A vote by a key off the roster, and a person's disagreeing ballots, are no counted vote. An answer that waits for a row its reader does not hold is no counted vote and no decision ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). A report is not undefended while the reader holds such an answer that its signer has not withdrawn. A ballot holds it off where the reader's held rows make its key a key of a person seated at the head the report names. A decision holds it off where they make its key a key of a holder of `moderate` there, or of that holder's deputy. Where no vote was counted and such an answer is held, the report has no outcome: no tombstone is written and no gate is set. The answer is counted once it concludes, as an answer concurrent with a landing is. A row by any other key makes no wait, since it never defaults to a voice ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). One cost is stated: a seated member can keep an undefended item from removal by an answer that never concludes. The item stays as it is until a moderator rules or one vote is counted. *Checked.* A model in this repository reads every world of five keys' ballots and two keys' decisions against seven properties, with no deputy among them. The removal of an undefended report is withheld for the `CommunityStandards` window of [CC 4.5.3](#4.5.3) before the bytes are deleted, and a lift by the members within that window restores the item, as for a notice of that basis. Two landings that stand and state different outcomes leave the proposal contested, and nothing changes: no tombstone is written and no gate is set.

**Why 48 hours (normative).** The window governs only the fallback, since a moderator rules at any time and a withhold is immediate. Its one job is the legitimacy of the members' majority, and 48 hours gives every member, in every time zone, two calendar days to respond, where 24 hours gives one. A weekday for every member, whatever day the window opens, would need 72 hours.

**Two acts, not one (normative).** A member who sees harm has two acts and they are separate choices. A **report filed privately with the duty holder** (a named moderator) opens no window and is not shown to the room. The person named sees that a record exists, its kind, its consequence and who answers for it ([CC 4.5.5](#4.5.5)). It becomes the duty holder's record under [CC 4.5.5](#4.5.5), the reporter shielded where the process protects them. The moderator rules on it at any time or lets it rest. A **moderation action raised in the room** is public, names what is asked, and starts the 48 h window at once, the members responding and the fallback carrying on the moderator's absence. The private report is a `moderation:{allegation_type}` row and the room action a `content_class:reported` row, so the two never share a family. The client offers both and never folds one into the other. Any reader of an item MAY file a report of it privately with the duty holder, member or not, and a public room's items are read by anyone. Raising an action in the room is a member's act ([CC 3.3.12](part_3_the_namespace.md#3.3.12)). A report by a member whose seat has ended is in force only where that end has the report in its past ([CC 3.3.4](part_3_the_namespace.md#3.3.4)). Out of force it opens no window and asks nobody, and no item is removed for want of an answer to it. Reports of one item are one matter however many there are, and a report by a key outside the duty holder's trust set raises no priority.

**The members' check — one acts, the room may lift (normative).** A duty holder's single signature takes effect at once, and the members may lift it. Members object by signing `objection:raised` rows that name the act. The act is lifted when a strict majority of the members seated at the head the act names, the act's author apart, has objected within the 48-hour window. The window is measured as every window of the policy table is (the clock of a window, below), so nodes may differ while it is open ([CC 2.7.9](part_2_the_grammar.md#2.7.9)). Only a member seated at the head the act names counts, so nobody joins a room to overturn it. The floor is two voices. The author's own objection is no voice, and the author is not among the members the majority is taken of. An objection that its signer's person withdrew is no voice of a lift that has the withdrawal in its past. Where the author is one of two members no lift is possible. Short of that count when the window closes, the act stands. (The policy table's row `moderation_overturn`.)

**The lift of an agent's removal.** The members' lift of a moderator's lone removal of an agent's key undoes that act, and it is not a new seating. It is a re-seating row that cites the removal, names the head the removal names and names the objections that are its voices. It carries the agent key's own signature as its consent and no voice. It seats only a key that held an agent seat at the head the removal names. The re-seating row reads no window. The lift takes effect by that row, and the window's reading alone seats nobody. It concludes whenever its objections meet the count over the members at the head the removal names, the author and the removed key apart. That count is a strict majority, and never fewer than two voices. So a lone removal is never final by time, and the cost is that the removed key may return whenever the members meet that count.

**A lone removal and the remover's seat.** A lone removal stands on the `moderate` seat live at the head it names ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). After any end of the removing moderator's own `moderate` seat, a lone removal of which no clean receipt is held is out of force from the end's head. The agent's key then holds its seat again, and nothing restores the removal, neither a re-acceptance of the same offer nor a new conferral. A moderator seated again signs the removal again, and that act stands on the seat live at its own head.

*Checked.* The lone removal, the re-seating and the removal's force are the rules the kernel's `seat` module computes (kernel-v0.4.0). They are checked by the kernel's vendored agent-removal and removal-in-force cases, read in arrival orders with planted breaks. The mutual removal of two keys of equal standing is the kernel's attack case 14, and none is a TLC result.

**What a lift undoes.** A lift undoes what can be undone: a warning, a block for the room, a withhold, and a takedown still inside its withhold window ([CC 4.5.3](#4.5.3)). An item restored by a lift returns consent-gated, behind the interstitial below, and is never restored to plain view. So a majority can end a silencing, and cannot put content before a member who has not chosen to see it.

**What no lift reaches.** A removal on an immediate-removal basis ([CC 4.5.3](#4.5.3)) is not objectable. A moderator's ruling on a report filed privately is not objectable, and no objection row names the report or its reporter. A removal from the roster, apart from an agent's key (above), was never a moderator's act and has its own door.

**No second bite.** The moderator whose act was lifted MUST NOT take the same act on the same item again. Another holder of the duty MAY act on it, and so MAY the same moderator on new facts stated in the act.

**Recall.** The members MAY recall any duty holder, however that holder was seated. A recall is one row cosigned by more than two thirds of the standing roster within the 72-hour standing window. The recall is counted over the standing roster less the holder it recalls, and that holder is no voice of it. So in a room of three the two others recall, and in a room of four it takes all three others. The floor is two voices. Where the recall leaves no duty holder, the room locks and elects. In a room whose roster seats nodes, a recall and an election count its persons alone ([CC 3.2](part_3_the_namespace.md#3.2)). The duty holders withdraw a seat by their own count ([CC 4.5.4](#4.5.4)). A counted withdrawal of a seat ends it where its voices meet either count, the members' recall or the duty holders' own, and it states neither. Each count is judged on its own line, and the withdrawal stands where one of them stands. (The policy table's row `moderator_recall`.) The withdrawal's row is `duty_seat:end` ([CC 3.1.3](part_3_the_namespace.md#3.1.3)). It names the room, the one holder and the one duty, and no row that seated the holder. So it ends that holder's seat for that duty however, and however many times, the holder was seated, the founding record included. It ends nothing else: not the member's seat, not the room and not another duty. A `duty` that is not in force in the room concludes nothing. A counted `withdraws` of a conferral is the earlier form of this row for a conferred seat, and it stands as it reads. A `withdraws` whose target is a founding record ends no seat but its own signer's: the seat for the duty it states, or the stay where it states none ([CC 4.5.4](#4.5.4)). Ends of duty seats concurrent at one head all stand, and none forks the roster. An end a holder signs of their own seat binds every reader that holds it, whatever head that reader has acknowledged, as a resignation does. That end is the holder's own `withdraws` of the row that seated them, and it names the roster head it acts from. Where the target is a founding record the row states the `duty` it lays down, since without one it ends the holder's stay. Where the target seats one duty the row MAY state it, and a row that states another concludes nothing. It ends that one duty seat and nothing else, and no withdrawal of it counts. A counted end is read at the head it names, as any counted change is. An end and a conferral of that duty on that holder, neither in the other's causal past, leave the seat ended. Seating that holder again takes a conferral that has the end in its causal past.

**The first seat.** Whoever founds a room alone holds its first duty seat, by the founding record they signed. That seat is a seat like every other. It carries no rank, and it is conferred and withdrawn as [CC 4.5.4](#4.5.4) states. The room MAY lift its holder's acts and MAY recall its holder, as it may any duty holder.

**The moderator election — the room locks and chooses (normative).** A community does not run without a moderator, and no node holds a key that could appoint one. So a community with no duty holder left **locks**: read-only to everyone, since nobody can moderate. Members may read, report an item and vote on a report, and nobody may post, admit or otherwise act until a moderator is seated. A seat whose holder has no key that stands is no duty holder for the lock, and its row is not ended by that. It then **elects**, in a vote of **24 hours**. The **ballot is the roster**, every member a candidate, shown in the order of [CC 4.5.4](#4.5.4) rule 2. That order is presentation only and decides nothing. The count reads no age row and no guardian's binding, and neither does the lock, so no person's age enters an election. A member a row places in a minor band is barred at their own node ([CC 3.2](part_3_the_namespace.md#3.2)): it signs no acceptance of a duty seat, and they MAY decline. A node that holds an assured row placing a seated holder in a minor band MAY decline to show or serve that holder's acts for itself, and MAY tell its person. It MAY also decline to keep those acts that no count of the room reads. That changes nothing the room counts: the roster, the lock and a Commit read no such decline. The members MAY recall such a holder. A minor whose client ignores the bar can be seated, by the members' ballots or by a conferral, and holds the duty seat until recalled (*Modified clients*, below). Each person ranks **up to three**. There is **one ballot per person** however many keys they hold, folded exactly as a vote is (one vote per person, below). A person's agreeing ballots are one ballot. Disagreeing ballots neither withdrawn are no ballot until a withdrawal leaves one, and no instant decides. The count is **instant runoff**, the weakest standing candidate eliminated in turn, until one remains. A tie seats nobody, and the count runs again over the ballots then held. The floor of two voices applies. **The winner accepts by their own row**, as a member accepts an invitation ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)). A winner who declines, or is silent past a grace the room's policy names, is struck as a candidate, and the count runs again without them, and so on. Nobody holds a duty they never signed for. A decline is the candidate's own signed row, `ballot:moderator_decline`, and it stands for that election: no withdrawal of it counts. A decline in the set an acceptance was counted over strikes its signer as a candidate, and that signer's ballot still counts. A candidate passed over is struck in the same way. A decline concurrent with its signer's own acceptance seats nobody. A decline that has that acceptance in its causal past concludes nothing, and the holder leaves the duty by ending the seat. The grace is the policy member `election_grace_secs`, and it reads 86,400 seconds where the policy names none. **The voters' ballots are the appointment's signatures**: the seated moderator is appointed by the body under its protocol, with no node signing anything. A room where nobody votes stays locked and the ballot stays open.

**One result on every node (normative).** Nothing signed opens an election, since a seat ends by rows of more than one kind. So the election is **named by what every node holds**. Its id is the digest of the community id and of the latest seating rows in order of id or, for a room never yet seated, of its founding record. The digest is SHA-256 over the deterministic encoding of `["CEG-election/1", community, seatings]`, the community as the row states it and `seatings` a set of row references. A seating row is a row that seats a duty holder and counts: a founding record that names one, a conferral with its acceptance, or an election's acceptance that stands. For a conferral the seating row is the conferral's own row, read as one only where its acceptance is in the past the id is read in. An acceptance that lost to a larger set, or that ties, is no seating row. The latest seating rows are those in no other seating row's causal past. An id is read in the causal past of the row that names it. So a row that states an id names under the also role cites the rows the id is the digest of. With a conferral among them it names that conferral's acceptance too, where the acceptance is a row of its own. A member leaving while the room is locked therefore changes nothing about the election (a resignation is the member's own act and a lock traps nobody; nothing is admitted or removed). A lock stops no person's withdrawal of their own row, which is that person's own act as a resignation is. A ballot names that id, and every ballot under it belongs to one election. An acceptance counts only ballots that name its own id, so members who held different seating rows vote again once they hold the same ones. Two elections under two ids that each meet their floor each seat their winner, and both hold the duty. The acceptance names the roster in `refs.head`. A head of that roster that a reader holds void is no counted version for that reader, and the roster is read on the rest ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). The electorate is the persons that roster seats, less each whose resignation is in the acceptance's set. A person with no key that stands is not of the electorate and is no candidate. The acceptance names each row that shows it, and those rows are in its set. A person is left out so only by rows the acceptance names, read at the heads of that person's roster it names. The rows named are rows every member of the room is owed. A key that the signer holds no such row for is not read. A key of theirs that stands again afterwards, or that the signer did not hold, unseats nobody, and the two hold the duty together. A ballot of any other person counts for nothing. A rank that names a person the electorate does not hold is struck, and the ballot that ranked them is kept. There is no reopening as a separate thing: the ballot stays open until a seating lands. A node's clock closes nothing: **the winner's acceptance row binds the ballot set it was seated on**, carrying the election id and naming every row of that set under the also role ack. The set covers every ballot, withdrawal, decline and resignation row of the election in the acceptance's causal past, so the count over it is reproducible. A withdrawal of a ballot, of a decline or of such a withdrawal is a withdrawal row of the election. An acceptance whose set leaves such a row out concludes nothing, and so does one that names under ack a row of no such kind. A row that shows a key's end is in the set only where its person has no key left that stands. So does an acceptance that has a standing acceptance of its election in its causal past. An acceptance waits until the node holds that set. An acceptance concludes only where the room is locked in its causal past, so the end of the last duty seat is in that past. Where that end is the holder's withdrawal of the seat's row, the acceptance names it under cites, and it is no row of the set. Where it is the landing of the end that row states, the acceptance names that landing so too. The 24 h ballot window and each candidate's grace close by two rows of `window:{state}` ([CC 3.1.3](part_3_the_namespace.md#3.1.3)), signed by one member of the roster the election names. They are a held row, naming the election id where an opener would stand and for a grace the candidate, and a landing that names that held row. One key signs the held row and its landing. An acceptance is not counted unless the count over exactly that set yields the signer, the set meets the floor, and the node holds the landing that closes the ballot window. An acceptance that rests on that landing MUST name it. One that names no landing stands by the early close alone, where every person asked has one ballot that counts in the set. The persons asked are the electorate, and every person the named roster leaves out whom the roster seats at the newest heads of the past the acceptance is read in. A person has one ballot that counts where their ballots in the set agree and none of them is withdrawn in the set. A later row reads the seating in its own causal past, and a node asking who is seated reads all the rows it holds. So a node that holds a later admission does not read that acceptance as standing, and the winner signs again. What the winner signed in between stands, each row by its own past. The early close reaches neither the floor nor a candidate's grace. The count runs over the set with each candidate who declined or was passed over struck, and the set covers the declines held. A candidate is passed over only by a held landing that closes that candidate's grace, and an acceptance concurrent with that landing is counted with it (the clock of a window, below). The end a seat's own row states closes by the same two rows, the held row naming the seating row. That end has run when the held row's `asserted_at` is not before it, and no node's clock is read. A member of the room signs the two rows: a person the roster seats at the newest heads in the held row's own past, by any live key of theirs, and that key signs the landing. Until that landing the seat stands for every row. The landing names no head. It is an end as a holder's withdrawal of the seat's row is, read at the newest heads of the roster in its own past. A row with the landing in its past finds the seat ended, and any other row counts at its own head ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). **The seat is a function of the rows held and never of their arrival**. Among the valid acceptances a node holds, the one counted over the larger set stands, a larger set being a count. Two acceptances over different sets of equal size are a tie, and neither seats anyone. The tie ends when the node holds an acceptance counted over the union of the two sets. A node stores every ballot and acceptance it receives rather than refusing a late one ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). A ballot is void only against the seating that wins. So a node never unseats on arrival order alone, and every node holding the same rows seats the same moderator. Two nodes that hold different rows, as halves of a fleet do across an edition in which one half admits a removal the other refuses, may seat differently until their rows converge. That is a residual of the mixed fleet, not of the rule.

**The floor in a small room** is the smaller of two voices and the size of the electorate, so a room of one elects itself by its own ballot. A room whose electorate holds fewer than two persons who vote, and more than one person, stays locked, and a present member's way out is to leave and found another room. A room of two where one leaves is seated by the other's ballot, and a room of two where one declines by the two ballots. The policy table's row is `moderator_election`, with the ranked-choice model of the register's row. The ballot, the acceptance and the decline are the rows of [CC 3.1.4](part_3_the_namespace.md#3.1.4), `ballot:moderator:v1`, `ballot:moderator_acceptance:v1` and `ballot:moderator_decline:v1`.

**What the lock reaches (normative).** Four rules decide every row. A person's own answer about themselves is never stopped: a resignation, a withdrawal, a decline, their own delegation, the rows by which their further device is added, and an appeal. A signal of harm is never stopped: a report, an objection, a member's vote on a report, a node's detection and a flag. What the members' vote concludes takes effect while the room is locked. That is the members' fallback on a report and the members' check on a holder's act, each with the two rows that close it, and neither waits for a holder. No room's state reaches a row whose standing comes from outside the room: a row of the accord or of a trust root, a takedown notice, an adjudication, a holder's receipt or custody row, and the room's census cell. Every other row placed in the room is reached. One that changes who is seated, the record or a duty, and has the lock in its causal past, concludes nothing, reason **`community_locked`**. That covers an invitation, its acceptance, a removal, a conferral, an act under a duty and the opening of a poll. A window's two rows are reached as what the window concludes is reached. So the ballot window, a candidate's grace and the end a seat's row states go on, and a landing that would change who is seated or the record concludes nothing. An invitation stopped so does not land after the seating, and is proposed again. One that adds content is refused at a holder's door with that reason, and a post a holder already admitted is read as before. A `membership:keeps` row is not stopped: it seats nobody, moves no duty and shows only rows the room holds. The room's group follows its roster. A Commit stands in a locked room where it adds a seated member's further device, or takes out the leaf of a person the roster does not seat. A key grant to a seated member stands. An appeal filed in a locked room is answered once a holder is seated. An item a holder quarantined stays held unless the members lift that act, and a holder's release of it waits for a holder. Before the last holder of the duty signs their leaving or the end of their seat, a client MUST say that the room will lock and MUST offer to confer the duty on another member. Where only one other member would stay, it need say neither: that member is seated by their own ballot or founds another room, and a chat of two persons goes on there ([CC 3.2](part_3_the_namespace.md#3.2)).

**Modified clients (normative).** A bar that a person's own client keeps is no rule of a count. Every node reads a row from a client that ignores such a bar as it reads any other row, so each bar of that kind is named here with what follows where it is ignored. A member a row places in a minor band takes no duty seat at their own node ([CC 3.2](part_3_the_namespace.md#3.2)). Where a client ignores that bar, the seat counts on every node until the members recall it. A person's acceptance of a duty seat states that they are an adult ([CC 4.5.4](#4.5.4)), so a seat taken so rests on a signed false statement, and the members can act on it.

**Ranked choice is one count, and any choice among options may use it (normative).** A ballot ranks up to a declared number of the options, best first. Where the choice declares no number, it is three. The count is instant runoff. While no option holds more than half of the ballots still counting, the weakest standing option is eliminated, and its ballots pass to their next standing choice. Options that no counting ballot places first are eliminated together before the weakest is sought, and that moves no ballot. A ballot with no standing choice left stops counting. A tie for weakest goes against the option later in the choice's declared order. An election declares no order, so a tie there seats nobody and the count runs again. One ballot counts for each person, and a person whose ballots disagree has none. The floor of two voices applies.

A node keeps a tally of how many ballots carry each ranking, and finishes the count from that tally alone. The tally is a sum, so it is the same in whatever order the ballots arrived, and two tallies of separate parts add to the tally of the whole. A secret poll ([CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9)) carries one cell for each ranking, and its composite is that same tally. The count ends in fewer rounds than there are options, and it uses whole numbers only.

**A poll states its own rule (normative).** A poll states its rule of count in the row that opens it. Where it states none, the poll carries by a strict majority of those who voted, and the floor is two voices. Those who vote are members of the roster the opening row names, and one ballot counts for each person. A secret poll keeps its own floor on the ballots counted ([CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9)). (The policy table's row `poll`.)

**Optional moderator quorum (community config).** Unilateral moderator action is the *default*. A community **MAY** instead require a **moderator quorum** for an action to carry. The quorum is either **full** (every named moderator must sign) or **live-within-window** (a live-quorum of the moderators who respond within a stated period — the reverse-quorum applied to the moderator set itself). This rides the community's existing `consensus_protocol` ([CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6)) applied to the `moderate` duty. It **tightens the fast path** without weakening the community-vote fallback, which still carries on total moderator absence. The choice is the community's to make and to change (the community vote may set it).

**Protective default — a report raised in the room defaults to removal.** For a takedown / harm report raised in the room, the window's **default outcome is removal**. Content stays in plain view **only** by an affirmative, on-record **keep-decision**: either **(A)** a moderator's unilateral *approve-to-keep* signature, **or** **(B)** a live-majority *vote-to-keep*. **Passive survival is impossible** — doing nothing within the window removes the content. A vote that goes against the item hides it behind the consent gate below and deletes nothing. Therefore **surviving reported content is always attributable**: the moderator who approved it, or the majority who voted to keep it, are cryptographically on record. *A community in which reported content survives has self-identified* — by name, by signature.

A harm report is not a change proposal. Its window's default is removal; the act that must land is the keep, and the floor applies to the keep — a moderator's named approve-to-keep, or a vote-to-keep that carries its majority. A takedown notice under a legal basis ([CC 4.5.3](#4.5.3)) is a third thing: duty-holder-signed, executed without a window.

**Infohazard consent gate — no passive exposure.** When the members' vote goes against a reported item, the item is **auto-hidden behind an active interstitial**, and that vote never deletes it. A deletion cannot be taken back, and the members' lift above exists to take decisions back. The interstitial reads *"I consent to view this material reported as a potential infohazard."* Clicking it **publishes the viewer's own signed row naming the item**, a claim that binds nobody but the viewer ([CC 3.4.5.1](part_3_the_namespace.md#3.4.5.1)). It is no `consent:state:*` row, which only a subject of the target signs ([CC 3.4.5](part_3_the_namespace.md#3.4.5)). The viewer's row is of the family `view_consent:{class}`, its `{class}` the flag it answers ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)). So **passive exposure is impossible here too**: every viewing is an affirmative, signed act by a named identity. This **rides the viewer's own claim + a [CC 3.3.12](part_3_the_namespace.md#3.3.12) `content_class:{class}` flag** (`content_class:infohazard` / `content_class:reported`). There is **no new wire shape**: it is the [CC 4.5.5](part_4_composition_governance.md#4.5.5) `content_class` gate composed with the [CC 3.3.1](part_3_the_namespace.md#3.3.1) consent primitive. **A moderator's withhold (normative).** A `content_class:{class}` row against an item, placed at the room's scope and signed by a holder of `moderate` over that room, is a withhold. The same row signed by a member who holds no such duty is the proposal that opens the window. While a withhold stands and is not lifted, a node MUST NOT show the item to a reader unless that reader's own `view_consent:{class}` row naming the item stands. A reader's consent serves that reader alone, and its withdrawal withholds the item from them again. A withhold stands on the `moderate` seat live at the head it names, and a flag that names no head is the proposal. After any end of that seat, a withhold of which no clean receipt by another holder of `moderate` is held is out of force from the end's head ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Each class is its own withhold: an item is held while any withhold on it stands, and a reader sees it only where their consent answers the class of every one. A withhold signed after a lift of an earlier one is a further act, and the members may lift it in turn.

**A moderator's approve-to-keep (normative).** A `ballot:moderation_action` row whose choice is `for`, signed by a holder of `moderate` over the room, is an approve-to-keep where it names in `refs.head` the roster head its signer holds the duty at. It answers the report it names in `refs.answers`. A `for` that names a head is an approve-to-keep and never a vote, also where it does not count as one. A ballot that names no head is a member's vote, a moderator's too, and a head on an `against` is not read. A client MUST NOT put a head on a member's vote. A moderator rules by an act of the duty, a withhold or an approve-to-keep, and a holder's vote resolves no window alone.

**A report a moderator answered (normative).** Reports of one item are one matter, and each report is read with the decisions on the others. A decision is a moderator's act that counts, a withhold or an approve-to-keep, or a count of votes, whatever it carried. A withhold answers every report of its item but two. It answers neither a report that has the withhold's end in its past, nor one whose window's landing the withhold has in its past. An approve-to-keep, and a count of votes, answer every other report of the item that does not have them in its past, a concurrent one included. A report that has a decision in its past is a new matter as to that decision. A report is undefended only where no decision answers it and no vote was counted on it. A report its reporter withdrew is not in force. The item is then shown where no other report, vote or act stands against it, and a keep or a vote given on that report stands. A producer that holds a release of a withhold on an item, its signer's withdrawal or the members' lift, names it in a report of that item.

**When a moderator's act counts (normative).** A withhold counts where its signer held `moderate` at the head it names and no end of that seat is in the withhold's own past. The seat is the one its signer's own key holds at that head, or else the one held there by the genesis key that names its signer's person. A seat given only to one device is not the seat of the person's other keys. For each end of that seat that a reader holds, the withhold counts there only in two cases. The end has the withhold in its past, or a row the reader signed has the withhold in its past and not the end. A withhold that does not count answers nothing, holds nothing and gates nothing. An approve-to-keep counts by the same test, and one that counted goes on counting after its signer's seat ends, with a receipt or without. A signer's withdrawal of a withhold counts by the test of the ends alone, read for the seat the withhold stood on. It need name no head, and any live device of that person signs it. An end of the seat is the holder's own end of it, a counted end of it, a counted removal of the member from the room, or the member's resignation. A counted end or removal ends the seat of the key it names, and the person's other seated key keeps its seat. The holder's own end and a resignation are the person's, and they end every seat of that duty the person holds in the room, whichever device signed. An end is read for a row only where no later seating of that key in `moderate` stands after it in the row's own past.

**What follows for the item (normative).** An answered report is never removed for want of votes. The votes of a window that a withhold answered are not counted, unless the withhold falls with its signer's seat. Votes beside an approve-to-keep decide nothing on that report, and they answer a later report that has the keep in its past and not the votes. While a withhold stands the item is held, whichever report it answers or none. Where the members lift it the item is consent-gated, and no approve-to-keep lifts that gate. Where its signer withdraws it and the withdrawal counts, the item is shown again. The withdrawal is that moderator's approve-to-keep for the reports the withhold answered, and for no other. A lift leaves the item shown only where it has such a withdrawal in its past. Where a withhold falls with its signer's seat and no clean receipt by another holder of `moderate` is held, another moderator's approve-to-keep that counts keeps the item. Failing that, the counts on the item's reports are read together, each for the reports that do not have its landing in their past. The item is then shown where at least one count kept it and none gated it, and it is consent-gated otherwise. A count gates the item where `against` carried. Where votes were counted and nothing carried, it gates only once the window of the report being read has closed. On the reports the withhold answered the item is never removed. A withdrawal that does not count still ends the withhold and approves nothing, and the withhold is then read as fallen with the seat, whatever receipt is held. An item that nobody reported is shown when its withhold falls with the seat. Several withholds that answer one report are read together. The item is held while any stands, consent-gated where any was lifted, shown where any was taken back, and read as fallen where all fell, in that order. Where no moderator's act answers and several reports were counted, the item is consent-gated where any count gated it, and shown otherwise. A contested count gates nothing, and it answers the item's other reports as any count does. Over several reports the item takes the first of these that any report reads: taken down, removed, held, consent-gated, shown. So an item one of whose reports reads removed is removed, also while a withhold signed after that landing stands. A withhold that answers a report whose window has closed holds the item where its bytes are held, and nothing returns where they are gone. Where a node cannot yet say which of these holds, it gates the item and removes nothing.

**The outcome ladder — every transition an attributable act.** A graduated, fully-attributable ladder; nobody passively flags, keeps, or views harmful content:

| Outcome | Trigger | Who is cryptographically on record |
|---|---|---|
| **Hard-removal** | CSAM perceptual-hash tripwire ([CC 4.5.3](part_4_composition_governance.md#4.5.3) `PerceptualHashCsam`) / takedown / **report undefended** (no decision answers it and no vote was counted on it) | the removal action ([CC 4.5.5](part_4_composition_governance.md#4.5.5) `takedown_notice`); for a report undefended no notice is signed, and each node reads the removal from the closed window; content does not survive |
| **Consent-gated** (retained, auto-hidden) | a members' **vote against the item**, which hides it and never deletes it; a **vote in which nothing carries**; a moderator's **withhold**; an item **restored by the members' lift**; a withhold that **fell with its signer's seat**, unless a moderator's approve-to-keep counts, or a count kept the item and none gated it | **each viewer** — every interstitial click publishes the viewer's own signed row |
| **Kept-visible** | a moderator's **approve-to-keep** (A), a moderator's **withdrawal of their own withhold** for the reports it answered, **or** live-majority **vote-to-keep** (B) | **the moderator** who approved, or **the majority** who voted to keep |

For a report undefended, each node writes the tombstone of [CC 4.5.3](#4.5.3) naming the proposal, the `content_class:reported` row, where a notice's id would stand.

**Single-point warning + recall.** A community with **only one duty holder MUST be warned to seat a second**. A lone authority is a single point of capture and of failure. **An absent duty holder is answered by recall:** silence alone ends no seat, and the members may recall any duty holder (above), or a member closes the seat at the end its own row states ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Where that leaves a duty holder, the remaining holders confer the vacant seat. Where it leaves none, the moderator election above **reconstitutes authority**: the room locks and its members elect. **No community of three or more persons is hostage to an absent duty holder.** In a room of two the floor of two voices is out of reach, and the other member's way out is to leave and found another room (the election, above).

**What the protocol guarantees — structure, not behavior (the M-1 framing).** The protocol guarantees the **structure**: **default-remove, attributable-keep, attributable-view**. It does **not** guarantee the *behavior* of a community that **affirmatively chooses harm** — a moderator may sign to keep abuse, a majority may vote to keep it, and a viewer may consent to view it. What the protocol forecloses is doing any of these **silently**: every transition up the ladder — flag, keep, view — is an **affirmative, attributable act by a named identity**. Per [CC 4.2](part_4_composition_governance.md#4.2) M-1, the federation's promise here is **revocability and accountability**, not behavioral control. A community that harbors harm is on the record as having done so, and that record is what justice composes over.

**A duty-view is an act of the duty, never a keep or a view (normative).** The attributable-view ladder above is about a viewer who *chooses* to see kept content. It is not about adjudication. Two parties are recorded as having performed **an act of the duty**, and not as a keep or a view on the ladder. One is a `moderate` / `takedown` / `review` duty-holder who examines reported or suspected infohazard material in order to act on it. The other is anyone who saw material before it was known to be an infohazard and then reported it. The record is a `moderation:*` row naming the duty, the purpose, the report or removal that followed, and the exposure. Best practice is built in, in this order:

- **minimise** (a known match on the perceptual-hash tripwire is removed and reported with no human eyes on it, ever; classifiers triage before a person is asked to look);
- **restrict** (a person looks only under a named duty, for a named purpose, with the viewer protections the operator provides — blurring, thumbnails, time limits, wellness rotation);
- **record** (the look is signed as duty, with its purpose and what followed, so the record supports the viewer rather than indicting them, and the mandated report rests on it);
- **report** (an inadvertent exposure is reported promptly through the same channel, which is what good-faith protection, where the law offers it, turns on).

Where the duty-holder acts for an organisation, the organisation is on the bond ([CC 3.2](part_3_the_namespace.md#3.2)) and the duty-holder is its agent for the purposes of any provider protection the law offers. A keep or a view that is not an act of a duty stays on the ladder, attributable and named.

**Consistency — member-reporting, not substrate scanning.** This is **member-reporting + reverse-quorum adjudication**, *not* substrate scanning of private content. CEG **refuses client-side scanning** ([CC 4.5.7](part_4_composition_governance.md#4.5.7)): a group's watchlist runs only at that group's publish/share seam and the hash tripwire only at the public seam ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)), never over [CC 5.2](part_5_transport_substrate.md#5.2) self/family private content. The principle is unchanged across the federation — **anonymity to outsiders, accountability to insiders** — applied here with teeth on harm: the structure makes silent survival, silent keeping, and silent viewing impossible. It scans no private content that its own group did not choose.

**The symmetry with the accord (explicit).** This is [CC 4.2.6](part_4_composition_governance.md#4.2.6) read at community scope, and the two halves correspond. In the accord, a **lone survivor fires** and the roster is changed by a **majority of the standing roster**, signed over a later bundle. In moderation, a **lone duty holder acts** and, when duty holders vanish, the **live community reconstitutes governance**. Fire-floor-of-1 ↔ one duty holder's signature; a count over a named set, the standing roster ↔ a count over the present members, within a window; Enoch-Arden return ↔ a new election once a recall leaves no duty holder. A majority's resumption of a halt ↔ the members' lift of a moderator's act. **Presence is authority, absence forfeits it, a timer decides** — at every scope; what differs by scope is only the set a count is taken over, which the policy table names.

**1+4 preserved.** The proposal/window/tally rides counted rows ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)) + the [CC 4.5.5](part_4_composition_governance.md#4.5.5) action primitives (`moderation:*` / `takedown_notice` / `reconsideration:*`). The consent gate rides the viewer's own claim ([CC 3.4.5.1](part_3_the_namespace.md#3.4.5.1)) + the [CC 3.3.12](part_3_the_namespace.md#3.3.12) `content_class` flag. **No new structural primitive.**

**The policy as data (normative).** Every door that opens a window runs one decision shape, and the shape is five numbers over a named standing set, published as a table rather than described door by door ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). The five numbers are these.

| Number | What it is | Count, bound and default |
|---|---|---|
| **enact** | the approvals that land the change at once | a fraction of the base, strictly more; never below a strict majority; the default two-thirds |
| **cancel** | the objections that void it at the window | at least the fraction; the default one-third |
| **floor** | the approvals the change must carry before silence may land it at the window | at least the fraction; the default one-third; never fewer than two voices in a community (the floor of two voices, below) |
| **window** | by the sensitivity of the change | 86 400 s for reversible content, 259 200 s for roster and standing, 604 800 s for the irreversible |
| **irreversible** | no instant landing | the change waits its whole window even at full approval, so every objection held before the window closes is counted |

**The floor of two voices.** In a community the floor is never fewer than two voices, so one voice never decides who is in a room, whatever the size. A family's removal of a person takes the same floor: it concludes on no fewer than two voices, and the person removed is not among them. The one exception is `founder_only`, where a founder removes alone, since the family chose that protocol. So in a family of two under any other protocol neither member removes the other, and the way out is one's own resignation. The lone removal of an agent's key is apart from this floor. Where admission is by invitation no single vote admits, and the second voice on an admission is the invitee's own acceptance ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)). So a room of one grows by its one member's proposal and the newcomer's yes, which are two keys and two consents. `founder_only` is a protocol for a family, a publication's subscriber list and a room's own listing. A community above the family that names it is refused `federation_community_consensus_protocol_violation`, as an infrastructure community already is. An affiliation names it only under the one-voice countersign rule of [CC 4.4.3.12](#4.4.3.12). `federation_community_consensus_protocol_violation` is the refusal token, whose emitted record is the `hard_case:community_consensus_protocol_violation` row of [CC 4.4.3.6](#4.4.3.6).

**The floor waits its window.** The floor is a reverse-path predicate only: nothing lands before the window closes except at enact, so a floored change still waits its time.

**The base.** The expected-active count is the community's own member-only census composite ([CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9)), which falls at most a tenth per period and never below its floor. The base of a row marked `active` is the standing roster at or below the size `k` the governance policy table's base law pins and, above it, the expected-active count — never below a stated minimum. A row marked `standing` counts the standing roster at every size, and `community_invite` is one: a vouch for a newcomer counts the full roster. A fraction therefore stays reachable at ten thousand members as at ten (the law's constants are provisional until measured). The members' vote on a moderation action does not read this base: it counts those who voted, with the floor of two voices (the mechanism above).

**The corridor.** A community may set its policy stricter than the defaults, up to a floor at enact, which is the reverse path switched off. It may not set it laxer than the corridor allows. A cancel or floor one voice can reach, an enact one voice can reach, a window under its class, or cancel or floor above enact, are refused as policy (the policy-corridor model; the register's row CLM-policy-corridor).

**The governance policy table is published as data with its decision function, its base law, its pin and its vectors** (the register's row CLM-governance-policy-table). The decision function is `(policy, base, approvals, objections, elapsed) → lands | pending | cancelled`, which an implementation replays rather than re-reading this paragraph. Every two-path row is also an instance of the two-path model, which the build regenerates and checks, so a row that breaks the machine's invariants fails the build.

The fraction is taken of the base. Enact is met by strictly more than its fraction of the base, and a fraction of the whole base by every voice of it. Cancel and floor are met by at least theirs, and never by one voice where the floor of two applies (the decision function above). A two-path row that shows no Enact lands only by its window: the lone admission to a family is one, and assents do not shorten its window ([CC 3.3.4](part_3_the_namespace.md#3.3.4)). A floor counts the voices the act carries, the answering party's among them, so the invitee's acceptance is the second voice on an admission. No count is met over an empty base.

The `accord_halt` row reads its two cells the other way round: Enact is the one holder's row that fires the halt at once, and Cancel is the count that confirms it ([CC 4.2.1.1](#4.2.1.1)).

The rows are these, generated into this section from the table:

| Row | Who is counted | Enact | Cancel | Floor | Window | At the window | Opened by | Landed by |
|---|---|---|---|---|---|---|---|---|
| `default_content` | `member`, one voice a person, the set at the head its row names | 2/3 | 1/3 | 1/3 | 86 400 s | cancelled | `member` | `member` |
| `default_standing` | `member`, one voice a person, the set at the head its row names | 2/3 | 1/3 | 1/3 | 259 200 s | cancelled | `member` | `member` |
| `default_irreversible` | `member`, one voice a person, the set at the head its row names | 2/3 | 1/3 | 1/3 | 604 800 s | cancelled | `member` | `member` |
| `community_invite` | `member`, one voice a person, the set at the head its row names | 2/3 | 1/3 | 1/3 | 259 200 s | cancelled | `member` | `member` |
| `community_remove` | `member`, one voice a person, the set at the head its row names | protocol | — | 2 voices | 259 200 s | dropped | `member` | — |
| `self_roster_add` | `self+key`, one voice a key, the set at the head its row names | 1/2 | more than 1/2 of the others (strict majority) | 1/N | 86 400 s | refused | `self` | `self` |
| `self_roster_evict` | `self+key`, one voice a key, the set at the head its row names, the target silent | 1/2 | more than 1/2 of the others (strict majority) | 1/N | 86 400 s | refused | `self` | `self` |
| `family_lone_admit` | `member`, one voice a person, the set at the head its row names | — | 1/N | 1/N | 259 200 s | refused | `member` | `member` |
| `moderation_action` | `member`, one voice a person, the set at the head its row names | — | — | more than 1/2 of those who voted, at least 2 voices | 172 800 s | tallied | `member` | `member` |
| `moderation_overturn` | `member-proposer`, one voice a person, the set at the act | more than 1/2 | — | 2 voices | 172 800 s | lapsed | `moderate` | `member-proposer` |
| `moderator_recall` | `member-target`, one voice a person, the set at the head its row names | 2/3 | — | 2 voices | 259 200 s | dropped | `member` | — |
| `duty_confer` | `moderate+review+slash+takedown`, one voice a person, the set at the head its row names | more than 1/2 | — | 2 voices, or the roster's size if smaller | 259 200 s | dropped | `moderate+review+slash+takedown` | — |
| `duty_withdraw` | `moderate+review+slash+takedown-target`, one voice a person, the set at the head its row names | more than 1/2 | — | 2 voices | 259 200 s | dropped | `moderate+review+slash+takedown-target` | — |
| `accord_halt` | `holder`, one voice a person, the set at the head its row names | 1/N fires | more than 1/2 confirms | — | the charter's `halt_fuse_secs`, 86 400 s where it states none | lapsed | `holder` | each node, unsigned |
| `custodian_replace` | `operator+wa`, voice not stated, instant not stated | 2/2 | — | — | none | — | `operator+wa` | — |
| `affiliation_member_action` | `deciding+outside`, voice not stated, instant not stated | 2/2 | — | — | none | — | `deciding` | — |
| `moderator_election` | `member`, one voice a person, the set at the head its row names | instant runoff over ranked choice of three | — | 2 voices, or the roster's size if smaller | 86 400 s | stay_open | — | `winner` |
| `cosigned_act` | `protocol`, voice not stated, the set at the head its row names | protocol | — | — | 259 200 s | dropped | `protocol` | — |
| `accord_majority` | `holder`, one voice a person, the set at the head its row names | more than 1/2 | — | — | none | — | `holder` | — |
| `poll` | `member`, one voice a person, the set at the head its row names | — | — | more than 1/2 of those who voted, at least 2 voices | none | tallied | not stated | `tally` |
| `wa_adjudication` | `wa`, one voice a person, the set at the head its row names | protocol | — | — | 259 200 s | dropped | `wa` | — |

Each row is stated where its act is. Invitation and removal are at [CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2), the self roster at [CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4) and the halt at [CC 4.2.1.1](#4.2.1.1). The custodian's replacement is at [CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5), a group's cosigned act at [CC 3.3.4](part_3_the_namespace.md#3.3.4), the accord's majority at [CC 4.2.1.3](#4.2.1.3) and an adjudication's count at [CC 4.3](#4.3). The other rows are stated in this section.

**How a family's act is counted.** Each family's row in the family model names the policy row its act runs and the roster that row is read against. A family whose rows one signature carries counts nothing. Where the count differs by stage or by the kind of identity, the family lists its cases in order and the first that holds decides.

Votes travel on `objection:{state}` ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)): `proposal`, `assent`, `raised`. Two further fields are on every row:

- `cancel_over`, the denominator of the cancel fraction — the base for a community, the proposer counted; the *other* keys for a self roster, since the proposer is not asked to object to itself;
- `at_window`, what the table gives a proposal that has not landed when its window closes. It reads `cancelled` for a community row unless the table states another value. A counted roster row of a community, a widening or a removal under the room's protocol, is decided by no window and is never cancelled by a node's clock. The 259 200 s its row states is the hold of [CC 3.3.4](part_3_the_namespace.md#3.3.4): at its end a node drops the voices it holds, which is no verdict, and the table reads `dropped`. The row lands when the voices it carries meet its count, and its proposer's withdrawal clears it. The one community row that meets a clock is the reverse path of an invitation, and it lands by a landing row. A member has at most one invitation pending by the window at a time. A second proposal by that member, while the first has not landed, been cancelled, lapsed or been withdrawn, concludes nothing. It is `refused` for the self roster: an eviction whose target gave a sign of life inside the window is refused, and so is a proposal that a strict majority of the others objected to ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)). The halt and a moderation overturn lapse. A moderation action and a poll are tallied, and a moderator election stays open.

**Who a row counts.** Each row also states who it counts, as typed cells. They are the roles whose seated keys make the set, whether a voice is a person or a key, and the instant the set is taken at. They also name the rows the voices travel on and whether the target must be silent. A cell this document does not state reads `unstated` in the table, and the build counts those cells so their number only falls. A row that removes from the set it counts fixes that set before the act, so the counted never choose who counts.

**The clock of a window (normative).** Every window of this table closes by two rows of one voice of its count, as the lone path of the self roster does ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)): a `window:held` row, and a landing that names it ([CC 3.1.3](part_3_the_namespace.md#3.1.3)). The window has run when the landing's `asserted_at`, less that of the held row it names, is at least the window's length. Both instants are one signer's own, and no node's clock is read. Any member lands the moderation fallback, and any member but the act's author lands the lift of a duty holder's act. An answer concurrent with a landing is counted again with it, and an answer that has the landing in its past counts for nothing ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). So whoever lands a window cannot choose which answers exist. The halt's fuse ([CC 4.2.1.1](#4.2.1.1)) is the halted node's own, read on that node's clock from its receipt, and it has no landing. A counted roster row of a community closes by no such rows, as the table's `at_window` cell states above. A voice's statement states no instant beyond the payload's own ([CC 2.6.2](part_2_the_grammar.md#2.6.2)), so no time of cosigning decides anything. Two nodes that hold the same rows reach the same close. What a node shows before a landing reaches it is that node's own reading, and it decides nothing that counts ([CC 2.7.9](part_2_the_grammar.md#2.7.9)).

**A row that a clock or a fold causes has one emitter (normative).** When a window closes, a deadline passes or a fold changes, a record of it is emitted by one node: the door at which the row that caused it first entered. That node keys the record's id on that row. Every other node re-derives the verdict from the rows it holds and emits nothing. The record marks the event and is never its cause, so a node that holds the same rows reaches the same verdict whether or not the record arrives. A landing is not such a record: its concluder signs it, and other nodes read the outcome from it ([CC 2.7.5](part_2_the_grammar.md#2.7.5), the window). [CC 3.2](part_3_the_namespace.md#3.2) states this for a stalled root, and it holds for every such row.

**The state processor (normative).** The queue, the preview and the door are one function run three ways, and a node holds one ([CC 2.7.5](part_2_the_grammar.md#2.7.5)).

**The processor's state.** Its state is the set of rows the node holds, each with the instant this node first held it, and nothing else ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). The first-held instant is the node's own receipt, outside the signed row and never replicated. The halt's fuse runs from it, and so does a node's own reading of a window whose landing it does not hold (the window clock above). A window another section defines runs from the instant that section names ([CC 2.6.7](part_2_the_grammar.md#2.6.7), [CC 3.2](part_3_the_namespace.md#3.2) T4a). An object's state, a person's standing toward it and a room's seated roles are folds over that set, never stored verdicts ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). So a node has no second copy of anything to drift.

**The processor's step.** Its step takes the held set, one row and the instant. The step answers that the row's transition is enabled for the signer's standing on the object's view, or names why the row concludes nothing. An admitted row is appended and nothing is rewritten, and the view after is the fold over the larger set. The instant is the one input from outside, for windows; the processor keeps no clock ([CC 2.7.1](part_2_the_grammar.md#2.7.1)).

**The fold.** A family states how its rows, read as a set, give a value. It names the rows that enter, the members they are grouped on, and which rows of a group stand. It also names how a member may move across versions, what a retraction removes, and how values combine. It says what a reader gets when no row stands, and whether the door, the node or a reader runs it. A family that states none reads by the default. By default the latest of a signer's own live rows stands, a retraction removes the row it names from that instant forward, and no row is no state.

**The guard.** A transition may carry a guard: what the node must hold, find live or find signed before it admits the row. A guard is a list of clauses, each a query over the rows held and joined to the row at the door. Each clause names its outcome when it fails: the row concludes nothing for a named reason, a key is left out, or the clause only advises. Only a clause that reads the row alone makes it Invalid. The guard runs inside the step, after the signer's standing is folded and before the row is appended. A required row the node does not yet hold is no failure of the guard: the arriving row waits for it.

**The change.** A transition that replaces, withdraws or removes may carry what its row is allowed to do. That is who signs the changing row, how it names the row it changes, and which members may move and in which direction. It also states which rows are displaced, what follows for the rows that depended on the old one, and what follows for keys. A transition that states none takes the default. By default the same attester replaces their own earlier row, and a withdrawal leaves standing the rows that cite the withdrawn one.

**Reactions and clocks.** What follows from a row in time is stated as data, in a table of its own. It holds when a row of a family expires, the named windows that run from a row, and what a node reads, does or emits when a row lands, a clock closes or a fold changes. A duration in it is a name and never a number. An emitted row enters by the door like any other row. Every other effect is a verdict that a node recomputes from the rows it holds and the instant.

**One function run three ways.** Run over the transitions enabled for one person it is the queue. Run over a row before it is signed it is the preview, which is exact because the same function is the door. Run over a row that arrives it is the door.

**A policy that is not one voice.** Some transitions run under a policy that is not one voice: the two-path, a cosigned act, the ranked election, the mirror of a moderator's act. Such a transition is admitted as a row at once and moves the object only when the fold over the rows meets the policy's numbers. So the preview of such a row says what the fold says: the object's state, unchanged, and what is still missing, the voices or the instant.

**What a preview claims.** The impact an item shows ([`manifests/choice_item.cddl`](../manifests/choice_item.cddl)) is the difference between the fold before and the fold after, with the family's columns for undo, never a stored field. What a preview claims is exact over the rows the node holds. Its counts and standings are the same on every node that holds those rows, since those folds are integer arithmetic over signed inputs. Its window answers are this node's own reading until it holds the landing that closes the window (the clock of a window, above), which is why the clock gates admission and never the count. It says nothing about rows the node does not hold.

What the processor does not model, so that it stays small:

- signatures, since a row in the held set is already verified;
- transport;
- what other nodes hold;
- projections;
- text;
- and any reader's weighting of what it reads, which is composition and never admission.

**The choice as data (normative).** Every decision a person is asked to make, a first-run step, a consent gate, a deferral, a vote in a room, a moderation action, is one object, and its context says which: `manifests/choice_item.cddl`. An item carries:

- a **context** (the circle, the role, the atoms in force, a title and body);
- **facts** that are displayed and never chosen, each with its provenance (`wire`, `by_rule`, `not_sent`);
- a **policy**, which is a row of the governance policy table above (a first-run or consent item runs the self row, one voice of one, no window; a room's item runs the room's row);
- and **options**, each with a benefit and a downside that are never empty ([CC 5.4.3](part_5_transport_substrate.md#5.4.3), the choice is explained before it is made). Each option carries the rows it would sign (`writes`: family, verb, scope) and an **impact** that is not written by hand but **derived from the family model** for those rows.

The impact says what moves, where it goes (the family's audience and tier), whether it widens or narrows, and whether it can be undone (the family's erasure route and lifecycle). So the four facts a confirmation shows are a lookup and never copy. Four kinds and no more: `choice` (two or more options), `act` (one option, a thing done), `entry` (a value typed or arriving by a ceremony, never an option), `notice` (no options: a fact, a state, a refusal).

**Consent is not a kind.** A consent is a choice whose writes are consent rows. Announcing is a choice whose write is the binding at federation scope. An anonymous identity is a choice whose write is the identity itself. Shaping is a choice whose write is a setting. Each is presented the same way, each changes something, and none is more or less a choice than another. So a first run has no separate class of consents, and nothing in it is `required` except what has to exist for the node to run.

**Choices belong to the person.** The node keeps one queue of the items awaiting the person's signature, the pending decisions of this section among them. The person signs, the row lands, the change follows, and the result can be viewed. An agent signs no item of a person's queue: the person's choices are the person's. An agent signs its own rows, its tasks, its traces, its receipts, under its own key and its steward-binding ([CC 3.2](part_3_the_namespace.md#3.2)). A person MAY delegate goals or roles to it, that delegation being itself a row the person signs. The purpose of a node and its client is twofold. It lets the person see the current state of the attestations they trust, through the policies they already hold ([CC 4.4.3.34](#4.4.3.34)). It puts before them, as one queue, what waits on their hand.

**Keeping an answer alive is not a new choice, and widening it is.** A node holding the person's pen MAY re-sign a row the person already chose, to refresh it or supersede the one before, only as the same row. The same row is the same scope, the same prefixes, the same peer, or a peer that follows the person's own later act (a root they accepted after the item said the grant goes to the roots they trust). The node never re-signs a wider row, which is a new choice and needs an item. It never re-signs after the person withdrew the row, since a withdrawal stands until the person answers again.

**One vote per person.** A vote counts once per person, whatever the number of their devices. A roster seats a key ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)), the person is the fedID whose self roster the key belongs to ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)), and a tally counts fedIDs. Two keys are one person's on a row that has the link between them in its past ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). Every vote row is admitted and kept. The count is a fold over the rows held, permutation-invariant and clock-free as every instrument of [CC 6.1](part_6_the_coherence_mathematics.md#6.1) is. A person's live vote rows on one proposal that agree count as one voice. Rows that disagree, neither withdrawn, count as no voice, since a person at odds with themself has not spoken, until a withdrawal ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 1, the author's own, which any key of the same fedID signs) leaves one standing. Nothing is refused at the door for arriving second, no instant orders two devices' rows, and every node holding the same rows reaches the same count ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). In a private room ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)) the roster seats voices, and the person of a room key is the one its binding names. A tally of persons there is missing at a node until that node holds the bindings, and the author's own withdrawal is signed under any room key of the same voice.

**The answer.** An **answer** records the state (`served`, `held`, `signed`, `deferred`, `changed`), the value, the digest of the item as it was shown, and the rows once they exist. Declining is a complete answer and never a failed vote.

**What starts unanswered, and what starts on.** A choice whose answer sends the person's content or their agent's traces beyond their own circle starts unanswered and is never preselected: sending traces, and any grant of content to a peer. **Announcing starts on,** its cost on screen. The reason is that an announced identity is shared as a short `ciris://` name rather than a node code handed by hand, and takes part in public groups. It can join the geographic communities near it where the person also chooses to share a rough location. What announcing sends is the binding and its delegations to the roots the person trusts, never content. Content keeps the smallest cohort scope by default ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)). The two costs of announcing when declined are those of [CC 5.4.6](part_5_transport_substrate.md#5.4.6). A default is otherwise admissible only for a choice that narrows or keeps things as they are, and every default's cost is on screen. **Relay offering is the stated exception:** it carries other people's sealed rows and discloses the node's route to a referred stranger, nothing of the person's content or identity. It is on by default for servers and home nodes under the device policy of [CC 5.4.6](part_5_transport_substrate.md#5.4.6), because the mesh does not seat its peers otherwise. It is a choice like the others, its cost on screen, and it may be turned off. An unanswered choice that the node does not need in order to run never blocks the person. It is `deferred`, nothing leaves on its account, since nothing leaves without a signed row, and it waits in the queue until answered.

**One step, or a confirmation.** An option that cannot be undone is never a default. An item is confirmed before it is signed when the rows it would sign widen or have no way back. Every other item takes one step, so withdrawing, leaving and taking back are one step each. Widening is read from where a row is entered: a row placed at the scope of the surface it is entered on does not widen, and a person's own space is the surface at `self`. A row placed at any other scope but `self` widens, as sharing from one's own space into a room, forwarding to another room or posting wider than the room does. A row addressed to one recipient is placed at that recipient too ([CC 2.1](part_2_the_grammar.md#2.1)), so it widens unless it is entered on a surface of that recipient alone. A withdrawal is one step where the signer's node keeps the signer's own copy, since attesting again is its way back ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). What the other holders drop is not a loss of the signer's. A stop that can be undone is also confirmed where its control is drawn on a surface the person reaches without choosing to go to it, since a slip is expected there. That confirmation takes one more step and asks for nothing else, and the same stop reached by navigating is one step. A stop whose delay can harm a person is one step wherever it is drawn, since a late stop costs more there than a mistaken one.

**Nothing is answered on anyone's behalf.** An item whose writes leave the node (a grant, a binding, a consent), if answered before the node is claimed, is held and not applied, since no owner key exists to sign it. Such an item lapses if the claim never comes. An item that writes nothing outward (a setting of the node itself, shaping among them) applies at once, because applying it leaks nothing and waiting would, and the owner's signed row supersedes the local record after the claim. A client renders an item with no node, from the data alone.

**The epistemic web client (normative).** A client of this document renders two served shapes and nothing else: the **view** (`manifests/view.cddl`) and the **queue**. The view is one object's rows and the atoms the node folded from them through the person's own policies. Each atom carries its provenance, the rows it read and the rule it ran, so that what is true is always shown beside why. The queue is the items of the choice as data, above. The record and the state are one thing seen twice: the record is the rows, the state is the node's fold of them, and the outcome of every choice is a row appearing in a view.

**Every string the client shows is served by the node as a text reference,** an id with parameters resolved for the locale the client asked for. The client holds no copy of its own, except a bundle it still holds while the node's bundle lacks the requested locale (below). A string the node cannot localize is served in its source language and marked so, never invented. **The way there is the same contract:** while a node's bundle lacks a locale it serves the reference with its text in the source language and the language marked. Meanwhile a consumer MAY resolve that id from a bundle it still holds, preferring the node's text whenever the node serves it in the requested locale. The ids are one namespace shared by every consumer, so the strings a consumer still holds and the ids a node serves can be compared. What one has and the other lacks is the measured distance between the surfaces built by hand and the surfaces rendered from the view and the queue.

**The client holds the keys of its deployment and no policy:** the person's own user key and the node's key, and the agent's key where an agent runs. These are two or three hybrid key sets by deployment, each signing only its own rows ([CC 3.2](part_3_the_namespace.md#3.2)). A view is read through the person's trust set ([CC 4.4.3.34](#4.4.3.34)) and the client decides nothing the node did not.

**How the view makes the queue (normative).** The queue is the door run forwards. For an object the person can see, the node holds the object's family, its lifecycle state, and the person's standing toward it. The standing is the roles the held rows give them: author, subject, member, moderator, founder, steward, holder, witness. Of these, founder is a signer of a trust-root lineage's founding record, or an active founder of an infrastructure room ([CC 3.2](part_3_the_namespace.md#3.2) T6, T7). Steward is the holder of a live owner-binding over a node or an agent ([CC 3.2](part_3_the_namespace.md#3.2)). A community has members and duty holders and no other tier ([CC 4.5.4](#4.5.4)). A family's lifecycle is the transitions of its row in the family model. Each transition is a verb with the state it leaves and reaches, the roles that may sign it, its governance row and whether it widens. The queue is exactly the transitions enabled for this person in this state, one item each, and an item's writes are the row that transition signs. The admission door is the same predicate, so the queue never offers what the door would refuse and the door never admits what the queue would not have offered. A stranger to an object sees no item on it. An item that moved the object's state is gone from the next view. An item that widens or has no way back is confirmed before it is signed, and every other item takes one step. A node derives the queue from the same held rows and the same policy it admits by, never from a separate list ([CC 2.7.5](part_2_the_grammar.md#2.7.5)).

**An item never crosses between nodes:** a node builds it for its own client from the rows it holds, the policy table and the family model, and only the rows an answer signs travel. A person's other devices learn the answer by the row. So each node keeps its own queue, an item clears when its row arrives, and no queue is synchronised. The queue never blocks: the transport carries signed rows and cosignatures and reports that a decision row landed, and the host decides from the rows which items present themselves.
